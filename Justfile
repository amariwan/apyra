set shell := ["bash", "-euo", "pipefail", "-c"]
set dotenv-load := true
set export := true

# ----------------------------------------------------------------------
# Konfiguration
# ----------------------------------------------------------------------
UV := "uv"
PYTHON := "python"
HOST := env("HOST", "0.0.0.0")
PORT := env("PORT", "5000")

# Integration-test services (start them with `just infra-up`; Docker is the only
# supported way to run them locally). Override via environment when needed.
export APYRA_TEST_POSTGRES_URL := env("APYRA_TEST_POSTGRES_URL", "postgresql+asyncpg://apyra:apyra@localhost:5432/apyra_test")
export APYRA_TEST_POSTGRES_URL_SYNC := env("APYRA_TEST_POSTGRES_URL_SYNC", "postgresql+psycopg://apyra:apyra@localhost:5432/apyra_test")
export APYRA_TEST_REDIS_URL := env("APYRA_TEST_REDIS_URL", "redis://localhost:6379/15")

# ----------------------------------------------------------------------
# Default
# ----------------------------------------------------------------------
@default:
    just --list

# ----------------------------------------------------------------------
# Entwicklung
# ----------------------------------------------------------------------
sync:
    uv sync --all-packages --all-extras

dev:
    uv run uvicorn main:app --app-dir examples/minimal-api --host {{HOST}} --port {{PORT}} --reload


update:
    uv sync --upgrade --all-extras
# ----------------------------------------------------------------------
# Tests
# ----------------------------------------------------------------------
test *args="":
    uv run pytest {{args}}

test-unit:
    uv run pytest -m unit

test-integration:
    uv run pytest -m integration

test-all:
    uv run pytest

test-cov:
    uv run pytest --cov=packages --cov-report=term-missing --cov-report=xml

# ----------------------------------------------------------------------
# Qualität
# ----------------------------------------------------------------------
lint:
    uv run ruff check .
    uv run ruff format --check .

fmt:
    uv run ruff format .

fix:
    uv run ruff check --fix .
    just fmt

typecheck:
    uv run ty check

version-check:
    uv run python scripts/check_release_versions.py

lock-check:
    uv lock --check

security:
    uv run pip-audit --skip-editable
    uv run bandit -r packages -ll -q
    uv run python scripts/scan_secrets.py

test-infra:
    uv run pytest -m "postgres or redis" --require-infra

# Start throwaway PostgreSQL and Redis in Docker for integration tests.
infra-up:
    docker run -d --rm --name apyra-test-postgres -e POSTGRES_USER=apyra -e POSTGRES_PASSWORD=apyra -e POSTGRES_DB=apyra_test -p 5432:5432 postgres:16-alpine
    docker run -d --rm --name apyra-test-redis -p 6379:6379 redis:7-alpine

infra-down:
    -docker rm -f apyra-test-postgres apyra-test-redis

check: lint typecheck test

# Full pre-release gate. Requires PostgreSQL and Redis (see test-infra).
release-check: lock-check lint typecheck version-check test test-infra security docs-check build sbom manifest validate-release
    @echo "RELEASE CHECK OK"

# ----------------------------------------------------------------------
# Dokumentation
# ----------------------------------------------------------------------
docs-serve:
    uv run --group docs mkdocs serve

docs-build:
    uv run --group docs mkdocs build --strict

docs-check:
    uv run --group docs pytest tests/integration/test_documentation.py -q
    just docs-build

# ----------------------------------------------------------------------
# Packaging
# ----------------------------------------------------------------------
build:
    uv build --all-packages

install-test: build
    rm -rf /tmp/apyra-install-test
    uv venv --python 3.12 /tmp/apyra-install-test
    uv pip install --python /tmp/apyra-install-test/bin/python dist/*.whl
    /tmp/apyra-install-test/bin/python -c "from scripts.workspace_packages import module_map; import importlib; [importlib.import_module(name) for name in module_map().values()]; print('install ok')"

validate-release: build
    uv run python scripts/validate_release.py --dist dist

sbom:
    uv run python scripts/generate_sbom.py --output dist

manifest:
    uv run python scripts/generate_manifest.py --dist dist


# ----------------------------------------------------------------------
# Aufräumen
# ----------------------------------------------------------------------
clean:
    rm -rf .venv .pytest_cache .ruff_cache \
           dist build site htmlcov coverage.xml
    find . -type d -name "__pycache__" -exec rm -rf {} +
    find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete

audit:
    uv run pip-audit
