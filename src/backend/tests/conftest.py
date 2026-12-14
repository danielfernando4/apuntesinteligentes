import os
import tempfile

os.environ.setdefault("TESTING", "1")

_existing_url = (
    os.environ.get("TEST_DATABASE_URL")
    or os.environ.get("DATABASE_URL")
    or os.environ.get("KOSMO_POSTGRES_DEV_URL")
)
_temp_db_path = None
if not _existing_url:
    fd, _temp_db_path = tempfile.mkstemp(prefix="kosmo_test_", suffix=".db")
    os.close(fd)
    _existing_url = f"sqlite:///{_temp_db_path}"
os.environ["DATABASE_URL"] = _existing_url

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient

import backend.acceso_y_espacio_personal_del_estudiante.models  # noqa: F401
from backend.database import Base, SessionLocal, engine
from backend.main import app

API = "/api/acceso_y_espacio_personal_del_estudiante"


@pytest.fixture(scope="session", autouse=True)
def _database_schema():
    inspector = sa.inspect(engine)
    existing = set(inspector.get_table_names())
    missing = [t for t in Base.metadata.tables if t not in existing]
    if missing:
        Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    if engine.url.get_backend_name() == "sqlite" and str(engine.url.database) not in (":memory:", ""):
        try:
            os.unlink(str(engine.url.database))
        except OSError:
            pass


@pytest.fixture(autouse=True)
def _clean_tables(_database_schema):
    yield
    with engine.begin() as conn:
        if engine.url.get_backend_name() == "postgresql":
            table_names = ", ".join(f'"{t.name}"' for t in reversed(Base.metadata.sorted_tables))
            conn.execute(sa.text(f"TRUNCATE TABLE {table_names} RESTART IDENTITY CASCADE"))
        else:
            for table in reversed(Base.metadata.sorted_tables):
                conn.execute(table.delete())


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _derive_username(email: str) -> str:
    import re

    local = email.split("@", 1)[0].lower()
    candidate = re.sub(r"[^a-z0-9_]", "_", local)
    if len(candidate) < 3:
        candidate = f"user_{candidate}"
    return candidate[:30]


@pytest.fixture()
def register_student(client):
    def _register(
        email: str,
        password: str = "ClaveSegura123",
        full_name: str | None = None,
        username: str | None = None,
        academic_unit: str = "secundaria",
    ):
        body = {
            "email": email,
            "username": username or _derive_username(email),
            "password": password,
            "academic_unit": academic_unit,
        }
        if full_name is not None:
            body["full_name"] = full_name
        response = client.post(f"{API}/auth/register", json=body)
        assert response.status_code == 201, response.text
        return response.json()

    return _register


def login_client(client, identifier: str, password: str = "ClaveSegura123"):
    response = client.post(f"{API}/auth/login", json={"identifier": identifier, "password": password})
    assert response.status_code == 200, response.text
    return response


def api_url(path: str) -> str:
    return f"{API}{path}"
