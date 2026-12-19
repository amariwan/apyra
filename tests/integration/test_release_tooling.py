from __future__ import annotations

from pathlib import Path

import pytest
from check_release_versions import expected_range, validate
from scan_secrets import scan_file
from workspace_packages import (
    Distribution,
    discover_distributions,
    module_map,
    publication_levels,
    publication_order,
)

ROOT = Path(__file__).resolve().parents[2]


def _distribution(name: str, *dependencies: str) -> Distribution:
    return Distribution(
        name=name,
        version="0.1.0",
        directory=name.removeprefix("apyra-") or "meta",
        module=f"apyra.{name}",
        dependencies=tuple(dependencies),
        optional_dependencies={},
    )


def test_workspace_discovery_covers_every_manifest() -> None:
    distributions = discover_distributions()

    manifests = sorted(ROOT.glob("packages/*/pyproject.toml"))
    assert len(distributions) == len(manifests) == 20
    assert len({distribution.name for distribution in distributions}) == len(distributions)


def test_publication_order_starts_with_core_and_ends_with_meta() -> None:
    order = publication_order()

    assert order[0] == "apyra-core"
    assert order[-1] == "apyra"
    assert publication_levels()[0] == ["apyra-core"]
    assert len(order) == 20


def test_publication_levels_detect_cycles() -> None:
    cycle = [
        _distribution("apyra-a", "apyra-b>=0.1.0"),
        _distribution("apyra-b", "apyra-a>=0.1.0"),
    ]

    with pytest.raises(ValueError, match="cycle"):
        publication_levels(cycle)


def test_module_map_covers_every_distribution() -> None:
    modules = module_map()

    assert len(modules) == 20
    assert modules["apyra-core"] == "apyra.core"
    assert modules["apyra-fastapi"] == "apyra.fastapi"
    assert modules["apyra"] == "apyra.core"
    assert all(module.startswith("apyra.") for module in modules.values())


def test_workspace_versions_are_consistent() -> None:
    distributions = discover_distributions()
    version = distributions[0].version

    assert validate(distributions) == []
    assert validate(distributions, expected=version) == []
    assert validate(distributions, expected="9.9.9")
    assert validate(distributions, expected="not-a-version")


def test_expected_range_uses_next_minor_bound() -> None:
    assert expected_range("0.1.0") == ">=0.1.0,<0.2.0"
    assert expected_range("1.2.3") == ">=1.2.3,<1.3.0"


def test_version_validation_rejects_incompatible_constraint() -> None:
    distribution = _distribution("apyra-example", "apyra-core>=0.1.0,<0.3.0")

    problems = validate([distribution])

    assert problems
    assert "apyra-core>=0.1.0,<0.2.0" in problems[0]


def test_version_validation_rejects_mixed_versions() -> None:
    first = _distribution("apyra-a")
    second = Distribution(
        name="apyra-b",
        version="0.2.0",
        directory="b",
        module="apyra.b",
        dependencies=(),
        optional_dependencies={},
    )

    problems = validate([first, second])

    assert problems
    assert "inconsistent versions" in problems[0]


def test_secret_scan_flags_credentials(tmp_path: Path) -> None:
    credential = tmp_path / "settings.py"
    credential.write_text('api_key = "a1b2c3d4e5f6g7h8i9j0k1l2"\n', encoding="utf-8")
    private_key = tmp_path / "key.pem"
    private_key.write_text(
        "-----BEGIN RSA PRIVATE KEY-----\nMIIEow\n-----END RSA PRIVATE KEY-----\n",
        encoding="utf-8",
    )

    assert scan_file(credential)
    assert scan_file(private_key)


def test_secret_scan_allows_placeholders(tmp_path: Path) -> None:
    fixture = tmp_path / "fixture.py"
    fixture.write_text(
        'api_key = "test-api-key-1234567890"\npassword = "changeme-changeme-changeme"\n',
        encoding="utf-8",
    )

    assert scan_file(fixture) == []
