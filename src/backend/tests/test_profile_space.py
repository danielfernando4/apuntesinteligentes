import uuid

from conftest import API, login_client
from fastapi.testclient import TestClient

from backend.acceso_y_espacio_personal_del_estudiante.models import AuditLog, Student
from backend.database import SessionLocal
from backend.main import app


def _register(client, email, password="ClaveSegura123", full_name=None):
    body = {"email": email, "password": password}
    if full_name is not None:
        body["full_name"] = full_name
    response = client.post(f"{API}/auth/register", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def test_req_04_ac1_profile_positive(client, register_student):
    student = register_student("perfil@example.com", full_name="Ana García")
    login_client(client, "perfil@example.com")
    response = client.get(f"{API}/profile")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == student["id"]
    assert data["email"] == "perfil@example.com"
    assert data["full_name"] == "Ana García"
    assert "password_hash" not in data
    alias = client.get(f"{API}/perfil")
    assert alias.status_code == 200
    assert alias.json()["id"] == student["id"]


def test_req_04_ac2_profile_unauthenticated_negative(client):
    response = client.get(f"{API}/profile")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_04_ac3_profile_other_user_forbidden(client, register_student):
    _register(client, "uno@example.com")
    other = _register(client, "otro@example.com")
    login_client(client, "uno@example.com")
    response = client.get(f"{API}/profile/{other['id']}")
    assert response.status_code == 403
    assert "Acceso denegado" in response.json()["detail"]
    unknown = client.get(f"{API}/profile/{uuid.uuid4()}")
    assert unknown.status_code == 403
    mine = client.get(f"{API}/profile")
    assert mine.status_code == 200
    assert mine.json()["email"] == "uno@example.com"


def test_req_05_ac1_update_profile_positive(client, register_student):
    student = register_student("actualizar@example.com", full_name="Nombre Viejo")
    login_client(client, "actualizar@example.com")
    response = client.patch(
        f"{API}/perfil",
        json={"full_name": "Ana García López", "email": "Nuevo.Correo@Example.com"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Ana García López"
    assert data["email"] == "nuevo.correo@example.com"
    assert "password_hash" not in data
    again = client.get(f"{API}/perfil")
    assert again.json()["email"] == "nuevo.correo@example.com"
    assert again.json()["full_name"] == "Ana García López"
    db = SessionLocal()
    try:
        stored = db.get(Student, uuid.UUID(student["id"]))
        assert stored.full_name == "Ana García López"
        assert stored.updated_at is not None
        assert db.query(AuditLog).filter(AuditLog.action == "profile_update").count() == 1
    finally:
        db.close()


def test_req_05_ac2_duplicate_email_conflict(client, register_student):
    register_student("primero@example.com")
    register_student("segundo@example.com")
    login_client(client, "primero@example.com")
    response = client.patch(f"{API}/perfil", json={"email": "SEGUNDO@example.com"})
    assert response.status_code == 409
    assert response.json()["detail"] == "El correo ya está en uso"
    assert client.get(f"{API}/perfil").json()["email"] == "primero@example.com"


def test_req_05_ac3_invalid_email_format(client, register_student):
    register_student("formato@example.com")
    login_client(client, "formato@example.com")
    response = client.patch(f"{API}/perfil", json={"email": "correo-invalido"})
    assert response.status_code == 422
    assert "correo" in response.json()["detail"].lower()
    assert client.get(f"{API}/perfil").json()["email"] == "formato@example.com"


def test_req_05_ac4_unauthenticated_update_rejected(client):
    response = client.patch(f"{API}/perfil", json={"full_name": "Sin Sesión"})
    assert response.status_code == 401
    assert response.json()["detail"]


def test_req_05_ac5_cannot_update_other_profile(client, register_student):
    _register(client, "propia@example.com")
    other = _register(client, "ajena@example.com", full_name="Otro")
    login_client(client, "propia@example.com")
    response = client.patch(
        f"{API}/perfil",
        json={"student_id": other["id"], "full_name": "Intruso"},
    )
    assert response.status_code == 200
    assert response.json()["full_name"] == "Intruso"
    db = SessionLocal()
    try:
        other_row = db.get(Student, uuid.UUID(other["id"]))
        assert other_row.full_name == "Otro"
    finally:
        db.close()
    other_login = TestClient(app)
    try:
        login_client(other_login, "ajena@example.com")
        assert other_login.get(f"{API}/perfil").json()["full_name"] == "Otro"
    finally:
        other_login.close()


def test_req_06_ac1_get_preferences_positive(client, register_student):
    register_student("prefs@example.com")
    login_client(client, "prefs@example.com")
    response = client.get(f"{API}/preferencias")
    assert response.status_code == 200
    assert response.json() == {"theme": "claro", "language": "es", "note_format": "markdown"}


def test_req_06_ac2_update_preferences_persisted(client, register_student):
    register_student("prefs2@example.com")
    login_client(client, "prefs2@example.com")
    response = client.patch(
        f"{API}/preferencias",
        json={"theme": "oscuro", "language": "en", "note_format": "texto"},
    )
    assert response.status_code == 200
    assert response.json() == {"theme": "oscuro", "language": "en", "note_format": "texto"}
    assert client.get(f"{API}/preferencias").json() == {
        "theme": "oscuro",
        "language": "en",
        "note_format": "texto",
    }
    db = SessionLocal()
    try:
        assert db.query(AuditLog).filter(AuditLog.action == "preferences_update").count() == 1
    finally:
        db.close()


def test_req_06_ac3_invalid_preference_value_rejected(client, register_student):
    register_student("prefs3@example.com")
    login_client(client, "prefs3@example.com")
    for body in (
        {"theme": "azul"},
        {"theme": None},
        {"language": "fr"},
        {"note_format": "html"},
    ):
        response = client.patch(f"{API}/preferencias", json=body)
        assert response.status_code == 422
        assert "válido" in response.json()["detail"].lower()
    assert client.get(f"{API}/preferencias").json() == {
        "theme": "claro",
        "language": "es",
        "note_format": "markdown",
    }


def test_req_06_ac4_unauthenticated_preferences_rejected(client):
    assert client.get(f"{API}/preferencias").status_code == 401
    assert client.patch(f"{API}/preferencias", json={"theme": "oscuro"}).status_code == 401


def test_req_06_ac5_preferences_isolated_between_students(client, register_student):
    _register(client, "aislado1@example.com")
    _register(client, "aislado2@example.com")
    with TestClient(app) as first:
        login_client(first, "aislado1@example.com")
        assert first.patch(f"{API}/preferencias", json={"theme": "oscuro"}).status_code == 200
    with TestClient(app) as second:
        login_client(second, "aislado2@example.com")
        assert second.get(f"{API}/preferencias").json()["theme"] == "claro"
        assert second.patch(f"{API}/preferencias", json={"language": "en"}).status_code == 200
    with TestClient(app) as first_again:
        login_client(first_again, "aislado1@example.com")
        data = first_again.get(f"{API}/preferencias").json()
        assert data["theme"] == "oscuro"
        assert data["language"] == "es"


def test_req_07_ac1_own_space_only(client, register_student):
    student = register_student("espacio@example.com", full_name="Dueño")
    login_client(client, "espacio@example.com")
    response = client.get(f"{API}/espacio")
    assert response.status_code == 200
    data = response.json()
    assert data["student_id"] == student["id"]
    assert data["email"] == "espacio@example.com"
    assert data["full_name"] == "Dueño"
    assert data["preferences"]["theme"] == "claro"
    assert data["counts"] == {"materias": 0, "subdivisiones": 0, "apuntes": 0}


def test_req_07_ac2_foreign_space_forbidden(client, register_student):
    _register(client, "propio@example.com")
    other = _register(client, "ajeno@example.com")
    login_client(client, "propio@example.com")
    response = client.get(f"{API}/espacio/{other['id']}")
    assert response.status_code == 403
    assert response.json()["detail"]
    unknown = client.get(f"{API}/espacio/{uuid.uuid4()}")
    assert unknown.status_code == 403


def test_req_07_ac3_unauthenticated_space_rejected(client):
    response = client.get(f"{API}/espacio")
    assert response.status_code == 401
    assert response.json()["detail"]
    other = client.get(f"{API}/espacio/{uuid.uuid4()}")
    assert other.status_code == 401


def test_req_07_ac4_entities_scoped_to_owner(client, register_student):
    first = register_student("scoped1@example.com")
    second = register_student("scoped2@example.com")
    login_client(client, "scoped1@example.com")
    forged = client.get(f"{API}/espacio", headers={"X-Actor-Id": second["id"], "X-Actor": second["id"]})
    assert forged.status_code == 200
    assert forged.json()["student_id"] == first["id"]
    assert forged.json()["email"] == "scoped1@example.com"
    forbidden = client.get(f"{API}/espacio/{second['id']}", headers={"X-Actor-Id": second["id"]})
    assert forbidden.status_code == 403
    db = SessionLocal()
    try:
        from backend.acceso_y_espacio_personal_del_estudiante.models import (
            StudentPreferences,
        )

        prefs = db.query(StudentPreferences).all()
        assert len(prefs) == 2
        assert {str(p.student_id) for p in prefs} == {first["id"], second["id"]}
    finally:
        db.close()
