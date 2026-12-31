# Security policy

## Reporting a vulnerability

Please do not open a public issue for an exploitable security problem. Use GitHub's private vulnerability reporting for this repository, or contact the maintainer privately. Include affected versions, reproduction steps, and impact. Avoid sending real user data or credentials.

## Operational notes

- Use unique production values for `JWT_SECRET` and `POSTGRES_PASSWORD`, stored in a secrets manager.
- Terminate TLS at a trusted reverse proxy and restrict direct access to the API container.
- Keep database backups encrypted and limit access to `login_audit` because it contains email addresses and client IPs.
- Set a retention period for audit rows that matches your legal and operational requirements.
- Local runs default to in-memory rate limits. Docker Compose uses a persistent Redis service so replicas can share limits when configured with the same Redis backend.
