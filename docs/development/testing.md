# Testing and quality

!!! success "Status: Available"
    Run the checks for every package your change touches before opening a pull request.

## Backend (`backend/`)

Ensure PostgreSQL is running (`docker compose up -d db mailpit`) and migrations are up to date (`uv run bash scripts/prestart.sh`), then from `backend/`:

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

From the project root, run Biome and the TypeScript/Vite production build. `bun run lint` applies automatic fixes, so review `git diff` afterwards:

```bash
# Lint and formatting (Biome)
bun run lint

# Type check and production build
(cd web && bun run build)
```

### End-to-end tests (Playwright)

Use a disposable local test database and stop any local FastAPI server on port `8000`. From the repository root, start the Compose stack with open registration enabled so signup and email recovery specs can execute:

```bash
docker compose run --rm backend bash scripts/prestart.sh
ALLOW_OPEN_REGISTRATION=true docker compose up -d --wait backend mailpit
VITE_API_URL=http://localhost:8000 MAILPIT_HOST=http://localhost:8025 bun run test
```

Use `bun run test:ui` to run Playwright interactively. Stop the test stack with `docker compose down` (add `-v` to wipe project volumes, including database contents).

## Documentation

Build the MkDocs Material site in strict mode and run the automated documentation and example validator from the repository root:

```bash
uv run --group docs mkdocs build --strict
python3 scripts/check_docs.py --site-dir site
git diff --check
```

`scripts/check_docs.py` verifies:

- Valid JSON syntax and semantic consistency across every example under `docs/examples/` (declared subnet/node/link/profile/task references, acyclic links, strictly ordered schedule timestamps before `max_duration`, Variant merge resolution and explicit seeds on comparative examples).
- The [local hyperparameter merge exercise](../reference/integrations/hyperparameters.md#try-it-locally) against `docs/examples/intrusion-detection/portfl.json` and `training.json`.
- Internal HTML anchor validity across the built MkDocs `site/` output when `--site-dir` is passed.

If you edit a PlantUML source under `docs/architecture/diagrams/`, regenerate its companion SVG under `docs/architecture/diagrams/generated/`.

## Continuous integration (GitHub Actions)

PR check workflows run on pull requests targeting `main` and enable `concurrency.cancel-in-progress: true` so pushing a new commit cancels stale PR runs. The `docs` workflow is the exception: it sets `cancel-in-progress: false` on the `pages` concurrency group so GitHub Pages deployments on `main` are not interrupted mid-deploy.

| Workflow | Trigger / path filter | Notes |
| --- | --- | --- |
| `pre-commit` | Every PR to `main` | Runs `prek` on changed files (**required** by `main` ruleset). |
| `test-backend` | PRs to `main` touching `backend/**`, `compose*.yml`, `.env.example`, `pyproject.toml`, `uv.lock`, `.github/workflows/test-backend.yml` | Reports `test-backend-alls-green` (**required** by `main` ruleset; skipped cleanly on docs-only PRs). |
| `playwright` | PRs to `main` touching `backend/**`, `web/**`, `.env.example`, `compose*.yml`, `.github/workflows/playwright.yml` | Runs single-shard Playwright E2E suite and reports `alls-green-playwright`. |
| `test-docker-compose` | PRs to `main` touching `backend/**`, `web/**`, `compose*.yml`, `.env.example`, `.github/workflows/test-docker-compose.yml` | Builds and smoke-tests the full Docker Compose stack. |
| `docs` | PRs and pushes to `main` touching `docs/**`, `mkdocs.yml`, `pyproject.toml`, `uv.lock`, `scripts/check_docs.py`, `.github/workflows/docs.yml` | Runs `mkdocs build --strict` and `scripts/check_docs.py` on PRs; deploys GitHub Pages on `main` (`cancel-in-progress: false`). |
| `zizmor` | PRs to `main` touching `.github/**` | Audits GitHub Actions workflow security (run locally with `uv run zizmor .`). |
| `guard-dependencies` | PRs to `main` touching `pyproject.toml` or `uv.lock` | Restricts dependency file edits to repository owners, members or Dependabot. |
