# Accessing the platform

!!! success "Status: Available"
    Account access, authentication, user settings and operator user administration are implemented in the current release.

This guide explains how researchers obtain and manage accounts, and how operators provision accounts and handle password resets on a PORT-FL installation.

## Roles and permissions

PORT-FL currently defines two account roles backed by the `is_superuser` flag.

| Role | Backend flag | Capabilities |
| --- | --- | --- |
| **Researcher** | `is_superuser = false` | Sign in to the console, manage own profile and password, delete own account, and use researcher API routes. |
| **Operator** | `is_superuser = true` | Everything a researcher can do (except self-deletion), plus access to the **Admin** panel to create, edit, deactivate, reset passwords for and remove accounts. |

An account must also be active (`is_active = true`) to authenticate. Deactivated accounts receive an `Inactive user` error at login and cannot use password recovery tokens.

## Obtaining an account

### Shared installations (default)

By default (`ALLOW_OPEN_REGISTRATION=false`), public signup is disabled and the sign-in screen hides self-registration links. Request an account from your research unit's PORT-FL operator (for example, your GECAD administrator).

If an unauthenticated client calls `POST /api/v1/users/signup` while open registration is disabled, the API responds with HTTP `403`.

### Installations with open registration

When an operator enables `ALLOW_OPEN_REGISTRATION=true`, visitors can create a researcher account directly from the **Sign Up** page (`/signup`) using their email address, optional full name and a password of at least 8 characters. Self-registered accounts are always created as active researchers (`is_superuser = false`).

## Signing in

1. Open the PORT-FL web console URL provided by your operator (or `http://localhost:5173` during [local development](../development/local-setup.md)).
2. Enter your registered **Email** and **Password** on the login page (`/login`).
3. On success, the backend issues a bearer JWT access token (`POST /api/v1/login/access-token`) valid for the configured token lifetime (default: 8 days).

## Managing your account settings

After signing in, open **User Settings** (`/settings`). Three tabs are available:

- **My profile** - Update your display name (`full_name`) or email address (`PATCH /api/v1/users/me`). Duplicate email addresses are rejected with HTTP `409`.
- **Password** - Change your password by confirming your current password and entering a new password (`PATCH /api/v1/users/me/password`). The new password must differ from the current password.
- **Danger zone** - Researchers can permanently delete their own account (`DELETE /api/v1/users/me`). Operators (`is_superuser = true`) cannot delete themselves to avoid locking out administration.

## Recovering a forgotten password

Password recovery behavior depends on whether SMTP is configured on the installation (`SMTP_HOST` and `EMAILS_FROM_EMAIL`). The console queries `GET /api/v1/login/options` to check whether email recovery is available.

- **When SMTP is configured:** Open **Forgot your password?** (`/recover-password`), enter your email address and submit. If the account exists, PORT-FL emails a time-limited reset link (default expiry: 48 hours) that opens `/reset-password` so you can set a new password. The response is intentionally generic to avoid disclosing whether an email address is registered.
- **When SMTP is not configured:** The recovery page informs you that email recovery is unavailable and directs you to contact your PORT-FL operator for a manual password reset.

## Operator administration

Operators sign in with an account where `is_superuser = true` (initially seeded from `FIRST_SUPERUSER` and `FIRST_SUPERUSER_PASSWORD` during database prestart).

Open **Admin** (`/admin`) in the console sidebar to manage users:

- **Create a user:** Click **Add User**, supply an email address, full name, temporary password, active state and role (`Is Superuser?`). If SMTP is configured, PORT-FL sends a new-account email automatically.
- **Edit a user or reset a password:** Open the row action menu and select **Edit User**. You can update the user's name, email, active status, superuser role, or enter a new password without requiring SMTP.
- **Delete a user:** Open the row action menu and select **Delete User**. Operators cannot delete their own account.

See the [API reference](../reference/api.md) for the corresponding REST endpoints.
