# Contributing

!!! success "Status: Available"
    Follow this workflow for all code, example and documentation contributions to PORT-FL.

## Branching and pull requests

1. Create a short feature branch from `main` (for example `feat/experiments-domain` or `docs/update-setup`). Direct pushes to `main` are blocked by the repository ruleset.
2. Keep each PR focused on one observable outcome and preserve unrelated working-tree changes.
3. Explain the problem, the observable behavior change, which checks ran locally and any remaining assumptions (for example, a cyber range capability not exercised locally).
4. Open a pull request targeting `main`. The `pre-commit` and `test-backend-alls-green` checks must pass before merging (docs-only PRs skip the backend test run automatically).
5. Squash-merge keeps `main` history linear; merged feature branches are deleted automatically.

## Keeping code and documentation in sync

- Use domain terms consistently with the [Glossary](../reference/glossary.md) and [Conceptual domain model](../architecture/domain-model.md).
- Mark every new documentation page with its implementation status (**Available**, **Experimental**, **Planned** or **Proposal**).
- Keep runnable examples under `docs/examples/` and embed them via `--8<--` snippets so rendered blocks and downloads never diverge.
- Regenerate `web/src/client/` with `bash ./scripts/generate-client.sh` whenever FastAPI routes or schemas change.
- Regenerate companion SVGs under `docs/architecture/diagrams/generated/` whenever editing `.puml` sources under `docs/architecture/diagrams/`.

## Pre-submission checklist

- Run all affected checks from [Testing and quality](testing.md).
- Inspect `git diff --check` for trailing whitespace or conflict markers.
- Confirm relative links resolve under `uv run --group docs mkdocs build --strict` and `python3 scripts/check_docs.py --site-dir site`.

See the root [CONTRIBUTING.md](https://github.com/bpc0sta/port-fl/blob/main/CONTRIBUTING.md) for the short repository summary.
