import uuid

from conftest import login_client

BASE = "/api/estructura_acad_mica_materias_y_subdivisiones"


def _user(client, register_student, email: str, username: str):
    student = register_student(email, username=username)
    login_client(client, username)
    return student


def _create_subject(client, name: str):
    response = client.post(f"{BASE}/materias", json={"nombre": name})
    assert response.status_code == 201, response.text
    return response.json()


def _create_subdivision(client, subject_id: str, name: str, parent_id: str | None = None):
    body = {"nombre": name}
    if parent_id is not None:
        body["padre_id"] = parent_id
    response = client.post(f"{BASE}/materias/{subject_id}/subdivisiones", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def test_req_01_ac1_create_materia_positive(client, register_student):
    _user(client, register_student, "req01a@example.com", "req01a")
    response = client.post(
        f"{BASE}/materias",
        json={"nombre": "  Matemáticas  ", "student_id": str(uuid.uuid4())},
    )
    assert response.status_code == 201, response.text
    data = response.json()
    uuid.UUID(data["id"])
    assert data["nombre"] == "Matemáticas"
    assert data["criterio_subdivision"] is None
    assert data["orden"] == 0
    assert data["creada_en"]


def test_req_01_ac2_nombre_vacio_negative(client, register_student):
    _user(client, register_student, "req01b@example.com", "req01b")
    for payload in ({"nombre": ""}, {"nombre": "   "}):
        response = client.post(f"{BASE}/materias", json=payload)
        assert response.status_code == 422
        assert response.json()["detail"] == "El nombre de la materia es obligatorio"
    assert client.get(f"{BASE}/materias").json() == []


def test_req_01_ac3_sin_sesion_negative(client):
    response = client.post(f"{BASE}/materias", json={"nombre": "Historia"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse para continuar"
    listing = client.get(f"{BASE}/materias")
    assert listing.status_code == 401


def test_req_01_ac4_materia_aparece_en_listado(client, register_student):
    _user(client, register_student, "req01c@example.com", "req01c")
    created = _create_subject(client, "Física")
    listing = client.get(f"{BASE}/materias")
    assert listing.status_code == 200
    assert [item["id"] for item in listing.json()] == [created["id"]]
    structure = client.get(f"{BASE}/structure")
    assert structure.status_code == 200
    assert [item["nombre"] for item in structure.json()] == ["Física"]


def test_req_01_ac5_aislamiento_por_estudiante(client, register_student):
    _user(client, register_student, "req01d@example.com", "req01d")
    created = _create_subject(client, "Química")
    _user(client, register_student, "req01e@example.com", "req01e")
    assert client.get(f"{BASE}/materias").json() == []
    foreign = client.get(f"{BASE}/subjects/{created['id']}")
    assert foreign.status_code == 403
    assert foreign.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_02_ac1_criterio_predefinido_positive(client, register_student):
    _user(client, register_student, "req02a@example.com", "req02a")
    subject = _create_subject(client, "Biología")
    response = client.patch(
        f"{BASE}/materias/{subject['id']}/criterio",
        json={"criterio_subdivision": "capitulos"},
    )
    assert response.status_code == 200
    assert response.json()["criterio_subdivision"] == "capitulos"
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    assert detail["criterio_subdivision"] == "capitulos"


def test_req_02_ac2_criterio_libre_positive(client, register_student):
    _user(client, register_student, "req02b@example.com", "req02b")
    subject = _create_subject(client, "Arte")
    response = client.patch(
        f"{BASE}/materias/{subject['id']}/criterio",
        json={"criterio_subdivision": "  por proyectos  "},
    )
    assert response.status_code == 200
    assert response.json()["criterio_subdivision"] == "por proyectos"


def test_req_02_ac3_materia_ajena_negative(client, register_student):
    _user(client, register_student, "req02c@example.com", "req02c")
    subject = _create_subject(client, "Ajenas")
    _user(client, register_student, "req02d@example.com", "req02d")
    response = client.patch(
        f"{BASE}/materias/{subject['id']}/criterio",
        json={"criterio_subdivision": "unidades"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_02_ac4_sin_sesion_negative(client):
    response = client.patch(
        f"{BASE}/materias/{uuid.uuid4()}/criterio",
        json={"criterio_subdivision": "meses"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse para continuar"


def test_req_02_ac5_criterio_unico_actualizable(client, register_student):
    _user(client, register_student, "req02e@example.com", "req02e")
    subject = _create_subject(client, "Historia")
    first = client.patch(
        f"{BASE}/materias/{subject['id']}/criterio",
        json={"criterio_subdivision": "unidades"},
    )
    second = client.patch(
        f"{BASE}/materias/{subject['id']}/criterio",
        json={"criterio_subdivision": "meses"},
    )
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["criterio_subdivision"] == "meses"
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    assert detail["criterio_subdivision"] == "meses"


def test_req_05_ac1_rename_subject_positive(client, register_student):
    _user(client, register_student, "req05a@example.com", "req05a")
    subject = _create_subject(client, "Nombre Viejo")
    response = client.patch(
        f"{BASE}/subjects/{subject['id']}",
        json={"nombre": "  Nombre Nuevo  "},
    )
    assert response.status_code == 200
    assert response.json()["nombre"] == "Nombre Nuevo"
    assert client.get(f"{BASE}/subjects/{subject['id']}").json()["nombre"] == "Nombre Nuevo"


def test_req_05_ac3_empty_name_negative(client, register_student):
    _user(client, register_student, "req05b@example.com", "req05b")
    subject = _create_subject(client, "Intacta")
    subdivision = _create_subdivision(client, subject["id"], "Sub Intacta")
    for url in (
        f"{BASE}/subjects/{subject['id']}",
        f"{BASE}/subdivisions/{subdivision['id']}",
    ):
        response = client.patch(url, json={"nombre": "   "})
        assert response.status_code == 422
        assert response.json()["detail"] == "El nombre es obligatorio"
    assert client.get(f"{BASE}/subjects/{subject['id']}").json()["nombre"] == "Intacta"


def test_req_05_ac4_foreign_owner_forbidden(client, register_student):
    _user(client, register_student, "req05c@example.com", "req05c")
    subject = _create_subject(client, "Propia")
    subdivision = _create_subdivision(client, subject["id"], "Propia Sub")
    _user(client, register_student, "req05d@example.com", "req05d")
    for url in (
        f"{BASE}/subjects/{subject['id']}",
        f"{BASE}/subdivisions/{subdivision['id']}",
    ):
        response = client.patch(url, json={"nombre": "Robada"})
        assert response.status_code == 403
        assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_05_ac5_unauthenticated_unauthorized(client):
    response = client.patch(
        f"{BASE}/subjects/{uuid.uuid4()}",
        json={"nombre": "Nueva"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes iniciar sesión"
    sub_response = client.patch(
        f"{BASE}/subdivisions/{uuid.uuid4()}",
        json={"nombre": "Nueva"},
    )
    assert sub_response.status_code == 401
    assert sub_response.json()["detail"] == "Debes iniciar sesión"


def test_req_05_ac6_hierarchy_and_position_preserved(client, register_student):
    _user(client, register_student, "req05e@example.com", "req05e")
    subject = _create_subject(client, "Jerarquía")
    parent = _create_subdivision(client, subject["id"], "Padre")
    child = _create_subdivision(client, subject["id"], "Hija", parent["id"])
    response = client.patch(
        f"{BASE}/subjects/{subject['id']}", json={"nombre": "Jerarquía 2"}
    )
    assert response.status_code == 200
    assert response.json()["orden"] == 0
    renamed = client.patch(
        f"{BASE}/subdivisions/{parent['id']}", json={"nombre": "Padre 2"}
    )
    assert renamed.status_code == 200
    assert renamed.json()["orden"] == 0
    assert renamed.json()["padre_id"] is None
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    root = detail["subdivisions"][0]
    assert root["nombre"] == "Padre 2"
    assert root["children"][0]["id"] == child["id"]
    assert root["children"][0]["padre_id"] == parent["id"]


def test_req_06_ac1_edit_subject_positive(client, register_student):
    _user(client, register_student, "req06a@example.com", "req06a")
    subject = _create_subject(client, "Editable")
    response = client.patch(
        f"{BASE}/subjects/{subject['id']}",
        json={"nombre": "Editada", "criterio_subdivision": "subtemas"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nombre"] == "Editada"
    assert data["criterio_subdivision"] == "subtemas"
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    assert detail["nombre"] == "Editada"
    assert detail["criterio_subdivision"] == "subtemas"
    cleared = client.patch(
        f"{BASE}/subjects/{subject['id']}", json={"criterio_subdivision": None}
    )
    assert cleared.status_code == 200
    assert cleared.json()["criterio_subdivision"] is None


def test_req_06_ac3_foreign_owner_forbidden(client, register_student):
    _user(client, register_student, "req06b@example.com", "req06b")
    subject = _create_subject(client, "Privada")
    _user(client, register_student, "req06c@example.com", "req06c")
    response = client.patch(
        f"{BASE}/subjects/{subject['id']}",
        json={"nombre": "No permitido", "criterio_subdivision": "meses"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_06_ac4_not_found_negative(client, register_student):
    _user(client, register_student, "req06d@example.com", "req06d")
    subject = client.patch(
        f"{BASE}/subjects/{uuid.uuid4()}", json={"nombre": "Fantasma"}
    )
    assert subject.status_code == 404
    assert subject.json()["detail"] == "El elemento no existe"
    subdivision = client.patch(
        f"{BASE}/subdivisions/{uuid.uuid4()}", json={"nombre": "Fantasma"}
    )
    assert subdivision.status_code == 404
    assert subdivision.json()["detail"] == "El elemento no existe"


def test_req_06_ac5_unauthenticated_unauthorized(client):
    response = client.patch(
        f"{BASE}/subjects/{uuid.uuid4()}", json={"nombre": "Sin sesión"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes iniciar sesión"


def test_req_09_ac1_delete_own_subject_removes_from_queries(client, register_student):
    _user(client, register_student, "req09a@example.com", "req09a")
    subject = _create_subject(client, "Eliminar")
    response = client.delete(f"{BASE}/subjects/{subject['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"{BASE}/materias").json() == []
    assert client.get(f"{BASE}/subjects/{subject['id']}").status_code == 404


def test_req_09_ac2_delete_subject_cascades_subdivisions(client, register_student):
    _user(client, register_student, "req09b@example.com", "req09b")
    subject = _create_subject(client, "Cascada")
    parent = _create_subdivision(client, subject["id"], "Padre")
    child = _create_subdivision(client, subject["id"], "Hija", parent["id"])
    grandchild = _create_subdivision(client, subject["id"], "Nieta", child["id"])
    response = client.delete(f"{BASE}/subjects/{subject['id']}")
    assert response.status_code == 204
    from backend.database import SessionLocal
    from backend.estructura_acad_mica_materias_y_subdivisiones.models import Subdivision

    db = SessionLocal()
    try:
        assert db.get(Subdivision, uuid.UUID(parent["id"])) is None
        assert db.get(Subdivision, uuid.UUID(child["id"])) is None
        assert db.get(Subdivision, uuid.UUID(grandchild["id"])) is None
    finally:
        db.close()


def test_req_09_ac3_delete_foreign_subject_returns_403_no_mutation(client, register_student):
    _user(client, register_student, "req09c@example.com", "req09c")
    subject = _create_subject(client, "Ajena")
    _user(client, register_student, "req09d@example.com", "req09d")
    response = client.delete(f"{BASE}/subjects/{subject['id']}")
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"
    login_client(client, "req09c")
    assert len(client.get(f"{BASE}/materias").json()) == 1


def test_req_09_ac4_delete_missing_subject_returns_404(client, register_student):
    _user(client, register_student, "req09e@example.com", "req09e")
    response = client.delete(f"{BASE}/subjects/{uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "La materia no existe"


def test_req_09_ac5_delete_without_session_returns_401(client):
    response = client.delete(f"{BASE}/subjects/{uuid.uuid4()}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes autenticarte para realizar esta operación"


def test_req_09_ac6_delete_preserves_other_subjects(client, register_student):
    _user(client, register_student, "req09f@example.com", "req09f")
    first = _create_subject(client, "Primera")
    second = _create_subject(client, "Segunda")
    response = client.delete(f"{BASE}/subjects/{first['id']}")
    assert response.status_code == 204
    listing = client.get(f"{BASE}/materias").json()
    assert [item["id"] for item in listing] == [second["id"]]


def test_req_10_ac1_get_structure_returns_subjects_with_hierarchy(client, register_student):
    _user(client, register_student, "req10a@example.com", "req10a")
    subject = _create_subject(client, "Estructura")
    client.patch(
        f"{BASE}/materias/{subject['id']}/criterio",
        json={"criterio_subdivision": "capitulos"},
    )
    parent = _create_subdivision(client, subject["id"], "Capítulo 1")
    _create_subdivision(client, subject["id"], "Sección 1.1", parent["id"])
    response = client.get(f"{BASE}/structure")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["nombre"] == "Estructura"
    assert data[0]["criterio_subdivision"] == "capitulos"
    assert data[0]["subdivisions"][0]["nombre"] == "Capítulo 1"
    assert data[0]["subdivisions"][0]["children"][0]["nombre"] == "Sección 1.1"


def test_req_10_ac2_get_own_subject_returns_full_subdivisions(client, register_student):
    _user(client, register_student, "req10b@example.com", "req10b")
    subject = _create_subject(client, "Detalle")
    root = _create_subdivision(client, subject["id"], "Raíz")
    child = _create_subdivision(client, subject["id"], "Hija", root["id"])
    response = client.get(f"{BASE}/subjects/{subject['id']}")
    assert response.status_code == 200
    data = response.json()
    assert data["nombre"] == "Detalle"
    assert data["subdivisions"][0]["id"] == root["id"]
    assert data["subdivisions"][0]["children"][0]["id"] == child["id"]
    tree = client.get(f"{BASE}/materias/{subject['id']}/subdivisiones")
    assert tree.status_code == 200
    assert tree.json()[0]["children"][0]["id"] == child["id"]


def test_req_10_ac3_get_foreign_subject_returns_403(client, register_student):
    _user(client, register_student, "req10c@example.com", "req10c")
    subject = _create_subject(client, "Privada 2")
    _user(client, register_student, "req10d@example.com", "req10d")
    response = client.get(f"{BASE}/subjects/{subject['id']}")
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_10_ac4_get_missing_subject_returns_404(client, register_student):
    _user(client, register_student, "req10e@example.com", "req10e")
    response = client.get(f"{BASE}/subjects/{uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "La materia no existe"


def test_req_10_ac5_get_structure_without_session_returns_401(client):
    response = client.get(f"{BASE}/structure")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes autenticarte para realizar esta operación"


def test_req_10_ac6_structure_respects_student_defined_order(client, register_student):
    _user(client, register_student, "req10f@example.com", "req10f")
    first = _create_subject(client, "Primera")
    second = _create_subject(client, "Segunda")
    response = client.put(
        f"{BASE}/subjects/reorder", json={"ids": [second["id"], first["id"]]}
    )
    assert response.status_code == 200
    data = client.get(f"{BASE}/structure").json()
    assert [item["nombre"] for item in data] == ["Segunda", "Primera"]


def test_req_12_ac1_create_subject_assigns_session_student_id(client, register_student):
    student = _user(client, register_student, "req12a@example.com", "req12a")
    response = client.post(
        f"{BASE}/subjects",
        json={"nombre": "Sesión", "student_id": str(uuid.uuid4())},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["student_id"] == student["id"]
    detail = client.get(f"{BASE}/subjects/{data['id']}").json()
    assert detail["student_id"] == student["id"]


def test_req_12_ac2_create_with_invalid_session_returns_401(client):
    response = client.post(f"{BASE}/subjects", json={"nombre": "Sin sesión"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes autenticarte para realizar esta operación"


def test_req_12_ac3_multiple_operations_keep_same_student_identity(client, register_student):
    student = _user(client, register_student, "req12b@example.com", "req12b")
    subject = client.post(f"{BASE}/subjects", json={"nombre": "Uno"}).json()
    subdivision = client.post(
        f"{BASE}/subjects/{subject['id']}/subdivisions",
        json={"nombre": "Sub"},
    )
    assert subdivision.status_code == 201
    data = subdivision.json()
    assert client.get(f"{BASE}/subjects/{subject['id']}").json()["student_id"] == student["id"]
    from backend.database import SessionLocal
    from backend.estructura_acad_mica_materias_y_subdivisiones.models import Subdivision

    db = SessionLocal()
    try:
        row = db.get(Subdivision, uuid.UUID(data["id"]))
        assert str(row.student_id) == student["id"]
    finally:
        db.close()


def test_req_12_ac4_identity_consumed_from_local_auth_endpoints(client, register_student):
    student = _user(client, register_student, "req12c@example.com", "req12c")
    me = client.get("/api/acceso_y_espacio_personal_del_estudiante/auth/me")
    assert me.status_code == 200
    subject = client.post(f"{BASE}/subjects", json={"nombre": "Local"}).json()
    created = client.get(f"{BASE}/subjects/{subject['id']}").json()
    assert created["student_id"] == me.json()["student_id"] == student["id"]
    fake = client.post(
        f"{BASE}/subjects",
        json={"nombre": "Suplantada", "student_id": str(uuid.uuid4())},
        headers={"X-Actor-Id": str(uuid.uuid4())},
    )
    assert fake.status_code == 201
    assert fake.json()["student_id"] == student["id"]
