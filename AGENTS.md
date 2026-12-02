# Working on PORT-FL

- Start with [docs/architecture/domain-model.md](docs/architecture/domain-model.md) for vocabulary and [docs/architecture/code-organization.md](docs/architecture/code-organization.md) for module boundaries, dependency direction, and naming rules.
- Keep `README.md` accurate about shipped capabilities and use `docs/guide/` for researcher workflows and candidate studies.
- Preserve unrelated working-tree changes and keep each change focused on one observable outcome.
- Run the affected checks before finishing (`backend/`: ruff, mypy, ty, pytest; `frontend/`: Biome, TypeScript build, Playwright when applicable; `docs/`: `uv run --group docs mkdocs build --strict`). Inspect `git diff --check` and report the checks actually run.
