"""Workspace-wide pytest configuration."""

from __future__ import annotations

from collections.abc import Generator

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--require-infra",
        action="store_true",
        default=False,
        help="Fail instead of skipping tests that require PostgreSQL or Redis.",
    )


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[None]
) -> Generator[pytest.TestReport, pytest.TestReport, pytest.TestReport]:
    report = yield
    requires_infra = any(item.iter_markers(name=name) for name in ("postgres", "redis"))
    if report.skipped and requires_infra and item.config.getoption("--require-infra"):
        report.outcome = "failed"
        report.longrepr = (
            f"--require-infra: {item.nodeid} was skipped instead of verified: {report.longrepr}"
        )
    return report
