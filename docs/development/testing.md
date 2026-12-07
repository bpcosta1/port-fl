# Testing and quality checks

Run the checks for every package you touch before opening a pull request.

## Backend (`backend/`)

Make sure PostgreSQL is running (`docker compose up -d db mailpit`) and the schema is up to date (`uv run bash scripts/prestart.sh`), then from `backend/`:

```bash
# Lint, formatting and type checks
uv run ruff check .
uv run ruff format --check .
uv run mypy app
uv run ty check app

# Test suite with coverage
uv run bash scripts/test.sh
```

Coverage reports are written to `backend/htmlcov/index.html`. CI enforces at least 90% coverage on `backend/app`.

## Web console (`web/`)

From the project root or `web/`:

```bash
# Lint and formatting (Biome)
bun run lint

# Type check and production build
cd web && bun run build
```

### End-to-end tests (Playwright)

Start the Compose stack with open registration enabled for the signup and email recovery tests:

```bash
docker compose run --rm backend bash scripts/prestart.sh
ALLOW_OPEN_REGISTRATION=true docker compose up -d --wait backend mailpit
VITE_API_URL=http://localhost:8000 MAILPIT_HOST=http://localhost:8025 bun run test
```

Use `bun run test:ui` to run Playwright interactively, and `docker compose down -v` afterwards to clean up test data.

## Documentation

Build the MkDocs Material site in strict mode to catch broken relative links or invalid configuration:

```bash
uv run --group docs mkdocs build --strict
```

If you edit a PlantUML source under `docs/architecture/diagrams/`, regenerate its companion SVG under `docs/architecture/diagrams/generated/`.

## Continuous integration (GitHub Actions)

All CI checks run on pull requests targeting `main`, with `concurrency` cancellation so pushing a new commit cancels stale runs:

| Workflow | Trigger | Notes |
| --- | --- | --- |
| `pre-commit` | Every PR to `main` | Runs `prek` on changed files (**required** by `main` ruleset). |
| `test-backend` | Every PR to `main` | Path-filtered to backend/Compose/lockfiles; reports `test-backend-alls-green` (**required** by `main` ruleset, skipped cleanly on docs-only PRs). |
| `playwright` | Every PR to `main` | Path-filtered to `backend/` and `web/`; runs single-shard E2E suite. |
| `test-docker-compose` | PRs touching stack files | Builds and smoke-tests the full Docker Compose stack. |
| `docs` | PRs & pushes to `main` touching docs | Runs `mkdocs build --strict` on PRs and deploys GitHub Pages on pushes to `main`. |
| `zizmor` | PRs touching `.github/**` | Audits GitHub Actions workflow security (run locally with `uv run zizmor .`). |
