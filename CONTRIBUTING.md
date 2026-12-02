# Contributing to PORT-FL

See [Local setup](docs/development/local-setup.md) for running the stack locally and [Testing and quality checks](docs/development/testing.md) for the full verification commands. Useful contributions include sharpening a research question, identifying an ambiguous requirement, finding a design assumption that would make two Runs difficult to compare, or implementing capabilities defined in the requirements.

## Where to make a change

| If your change concerns… | Start here |
| --- | --- |
| A question a researcher could investigate | [Example research studies](docs/guide/example-studies.md) — describe what varies, what stays fixed and what the researcher measures. |
| A capability the platform should provide | [Requirements](docs/architecture/requirements.md) — describe an outcome someone can verify. |
| The meaning or lifetime of an Experiment, Variant, Testbed Definition, Deployment or Run | [Domain model](docs/architecture/domain-model.md) — follow one concrete example through the change. |
| A technical choice | [Architecture overview](docs/architecture/overview.md). For a lasting decision with meaningful alternatives, use the [ADR template](docs/architecture/decisions/000-template.md). |
| Backend or frontend code boundaries | [Code organization](docs/architecture/code-organization.md). |

## Development loop

- **Backend (`backend/`):** run `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy app`, `uv run ty check app`, and `uv run bash scripts/test.sh`.
- **Frontend (`frontend/`):** run `bun run lint` and `cd frontend && bun run build` (and `bun run test` for Playwright E2E when UI flows change). Whenever backend OpenAPI schemas change, run `bash ./scripts/generate-client.sh`.
- **Documentation (`docs/`):** run `uv run --group docs mkdocs build --strict`. If you edit a PlantUML diagram in `docs/architecture/diagrams/`, regenerate its companion SVG under `docs/architecture/diagrams/generated/`.
- **Pre-commit (`prek`):** install hooks once with `uv run prek install -f`.

## Submitting a change

1. Create a short feature branch from `main` (or `dev`, if integrating through `dev`).
2. Keep each PR focused on one observable outcome and explain both the problem and how the change addresses it.
3. Keep domain terms consistent with [docs/architecture/domain-model.md](docs/architecture/domain-model.md), use relative links between Markdown pages, and check `git diff --check` before submitting.
