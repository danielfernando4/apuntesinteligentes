from datetime import UTC, datetime, timedelta

from conftest import API, api_url, login_client
from fastapi.testclient import TestClient

from backend.acceso_y_espacio_personal_del_estudiante.models import (
    AuditLog,
    Session,
    Student,
)
from backend.database import SessionLocal
from backend.main import app


def _auth(client):
    return f"{API}/auth"


def test_req_01_ac1_register_positive(client):
    response = client.post(
        f"{API}/auth/register",
        json={"email": "Estudiante.Uno@Example.com", "password": "ClaveSegura123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"]
    assert data["email"] == "estudiante.uno@example.com"
    assert data["user_type"] == "estudiante"
    db = SessionLocal()
    try:
        stored = db.get(Student, __import__("uuid").UUID(data["id"]))
        assert stored is not None
        assert stored.email == "estudiante.uno@example.com"
    finally:
        db.close()


def test_req_01_ac2_duplicate_email_negative(client):
    payload = {"email": "duplicado@example.com", "password": "ClaveSegura123"}
    assert client.post(f"{API}/auth/register", json=payload).status_code == 201
    response = client.post(f"{API}/auth/register", json={**payload, "email": "DUPLICADO@example.com"})
    assert response.status_code == 409
    assert response.json()["detail"] == "El correo ya está en uso"
    db = SessionLocal()
    try:
        assert db.query(Student).filter(Student.email == "duplicado@example.com").count() == 1
    finally:
        db.close()


def test_req_01_ac3_invalid_email_negative(client):
    response = client.post(f"{API}/auth/register", json={"email": "no-es-correo", "password": "ClaveSegura123"})
    assert response.status_code == 422
    assert "correo" in response.json()["detail"].lower()
    db = SessionLocal()
    try:
        assert db.query(Student).count() == 0
    finally:
        db.close()


def test_req_01_ac4_empty_password_negative(client):
    response = client.post(f"{API}/auth/register", json={"email": "vacio@example.com", "password": ""})
    assert response.status_code == 422
    assert response.json()["detail"] == "La contraseña es obligatoria"
    short = client.post(f"{API}/auth/register", json={"email": "corta@example.com", "password": "abc"})
    assert short.status_code == 422
    assert "8" in short.json()["detail"]
    db = SessionLocal()
    try:
        assert db.query(Student).count() == 0
    finally:
        db.close()


def test_req_01_ac5_password_not_exposed(client):
    raw_password = "ClaveSegura123"
    response = client.post(f"{API}/auth/register", json={"email": "hash@example.com", "password": raw_password})
    assert response.status_code == 201
    body_text = response.text
    assert "password_hash" not in body_text
    assert raw_password not in body_text
    assert "password" not in response.json()
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.email == "hash@example.com").one()
        assert student.password_hash != raw_password
        assert raw_password not in student.password_hash
    finally:
        db.close()


def test_req_01_ac6_user_type_estudiante(client):
    response = client.post(
        f"{API}/auth/register",
        json={"email": "tipo@example.com", "password": "ClaveSegura123", "user_type": "admin"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["user_type"] == "estudiante"
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.email == "tipo@example.com").one()
        assert student.user_type == "estudiante"
        assert db.query(AuditLog).filter(AuditLog.action == "register").count() == 1
    finally:
        db.close()


def test_req_02_ac1_login_positive(client, register_student):
    student = register_student("login@example.com")
    response = client.post(f"{API}/auth/login", json={"email": "LOGIN@example.com", "password": "ClaveSegura123"})
    assert response.status_code == 200
    data = response.json()
    assert data["student_id"] == student["id"]
    assert data["email"] == "login@example.com"
    assert data.get("expires_at")
    assert client.cookies.get("session_token")
    assert client.get(f"{API}/auth/me").status_code == 200


def test_req_02_ac2_unknown_email_negative(client):
    response = client.post(f"{API}/auth/login", json={"email": "nadie@example.com", "password": "ClaveSegura123"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Credenciales no válidas"
    assert client.cookies.get("session_token") is None


def test_req_02_ac3_wrong_password_negative(client, register_student):
    register_student("clave@example.com")
    response = client.post(f"{API}/auth/login", json={"email": "clave@example.com", "password": "OtraClave999"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Credenciales no válidas"


def test_req_02_ac4_empty_fields_negative(client):
    response = client.post(f"{API}/auth/login", json={"email": "", "password": ""})
    assert response.status_code == 422
    assert response.json()["detail"] == "Correo y contraseña son obligatorios"
    missing = client.post(f"{API}/auth/login", json={})
    assert missing.status_code == 422
    assert missing.json()["detail"] == "Correo y contraseña son obligatorios"


def test_req_02_ac5_session_identifies_student(client, register_student):
    student = register_student("sesion@example.com")
    login_client(client, "sesion@example.com")
    profile = client.get(f"{API}/profile")
    assert profile.status_code == 200
    assert profile.json()["id"] == student["id"]
    me = client.get(f"{API}/auth/me")
    assert me.status_code == 200
    assert me.json()["student_id"] == student["id"]


def test_req_02_ac6_identical_error_message(client, register_student):
    register_student("existente@example.com")
    unknown = client.post(f"{API}/auth/login", json={"email": "otro@example.com", "password": "ClaveSegura123"})
    wrong = client.post(f"{API}/auth/login", json={"email": "existente@example.com", "password": "Incorrecta123"})
    malformed = client.post(f"{API}/auth/login", json={"email": "correo-invalido", "password": "ClaveSegura123"})
    assert unknown.status_code == wrong.status_code == malformed.status_code == 401
    assert unknown.json() == wrong.json() == malformed.json()
    assert unknown.json()["detail"] == "Credenciales no válidas"


def test_req_03_ac1_logout_invalidates_session(client, register_student):
    register_student("logout@example.com")
    login_client(client, "logout@example.com")
    token = client.cookies.get("session_token")
    response = client.post(f"{API}/auth/logout")
    assert response.status_code == 204
    db = SessionLocal()
    try:
        from backend.acceso_y_espacio_personal_del_estudiante.security import hash_token

        session = db.query(Session).filter(Session.token_hash == hash_token(token)).one()
        assert session.revoked_at is not None
    finally:
        db.close()
    client.cookies.set("session_token", token)
    repeat = client.post(f"{API}/auth/logout")
    assert repeat.status_code == 204


def test_req_03_ac2_access_after_logout_denied(client, register_student):
    register_student("postlogout@example.com")
    login_client(client, "postlogout@example.com")
    old_token = client.cookies.get("session_token")
    assert client.post(f"{API}/auth/logout").status_code == 204
    client.cookies.set("session_token", old_token)
    response = client.get(f"{API}/auth/me")
    assert response.status_code == 401
    assert "inicie sesión" in response.json()["detail"].lower() or "iniciar sesión" in response.json()["detail"].lower()
    assert client.get(f"{API}/espacio").status_code == 401


def test_req_03_ac3_logout_only_current_session(client, register_student):
    register_student("dosdispositivos@example.com")
    login_client(client, "dosdispositivos@example.com")
    device_a_token = client.cookies.get("session_token")
    with TestClient(app) as device_b:
        login_client(device_b, "dosdispositivos@example.com")
        device_b_token = device_b.cookies.get("session_token")
    assert device_a_token != device_b_token
    assert client.post(f"{API}/auth/logout").status_code == 204
    with TestClient(app) as device_b:
        device_b.cookies.set("session_token", device_b_token)
        assert device_b.get(f"{API}/auth/me").status_code == 200
    with TestClient(app) as device_a:
        device_a.cookies.set("session_token", device_a_token)
        assert device_a.get(f"{API}/auth/me").status_code == 401


def test_req_03_ac4_logout_from_any_device(client, register_student):
    register_student("cualquiera@example.com")
    login_client(client, "cualquiera@example.com")
    first = client.cookies.get("session_token")
    with TestClient(app) as device_b:
        login_client(device_b, "cualquiera@example.com")
        second = device_b.cookies.get("session_token")
        assert device_b.post(f"{API}/auth/logout").status_code == 204
    with TestClient(app) as device_a:
        device_a.cookies.set("session_token", first)
        assert device_a.post(f"{API}/auth/logout").status_code == 204
    db = SessionLocal()
    try:
        from backend.acceso_y_espacio_personal_del_estudiante.security import hash_token

        rows = db.query(Session).filter(
            Session.token_hash.in_([hash_token(first), hash_token(second)])
        ).all()
        assert len(rows) == 2
        assert all(row.revoked_at is not None for row in rows)
    finally:
        db.close()


def test_req_08_ac1_session_returns_student_id(client, register_student):
    student = register_student("dependiente@example.com")
    login_client(client, "dependiente@example.com")
    response = client.get(f"{API}/auth/sesion")
    assert response.status_code == 200
    assert response.json()["student_id"] == student["id"]
    assert response.json()["email"] == "dependiente@example.com"


def test_req_08_ac2_unauthenticated_dependent_rejected(client):
    for path in ("/auth/sesion", "/auth/me", "/profile", "/perfil", "/preferencias", "/espacio"):
        response = client.get(api_url(path))
        assert response.status_code == 401
        assert response.json()["detail"]
    assert client.post(f"{API}/auth/logout").status_code == 401


def test_req_08_ac3_session_identity_consistent(client, register_student):
    student = register_student("consistente@example.com")
    login_client(client, "consistente@example.com")
    first = client.get(f"{API}/auth/me")
    second = client.get(f"{API}/auth/sesion")
    third = client.get(f"{API}/profile")
    assert first.status_code == second.status_code == third.status_code == 200
    assert first.json()["student_id"] == second.json()["student_id"] == third.json()["id"] == student["id"]


def test_req_08_ac4_local_secure_endpoints_no_external_dependency(client, register_student):
    register_student("local@example.com")
    response = login_client(client, "local@example.com")
    set_cookie = response.headers.get("set-cookie", "").lower()
    assert "session_token=" in set_cookie
    assert "httponly" in set_cookie
    db = SessionLocal()
    try:
        session = db.query(Session).one()
        assert session.expires_at is not None
        expires = session.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=UTC)
        assert expires > datetime.now(UTC)
        assert expires <= datetime.now(UTC) + timedelta(hours=25)
        session.expires_at = datetime.now(UTC) - timedelta(minutes=1)
        db.commit()
    finally:
        db.close()
    token = client.cookies.get("session_token")
    with TestClient(app) as expired_client:
        expired_client.cookies.set("session_token", token)
        assert expired_client.get(f"{API}/auth/me").status_code == 401


def test_logout_without_session_returns_401(client):
    response = client.post(f"{API}/auth/logout")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe iniciar sesión"
