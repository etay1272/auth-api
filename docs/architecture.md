# Architecture and trust boundaries

```text
Client -> trusted TLS proxy -> FastAPI -> SQLAlchemy -> PostgreSQL
                             |             |
                             |             +-- users and login_audit
                             +-- SlowAPI -> Redis limiter storage (Compose)
```

## Authentication flow

1. Registration validates the email and password, then stores an Argon2id hash.
2. Login verifies a submitted password. Unknown users run a dummy hash verification to reduce timing differences.
3. Every login outcome writes an audit row with normalized email, result, reason, source IP, and timestamp. Passwords and tokens are not written to the audit table.
4. Successful login returns an HS256 JWT with issuer, subject, issue time, and expiry claims.
5. Protected routes validate the signature, issuer, expiry, and active user record on each request.

## Data

- `users`: unique email, password hash, active flag, and creation time.
- `login_audit`: nullable user reference, attempted email, outcome, reason, client IP, and creation time.
- Schema changes are applied with Alembic. The container applies pending migrations before starting the API.

## Deployment boundaries

- Configure a TLS-terminating reverse proxy and restrict direct traffic to the API container. Uvicorn proxy headers are enabled, so forwarded headers must come from a trusted proxy.
- Local development defaults to process-local limiter memory. Docker Compose configures Redis for shared rate-limit state.
- Keep JWT and PostgreSQL credentials in the deployment platform's secrets manager. Do not bake them into images or commit them.
- The API does not provide refresh tokens, logout/revocation, account recovery, or audit export. Add those deliberately when product requirements call for them.
