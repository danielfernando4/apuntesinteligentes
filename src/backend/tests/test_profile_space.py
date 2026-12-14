import re
import uuid

from conftest import API, login_client
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.acceso_y_espacio_personal_del_estudiante.models import AuditLog, Student
from backend.acceso_y_espacio_personal_del_estudiante.routes_profile import (
    get_profile_by_id,
)
from backend.database import SessionLocal
from backend.main import app


def _derive_username(email: str) -> str:
    local = email.split("@", 1)[0].lower()
    candidate = re.sub(r"[^a-z0-9_]", "_", local)
    if len(candidate) < 3:
        candidate = f"user_{candidate}"
    return candidate[:30]


def _register(
    client,
    email,
    password="ClaveSegura123",
    full_name=None,
    username=None,
    academic_unit="secundaria",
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


def test_req_04_ac1_positive_get_own_profile(client, register_student):
    student = register_student(
        "perfil@example.com",
        full_name="Ana García",
        username="perfil_user",
        academic_unit="universidad",
    )
    login_client(client, "perfil_user")
    response = client.get(f"{API}/profile")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == student["id"]
    assert data["email"] == "perfil@example.com"
    assert data["username"] == "perfil_user"
    assert data["academic_unit"] == "universidad"
    assert data["full_name"] == "Ana García"
    assert "password_hash" not in data
    alias = client.get(f"{API}/perfil")
    assert alias.status_code == 200
    assert alias.json()["id"] == student["id"]
    assert alias.json()["username"] == "perfil_user"


def test_req_04_ac2_negative_profile_without_session_401(client):
    response = client.get(f"{API}/profile")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_04_ac3_negative_profile_other_student_403(client, register_student):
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


def test_req_04_ac3_negative_get_nonexistent_profile_authorized_404(client):
    own_id = uuid.uuid4()
    fake_student = Student(
        id=own_id,
        email="fantasma@example.com",
        username="fantasma_user",
        academic_unit="secundaria",
        password_hash="not-a-real-hash",
    )
    db = SessionLocal()
    try:
        try:
            get_profile_by_id(str(own_id), current=(fake_student, object()), db=db)
            assert False, "Se esperaba HTTPException 404"
        except HTTPException as exc:
            assert exc.status_code == 404
            assert exc.detail == "Perfil no encontrado"
    finally:
        db.close()


def test_req_05_ac1_update_profile_positive(client, register_student):
    student = register_student("actualizar@example.com", full_name="Nombre Viejo", username="viejo_user")
    login_client(client, "actualizar@example.com")
    response = client.patch(
        f"{API}/perfil",
        json={
            "full_name": "Ana García López",
            "email": "Nuevo.Correo@Example.com",
            "username": "nuevo_usuario",
            "academic_unit": "universidad",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Ana García López"
    assert data["email"] == "nuevo.correo@example.com"
    assert data["username"] == "nuevo_usuario"
    assert data["academic_unit"] == "universidad"
    assert "password_hash" not in data
    db = SessionLocal()
    try:
        stored = db.get(Student, uuid.UUID(student["id"]))
        assert stored.full_name == "Ana García López"
        assert stored.username == "nuevo_usuario"
        assert stored.academic_unit == "universidad"
        assert stored.updated_at is not None
        assert db.query(AuditLog).filter(AuditLog.action == "profile_update").count() == 1
    finally:
        db.close()


def test_req_05_ac1b_changes_persist_on_get(client, register_student):
    register_student("persistir@example.com", username="persistir_old")
    login_client(client, "persistir@example.com")
    response = client.patch(
        f"{API}/perfil",
        json={"username": "persistir_new", "academic_unit": "universidad", "full_name": "Nuevo Nombre"},
    )
    assert response.status_code == 200
    again = client.get(f"{API}/perfil")
    assert again.status_code == 200
    assert again.json()["username"] == "persistir_new"
    assert again.json()["academic_unit"] == "universidad"
    assert again.json()["full_name"] == "Nuevo Nombre"


def test_req_05_ac2_duplicate_email_conflict(client, register_student):
    register_student("primero@example.com", username="primero_user")
    register_student("segundo@example.com", username="segundo_user")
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
    assert response.json()["detail"] == "El correo no es válido"
    assert client.get(f"{API}/perfil").json()["email"] == "formato@example.com"


def test_req_05_ac4_duplicate_username_conflict(client, register_student):
    register_student("usuario.uno@example.com", username="usuario_uno")
    register_student("usuario.dos@example.com", username="usuario_dos")
    login_client(client, "usuario.uno@example.com")
    response = client.patch(f"{API}/perfil", json={"username": "USUARIO_DOS"})
    assert response.status_code == 409
    assert response.json()["detail"] == "El nombre de usuario ya está en uso"
    assert client.get(f"{API}/perfil").json()["username"] == "usuario_uno"


def test_req_05_ac5_invalid_username_format(client, register_student):
    register_student("usuario.invalido@example.com", username="usuario_valido")
    login_client(client, "usuario.invalido@example.com")
    for value in ("", "ab", "con espacio", "con-guion"):
        response = client.patch(f"{API}/perfil", json={"username": value})
        assert response.status_code == 422
        assert response.json()["detail"] == "El nombre de usuario no es válido"
    assert client.get(f"{API}/perfil").json()["username"] == "usuario_valido"


def test_req_05_ac6_academic_unit_free_text(client, register_student):
    register_student("unidad.libre@example.com")
    login_client(client, "unidad.libre@example.com")
    for value in ("colegio", "Facultad de Ingeniería"):
        response = client.patch(f"{API}/perfil", json={"academic_unit": value})
        assert response.status_code == 200
        assert response.json()["academic_unit"] == value
        assert client.get(f"{API}/perfil").json()["academic_unit"] == value


def test_req_05_ac7_empty_academic_unit_accepted(client, register_student):
    student = register_student("unidad.vacia.perfil@example.com")
    login_client(client, "unidad.vacia.perfil@example.com")
    response = client.patch(f"{API}/perfil", json={"academic_unit": ""})
    assert response.status_code == 200
    assert response.json()["academic_unit"] == ""
    db = SessionLocal()
    try:
        stored = db.get(Student, uuid.UUID(student["id"]))
        assert stored.academic_unit == ""
    finally:
        db.close()
    assert client.get(f"{API}/perfil").json()["academic_unit"] == ""


def test_req_05_ac8_unauthenticated_update_rejected(client):
    response = client.patch(f"{API}/perfil", json={"full_name": "Sin Sesión"})
    assert response.status_code == 401
    assert response.json()["detail"]


def test_req_05_ac9_cannot_update_other_profile(client, register_student):
    _register(client, "propia@example.com")
    other = _register(client, "ajena@example.com", full_name="Otro", username="ajena_user")
    login_client(client, "propia@example.com")
    response = client.patch(
        f"{API}/perfil",
        json={"student_id": other["id"], "full_name": "Intruso"},
    )
    assert response.status_code == 403
    assert response.json()["detail"]
    db = SessionLocal()
    try:
        other_row = db.get(Student, uuid.UUID(other["id"]))
        assert other_row.full_name == "Otro"
        own_row = db.query(Student).filter(Student.email == "propia@example.com").one()
        assert own_row.full_name != "Intruso"
    finally:
        db.close()


def test_req_06_ac1_get_preferences_positive(client, register_student):
    register_student("prefs@example.com")
    login_client(client, "prefs@example.com")
    response = client.get(f"{API}/preferencias")
    assert response.status_code == 200
    assert response.json() == {"theme": "claro", "language": "es", "note_format": "markdown"}


def test_req_06_ac2_update_preferences_positive(client, register_student):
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


def test_req_06_ac3_theme_persists_across_sessions(client, register_student):
    register_student("tema@example.com", username="tema_user")
    login_client(client, "tema_user")
    response = client.patch(f"{API}/preferencias", json={"theme": "oscuro"})
    assert response.status_code == 200
    assert client.post(f"{API}/auth/logout").status_code == 204
    login_client(client, "tema_user")
    assert client.get(f"{API}/preferencias").json()["theme"] == "oscuro"


def test_req_06_ac4_invalid_theme_rejected(client, register_student):
    register_student("prefs3@example.com")
    login_client(client, "prefs3@example.com")
    for body in ({"theme": "azul"}, {"theme": None}):
        response = client.patch(f"{API}/preferencias", json=body)
        assert response.status_code == 422
        assert response.json()["detail"] == "El valor no es válido"
    assert client.get(f"{API}/preferencias").json()["theme"] == "claro"


def test_req_06_ac4_invalid_language_or_format_rejected(client, register_student):
    register_student("prefs4@example.com")
    login_client(client, "prefs4@example.com")
    for body in ({"language": "fr"}, {"note_format": "html"}):
        response = client.patch(f"{API}/preferencias", json=body)
        assert response.status_code == 422
        assert response.json()["detail"] == "El valor no es válido"
    assert client.get(f"{API}/preferencias").json() == {
        "theme": "claro",
        "language": "es",
        "note_format": "markdown",
    }


def test_req_06_ac5_unauthenticated_preferences_rejected(client):
    assert client.get(f"{API}/preferencias").status_code == 401
    assert client.patch(f"{API}/preferencias", json={"theme": "oscuro"}).status_code == 401


def test_req_06_ac6_preferences_isolated_per_student(client, register_student):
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


def test_req_06_get_preferences_by_id_isolated(client, register_student):
    own = register_student("pref.id.propia@example.com")
    other = register_student("pref.id.ajena@example.com")
    login_client(client, "pref.id.propia@example.com")
    assert client.get(f"{API}/preferencias/{own['id']}").status_code == 200
    assert client.get(f"{API}/preferencias/{other['id']}").status_code == 403
    assert client.get(f"{API}/preferencias/{uuid.uuid4()}").status_code == 403


def test_req_06_patch_foreign_student_forbidden(client, register_student):
    _register(client, "pref.propia@example.com")
    other = _register(client, "pref.ajena@example.com")
    login_client(client, "pref.propia@example.com")
    response = client.patch(
        f"{API}/preferencias",
        json={"student_id": other["id"], "theme": "oscuro"},
    )
    assert response.status_code == 403
    assert client.get(f"{API}/preferencias").json()["theme"] == "claro"


def test_req_07_ac1_space_returns_own_data(client, register_student):
    student = register_student(
        "espacio@example.com",
        full_name="Dueño",
        username="dueno_user",
        academic_unit="universidad",
    )
    login_client(client, "dueno_user")
    response = client.get(f"{API}/espacio")
    assert response.status_code == 200
    data = response.json()
    assert data["student_id"] == student["id"]
    assert data["email"] == "espacio@example.com"
    assert data["username"] == "dueno_user"
    assert data["academic_unit"] == "universidad"
    assert data["full_name"] == "Dueño"
    assert data["preferences"]["theme"] == "claro"
    assert data["counts"] == {"materias": 0, "subdivisiones": 0, "apuntes": 0}


def test_req_07_ac2_cross_student_access_forbidden(client, register_student):
    _register(client, "propio@example.com")
    other = _register(client, "ajeno@example.com")
    login_client(client, "propio@example.com")
    response = client.get(f"{API}/espacio/{other['id']}")
    assert response.status_code == 403
    assert response.json()["detail"]


def test_req_07_ac2_foreign_id_returns_403_before_404(client, register_student):
    _register(client, "propio2@example.com")
    other = _register(client, "ajeno2@example.com")
    login_client(client, "propio2@example.com")
    foreign = client.get(f"{API}/espacio/{other['id']}")
    unknown = client.get(f"{API}/espacio/{uuid.uuid4()}")
    assert foreign.status_code == unknown.status_code == 403
    assert foreign.json()["detail"] == unknown.json()["detail"]


def test_req_07_ac3_unauthenticated_space_rejected(client):
    response = client.get(f"{API}/espacio")
    assert response.status_code == 401
    assert response.json()["detail"]
    other = client.get(f"{API}/espacio/{uuid.uuid4()}")
    assert other.status_code == 401


def test_req_07_ac4_resources_owned_by_student(client, register_student):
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


def test_req_07_spoofed_actor_header_rejected(client, register_student):
    first = register_student("spoof1@example.com")
    second = register_student("spoof2@example.com")
    login_client(client, "spoof1@example.com")
    response = client.get(
        f"{API}/espacio/{second['id']}",
        headers={"X-Actor-Id": second["id"], "X-Actor-Rol": "admin"},
    )
    assert response.status_code in (401, 403)
    own = client.get(
        f"{API}/espacio",
        headers={"X-Actor-Id": second["id"], "X-Actor-Rol": "admin"},
    )
    assert own.status_code == 200
    assert own.json()["student_id"] == first["id"]
