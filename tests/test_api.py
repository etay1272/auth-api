import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import LoginAudit, User

PASSWORD = "correct horse battery staple"


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_db():
        db = session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        yield test_client, session
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def register(http: TestClient, email: str = "ada@example.com"):
    return http.post("/auth/register", json={"email": email, "password": PASSWORD})


def test_health_and_root(client):
    http, _ = client
    assert http.get("/health").json() == {"status": "ok"}
    assert http.get("/").json()["docs"] == "/docs"


def test_register_login_and_me(client):
    http, session = client
    response = register(http)
    assert response.status_code == 201
    assert "password_hash" not in response.json()
    with session() as db:
        user = db.scalar(select(User).where(User.email == "ada@example.com"))
        assert user is not None
        assert user.password_hash != PASSWORD
        assert user.password_hash.startswith("$argon2")

    login = http.post("/auth/login", json={"email": "ADA@example.com", "password": PASSWORD})
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    me = http.get("/users/me", headers={"Authorization": f"Bearer {login.json()['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "ada@example.com"
    with session() as db:
        audit = db.scalar(select(LoginAudit).where(LoginAudit.success.is_(True)))
        assert audit is not None
        assert audit.reason == "success"
        assert audit.client_ip is not None


def test_failed_password_is_audited(client):
    http, session = client
    assert register(http).status_code == 201
    response = http.post(
        "/auth/login", json={"email": "ada@example.com", "password": "wrong password"}
    )
    assert response.status_code == 401
    with session() as db:
        audit = db.scalar(select(LoginAudit).where(LoginAudit.success.is_(False)))
        assert audit is not None
        assert audit.reason == "invalid_credentials"
        assert audit.user_id is not None


def test_unknown_account_login_is_audited(client):
    http, session = client
    response = http.post("/auth/login", json={"email": "nobody@example.com", "password": PASSWORD})
    assert response.status_code == 401
    with session() as db:
        audit = db.scalar(select(LoginAudit))
        assert audit is not None
        assert audit.reason == "invalid_credentials"
        assert audit.user_id is None


def test_duplicate_registration_is_rejected_case_insensitively(client):
    http, _ = client
    assert register(http).status_code == 201
    duplicate = register(http, "ADA@example.com")
    assert duplicate.status_code == 409


def test_registration_rejects_short_password_and_bad_email(client):
    http, _ = client
    short_password = http.post(
        "/auth/register", json={"email": "ada@example.com", "password": "short"}
    )
    invalid_email = http.post(
        "/auth/register", json={"email": "not-an-email", "password": PASSWORD}
    )
    assert short_password.status_code == 422
    assert invalid_email.status_code == 422


def test_protected_endpoint_rejects_missing_and_invalid_tokens(client):
    http, _ = client
    assert http.get("/users/me").status_code == 401
    invalid = http.get("/users/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert invalid.status_code == 401


def test_duplicate_user_and_wrong_password_do_not_leak_account_state(client):
    http, _ = client
    assert register(http).status_code == 201
    known = http.post("/auth/login", json={"email": "ada@example.com", "password": "wrong"})
    unknown = http.post("/auth/login", json={"email": "nobody@example.com", "password": "wrong"})
    assert known.status_code == unknown.status_code == 401
    assert known.json() == unknown.json()


def test_registration_rate_limit_returns_429(client):
    http, _ = client
    assert register(http).status_code == 201
    responses = [register(http) for _ in range(31)]
    assert responses[-1].status_code == 429
