<div align="center">

<img src="docs/assets/apyra-banner.svg" alt="Apyra — Composable infrastructure for FastAPI" width="100%" />

<br />

**Ship the application. Compose the infrastructure.**

A modular, async-first Python toolkit that brings explicit infrastructure building blocks to FastAPI — without replacing the framework you already know.

<br />

[![CI](https://github.com/amariwan/apyra/actions/workflows/ci.yml/badge.svg)](https://github.com/amariwan/apyra/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-2A8D76)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Early%20stage-6E8298)](#project-status)

[Get started](#quickstart) · [Explore architecture](#architecture) · [Browse examples](#examples) · [Read docs](docs/index.md) · [Contribute](CONTRIBUTING.md)

</div>

---

> [!IMPORTANT]
> **Early-stage project · v0.1.0 source.** Apyra is **not yet published to PyPI**, and its public interfaces may change. The quickstart below uses the repository checkout. A passing CI badge does not mean every optional integration has been validated for production.

## Why Apyra?

**FastAPI handles requests beautifully. Production applications need more than request handling.**

Authentication, persistence, object storage, caching, background work, event delivery, and observability each introduce their own interfaces and lifecycle concerns. Apyra gives you optional, typed components for these responsibilities so you can **compose an application intentionally** rather than adopt an all-or-nothing platform.

| | With FastAPI | Add Apyra when you need… |
| :-- | :-- | :-- |
| **HTTP** | Routes, dependencies, validation, OpenAPI | App factories and shared HTTP integration |
| **Security** | Your choice of auth integration | Token validation, authorization primitives, policy composition |
| **Data** | Your choice of ORM or database client | Async repository and database infrastructure |
| **Operations** | Your choice of middleware and SDKs | Logging, monitoring, tasks, messaging, and workflows |

**Design principles:** lightweight core · explicit composition · opt-in integrations · async-first · typed APIs.

Apyra is a **20-distribution [uv](https://docs.astral.sh/uv/) workspace** under the `apyra.*` Python namespace. This is a set of independently buildable packages, not 20 dependencies that every application must install.

## Quickstart

**Prerequisites:** Python 3.12+ and [uv](https://docs.astral.sh/uv/). Docker and Node.js are not needed for this example.

### 1 · Run the minimal API from source

```bash
git clone https://github.com/amariwan/apyra.git
cd apyra
uv sync --all-packages --all-extras

uv run --project examples/minimal-api uvicorn main:app \
  --app-dir examples/minimal-api \
  --host 127.0.0.1 --port 5000
```

### 2 · Send your first request

```bash
curl --fail http://127.0.0.1:5000/api/hello
# {"message":"Hello from Apyra"}
```

Explore the generated OpenAPI UI at **[127.0.0.1:5000/docs](http://127.0.0.1:5000/docs)**.

### 3 · See the application code

The example above runs the actual [`examples/minimal-api/main.py`](examples/minimal-api/main.py):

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

**What happens here?** You use ordinary FastAPI routes. Apyra's `create_app` assembles an application with the chosen routers and settings. The configured `/api` prefix makes the route available at `/api/hello`. No database, Redis, or authentication provider is required for this example.

**Next:** [Five-minute quickstart](docs/getting-started/quickstart.md) · [Installation paths](docs/getting-started/installation.md)

## Architecture

Apyra is a collection of **building blocks**, not a new HTTP runtime. Your application chooses its dependencies; the integration packages do not silently enable every provider.

### System composition

```mermaid
flowchart TB
    A["Your Python / FastAPI application"]
    F["apyra-fastapi<br/>HTTP integration & app composition"]
    C["apyra-core<br/>Settings · errors · primitives"]

    subgraph OPTIONAL["Optional application infrastructure"]
      direction LR
      SEC["apyra-auth<br/>apyra-security"]
      DATA["apyra-db<br/>apyra-storage · apyra-cache"]
      ASYNC["apyra-events<br/>apyra-messaging · apyra-tasks"]
      OPS["apyra-observability<br/>apyra-workflow · apyra-ai"]
    end

    A --> F
    F --> C
    A -. "opt in" .-> SEC
    A -. "opt in" .-> DATA
    A -. "opt in" .-> ASYNC
    A -. "opt in" .-> OPS

    classDef app fill:#132f43,stroke:#58c6c0,color:#f4fafc,stroke-width:2px;
    classDef primary fill:#233e51,stroke:#75b5d5,color:#fff;
    classDef optional fill:#eef7f7,stroke:#68a8a3,color:#183640;
    class A app;
    class F,C primary;
    class SEC,DATA,ASYNC,OPS optional;
```

**How to read this:** solid arrows show the basic HTTP composition. Dashed arrows show optional adoption by the application, not a literal dependency graph. Each optional module provides contracts or adapters for a specific infrastructure concern.

### From HTTP request to response

```mermaid
sequenceDiagram
    autonumber
    actor Client
    participant App as FastAPI / Apyra app
    participant Router as FastAPI router
    participant Logic as Application logic

    Client->>App: GET /api/hello
    App->>Router: Route /api/hello
    Router->>Logic: hello()
    Logic-->>Router: {"message": "Hello from Apyra"}
    Router-->>App: JSON response
    App-->>Client: HTTP 200
```

This diagram illustrates the [minimal example](examples/minimal-api/main.py); it does **not** imply extra middleware, database calls, or background workers.

### Modular package boundaries

```mermaid
flowchart LR
    M["apyra metapackage"] --> C["apyra-core"]
    M -. "web extra" .-> F["apyra-fastapi"]
    F --> C
    F --> AUTH["apyra-auth"]
    APP["Consumer application"] --> F
    APP -. "selects" .-> DB["apyra-db"]
    APP -. "selects" .-> STORAGE["apyra-storage"]
    APP -. "selects" .-> EV["apyra-events"]

    classDef core fill:#163d4b,stroke:#54c6b7,color:#fff;
    classDef integration fill:#e7f2f7,stroke:#6ca9ca,color:#153445;
    class C core;
    class M,F,AUTH,APP,DB,STORAGE,EV integration;
```

This focused dependency sketch highlights the metapackage, the FastAPI integration, and selected opt-in packages. For the full architecture, see the [architecture overview](docs/architecture/overview.md) and [repository architecture source](docs/architecture/apyra-architecture.mmd).

## Choose only what you need

| Capability | Modules | Learn with |
| :-- | :-- | :-- |
| **API foundation** | `apyra-core`, `apyra-fastapi` | [Minimal API](examples/minimal-api) |
| **Authentication & policy** | `apyra-auth`, `apyra-security` | [Authenticated API](examples/authenticated-api) |
| **Persistence** | `apyra-db` | [Database API](examples/database-api) |
| **Storage & caching** | `apyra-storage`, `apyra-cache` | [Storage](examples/storage-api) · [Cache](examples/cache-api) |
| **Events & messaging** | `apyra-events`, `apyra-messaging` | [Events](examples/events-api) · [Messaging guide](docs/guides/messaging.md) |
| **Background work** | `apyra-tasks`, `apyra-workflow` | [Tasks](docs/guides/tasks.md) · [Workflow](docs/guides/workflow.md) |
| **Operations** | `apyra-observability` | [Observability guide](docs/guides/observability.md) |
| **Other integrations** | `apyra-ai`, `apyra-email`, `apyra-channels`, `apyra-i18n` | [Package reference](docs/reference/index.md) |
| **Application structure** | `apyra-domain`, `apyra-application`, `apyra-cli` | [Architecture](docs/architecture/overview.md) |

**Note:** Feature depth and production guarantees vary by package. Review package documentation and the [release readiness assessment](docs/release/readiness-assessment.md) before relying on optional integrations.

## Examples

| Example | What it demonstrates |
| :-- | :-- |
| [Minimal API](examples/minimal-api) | Small application using `create_app` |
| [Authenticated API](examples/authenticated-api) | JWT issuance and role/scope guards |
| [Database API](examples/database-api) | SQLite repositories and CRUD |
| [Storage API](examples/storage-api) | Local filesystem upload/download |
| [Cache API](examples/cache-api) | Caching decorator |
| [Events API](examples/events-api) | Typed event bus |
| [Enterprise reference](examples/enterprise-reference) | Broader integration example |

The [quickstart guide](docs/getting-started/quickstart.md) also demonstrates a generated project and its first test.

## Developing Apyra

The repository uses [uv](https://docs.astral.sh/uv/), [Ruff](https://docs.astral.sh/ruff/), [ty](https://docs.astral.sh/ty/), and [pytest](https://docs.pytest.org/). [just](https://github.com/casey/just) provides optional task shortcuts.

```bash
uv sync --all-packages --all-extras
just check       # Ruff + ty + full pytest run
just docs-build  # Strict MkDocs build
just build       # Build all publishable distributions
```

Without `just`, use `uv run ruff check .`, `uv run ruff format --check .`, `uv run ty check`, and `uv run pytest` directly.

**Integration tests:** PostgreSQL and Redis scenarios may require extra services. Skipped tests are not proof those integrations work. See the [testing guide](docs/guides/testing.md) and [release validation](docs/release/validation.md).

## Project status

**Apyra is early-stage software, currently at v0.1.0 in source.** APIs may change and there is no verified public package-index release. The project's CI and publishing workflows exist, but they are not a substitute for an audited release.

- [Changelog](CHANGELOG.md) — changes and compatibility notes
- [Release readiness](docs/release/readiness-assessment.md) — what must pass before publishing
- [Release runbook](docs/release/runbook.md) — validation and publishing process
- [Documentation](docs/index.md) — current source-hosted docs

The next milestones are API stabilization, independently validated distributions, a public release, and hosted versioned documentation.

## Community

Have a question, found a bug, or want to contribute?

[Open an issue](https://github.com/amariwan/apyra/issues) · [Start a discussion](https://github.com/amariwan/apyra/discussions) · [Read contributing guidelines](CONTRIBUTING.md)

For vulnerabilities, follow [SECURITY.md](SECURITY.md) rather than filing a public issue. Contributions are covered by the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

Apyra is open source under the [MIT License](LICENSE).
