# Authentication & Authorization System

FastAPI + PostgreSQL + SQLAlchemy + Alembic + PyJWT

---

## RBAC Scheme

### Design overview

The system uses **Role-Based Access Control (RBAC)** with a flat permission model:

```
User → Role → [Permission, Permission, ...]
```

Each user has exactly **one role**. Each role can have **many permissions**. Permissions are granular, resource-scoped action codes (e.g. `orders:view`, `documents:delete`).

### Database structure

| Table | Purpose |
|---|---|
| `users` | Registered accounts. `is_active=False` = soft-deleted. |
| `roles` | Named roles (e.g. `admin`, `manager`). |
| `permissions` | Granular access rights, identified by `codename` (`resource:action`). |
| `role_permissions` | M2M join: which permissions belong to which role. |
| `token_blacklist` | Invalidated access token JTIs (for logout/revoke). |
| `refresh_tokens` | Active refresh tokens stored as SHA-256 hashes (whitelist). |

### Permission codename format

```
<resource>:<action>

orders:view
orders:create
orders:edit
orders:delete
reports:view
documents:view
documents:delete
```

### System roles

Two roles are **protected** and cannot be deleted via the API:

| Role | Purpose |
|---|---|
| `admin` | Full access to all resources and admin API |
| `register` | Default role assigned to every new user on registration |

Additional roles can be created, configured, and assigned through the admin API.

### Access control flow

```
Incoming request with Authorization: Bearer <access_token>
  │
  ├─ Decode JWT → invalid/expired → 401
  ├─ Check jti not in token_blacklist → revoked → 401
  ├─ Load user from DB → not found → 401
  ├─ Check user.is_active → inactive → 403
  │
  └─ Endpoint requires permission?
       ├─ No  → allow (any authenticated user)
       └─ Yes → check user.role.permissions for codename
                  ├─ Found → allow → 200
                  └─ Not found → 403
```

### Token lifecycle

**Login / Register**
- Issue access token (JWT, 15 min, contains `jti`)
- Issue refresh token (JWT, 30 days)
- Store `sha256(refresh_token)` in `refresh_tokens` table

**Refresh**
- Validate refresh token signature and expiry
- Look up `sha256(refresh_token)` in DB → not found → 401
- Delete old refresh token record (rotation)
- Issue new access token + new refresh token

**Logout**
- Add access token `jti` to `token_blacklist`
- Delete refresh token record from DB

**Revoke all sessions**
- Blacklist current access token
- Delete all refresh tokens for the user

---

## API

### Auth `/auth`

| Method | URL | Description |
|---|---|---|
| POST | `/auth/register` | Register new account (returns token pair) |
| POST | `/auth/login` | Login (returns token pair) |
| POST | `/auth/logout` | Logout current session |
| POST | `/auth/refresh` | Rotate refresh token, get new access token |
| DELETE | `/auth/sessions` | Revoke all active sessions |

### User `/users`

| Method | URL | Description |
|---|---|---|
| GET | `/users/me` | Get own profile |
| PATCH | `/users/me` | Update own profile |
| DELETE | `/users/me` | Soft-delete account + logout |

### Admin `/admin` (requires `admin` role)

| Method | URL | Description |
|---|---|---|
| GET | `/admin/roles` | List all roles |
| POST | `/admin/roles` | Create role |
| PATCH | `/admin/roles/{id}` | Update role |
| DELETE | `/admin/roles/{id}` | Delete role (system roles protected) |
| GET | `/admin/permissions` | List all permissions |
| POST | `/admin/permissions` | Create permission |
| PATCH | `/admin/users/{id}/activate` | Restore deactivated user |
| POST | `/admin/users/{id}/roles` | Assign role to user |
| DELETE | `/admin/users/{id}/roles/{role_id}` | Remove role from user (resets to `register`) |
| GET | `/admin/roles/{id}/permissions` | List permissions for role |
| POST | `/admin/roles/{id}/permissions` | Add permission to role |
| DELETE | `/admin/roles/{id}/permissions/{perm_id}` | Remove permission from role |

### Business resources (mock)

| Method | URL | Required permission |
|---|---|---|
| GET | `/orders` | `orders:view` |
| POST | `/orders` | `orders:create` |
| GET | `/reports` | `reports:view` |
| GET | `/documents` | `documents:view` |
| DELETE | `/documents/{id}` | `documents:delete` |

---

## Seed data

Run `python app/fixtures/seed.py` to populate the database.

| User | Role | Permissions |
|---|---|---|
| `admin@test.com` / `admin123` | `admin` | All |
| `manager@test.com` / `manager123` | `manager` | `orders:view`, `orders:create`, `reports:view` |
| `user@test.com` / `user123` | `register` | `orders:view`, `documents:view` |

---

## Setup

### Docker (recommended)

```bash
cp .env.example .env
# edit .env if needed

docker compose up --build -d
docker compose exec app alembic upgrade head
docker compose exec app python app/fixtures/seed.py
```

### Local

```bash
uv sync

cp .env.example .env
# edit .env with DATABASE_URL, SECRET_KEY, etc.

alembic upgrade head
python app/fixtures/seed.py

uvicorn main:app --reload --port 8000
```
