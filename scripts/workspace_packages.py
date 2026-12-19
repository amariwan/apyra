"""Discover Apyra workspace distributions from package manifests.

The workspace is the single source of truth for the release inventory: every
``packages/*/pyproject.toml`` with a ``[project]`` table is a publishable
distribution. Scripts and recipes use this module instead of maintaining their
own hard-coded package lists.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The metapackage ships no importable module of its own; ``apyra.core`` is the
# smallest installed surface that proves its wheel is importable.
_MODULE_OVERRIDES = {"apyra": "apyra.core"}

_REQUIREMENT_NAME = re.compile(r"[<>=!~\[; ]")


@dataclass(frozen=True)
class Distribution:
    """A publishable Apyra distribution and the metadata needed to release it."""

    name: str
    version: str
    directory: str
    module: str
    dependencies: tuple[str, ...]
    optional_dependencies: dict[str, tuple[str, ...]]

    @property
    def internal_dependencies(self) -> tuple[str, ...]:
        """Names of Apyra dependencies, excluding external requirements."""
        return tuple(
            requirement_name(dependency)
            for dependency in self.dependencies
            if dependency.startswith("apyra")
        )


def requirement_name(requirement: str) -> str:
    """Return the distribution name from a PEP 508 requirement string."""
    return _REQUIREMENT_NAME.split(requirement, maxsplit=1)[0].strip()


def discover_distributions(root: Path = ROOT) -> list[Distribution]:
    """Read every workspace package manifest, sorted by distribution name."""
    distributions: list[Distribution] = []
    for manifest in sorted((root / "packages").glob("*/pyproject.toml")):
        project = tomllib.loads(manifest.read_text(encoding="utf-8"))["project"]
        name = project["name"]
        directory = manifest.parent.name
        distributions.append(
            Distribution(
                name=name,
                version=project["version"],
                directory=directory,
                module=_MODULE_OVERRIDES.get(name, f"apyra.{directory}"),
                dependencies=tuple(project.get("dependencies", [])),
                optional_dependencies={
                    extra: tuple(dependencies)
                    for extra, dependencies in project.get("optional-dependencies", {}).items()
                },
            )
        )
    return sorted(distributions, key=lambda distribution: distribution.name)


def publication_levels(
    distributions: Iterable[Distribution] | None = None,
) -> list[list[str]]:
    """Group distributions into dependency levels for ordered publication.

    Every distribution in a level depends only on distributions in earlier
    levels. Raises ``ValueError`` when the workspace dependency graph contains
    a cycle.
    """
    items = list(distributions) if distributions is not None else discover_distributions()
    remaining = {
        item.name: {
            requirement_name(dependency)
            for dependency in (
                *item.dependencies,
                *(dep for deps in item.optional_dependencies.values() for dep in deps),
            )
            if dependency.startswith("apyra")
        }
        for item in items
    }
    levels: list[list[str]] = []
    while remaining:
        ready = sorted(name for name, dependencies in remaining.items() if not dependencies)
        if not ready:
            raise ValueError("Apyra workspace dependency graph contains a cycle")
        levels.append(ready)
        for name in ready:
            del remaining[name]
        for dependencies in remaining.values():
            dependencies.difference_update(ready)
    return levels


def publication_order(distributions: Iterable[Distribution] | None = None) -> list[str]:
    """Flatten :func:`publication_levels` into the release upload order."""
    return [name for level in publication_levels(distributions) for name in level]


def module_map(distributions: Iterable[Distribution] | None = None) -> dict[str, str]:
    """Map distribution names to the importable module each one ships."""
    items = list(distributions) if distributions is not None else discover_distributions()
    return {item.name: item.module for item in items}
