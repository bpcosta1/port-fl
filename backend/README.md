# PORT-FL - Backend

## Requirements

* [Docker](https://www.docker.com/)
* [uv](https://docs.astral.sh/uv/) for Python package and environment management

## Local Development

See [../docs/development/local-setup.md](../docs/development/local-setup.md) for full-stack setup. To run the backend locally against PostgreSQL and Mailpit in Docker Compose:

```console
$ docker compose up -d db mailpit
$ cd backend
$ uv sync
$ uv run bash scripts/prestart.sh
$ uv run fastapi dev
```

The API is available at `http://localhost:8000`, with interactive Swagger UI at `http://localhost:8000/docs`.

## Code Layout

PORT-FL organizes backend capabilities as vertical modules under `backend/app/` (`users`, `experiments`, `testbeds`, `deployments`, `runs`), each with `domain.py`, `service.py`, `repository.py`, and `router.py`, alongside shared plumbing in `app/core/` and `app/api/`. See [../docs/architecture/code-organization.md](../docs/architecture/code-organization.md) for dependency rules.

## Backend Checks & Tests

From `./backend/`:

```console
$ uv run ruff check .
$ uv run ruff format --check .
$ uv run mypy app
$ uv run ty check app
$ uv run bash scripts/test.sh
```

Coverage reports are generated at `backend/htmlcov/index.html`.

To run tests inside a running Docker Compose stack:

```bash
docker compose exec backend bash scripts/tests-start.sh
```

## Migrations (Alembic)

Alembic reads `SQLModel.metadata` via `./backend/app/alembic/env.py`. Make sure every module's `table=True` SQLModel class is imported there.

After changing a table model, generate and apply a migration from `./backend/`:

```console
$ uv run alembic revision --autogenerate -m "Describe schema change"
$ uv run alembic upgrade head
```

Commit the generated migration file under `./backend/app/alembic/versions/`.

## Email Templates

Email templates are authored with [React Email](https://react.email) in `./packages/react-email/` and exported into `./backend/app/email-templates/` (do not edit generated HTML directly):

```console
$ bun run email:dev
$ bun run email:export
```
