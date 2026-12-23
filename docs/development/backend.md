# Backend development

!!! success "Status: Available"
    This guide covers working in `backend/` with FastAPI, SQLModel, Alembic and uv.

## Technology stack

- **Framework:** FastAPI (`backend/app/main.py`)
- **Validation & settings:** Pydantic v2 and `pydantic-settings` (`backend/app/core/config.py`)
- **Database & ORM:** PostgreSQL via SQLModel / SQLAlchemy and Alembic migrations (`backend/app/alembic/`)
- **Quality toolchain:** Ruff (lint + format), mypy, ty and pytest with coverage (`>= 90%` required on `backend/app`)

## Existing routes vs. vertical capability modules

The baseline application currently mounts routes from `backend/app/api/routes/` (`login`, `users`, `utils`, `items`, plus `private` when `FASTAPI_ENV == "development"`) and persists baseline models through `backend/app/models.py` and `backend/app/crud.py`.

All new PORT-FL domain features belong in their owning vertical package under `backend/app/` (`users`, `experiments`, `testbeds`, `deployments`, `runs`) following the four-file boundary in [Code organization](../architecture/code-organization.md):

1. `domain.py` - Pure `pydantic.BaseModel` aggregates, value objects, invariants and Variant/topology resolution logic (zero ORM or FastAPI imports).
2. `service.py` - Use-case orchestration consuming repository `Protocol` interfaces.
3. `repository.py` - `SQLModel(..., table=True)` tables and SQL persistence mapping to/from domain models.
4. `router.py` - Thin FastAPI `APIRouter` handlers wiring concrete services via `Depends()` and `SessionDep`.

## Configuration (`pydantic-settings`)

`backend/app/core/config.py` loads `../.env` automatically. Notable invariants enforced on startup:

- `DATABASE_URL` schemes `postgres://` and `postgresql://` are rewritten to `postgresql+psycopg://`.
- Default placeholder `"changethis"` values for `SECRET_KEY`, `DATABASE_URL` password and `FIRST_SUPERUSER_PASSWORD` emit a warning when `FASTAPI_ENV=development` and raise a `ValueError` in all other environments.
- `emails_enabled` is computed from `bool(SMTP_HOST and EMAILS_FROM_EMAIL)`.
- `ALLOW_OPEN_REGISTRATION` defaults to `False`.

## Database migrations (Alembic)

Alembic discovers tables via `SQLModel.metadata` imported in `backend/app/alembic/env.py`. Always import new `table=True` models there before generating a revision.

From `backend/`:

```bash
uv run alembic revision --autogenerate -m "Describe schema change"
uv run alembic upgrade head
```

Commit the generated migration under `backend/app/alembic/versions/`.

## Email templates

Email templates are authored with React Email in `packages/react-email/` and exported into `backend/app/email-templates/`. Do not edit generated HTML directly:

```bash
bun run email:dev
bun run email:export
```

## Updating the OpenAPI client

Whenever you add, rename or change request/response schemas on a FastAPI route, regenerate the frontend TypeScript SDK from the repository root and commit the updated files alongside your backend change:

```bash
bash ./scripts/generate-client.sh
```

## Verification

See [Testing and quality](testing.md#backend-backend) for the full Ruff, mypy, ty and pytest commands.
