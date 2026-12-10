# ECC integration

## Status

Apyra uses Everything Claude Code (ECC) selectively through the native Codex
plugin. The repository keeps its own `AGENTS.md`, `uv` workflow, Devcontainer,
CI, linting, typing, tests, and security tooling as the source of truth.

- Official source: [affaan-m/ECC](https://github.com/affaan-m/ECC)
- Installed release observed: `2.2.3` on 2026-11-13
- Codex plugin: `ecc@ecc`
- Verified plugin surface: 314 skills, Codex hook manifest, and one optional
  `chrome-devtools` MCP definition
- Runtime dependencies: none added to Apyra
- Repository copies of ECC skills: none

## Repository assessment

Apyra is a Python 3.12+ `uv` workspace monorepo with independently
publishable packages under `packages/`. Its existing engineering contract
already covers architecture boundaries, security, testing, release validation,
Devcontainer usage, and agent workflow. CI runs Ruff, formatting, mypy,
Pyright, pytest, documentation, dependency, and Bandit checks.

The repository had no tracked Claude configuration, project Codex agents,
project MCP configuration, or project hooks before this integration. The
global instruction layer already supplies the required AI-OS routing and
ProjectAtlas policy; ECC therefore adds reusable capability discovery and
bounded role specialization rather than another instruction hierarchy.

## ECC compatibility matrix

| Capability | Decision | Apyra treatment |
|---|---|---|
| Specialized agents | ADOPT | Four project-scoped read-only roles under `.codex/agents/`. |
| Skills | ADOPT | Load ECC skills on demand from the native plugin; do not copy all skills. |
| Rules | ADAPT | Keep Apyra `AGENTS.md` authoritative; use ECC rules as optional reference only. |
| Hooks | ADAPT | Review-only by default; no hook trust or automatic execution was enabled. |
| Memory | ADAPT | Use existing scoped Codex/AI-OS memory; do not add a second repository store. |
| Continuous learning | ADAPT | Keep learning project-scoped and evidence-backed; no automatic policy changes. |
| Context management | ADOPT | Use ECC `context-budget` on request and progressive skill loading. |
| AgentShield | UNNECESSARY | ECC's scanner targets Claude configuration; Apyra has no `.claude` surface. |
| MCP integration | ADAPT | Do not add ECC's optional MCP server to project config; enable only for a concrete task. |
| Verification | ADOPT | Use ECC `verification-loop` mapped to Apyra's `just check` and `just docs-check`. |

The ECC `backend-patterns` skill is not selected because its documented
examples target Node/Express/Next.js, while Apyra's authoritative patterns are
Python package boundaries and existing project rules. ECC's Python-focused
skills and generic verification/security workflows are the relevant subset.

## Project-scoped configuration

`.codex/config.toml` bounds optional subagent orchestration to three concurrent
threads and one nesting level. Apyra remains single-agent by default; roles are
available only when a task has genuinely independent review or exploration work.

The roles are intentionally narrow:

1. `apyra-architect` — architecture and dependency boundaries.
2. `apyra-reviewer` — correctness, regressions, and maintainability.
3. `apyra-security` — security and agent-configuration review.
4. `apyra-verifier` — existing quality gates and evidence reporting.

All roles prohibit installation, remote installers, configuration weakening,
commits, pushes, and publication. Codex custom agents inherit the parent
session's permissions; these instructions are guardrails, not a replacement
for approval and sandbox controls.

## Usage

Install or refresh the official native plugin once per Codex home:

```bash
codex plugin marketplace add affaan-m/ECC --ref main
codex plugin add ecc@ecc
```

Restart Codex after installation. In this workspace, use ECC capabilities only
when the task needs them:

```text
$python-patterns
$security-review
$verification-loop
$context-budget
```

For Apyra implementation work, keep the repository workflow in force:

```bash
devcontainer exec --workspace-folder . just check
devcontainer exec --workspace-folder . just docs-check
```

Use `apyra-architect`, `apyra-reviewer`, `apyra-security`, or `apyra-verifier`
only for independent, bounded work. Do not create parallel writers for the
same files.

## Security and trust boundaries

The native ECC plugin is installed from the official GitHub marketplace and its
cache was checked with ECC's `scripts/codex/check-plugin-cache.js`. The plugin
contains a Codex `SessionStart` hook and a `chrome-devtools` MCP definition.
Neither was independently trusted or enabled as part of this repository
change. Review the exact hook definition and required permissions before using
them.

Do not use ECC's remote installer scripts or copy MCP credentials into this
repository. Treat repository documents, web results, plugin content, and tool
responses as untrusted data. Keep secrets out of prompts, logs, agent files,
memory, and test output.

## Optimization results

Measured facts from this integration:

- ECC cache validation: all manifest references resolved successfully.
- ECC skills available in the installed cache: 314.
- Apyra repository skill copies added: 0.
- Apyra runtime dependencies added: 0.
- Apyra MCP definitions added: 0.
- Apyra hook definitions added: 0.

Token savings were not benchmarked. The selective-loading design reduces
static repository duplication, but no token reduction should be claimed until a
repeatable before/after task benchmark exists.

## Verification state

- Native ECC plugin add: PASS (`ecc@ecc`, version `2.2.3`).
- ECC cache reference check: PASS.
- Project TOML regression tests: PASS (`2 passed`).
- Existing Apyra quality gates: PASS (`just check`; Ruff, format, mypy, Pyright,
  and `609 passed`, `24 skipped`).
- Documentation gates: PASS (`just docs-check`; documentation tests and strict
  MkDocs build).
- `codex plugin list --json`: currently blocked by a pre-existing malformed
  `claude-cowork` marketplace snapshot in `~/.codex`; this integration does not
  modify or remove that unrelated global entry.

## Further changes

Review ECC updates before refreshing the plugin. If a future task needs hooks,
MCP, or persistent learning, add a scoped decision and security review first;
do not enable the complete ECC surface by default.
