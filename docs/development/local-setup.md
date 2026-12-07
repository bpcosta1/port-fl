# Local setup

## Prerequisites

- [Docker](https://www.docker.com/) (for PostgreSQL and Mailpit)
- [uv](https://docs.astral.sh/uv/) (Python 3.14 toolchain and backend workspace)
- [Bun](https://bun.sh/) (web workspace and Playwright)

## 1. Environment file

Copy the example environment file to `.env` before starting any services:

```bash
cp .env.example .env
```

`.env` is gitignored so local overrides and future credentials (such as DIATEAM/HAPI tokens) are never committed. Docker Compose overrides `localhost` hostnames inside containers automatically.

The operator account uses `FIRST_SUPERUSER` and `FIRST_SUPERUSER_PASSWORD`. To test public signup, set `ALLOW_OPEN_REGISTRATION=true` before starting the backend. The example SMTP settings target Mailpit for local email recovery. To run locally without email recovery, omit `EMAILS_FROM_EMAIL`.

## 2. Run backend and web console locally (recommended loop)

Start PostgreSQL and Mailpit in Docker Compose from the project root:

```bash
docker compose up -d db mailpit
```

In one terminal, install backend dependencies, run migrations/seed data, and start FastAPI:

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

### Serving the built web bundle from FastAPI

To test the production bundle served directly by FastAPI:

```bash
cd web
bun run build
```

Vite writes the static bundle to `backend/app/frontend`, which FastAPI serves at <http://localhost:8000>.

## 3. Full stack with Docker Compose

To run the entire stack inside containers (stop any local `fastapi dev` server on port `8000` first):

```bash
docker compose run --rm backend bash scripts/prestart.sh
docker compose watch
```

Additional services in Compose mode:

- Adminer (PostgreSQL UI): <http://localhost:8080>
- Traefik dashboard: <http://localhost:8090>

`compose.yml` holds the shared stack definition and `compose.override.yml` automatically layers local ports, source sync and hot reload on top.

## 4. Regenerating the TypeScript API client

Whenever backend routes or schemas change, regenerate `web/src/client/` from the project root:

```bash
bash ./scripts/generate-client.sh
```

## 5. Previewing the documentation site locally

The documentation site uses MkDocs Material configured in `mkdocs.yml`:

```bash
uv run --group docs mkdocs serve
```

Then open <http://127.0.0.1:8000> (or pass `-a 127.0.0.1:8001` if FastAPI is already using port `8000`).

## 6. Pre-commit hooks (`prek`)

Install the Git hooks from the project root so formatting, linting and type checks run before commits:

```bash
uv run prek install -f
```

Run all hooks manually at any time:

```bash
uv run prek run --all-files
```
