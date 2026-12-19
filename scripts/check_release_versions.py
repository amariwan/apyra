"""Validate release version consistency across the Apyra workspace.

Checks that every distribution shares one version, that internal dependency
constraints pin the compatible minor range, and optionally that the workspace
matches an expected release version (used by the publish workflow).
"""

from __future__ import annotations

import argparse
import re
import sys

from workspace_packages import Distribution, discover_distributions, requirement_name

_SPECIFIER = re.compile(r"^[A-Za-z0-9._-]+(?:\[[^\]]+\])?(?P<specifier>.*)$")


def expected_range(version: str) -> str:
    """Return the compatible minor range for a release version."""
    major, minor, *_rest = version.split(".")
    return f">={version},<{major}.{int(minor) + 1}.0"


def internal_requirements(distribution: Distribution) -> list[str]:
    """Collect every Apyra requirement from required and optional dependencies."""
    requirements = list(distribution.dependencies)
    for dependencies in distribution.optional_dependencies.values():
        requirements.extend(dependencies)
    return [requirement for requirement in requirements if requirement.startswith("apyra")]


def validate(distributions: list[Distribution], expected: str | None = None) -> list[str]:
    """Return human-readable problems; an empty list means the release is consistent."""
    problems: list[str] = []
    versions = sorted({distribution.version for distribution in distributions})
    if len(versions) != 1:
        details = ", ".join(f"{d.name}={d.version}" for d in distributions)
        problems.append(f"Workspace distributions have inconsistent versions: {details}")
        return problems
    version = versions[0]
    if expected is not None:
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", expected):
            problems.append(f"Invalid release version: {expected!r}")
        elif version != expected:
            problems.append(f"Workspace version {version!r} does not match expected {expected!r}")
    compatible = expected_range(version)
    for distribution in distributions:
        for requirement in internal_requirements(distribution):
            match = _SPECIFIER.match(requirement)
            specifier = match.group("specifier") if match else ""
            if specifier != compatible:
                problems.append(
                    f"{distribution.name} requires {requirement!r}; "
                    f"expected {requirement_name(requirement)}{compatible}"
                )
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", help="Release version that the workspace must match")
    args = parser.parse_args()

    distributions = discover_distributions()
    problems = validate(distributions, args.expected)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"Validated {len(distributions)} distributions at version {distributions[0].version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
