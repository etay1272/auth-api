# Auth API

A FastAPI service that demonstrates account registration, Argon2 password hashing, signed access tokens, request limits, and an audit trail for login attempts.

## Features

- `POST /auth/register` creates a user. Passwords require at least 12 characters and are stored as Argon2 hashes.
- `POST /auth/login` returns a short lived JWT. Successes and failures are written to `login_audit`; passwords and tokens are never stored in audit rows.
- `GET /users/me` requires a valid bearer token. `GET /health` checks database connectivity.
- Registration and login are limited per IP (30/minute by default).
- Docker Compose runs the API and PostgreSQL. The API container runs as an unprivileged user.
- GitHub Actions tests, lints, then publishes multi-architecture images to GHCR on pushes to `main` and version tags.
- Alembic migrations, architecture and operations docs, security policy, and contributor instructions.

## Run locally

Requires Python 3.12+.

```bash
cd auth-api
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
alembic upgrade head
uvicorn app.main:app --reload
```

By default this uses SQLite at `./auth.db` and a development-only JWT secret. Open `http://127.0.0.1:8000/docs` for interactive API documentation.

## Example requests

The same request bodies are in `examples/`. Import the collection and environment from `postman/` to try the endpoints in Postman.

Register:

```bash
curl -i http://127.0.0.1:8000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"ada@example.com","password":"correct horse battery staple"}'
```

Log in and copy the returned `access_token`:

```bash
curl -i http://127.0.0.1:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ada@example.com","password":"correct horse battery staple"}'
```

Get the current user:

```bash
curl http://127.0.0.1:8000/users/me \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

Invalid credentials return `401`; duplicate registration returns `409`; request limit returns `429`.

## Docker Compose

Copy `.env.example` to `.env`, set unique values for both secrets, then run:

```bash
docker compose up --build -d
curl http://localhost:8000/health
```

Generate a secret with `python -c 'import secrets; print(secrets.token_urlsafe(48))'`. Keep `.env` out of Git. Put TLS and a trusted reverse proxy in front of the service for public deployments. The app trusts forwarded headers, so only expose it behind a proxy you control.

## GitHub CI/CD

Clone the project and run its checks:

```bash
git clone https://github.com/etay1272/auth-api.git
cd auth-api
make check
docker compose up --build -d
```

GitHub Actions runs tests and publishes `ghcr.io/etay1272/auth-api:latest` plus a commit tag. A version tag such as `v1.0.0` publishes a semver image too. The workflow uses the repository `GITHUB_TOKEN`; enable Actions and package publishing in repository settings if needed. Production deployment depends on your host/cloud provider. Configure a protected GitHub Environment and a deployment job for that target before putting server credentials into Actions.

## Jenkins

`Jenkinsfile` runs lint and tests, starts the Compose stack for a health check, and publishes multi-architecture GHCR images on the `main` branch. The Jenkins agent needs Python 3.12, Docker Engine, Docker Compose v2, and Docker Buildx. Add a Jenkins username/password credential with ID `ghcr-packages`; use your GitHub username and a token allowed to publish packages. Configure the job as a multibranch pipeline or set up a webhook for this repository. Test-only database and JWT values in the pipeline are disposable CI values, not production credentials.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `ENVIRONMENT` | `development` | `production` requires a 32+ character JWT secret |
| `DATABASE_URL` | `sqlite:///./auth.db` | SQLAlchemy URL; Compose uses PostgreSQL |
| `JWT_SECRET` | development-only value | HS256 signing key; use a random secret in production |
| `JWT_ISSUER` | `auth-api` | JWT issuer claim |
| `ACCESS_TOKEN_MINUTES` | `30` | Access token lifetime |
| `RATE_LIMIT` | `30/minute` | Limit for registration and login |
| `RATE_LIMIT_STORAGE_URI` | `memory://` | SlowAPI storage URI; Compose points it at Redis |
| `CORS_ORIGINS` | empty | Comma-separated allowed browser origins |

## Checks

```bash
pip install -e '.[dev]'
ruff check app tests
pytest -q
```

Alembic migrations run at container startup. For local work, run `alembic upgrade head` after installing dependencies. Tests cover registration, validation, login, token authentication, duplicate accounts, and audit entries for successful, invalid-password, and unknown-account attempts.

For a larger deployment, use a shared rate-limit backend such as Redis, monitoring and alerting for audit events, and a managed secrets store. This example does not expose audit records through an HTTP endpoint. See [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md), [architecture](docs/architecture.md), and the [operations runbook](docs/operations.md).
