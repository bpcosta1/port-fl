# Developer getting started

!!! success "Status: Available"
    The FastAPI backend foundation, PostgreSQL migrations, React/TypeScript web console, OpenAPI SDK generation and CI test pipelines are implemented and runnable today.

PORT-FL is under active development. Authentication, user management, the web console shell and quality tooling are live; the domain packages (`experiments`, `testbeds`, `deployments`, `runs`) are scaffolded so new capabilities can be implemented incrementally without blocking on infrastructure adapters.

## Choose a starting point

| If you want to... | First files to inspect | How to verify |
| --- | --- | --- |
| Improve an example or guide | `docs/examples/`, [Experiment configuration](../reference/experiment-configuration/index.md) | Run `python3 scripts/check_docs.py` and `uv run --group docs mkdocs build --strict`. |
| Implement a domain rule | [Domain model](../architecture/domain-model.md), [Experiment resolution](../architecture/experiment-resolution.md), `backend/app/experiments/domain.py` | Write fast pure unit tests for valid and rejected cases (no DB required). |
| Modify an existing API route | `backend/app/api/main.py`, `backend/app/api/routes/`, `backend/tests/api/routes/` | Run backend tests and regenerate `web/src/client/` if the OpenAPI contract changes. |
| Change the web console | `web/src/routes/`, `web/src/components/`, `web/tests/` | Run Biome, TypeScript build and Playwright E2E tests. |
| Propose an architectural decision | [Requirements](../architecture/requirements.md), [Architecture decisions](../architecture/decisions/README.md) | Draft an ADR using the [ADR template](../architecture/decisions/000-template.md). |

## Fast documentation-only loop

For documentation changes, you do not need Docker, PostgreSQL or Node/Bun:

```bash
uv run --group docs mkdocs serve -a 127.0.0.1:8001
```

Open <http://127.0.0.1:8001>. Complete JSON and Python examples under `docs/examples/` are embedded directly into pages during build, so editing the source file updates both rendered code blocks and downloads.

## Full-stack product loop

Follow [Local development](local-setup.md) to start PostgreSQL, Mailpit, FastAPI and Vite. Verify the baseline before making edits:

1. Confirm <http://localhost:8000/api/v1/utils/health-check/> returns `true`.
2. Open Swagger UI at <http://localhost:8000/docs>.
3. Sign in at <http://localhost:5173> using `FIRST_SUPERUSER` and `FIRST_SUPERUSER_PASSWORD` from `.env`.

## Example first task: Variant parameter resolution

A great first code contribution exercises pure domain logic without needing a cluster or NVFLARE installation. Using [intrusion-detection/training.json](../examples/intrusion-detection/training.json) and [intrusion-detection/portfl.json](../examples/intrusion-detection/portfl.json) alongside the [Hyperparameters contract](../reference/integrations/hyperparameters.md):

1. Resolve `lower_rate` and verify `num_rounds: 20` (baseline), `local_epochs: 2` (manifest default) and `learning_rate: 0.0003` (Variant override).
2. Resolve `baseline` afterwards and confirm `learning_rate` is still `0.001` (catching accidental baseline mutation).
3. Reject unknown keys and out-of-range values (such as `learning_rate: 0`) with errors identifying both the Variant name and field path.

Keep pure rules ORM-free in `domain.py`. See [Code organization](../architecture/code-organization.md) and [Backend development](backend.md) for package boundaries.
