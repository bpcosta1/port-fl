# Frontend development

!!! success "Status: Available"
    This guide covers working on the React + TypeScript web console under `web/`.

## Technology stack

- **Runtime & package manager:** Bun
- **Build & UI:** Vite, React, TypeScript, Tailwind CSS and shadcn/ui (`web/src/components/ui/`)
- **Routing & state:** File-based TanStack Router (`web/src/routes/`) and TanStack Query
- **API client:** Auto-generated OpenAPI TypeScript SDK (`web/src/client/`)
- **Quality & tests:** Biome (`bun run lint`), TypeScript + Vite build (`bun run build`) and Playwright E2E (`web/tests/`)

## Directory conventions

| Path | Responsibility |
| --- | --- |
| `web/src/routes/` | File-based routes (`login.tsx`, `signup.tsx`, `recover-password.tsx`, `reset-password.tsx`, `_layout/` authenticated shell). |
| `web/src/routes/_layout/` | Authenticated pages: dashboard (`index.tsx`), `admin.tsx` (operator-only), `items.tsx` and `settings.tsx`. |
| `web/src/components/` | Feature components (`Admin/`, `Items/`, `UserSettings/`, `Sidebar/`, `Common/`) and shared `ui/` primitives. |
| `web/src/hooks/` | Custom React hooks such as `useAuth` and `useAuthOptions`. |
| `web/src/client/` | Generated OpenAPI client - **never edit by hand**. |
| `web/tests/` | Playwright end-to-end specifications and fixtures. |

## Working with the generated API client

The web console communicates with FastAPI exclusively through the typed SDK in `web/src/client/`. When backend schemas or endpoints change, regenerate the client from the repository root:

```bash
bash ./scripts/generate-client.sh
```

Commit regenerated files in `web/src/client/` together with the backend changes that produced them.

## Auth options and role-aware views

- `useAuthOptions` queries `GET /api/v1/login/options` so the login, signup and password recovery pages adapt automatically to `ALLOW_OPEN_REGISTRATION` and SMTP availability.
- Operator-only routes such as `/_layout/admin` check `user.is_superuser` in `beforeLoad` and redirect non-superusers to `/`.
- Keep user-visible labels aligned with the [Glossary](../reference/glossary.md) and [Domain model](../architecture/domain-model.md) even when transport payloads use `snake_case`.

## Pointing Vite at a remote API

By default, the production bundle built into `backend/app/frontend` talks to the same origin as FastAPI. During local Vite development, point `web/.env` to another backend URL if needed:

```env
VITE_API_URL=https://my-domain.example.com
```

## Verification

From the repository root:

```bash
bun run lint
(cd web && bun run build)
```

For Playwright end-to-end tests against Docker Compose, see [Testing and quality](testing.md#end-to-end-tests-playwright).
