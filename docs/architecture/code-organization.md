# Code organization and naming

!!! success "Status: Available (Foundation routes and scaffolded capability packages)"
    The mounted baseline routes, persistence layer and web console structure below exist today. The five vertical capability packages are scaffolded for incremental implementation.

The current API mounts `login`, `users`, `utils` and `items` routes from `backend/app/api/routes/` through `backend/app/api/main.py`, plus the development-only `private` router when `FASTAPI_ENV == "development"`. Existing baseline persistence lives in `backend/app/models.py` and `backend/app/crud.py`. Use the vertical capability layout below for all new domain features.

PORT-FL uses a modular monolith organized by capability inside the FastAPI backend. Each core domain concept (`users`, `experiments`, `testbeds`, `deployments`, `runs`) owns a vertical package under `backend/app/`, while cross-cutting technical plumbing stays in `backend/app/core/` and shared HTTP wiring stays in `backend/app/api/`.

## Backend module layout

```text
backend/app/
├── main.py          # FastAPI app creation, middleware, router mounting
├── core/            # Settings (pydantic-settings), DB engine, security helpers
├── api/
│   ├── main.py      # Aggregates routers under /api/v1 (login, users, utils, items, dev-only private)
│   ├── deps.py      # Shared FastAPI dependencies (SessionDep, CurrentUser)
│   └── routes/      # Current baseline route handlers
├── users/           # Authentication and user accounts
├── experiments/     # Experiment and Variant authoring and resolution
├── testbeds/        # Versioned Testbed Definitions
├── deployments/     # Desired vs. observed Deployment state
└── runs/            # Run pinning, lifecycle and evidence records
```

The target layout for each capability package starts with four focused files (splitting a file into a sub-package only when it genuinely grows large):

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

### Planned provider integrations

Keep the [provider contracts](decisions/003-infrastructure-provider-boundary.md) close to the services that consume them. The Deployment controller coordinates capacity, node preparation and experimental links. Run orchestration uses the verified node bindings to execute workloads and collect evidence. Keep Kubernetes objects, Clabernetes resources and HAPI identifiers inside the adapters. Test Variant resolution without a live cluster and verify provider behavior separately with the [network prototype](experimental-network.md#prototype-acceptance-checks).

## Web console layout

The React + TypeScript web console lives in `web/src/`:

- `routes/` - File-based TanStack Router routes.
- `client/` - Auto-generated OpenAPI TypeScript SDK (`bash scripts/generate-client.sh`); never edit by hand.
- `components/` - Feature components grouped by capability (plus shared `ui/` shadcn primitives and `Common/` chrome).
- `hooks/` & `lib/` - Custom hooks (`use*`) and shared utilities.

## Names

- **Python** uses `snake_case` for packages, files, fields and functions, and `PascalCase` for classes. Name domain types after the shared vocabulary, use-case methods with verbs, and concrete repositories after the storage mechanism. Use `snake_case` JSON fields and plural resource paths at the API boundary.
- **TypeScript / React** uses `PascalCase` for React components and their files, `camelCase` for functions and variables, and a `use` prefix for hooks. Keep API field spellings at the transport boundary and use the domain terms from the [domain model](domain-model.md) for user-visible labels.
- **Tests** name the behavior under test. Keep aggregate and invariant checks under fast unit tests and HTTP, migration and persistence checks under API tests.
