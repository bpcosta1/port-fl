# PORT-FL - Web Console

The web console is built with [Vite](https://vitejs.dev/), [React](https://react.dev/), [TypeScript](https://www.typescriptlang.org/), [TanStack Query](https://tanstack.com/query), [TanStack Router](https://tanstack.com/router), [Tailwind CSS](https://tailwindcss.com/), and [shadcn/ui](https://ui.shadcn.com/).

## Requirements

- [Bun](https://bun.sh/)

## Quick Start

From the project root:

```bash
bun install
bun run dev
```

Then open <http://localhost:5173/> in your browser. See [../docs/development/local-setup.md](../docs/development/local-setup.md) for running PostgreSQL and the FastAPI backend alongside it.

To build the static bundle served by FastAPI at `http://localhost:8000`:

```bash
cd web
bun run build
```

## Regenerating the API Client

Whenever backend routes or OpenAPI schemas change, regenerate `web/src/client/` from the project root:

```bash
bash ./scripts/generate-client.sh
```

Commit the updated client files alongside the backend change.

## Using a Remote API

By default, the built web bundle uses the same origin as the FastAPI app. During local Vite development, point `web/.env` to another backend with:

```env
VITE_API_URL=https://my-domain.example.com
```

## Code Structure

- `web/src/routes` — File-based TanStack Router pages
- `web/src/client` — Generated OpenAPI TypeScript SDK
- `web/src/components` — Feature components and shadcn/ui primitives (`ui/`)
- `web/src/hooks` — Custom React hooks
- `web/src/lib` — Shared web utilities
- `web/public` — Static assets

## Linting & End-to-End Tests (Playwright)

```bash
# Biome lint/format
bun run lint

# Playwright E2E against Docker Compose stack
docker compose run --rm backend bash scripts/prestart.sh
ALLOW_OPEN_REGISTRATION=true docker compose up -d --wait backend mailpit
VITE_API_URL=http://localhost:8000 MAILPIT_HOST=http://localhost:8025 bun run test
```

Use `bun run test:ui` for interactive Playwright mode and `docker compose down -v` afterwards to clean up test data.
