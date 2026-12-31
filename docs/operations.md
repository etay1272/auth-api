# Operations runbook

## Start and verify

```bash
cp .env.example .env
# Edit .env and use unique generated secret values.
docker compose up --build -d
docker compose ps
curl --fail http://localhost:8000/health
```

The API container runs database migrations before Uvicorn. Check `docker compose logs api` if it exits during startup. Check `docker compose logs db` for PostgreSQL readiness and credential errors.

## Stop and preserve data

```bash
docker compose down
```

This stops containers and preserves the named PostgreSQL volume. `docker compose down -v` removes that volume and its database contents; use it only when intentionally deleting local data.

## Update

Pull or check out the intended code revision, then run `docker compose up --build -d`. Back up the database before applying migrations in a production environment and review new migration files first.

## Backup and restore

Use PostgreSQL's `pg_dump` and `pg_restore` in a controlled environment, encrypt backups, and test restores regularly. Keep database backup credentials outside the repository. Establish retention and restore objectives before production use.

## Common responses

- `401`: credentials are invalid, or bearer token is missing/invalid/expired.
- `409`: the email is already registered.
- `422`: request JSON, email, or password constraints failed.
- `429`: the current IP exceeded the configured rate limit.
