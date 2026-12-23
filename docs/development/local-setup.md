# Local development

!!! success "Status: Available"
    These instructions start the current FastAPI, PostgreSQL, Mailpit and React/TypeScript development stack. For documentation-only changes, see the [fast documentation loop](getting-started.md#fast-documentation-only-loop).

## Prerequisites

- [Docker](https://www.docker.com/) (for PostgreSQL and Mailpit)
- [uv](https://docs.astral.sh/uv/) (Python 3.14 toolchain and backend workspace)
- [Bun](https://bun.sh/) (web workspace and Playwright)

Clone [the PORT-FL repository](https://github.com/bpc0sta/port-fl) if you do not already have a checkout:

```bash
git clone https://github.com/bpc0sta/port-fl.git
cd port-fl
```

## 1. Environment file

From the repository root, create `.env` without overwriting an existing local file:

```bash
cp -n .env.example .env
```

`.env` is gitignored so local overrides and future credentials (such as DIATEAM/HAPI tokens) are never committed. Docker Compose overrides `localhost` hostnames inside containers automatically.

Key local settings:

- `FIRST_SUPERUSER` and `FIRST_SUPERUSER_PASSWORD` seed the initial operator account during prestart.
- `ALLOW_OPEN_REGISTRATION=true` enables public self-registration (`/signup`) for local testing.
- `SMTP_HOST` and `EMAILS_FROM_EMAIL` enable email recovery (defaulting to local Mailpit). Omit `EMAILS_FROM_EMAIL` to test the non-SMTP operator-reset flow.

## 2. Run backend and web console locally (recommended loop)

Start PostgreSQL and Mailpit from the project root:

```bash
docker compose up -d db mailpit
```

In one terminal, install backend dependencies, run migrations/seed data and start FastAPI:

```bash
cd backend
uv sync
uv run bash scripts/prestart.sh
uv run fastapi dev
```

In a second terminal from the project root, install web dependencies and start Vite:

```bash
bun install
bun run dev
```

Local URLs:

- Web dev server: <http://localhost:5173>
- Backend API: <http://localhost:8000>
- Interactive OpenAPI docs (Swagger UI): <http://localhost:8000/docs>
- Mailpit (local email inbox): <http://localhost:8025>

Check that <http://localhost:8000/api/v1/utils/health-check/> returns `true`, then sign in with the operator account and open **Admin**. If the API is unavailable, inspect the backend terminal and verify that PostgreSQL is healthy and migrations succeeded.

### Serving the built web bundle from FastAPI

To verify the production static bundle served directly by FastAPI:

```bash
cd web
bun run build
```

Vite writes the static assets into `backend/app/frontend`, which FastAPI serves at <http://localhost:8000>.

## 3. Full stack with Docker Compose

To run the entire stack inside containers (stop any local `fastapi dev` server on port `8000` first):

```bash
docker compose run --rm backend bash scripts/prestart.sh
docker compose watch
```

Additional Compose services:

- Adminer (PostgreSQL UI): <http://localhost:8080>
- Traefik dashboard: <http://localhost:8090>

`compose.yml` defines the shared stack and `compose.override.yml` automatically layers local ports, source sync and hot reload.

## 4. Regenerating the TypeScript API client

Whenever backend routes or OpenAPI schemas change, regenerate `web/src/client/` from the project root:

```bash
bash ./scripts/generate-client.sh
```

## 5. Previewing the documentation site locally

```bash
uv run --group docs mkdocs serve -a 127.0.0.1:8001
```

Then open <http://127.0.0.1:8001>.

## 6. Pre-commit hooks (`prek`)

Install Git hooks from the project root so formatting, linting, typos and type checks run before commits:

```bash
uv run prek install -f
```

Run all hooks manually at any time:

```bash
uv run prek run --all-files
```
