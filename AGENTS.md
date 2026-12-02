# Working on PORT-FL

- Start with [docs/architecture/domain-model.md](docs/architecture/domain-model.md) for vocabulary and [docs/architecture/code-organization.md](docs/architecture/code-organization.md) for module boundaries, dependency direction, and naming rules.
- Keep `README.md` accurate about shipped capabilities and use `docs/guide/` for researcher workflows and candidate studies.
- Preserve unrelated working-tree changes and keep each change focused on one observable outcome.
- When opening or updating pull requests, follow [.github/pull_request_template.md](.github/pull_request_template.md) and link the tracked issue with a closing keyword (for example, `Closes #<n>`) when applicable.
- Run the affected checks before finishing (`backend/`: ruff, mypy, ty, pytest; `web/`: Biome, TypeScript build, Playwright when applicable; `docs/`: `uv run --group docs mkdocs build --strict`). Inspect `git diff --check` and report the checks actually run.
