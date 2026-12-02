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

## Frontend (`frontend/`)

From the project root or `frontend/`:

```bash
# Lint and formatting (Biome)
bun run lint

# Type check and production build
cd frontend && bun run build
```

### End-to-end tests (Playwright)

Start the Compose stack and run Playwright:

```bash
docker compose run --rm backend bash scripts/prestart.sh
docker compose up -d --wait backend
bun run test
```

Use `bun run test:ui` to run Playwright interactively, and `docker compose down -v` afterwards to clean up test data.

## Documentation

Build the MkDocs Material site in strict mode to catch broken relative links or invalid configuration:

```bash
uv run --group docs mkdocs build --strict
```

If you edit a PlantUML source under `docs/architecture/diagrams/`, regenerate its companion SVG under `docs/architecture/diagrams/generated/`.
