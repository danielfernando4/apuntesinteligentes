import uuid
from datetime import UTC, datetime, timedelta

from conftest import API, api_url, login_client
from fastapi.testclient import TestClient

from backend.acceso_y_espacio_personal_del_estudiante.models import (
    AuditLog,
    Session,
    Student,
    StudentPreferences,
)
from backend.database import SessionLocal
from backend.main import app


def _register_payload(**overrides):
    body = {
        "email": "estudiante.uno@example.com",
        "username": "estudiante_uno",
        "password": "ClaveSegura123",
        "academic_unit": "secundaria",
    }
    body.update(overrides)
    return body


def test_req_01_ac1_register_positive(client):
    response = client.post(f"{API}/auth/register", json=_register_payload(email="Estudiante.Uno@Example.com"))
    assert response.status_code == 201
    data = response.json()
    assert data["id"]
    assert data["email"] == "estudiante.uno@example.com"
    assert data["username"] == "estudiante_uno"
    assert data["academic_unit"] == "secundaria"
    assert data["user_type"] == "estudiante"
    db = SessionLocal()
    try:
        stored = db.get(Student, uuid.UUID(data["id"]))
        assert stored is not None
        assert stored.email == "estudiante.uno@example.com"
        assert stored.username == "estudiante_uno"
        assert stored.academic_unit == "secundaria"
        prefs = db.get(StudentPreferences, stored.id)
        assert prefs is not None
        assert prefs.theme == "claro"
    finally:
        db.close()


def test_req_01_ac2_duplicate_email_409(client):
    payload = _register_payload()
    assert client.post(f"{API}/auth/register", json=payload).status_code == 201
    response = client.post(
        f"{API}/auth/register",
        json={**payload, "email": "ESTUDIANTE.UNO@example.com", "username": "otro_usuario"},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "El correo ya está en uso"
    db = SessionLocal()
    try:
        assert db.query(Student).filter(Student.email == "estudiante.uno@example.com").count() == 1
    finally:
        db.close()


def test_req_01_ac3_invalid_email_422(client):
    response = client.post(f"{API}/auth/register", json=_register_payload(email="no-es-correo"))
    assert response.status_code == 422
    assert response.json()["detail"] == "El correo no es válido"
    db = SessionLocal()
    try:
        assert db.query(Student).count() == 0
    finally:
        db.close()


def test_req_01_ac4_duplicate_username_409(client):
    payload = _register_payload()
    assert client.post(f"{API}/auth/register", json=payload).status_code == 201
    response = client.post(
        f"{API}/auth/register",
        json={**payload, "email": "otro.correo@example.com", "username": "ESTUDIANTE_UNO"},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "El nombre de usuario ya está en uso"
    db = SessionLocal()
    try:
        assert db.query(Student).count() == 1
    finally:
        db.close()


def test_req_01_ac5_empty_username_422(client):
    response = client.post(f"{API}/auth/register", json=_register_payload(username=""))
    assert response.status_code == 422
    assert response.json()["detail"] == "El nombre de usuario no es válido"
    missing = client.post(
        f"{API}/auth/register",
        json={"email": "sin.usuario@example.com", "password": "ClaveSegura123", "academic_unit": "secundaria"},
    )
    assert missing.status_code == 422
    assert missing.json()["detail"] == "El nombre de usuario no es válido"


def test_req_01_ac6_invalid_username_format_422(client):
    for invalid in ("ab", "con espacio", "con-guion", "a" * 31, "acentuado_ñ"):
        response = client.post(f"{API}/auth/register", json=_register_payload(username=invalid))
        assert response.status_code == 422
        assert response.json()["detail"] == "El nombre de usuario no es válido"


def test_req_01_ac7_empty_password_422(client):
    response = client.post(f"{API}/auth/register", json=_register_payload(password=""))
    assert response.status_code == 422
    assert response.json()["detail"] == "La contraseña es obligatoria"
    short = client.post(f"{API}/auth/register", json=_register_payload(password="abc"))
    assert short.status_code == 422
    assert "8" in short.json()["detail"]
    db = SessionLocal()
    try:
        assert db.query(Student).count() == 0
    finally:
        db.close()


def test_req_01_ac9_blank_academic_unit_allowed(client):
    empty = client.post(
        f"{API}/auth/register",
        json=_register_payload(email="unidad.vacia@example.com", username="unidad_vacia", academic_unit=""),
    )
    assert empty.status_code == 201
    assert empty.json()["academic_unit"] == ""
    missing = client.post(
        f"{API}/auth/register",
        json={"email": "sin.unidad@example.com", "username": "sin_unidad", "password": "ClaveSegura123"},
    )
    assert missing.status_code == 201
    assert missing.json()["academic_unit"] == ""
    db = SessionLocal()
    try:
        stored_empty = db.query(Student).filter(Student.email == "unidad.vacia@example.com").one()
        assert stored_empty.academic_unit == ""
        stored_missing = db.query(Student).filter(Student.email == "sin.unidad@example.com").one()
        assert stored_missing.academic_unit == ""
    finally:
        db.close()


def test_req_01_password_minimum_policy(client):
    response = client.post(
        f"{API}/auth/register",
        json=_register_payload(email="corta@example.com", username="clave_corta", password="1234567"),
    )
    assert response.status_code == 422
    assert "8" in response.json()["detail"]


def test_req_01_ac7_positive_free_text_academic_unit(client):
    for email, username, academic_unit in (
        ("unidad.colegio@example.com", "unidad_colegio", "colegio"),
        ("unidad.facultad@example.com", "unidad_facultad", "Facultad de Ingeniería"),
    ):
        response = client.post(
            f"{API}/auth/register",
            json=_register_payload(email=email, username=username, academic_unit=academic_unit),
        )
        assert response.status_code == 201
        assert response.json()["academic_unit"] == academic_unit
    db = SessionLocal()
    try:
        stored = db.query(Student).filter(Student.email == "unidad.facultad@example.com").one()
        assert stored.academic_unit == "Facultad de Ingeniería"
    finally:
        db.close()


def test_req_01_ac10_password_not_exposed(client):
    raw_password = "ClaveSegura123"
    response = client.post(f"{API}/auth/register", json=_register_payload(password=raw_password))
    assert response.status_code == 201
    body_text = response.text
    assert "password_hash" not in body_text
    assert raw_password not in body_text
    assert "password" not in response.json()
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.email == "estudiante.uno@example.com").one()
        assert student.password_hash != raw_password
        assert raw_password not in student.password_hash
    finally:
        db.close()


def test_req_01_ac11_user_type_student(client):
    response = client.post(f"{API}/auth/register", json={**_register_payload(), "user_type": "admin"})
    assert response.status_code == 201
    data = response.json()
    assert data["user_type"] == "estudiante"
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.email == data["email"]).one()
        assert student.user_type == "estudiante"
        assert db.query(AuditLog).filter(AuditLog.action == "register").count() == 1
    finally:
        db.close()


def test_req_02_ac1_login_positive(client, register_student):
    student = register_student("login@example.com", username="login_user")
    response = client.post(
        f"{API}/auth/login",
        json={"identifier": "LOGIN@example.com", "password": "ClaveSegura123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["student_id"] == student["id"]
    assert data["email"] == "login@example.com"
    assert data["username"] == "login_user"
    assert data["academic_unit"] == "secundaria"
    assert data.get("expires_at")
    assert client.cookies.get("session_token")
    assert client.get(f"{API}/auth/me").status_code == 200


def test_req_02_ac2_positive_login_with_username(client, register_student):
    student = register_student("nombre.usuario@example.com", username="estudiante_uno")
    response = client.post(
        f"{API}/auth/login",
        json={"identifier": "estudiante_uno", "password": "ClaveSegura123"},
    )
    assert response.status_code == 200
    assert response.json()["student_id"] == student["id"]
    assert client.get(f"{API}/auth/me").status_code == 200


def test_req_02_ac2_unknown_identifier_401(client):
    response = client.post(
        f"{API}/auth/login",
        json={"identifier": "nadie@example.com", "password": "ClaveSegura123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Las credenciales no son válidas"
    assert client.cookies.get("session_token") is None


def test_req_02_ac4_negative_unknown_username_401(client):
    response = client.post(
        f"{API}/auth/login",
        json={"identifier": "usuario_inexistente", "password": "ClaveSegura123"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Las credenciales no son válidas"


def test_req_02_ac3_wrong_password_401(client, register_student):
    register_student("clave@example.com", username="clave_user")
    response = client.post(
        f"{API}/auth/login",
        json={"identifier": "clave@example.com", "password": "OtraClave999"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Las credenciales no son válidas"


def test_req_02_ac4_empty_fields_422(client):
    response = client.post(f"{API}/auth/login", json={"identifier": "", "password": "ClaveSegura123"})
    assert response.status_code == 422
    assert response.json()["detail"] == "El identificador y la contraseña son obligatorios"
    missing = client.post(f"{API}/auth/login", json={"password": "ClaveSegura123"})
    assert missing.status_code == 422
    assert missing.json()["detail"] == "El identificador y la contraseña son obligatorios"


def test_req_02_ac7_negative_empty_password_422(client, register_student):
    register_student("sinclave@example.com", username="sin_clave")
    response = client.post(f"{API}/auth/login", json={"identifier": "sin_clave", "password": ""})
    assert response.status_code == 422
    assert response.json()["detail"] == "El identificador y la contraseña son obligatorios"


def test_req_02_ac5_session_identifies_student(client, register_student):
    student = register_student("sesion@example.com", username="sesion_user")
    login_client(client, "sesion_user")
    me = client.get(f"{API}/auth/me")
    assert me.status_code == 200
    assert me.json()["student_id"] == student["id"]
    profile = client.get(f"{API}/profile")
    assert profile.status_code == 200
    assert profile.json()["id"] == student["id"]
    assert profile.json()["username"] == "sesion_user"


def test_req_02_ac6_identical_error_message(client, register_student):
    register_student("existente@example.com", username="existente_user")
    unknown = client.post(
        f"{API}/auth/login",
        json={"identifier": "otro@example.com", "password": "ClaveSegura123"},
    )
    unknown_username = client.post(
        f"{API}/auth/login",
        json={"identifier": "no_existe", "password": "ClaveSegura123"},
    )
    wrong = client.post(
        f"{API}/auth/login",
        json={"identifier": "existente@example.com", "password": "Incorrecta123"},
    )
    assert unknown.status_code == unknown_username.status_code == wrong.status_code == 401
    assert unknown.json() == unknown_username.json() == wrong.json()
    assert unknown.json()["detail"] == "Las credenciales no son válidas"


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


def test_req_03_ac2_access_after_logout_401(client, register_student):
    register_student("postlogout@example.com")
    login_client(client, "postlogout@example.com")
    old_token = client.cookies.get("session_token")
    assert client.post(f"{API}/auth/logout").status_code == 204
    client.cookies.set("session_token", old_token)
    response = client.get(f"{API}/auth/me")
    assert response.status_code == 401
    assert "inicie sesión" in response.json()["detail"].lower() or "iniciar sesión" in response.json()["detail"].lower()
    assert client.get(f"{API}/espacio").status_code == 401


def test_req_03_ac3_logout_preserves_other_sessions(client, register_student):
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


def test_req_08_ac1_identity_from_active_session(client, register_student):
    student = register_student("dependiente@example.com", username="dependiente_user")
    login_client(client, "dependiente_user")
    response = client.get(f"{API}/auth/sesion")
    assert response.status_code == 200
    assert response.json()["student_id"] == student["id"]
    assert response.json()["email"] == "dependiente@example.com"
    assert response.json()["username"] == "dependiente_user"
    assert response.json()["academic_unit"] == "secundaria"


def test_req_08_ac2_dependent_module_without_session_unauthorized(client):
    for path in ("/auth/sesion", "/auth/me", "/profile", "/perfil", "/preferencias", "/espacio"):
        response = client.get(api_url(path))
        assert response.status_code == 401
        assert response.json()["detail"]
    assert client.post(f"{API}/auth/logout").status_code == 401


def test_req_08_ac3_identity_stable_across_requests(client, register_student):
    student = register_student("consistente@example.com")
    login_client(client, "consistente@example.com")
    first = client.get(f"{API}/auth/me")
    second = client.get(f"{API}/auth/sesion")
    third = client.get(f"{API}/profile")
    assert first.status_code == second.status_code == third.status_code == 200
    assert first.json()["student_id"] == second.json()["student_id"] == third.json()["id"] == student["id"]


def test_req_08_ac4_local_auth_endpoints_no_external_dependency(client, register_student):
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


def test_req_08_logout_revokes_only_current_session(client, register_student):
    register_student("soloactual@example.com")
    login_client(client, "soloactual@example.com")
    first = client.cookies.get("session_token")
    with TestClient(app) as other:
        login_client(other, "soloactual@example.com")
        other_token = other.cookies.get("session_token")
    assert client.post(f"{API}/auth/logout").status_code == 204
    with TestClient(app) as still_valid:
        still_valid.cookies.set("session_token", other_token)
        assert still_valid.get(f"{API}/auth/me").status_code == 200
    with TestClient(app) as revoked:
        revoked.cookies.set("session_token", first)
        assert revoked.get(f"{API}/auth/me").status_code == 401


def test_logout_without_session_returns_401(client):
    response = client.post(f"{API}/auth/logout")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe iniciar sesión"


def test_req_02_negative_login_null_password_422(client):
    response = client.post(f"{API}/auth/login", json={"identifier": "alguien", "password": None})
    assert response.status_code == 422
    assert response.json()["detail"] == "El identificador y la contraseña son obligatorios"


def test_setup_seed_account_available_at_root_and_module(client):
    created = client.post("/setup", json={"email": "admin@example.com", "password": "AdminPass123"})
    assert created.status_code == 201, created.text
    assert created.json()["email"] == "admin@example.com"
    assert created.json()["username"]
    assert created.json()["academic_unit"] == "secundaria"
    assert client.get(f"{API}/auth/me").status_code == 200
    assert client.post(f"{API}/auth/logout").status_code == 204
    again = client.post(f"{API}/setup", json={"email": "admin@example.com", "password": "OtraClave123"})
    assert again.status_code == 403
    assert again.json()["detail"] == "La configuración inicial ya fue completada"
