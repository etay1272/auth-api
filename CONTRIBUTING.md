# Contributing

1. Use Python 3.12 or newer and create an isolated virtual environment.
2. Install development dependencies with `pip install -e '.[dev]'`.
3. Make database changes with a new Alembic revision; do not edit an already released migration.
4. Add or update tests for behavior changes.
5. Run `make check` before opening a pull request.

Pull requests should explain the behavior change, tests run, and any deployment or migration steps. Never commit `.env` files, credentials, real user data, or production audit logs.
