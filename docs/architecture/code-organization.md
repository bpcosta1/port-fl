# Code organization and naming

PORT-FL uses a modular monolith organized by capability inside the FastAPI backend. Each core domain concept (`users`, `experiments`, `testbeds`, `deployments`, `runs`) owns a vertical package under `backend/app/`, while cross-cutting technical plumbing stays in `backend/app/core/` and shared HTTP wiring stays in `backend/app/api/`.

## Backend module layout

```text
backend/app/
├── main.py          # FastAPI app creation, middleware, router mounting
├── core/            # Settings (pydantic-settings), DB engine, security helpers
├── api/
│   ├── main.py      # Aggregates capability routers under /api/v1
│   └── deps.py      # Shared FastAPI dependencies (SessionDep, CurrentUser)
├── users/           # Authentication and user accounts
├── experiments/     # Experiment and Variant authoring and resolution
├── testbeds/        # Versioned Testbed Definitions
├── deployments/     # Desired vs. observed Deployment state
└── runs/            # Run pinning, lifecycle and evidence records
```

Each capability package starts with four focused files (splitting a file into a sub-package only when it genuinely grows large):

| File / Boundary | Owns | Can depend on |
| --- | --- | --- |
| `domain.py` | Pure Pydantic value objects, aggregates, invariants and resolution logic | Python standard library and Pydantic |
| `service.py` | Application use cases and the repository `Protocol` each use case consumes | `domain.py` (and other modules' public services/types) |
| `repository.py` | `SQLModel(..., table=True)` ORM tables, persistence and domain reconstruction | `domain.py`, `service.py` protocols, SQLModel/SQLAlchemy |
| `router.py` | FastAPI `APIRouter`, HTTP request/response schemas and `Depends()` wiring | `service.py`, `domain.py`, `repository.py`, `app.api.deps` |

### Key rules

- **Keep domain aggregates ORM-free.** Use plain `pydantic.BaseModel` in `domain.py` and keep `SQLModel(..., table=True)` strictly inside `repository.py`. Pure domain unit tests (for example, validating and resolving a Variant) must run without FastAPI or PostgreSQL.
- **Use FastAPI `Depends()` for concrete wiring.** Route handlers depend on typed service aliases injected via `Depends()` (which construct concrete SQL repositories from `SessionDep`).
- **Register table models for Alembic.** Import every module's ORM table classes in `backend/app/alembic/env.py` so `alembic revision --autogenerate` detects schema changes.
- **Use public operations across modules.** Keep new features inside their owning capability and call another module's service interface instead of querying its tables directly.

## Frontend layout

The React + TypeScript web console lives in `frontend/src/`:

- `routes/` — File-based TanStack Router routes.
- `client/` — Auto-generated OpenAPI TypeScript SDK (`bash scripts/generate-client.sh`); never edit by hand.
- `components/` — Feature components grouped by capability (plus shared `ui/` shadcn primitives and `Common/` chrome).
- `hooks/` & `lib/` — Custom hooks (`use*`) and shared utilities.

## Names

- **Python** uses `snake_case` for packages, files, fields and functions, and `PascalCase` for classes. Name domain types after the shared vocabulary, use-case methods with verbs, and concrete repositories after the storage mechanism. Use `snake_case` JSON fields and plural resource paths at the API boundary.
- **TypeScript / React** uses `PascalCase` for React components and their files, `camelCase` for functions and variables, and a `use` prefix for hooks. Keep API field spellings at the transport boundary and use the domain terms from the [domain model](domain-model.md) for user-visible labels.
- **Tests** name the behavior under test. Keep aggregate and invariant checks under fast unit tests and HTTP, migration and persistence checks under API tests.
