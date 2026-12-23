# API reference

!!! success "Status: Available (Foundation routes) / Planned (Domain routes)"
    Authentication, user management, items and utility routes below are **Available** today under `/api/v1`. Domain endpoints for Experiments, Testbeds, Deployments and Runs are **Planned**.

When running locally, interactive OpenAPI documentation is available directly from FastAPI:

- **Swagger UI:** <http://localhost:8000/docs>
- **ReDoc:** <http://localhost:8000/redoc>
- **OpenAPI JSON:** <http://localhost:8000/api/v1/openapi.json>

## Planned public research API

Programmers will be able to integrate directly with PORT-FL on an operator-approved private network or local installation. The public API is the documented contract for authorized callers, including the CLI and web client. Research operations require authentication and permission to access the requested resources. Keep the installation private.

The planned contract covers Experiment validation and previews, Variant comparisons, Testbed Definitions, Deployment status, Run control, datasets, artifacts and results. The backend will apply the same rules to each client. The planned Python SDK will load JSON and YAML files for the CLI, scripts and notebooks. Direct REST callers submit Experiments as JSON. See [Researcher interfaces and public API](../architecture/decisions/005-researcher-interfaces.md).

The route tables below cover the current foundation only. Development helpers and template resources are outside the planned research contract.

## Authentication

Protected endpoints expect an OAuth2 bearer JWT obtained from `POST /api/v1/login/access-token`:

```http
Authorization: Bearer <access_token>
```

Access levels in the tables below:

- **Unauthenticated:** No bearer token required.
- **Authenticated:** Any active user (`is_active = true`).
- **Operator:** Active superuser (`is_superuser = true`).

## Login and recovery (`/api/v1`)

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v1/login/options` | Unauthenticated | Returns `{ allow_open_registration, password_recovery_enabled }` so clients know whether signup and email recovery are enabled. |
| `POST` | `/api/v1/login/access-token` | Unauthenticated | OAuth2 password form login (`username` = email, `password`); returns a JWT bearer token. |
| `POST` | `/api/v1/login/test-token` | Authenticated | Validates the bearer token and returns the current `UserPublic` record. |
| `POST` | `/api/v1/password-recovery/{email}` | Unauthenticated | Sends a password recovery email if SMTP is enabled; otherwise instructs the caller to contact their operator. |
| `POST` | `/api/v1/reset-password/` | Unauthenticated | Completes password reset using a valid recovery token and new password. |
| `POST` | `/api/v1/password-recovery-html-content/{email}` | Operator | Renders recovery email HTML preview for an existing user. |

## Users (`/api/v1/users`)

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v1/users/` | Operator | List users ordered newest-first (`skip`, `limit`). |
| `POST` | `/api/v1/users/` | Operator | Create a user account (sends welcome email if SMTP is configured). |
| `POST` | `/api/v1/users/signup` | Unauthenticated (if enabled) | Self-register a researcher account when `ALLOW_OPEN_REGISTRATION=true` (`403` otherwise). |
| `GET` | `/api/v1/users/me` | Authenticated | Retrieve the authenticated user's profile. |
| `PATCH` | `/api/v1/users/me` | Authenticated | Update own full name or email address. |
| `PATCH` | `/api/v1/users/me/password` | Authenticated | Change own password after verifying the current password. |
| `DELETE` | `/api/v1/users/me` | Authenticated (non-operator) | Delete own researcher account (`403` for superusers). |
| `GET` | `/api/v1/users/{user_id}` | Self or Operator | Retrieve a user by UUID. |
| `PATCH` | `/api/v1/users/{user_id}` | Operator | Update a user's profile, active state, role or password. |
| `DELETE` | `/api/v1/users/{user_id}` | Operator | Delete another user and their owned items (self-deletion returns `403`). |

## Items (`/api/v1/items`)

Template CRUD resource currently mounted by the baseline application (`backend/app/api/routes/items.py`):

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v1/items/` | Authenticated | List own items (operators see all items). |
| `POST` | `/api/v1/items/` | Authenticated | Create an item owned by the current user. |
| `GET` | `/api/v1/items/{id}` | Owner or Operator | Read one item by UUID. |
| `PUT` | `/api/v1/items/{id}` | Owner or Operator | Update an item by UUID. |
| `DELETE` | `/api/v1/items/{id}` | Owner or Operator | Delete an item by UUID. |

## Utilities (`/api/v1/utils`)

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v1/utils/health-check/` | Unauthenticated | Returns `true` when the API is healthy. |
| `POST` | `/api/v1/utils/test-email/` | Operator | Sends a test email to `email_to`. |

## Development-only routes (`/api/v1/private`)

Mounted **only** when `FASTAPI_ENV=development`:

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/private/users/` | Development only | Unauthenticated local helper to create a user for development/testing. |

## Regenerating the TypeScript SDK

Whenever backend routes or Pydantic schemas change, regenerate `web/src/client/` from the repository root:

```bash
bash ./scripts/generate-client.sh
```
