# Apyra

**Composable infrastructure for FastAPI.**

Build Python backends with explicit, opt-in building blocks for authentication, persistence, storage, messaging, observability, background tasks, and more—without replacing FastAPI.

[![CI](https://github.com/amariwan/apyra/actions/workflows/ci.yml/badge.svg)](https://github.com/amariwan/apyra/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB)](https://www.python.org/downloads/)
[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **Early-stage project (v0.1.0 source).** Public APIs may change. The Apyra packages are **not yet published to PyPI**; follow the source-checkout quickstart below. CI is a live status indicator, not a guarantee of production readiness.

**[Quickstart](#quickstart)** · **[Examples](#examples)** · **[Architecture](#architecture)** · **[Documentation](docs/index.md)** · **[Contributing](CONTRIBUTING.md)**

## Why Apyra?

FastAPI already provides routing, dependency injection, and OpenAPI. Apyra focuses on the infrastructure around an API, so you can adopt only the integrations your application needs.

- **Start small:** core primitives and FastAPI integration, without pulling in every infrastructure provider.
- **Compose explicitly:** application factories, adapters, and dependencies are wired intentionally.
- **Choose your building blocks:** database, authentication, cache, storage, events, messaging, workflows, and more are separate distributions.
- **Stay typed and async-first:** Python 3.12+, typed public packages (PEP 561), and an async-oriented API design.

Apyra is a **20-distribution uv workspace** under the `apyra.*` Python namespace. It complements FastAPI; it does not replace FastAPI or its ecosystem.

## Quickstart

**Requirements:** Python 3.12+ and [uv](https://docs.astral.sh/uv/). These commands run the checked-in source; no PyPI release, Docker, or Devcontainer is required.

```bash
git clone https://github.com/amariwan/apyra.git
cd apyra
uv sync --all-packages --all-extras
uv run --project examples/minimal-api uvicorn main:app \
  --app-dir examples/minimal-api --host 127.0.0.1 --port 5000
```

Open [http://127.0.0.1:5000/docs](http://127.0.0.1:5000/docs) for interactive API documentation, or try:

```bash
curl --fail http://127.0.0.1:5000/api/hello
# {"message":"Hello from Apyra"}
```

### The application you're running

From [`examples/minimal-api/main.py`](examples/minimal-api/main.py):

```python
from fastapi import APIRouter

from apyra.core import Settings
from apyra.fastapi import create_app

router = APIRouter()


@router.get("/hello")
async def hello() -> dict[str, str]:
    return {"message": "Hello from Apyra"}


app = create_app(
    title="Minimal Apyra API",
    routers=[router],
    settings=Settings(api_prefix="/api"),
)
```

For project generation, a protected endpoint, and tests, follow the [five-minute quickstart](docs/getting-started/quickstart.md).

## What can you build?

| Need | Apyra packages | Working examples or guides |
| --- | --- | --- |
| HTTP application | `apyra-fastapi`, `apyra-core` | [Minimal API](examples/minimal-api) |
| Authentication and authorization | `apyra-auth`, `apyra-security` | [Authenticated API](examples/authenticated-api) |
| Database persistence | `apyra-db` | [Database API](examples/database-api) |
| File and object storage | `apyra-storage` | [Storage API](examples/storage-api) |
| Caching | `apyra-cache` | [Cache API](examples/cache-api) |
| Typed events | `apyra-events` | [Events API](examples/events-api) |
| Messaging, outbox, idempotency | `apyra-messaging` | [Messaging guide](docs/guides/messaging.md) |
| Background work and workflows | `apyra-tasks`, `apyra-workflow` | [Tasks](docs/guides/tasks.md) · [Workflows](docs/guides/workflow.md) |
| Logging and instrumentation | `apyra-observability` | [Observability guide](docs/guides/observability.md) |

Other workspace packages cover AI clients, email, realtime channels, internationalization, domain/application contracts, and a developer CLI. See the [package reference](docs/reference/index.md) and [repository packages](packages/) for the full list.

## Architecture

Apyra separates the HTTP integration from core primitives and optional infrastructure packages.

```mermaid
flowchart TD
    App["Your FastAPI application"] --> Http["apyra-fastapi"]
    Http --> Core["apyra-core"]
    App --> Optional["Opt-in infrastructure packages"]
    Optional --> Core
    Optional --> Services["Database · Auth · Storage · Cache · Events · …"]
```

This diagram illustrates **how you compose Apyra**, not every package-to-package dependency.

- `apyra-core` does not depend on FastAPI or optional infrastructure providers.
- Packages use the [PEP 420](https://peps.python.org/pep-0420/) implicit `apyra` namespace.
- The `apyra` metapackage provides installation bundles, including optional extras.
- Packages are independently buildable, but compatibility and APIs are still being stabilized.

Read the [architecture overview](docs/architecture/overview.md) for boundaries and dependency details.

## Examples

Start with the [minimal API](examples/minimal-api), then explore:

- [Authentication with JWT and role/scope guards](examples/authenticated-api)
- [SQLite repositories and CRUD](examples/database-api)
- [Filesystem upload and download](examples/storage-api)
- [Response caching](examples/cache-api)
- [Typed event bus](examples/events-api)
- [Enterprise reference application](examples/enterprise-reference)

See the [installation guide](docs/getting-started/installation.md) for the current supported setup.

## Development

Apyra uses **uv**, **Ruff**, **ty**, and **pytest**. [just](https://github.com/casey/just) is an optional shortcut for the repository's common tasks.

```bash
uv sync --all-packages --all-extras
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run pytest
```

With `just` installed, `just check` runs linting, type checking, and pytest. For the full release criteria, consult the [release readiness guide](docs/release/readiness-assessment.md). Some infrastructure tests need PostgreSQL or Redis; a skipped test does not count as validation of that integration.

To build and inspect the documentation:

```bash
just docs-build
just docs-serve
```

The MkDocs site is currently maintained in this repository; a public documentation site is not yet available.

## Status and roadmap

**Status: early-stage.** This repository contains v0.1.0 source code, examples, documentation, and CI/release workflows. **No public PyPI or GitHub release is claimed here.** Review [CHANGELOG.md](CHANGELOG.md) for changes and the [release runbook](docs/release/runbook.md) for publication criteria.

Current priorities:

- Stabilize public package APIs and compatibility guarantees.
- Complete release validation and publish the first PyPI distributions.
- Improve package-level documentation and independent installation guidance.
- Publish versioned documentation.

## Contributing and support

Contributions and feedback are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), the [Code of Conduct](CODE_OF_CONDUCT.md), and the [testing guide](docs/guides/testing.md) before opening a PR.

- [Issues](https://github.com/amariwan/apyra/issues) — bugs and feature requests
- [Discussions](https://github.com/amariwan/apyra/discussions) — questions and design ideas
- [Security policy](SECURITY.md) — report vulnerabilities privately, not in public issues

## License

Apyra is licensed under the [MIT License](LICENSE).
