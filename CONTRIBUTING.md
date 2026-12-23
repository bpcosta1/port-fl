# Contributing to PORT-FL

See [Local setup](docs/development/local-setup.md) for running the stack locally and [Testing and quality checks](docs/development/testing.md) for the full verification commands. Useful contributions include sharpening a research question, identifying an ambiguous requirement, finding a design assumption that would make two Runs difficult to compare, or implementing capabilities defined in the requirements.

## Where to make a change

| If your change concerns… | Start here |
| --- | --- |
| A question a researcher could investigate | [Example studies](docs/guide/examples/index.md) - describe what varies, what stays fixed and what the researcher measures. |
| A capability the platform should provide | [Requirements](docs/architecture/requirements.md) - describe an outcome someone can verify. |
| The meaning or lifetime of an Experiment, Variant, Testbed Definition, Deployment or Run | [Domain model](docs/architecture/domain-model.md) - follow one concrete example through the change. |
| A technical choice | [Architecture overview](docs/architecture/overview.md). For a lasting decision with meaningful alternatives, use the [ADR template](docs/architecture/decisions/000-template.md). |
| Backend or web console code boundaries | [Code organization](docs/architecture/code-organization.md). |

## Development loop

- **Backend (`backend/`):** run `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy app`, `uv run ty check app`, and `uv run bash scripts/test.sh`.
- **Web console (`web/`):** run `bun run lint` and `cd web && bun run build` (and `bun run test` for Playwright E2E when UI flows change). Whenever backend OpenAPI schemas change, run `bash ./scripts/generate-client.sh`.
- **Documentation (`docs/`):** run `uv run --group docs mkdocs build --strict` and `python3 scripts/check_docs.py --site-dir site`. If you edit a PlantUML diagram in `docs/architecture/diagrams/`, regenerate its companion SVG under `docs/architecture/diagrams/generated/`.
- **Pre-commit (`prek`):** install hooks once with `uv run prek install -f`.

## Submitting a change

1. Create a short feature branch from `main` (for example, `feat/experiments-domain` or `docs/update-setup`). Direct pushes to `main` are blocked by the repository ruleset.
2. Keep each PR focused on one observable outcome and explain both the problem and how the change addresses it.
3. Keep domain terms consistent with [docs/architecture/domain-model.md](docs/architecture/domain-model.md), use relative links between Markdown pages, and check `git diff --check` before submitting.
4. Open a pull request targeting `main` using [.github/pull_request_template.md](.github/pull_request_template.md) and link the tracked issue with a closing keyword (for example, `Closes #<n>`) when applicable. The `pre-commit` and `test-backend-alls-green` checks must pass before merging (docs-only PRs skip the heavy backend test run automatically). Squash-merge to keep `main` history clean; merged feature branches are deleted automatically.
5. Tag releases directly on `main` (for example, `v0.1.0`) when cutting a milestone.
