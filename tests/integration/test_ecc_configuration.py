"""Regression checks for the repository-scoped ECC/Codex configuration."""

from __future__ import annotations

import tomllib
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CODEX_ROOT = REPOSITORY_ROOT / ".codex"
AGENT_ROOT = CODEX_ROOT / "agents"


def _read_toml(path: Path) -> dict[str, object]:
    with path.open("rb") as config_file:
        return tomllib.load(config_file)


def test_project_codex_settings_keep_agent_execution_bounded() -> None:
    config = _read_toml(CODEX_ROOT / "config.toml")

    agents = config["agents"]
    assert isinstance(agents, dict)
    assert agents["enabled"] is True
    assert agents["max_concurrent_threads_per_session"] == 3
    assert agents["max_depth"] == 1


def test_project_agents_have_native_codex_contract() -> None:
    agent_files = sorted(AGENT_ROOT.glob("*.toml"))

    assert agent_files
    for agent_file in agent_files:
        agent = _read_toml(agent_file)
        assert isinstance(agent.get("name"), str)
        assert isinstance(agent.get("description"), str)
        instructions = agent.get("developer_instructions")
        assert isinstance(instructions, str)
        assert instructions.strip()
