import uuid

from conftest import login_client

BASE = "/api/estructura_acad_mica_materias_y_subdivisiones"


def _user(client, register_student, email: str, username: str):
    student = register_student(email, username=username)
    login_client(client, username)
    return student


def _subject(client, name: str):
    response = client.post(f"{BASE}/materias", json={"nombre": name})
    assert response.status_code == 201, response.text
    return response.json()


def _subdivision(client, subject_id: str, name: str, parent_id: str | None = None):
    body = {"nombre": name}
    if parent_id is not None:
        body["padre_id"] = parent_id
    response = client.post(f"{BASE}/materias/{subject_id}/subdivisiones", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def test_req_03_ac1_create_subdivision_positive(client, register_student):
    _user(client, register_student, "req03a@example.com", "req03a")
    subject = _subject(client, "Álgebra")
    response = client.post(
        f"{BASE}/materias/{subject['id']}/subdivisiones",
        json={"nombre": "  Capítulo 1  "},
    )
    assert response.status_code == 201
    data = response.json()
    uuid.UUID(data["id"])
    assert data["nombre"] == "Capítulo 1"
    assert data["materia_id"] == subject["id"]
    assert data["padre_id"] is None
    assert data["orden"] == 0


def test_req_03_ac2_nombre_vacio_negative(client, register_student):
    _user(client, register_student, "req03b@example.com", "req03b")
    subject = _subject(client, "Álgebra 2")
    for payload in ({"nombre": ""}, {"nombre": "   "}):
        response = client.post(
            f"{BASE}/materias/{subject['id']}/subdivisiones", json=payload
        )
        assert response.status_code == 422
        assert response.json()["detail"] == "El nombre de la subdivisión es obligatorio"
    assert client.get(f"{BASE}/materias/{subject['id']}/subdivisiones").json() == []


def test_req_03_ac3_materia_ajena_negative(client, register_student):
    _user(client, register_student, "req03c@example.com", "req03c")
    subject = _subject(client, "Ajena 3")
    _user(client, register_student, "req03d@example.com", "req03d")
    response = client.post(
        f"{BASE}/materias/{subject['id']}/subdivisiones",
        json={"nombre": "Intrusa"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"
    missing = client.post(
        f"{BASE}/materias/{uuid.uuid4()}/subdivisiones",
        json={"nombre": "Fantasma"},
    )
    assert missing.status_code == 404
    assert missing.json()["detail"] == "La materia no existe"


def test_req_03_ac4_sin_sesion_negative(client):
    response = client.post(
        f"{BASE}/materias/{uuid.uuid4()}/subdivisiones",
        json={"nombre": "Sin sesión"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse para continuar"


def test_req_03_ac5_subdivision_aparece_en_estructura(client, register_student):
    _user(client, register_student, "req03e@example.com", "req03e")
    subject = _subject(client, "Estructura 3")
    created = _subdivision(client, subject["id"], "Unidad 1")
    structure = client.get(f"{BASE}/structure").json()
    assert structure[0]["subdivisions"][0]["id"] == created["id"]
    tree = client.get(f"{BASE}/materias/{subject['id']}/subdivisiones").json()
    assert tree[0]["nombre"] == "Unidad 1"


def test_req_03_ac6_multiples_subdivisiones_una_materia(client, register_student):
    _user(client, register_student, "req03f@example.com", "req03f")
    subject = _subject(client, "Múltiples")
    first = _subdivision(client, subject["id"], "Uno")
    second = _subdivision(client, subject["id"], "Dos")
    tree = client.get(f"{BASE}/materias/{subject['id']}/subdivisiones").json()
    assert [item["id"] for item in tree] == [first["id"], second["id"]]
    assert all(item["materia_id"] == subject["id"] for item in tree)


def test_req_04_ac1_create_hija_positive(client, register_student):
    _user(client, register_student, "req04a@example.com", "req04a")
    subject = _subject(client, "Cálculo")
    parent = _subdivision(client, subject["id"], "Capítulo")
    child = _subdivision(client, subject["id"], "Unidad", parent["id"])
    assert child["padre_id"] == parent["id"]
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    assert detail["subdivisions"][0]["children"][0]["id"] == child["id"]


def test_req_04_ac2_padre_otra_materia_negative(client, register_student):
    _user(client, register_student, "req04b@example.com", "req04b")
    first = _subject(client, "Materia Uno")
    second = _subject(client, "Materia Dos")
    parent = _subdivision(client, first["id"], "Padre de Uno")
    response = client.post(
        f"{BASE}/materias/{second['id']}/subdivisiones",
        json={"nombre": "Hija incorrecta", "padre_id": parent["id"]},
    )
    assert response.status_code == 422
    assert (
        response.json()["detail"]
        == "La subdivisión padre no pertenece a la materia indicada"
    )


def test_req_04_ac3_padre_inexistente_negative(client, register_student):
    _user(client, register_student, "req04c@example.com", "req04c")
    subject = _subject(client, "Huérfana")
    response = client.post(
        f"{BASE}/materias/{subject['id']}/subdivisiones",
        json={"nombre": "Hija", "padre_id": str(uuid.uuid4())},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La subdivisión padre no existe"


def test_req_04_ac4_padre_otro_estudiante_negative(client, register_student):
    _user(client, register_student, "req04d@example.com", "req04d")
    foreign_subject = _subject(client, "Ajena 4")
    foreign_parent = _subdivision(client, foreign_subject["id"], "Padre ajeno")
    _user(client, register_student, "req04e@example.com", "req04e")
    own_subject = _subject(client, "Propia 4")
    response = client.post(
        f"{BASE}/materias/{own_subject['id']}/subdivisiones",
        json={"nombre": "Hija intrusa", "padre_id": foreign_parent["id"]},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_04_ac5_multinivel_sin_limite(client, register_student):
    _user(client, register_student, "req04f@example.com", "req04f")
    subject = _subject(client, "Profundidad")
    parent_id = None
    names = []
    for level in range(6):
        name = f"Nivel {level}"
        node = _subdivision(client, subject["id"], name, parent_id)
        parent_id = node["id"]
        names.append(name)
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    node = detail["subdivisions"][0]
    traversal = []
    while node is not None:
        traversal.append(node["nombre"])
        node = node["children"][0] if node["children"] else None
    assert traversal == names


def test_req_05_ac2_rename_subdivision_positive(client, register_student):
    _user(client, register_student, "req05f@example.com", "req05f")
    subject = _subject(client, "Renombrar")
    subdivision = _subdivision(client, subject["id"], "Vieja")
    response = client.patch(
        f"{BASE}/subdivisions/{subdivision['id']}",
        json={"nombre": "  Nueva  "},
    )
    assert response.status_code == 200
    assert response.json()["nombre"] == "Nueva"
    assert response.json()["materia_id"] == subject["id"]


def test_req_06_ac2_edit_subdivision_positive(client, register_student):
    _user(client, register_student, "req06e@example.com", "req06e")
    subject = _subject(client, "Editar Sub")
    subdivision = _subdivision(client, subject["id"], "Original")
    response = client.patch(
        f"{BASE}/subdivisions/{subdivision['id']}",
        json={"nombre": "Actualizada"},
    )
    assert response.status_code == 200
    assert response.json()["nombre"] == "Actualizada"
    tree = client.get(f"{BASE}/materias/{subject['id']}/subdivisiones").json()
    assert tree[0]["nombre"] == "Actualizada"


def test_req_06_ac6_hierarchy_preserved(client, register_student):
    _user(client, register_student, "req06f@example.com", "req06f")
    subject = _subject(client, "Jerarquía 6")
    parent = _subdivision(client, subject["id"], "Padre")
    child = _subdivision(client, subject["id"], "Hija", parent["id"])
    response = client.patch(
        f"{BASE}/subdivisions/{parent['id']}", json={"nombre": "Padre Editado"}
    )
    assert response.status_code == 200
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    root = detail["subdivisions"][0]
    assert root["nombre"] == "Padre Editado"
    assert root["children"][0]["id"] == child["id"]
    assert root["children"][0]["padre_id"] == parent["id"]


def test_req_07_ac1_reorder_subjects_positive(client, register_student):
    _user(client, register_student, "req07a@example.com", "req07a")
    first = _subject(client, "A")
    second = _subject(client, "B")
    third = _subject(client, "C")
    ids = [third["id"], first["id"], second["id"]]
    response = client.put(f"{BASE}/subjects/reorder", json={"ids": ids})
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == ids
    structure = client.get(f"{BASE}/structure").json()
    assert [item["id"] for item in structure] == ids
    assert [item["orden"] for item in structure] == [0, 1, 2]


def test_req_07_ac2_reorder_subdivisions_positive(client, register_student):
    _user(client, register_student, "req07b@example.com", "req07b")
    subject = _subject(client, "Orden Sub")
    first = _subdivision(client, subject["id"], "Uno")
    second = _subdivision(client, subject["id"], "Dos")
    ids = [second["id"], first["id"]]
    response = client.put(f"{BASE}/subdivisions/reorder", json={"ids": ids})
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == ids
    tree = client.get(f"{BASE}/materias/{subject['id']}/subdivisiones").json()
    assert [item["id"] for item in tree] == ids
    assert [item["orden"] for item in tree] == [0, 1]


def test_req_07_ac3_foreign_owner_forbidden(client, register_student):
    _user(client, register_student, "req07c@example.com", "req07c")
    subject = _subject(client, "Ajena 7")
    subdivision = _subdivision(client, subject["id"], "Sub ajena")
    _user(client, register_student, "req07d@example.com", "req07d")
    own = _subject(client, "Propia 7")
    response = client.put(
        f"{BASE}/subjects/reorder", json={"ids": [str(uuid.uuid4()), subject["id"]]}
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"
    sub_response = client.put(
        f"{BASE}/subdivisions/reorder", json={"ids": [subdivision["id"]]}
    )
    assert sub_response.status_code == 403
    own_structure = client.get(f"{BASE}/structure").json()
    assert [item["id"] for item in own_structure] == [own["id"]]


def test_req_07_ac4_unauthenticated_unauthorized(client):
    response = client.put(
        f"{BASE}/subjects/reorder", json={"ids": [str(uuid.uuid4())]}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes iniciar sesión"
    sub_response = client.put(
        f"{BASE}/subdivisions/reorder", json={"ids": [str(uuid.uuid4())]}
    )
    assert sub_response.status_code == 401
    assert sub_response.json()["detail"] == "Debes iniciar sesión"


def test_req_07_ac5_parent_isolation_preserved(client, register_student):
    _user(client, register_student, "req07e@example.com", "req07e")
    subject = _subject(client, "Padres")
    root_a = _subdivision(client, subject["id"], "Raíz A")
    root_b = _subdivision(client, subject["id"], "Raíz B")
    a1 = _subdivision(client, subject["id"], "A1", root_a["id"])
    a2 = _subdivision(client, subject["id"], "A2", root_a["id"])
    b1 = _subdivision(client, subject["id"], "B1", root_b["id"])
    mixed = client.put(
        f"{BASE}/subdivisions/reorder", json={"ids": [a1["id"], b1["id"]]}
    )
    assert mixed.status_code == 422
    assert mixed.json()["detail"] == "El orden proporcionado no es válido"
    response = client.put(
        f"{BASE}/subdivisions/reorder", json={"ids": [a2["id"], a1["id"]]}
    )
    assert response.status_code == 200
    detail = client.get(f"{BASE}/subjects/{subject['id']}").json()
    roots = {item["nombre"]: item for item in detail["subdivisions"]}
    assert [child["id"] for child in roots["Raíz A"]["children"]] == [a2["id"], a1["id"]]
    assert [child["id"] for child in roots["Raíz B"]["children"]] == [b1["id"]]
    assert all(child["padre_id"] == root_a["id"] for child in roots["Raíz A"]["children"])


def test_req_07_subject_invalid_list_negative(client, register_student):
    _user(client, register_student, "req07f@example.com", "req07f")
    subject = _subject(client, "Incompleta")
    response = client.put(f"{BASE}/subjects/reorder", json={"ids": []})
    assert response.status_code == 422
    assert response.json()["detail"] == "El orden proporcionado no es válido"
    missing = client.put(
        f"{BASE}/subjects/reorder", json={"ids": [subject["id"], str(uuid.uuid4())]}
    )
    assert missing.status_code == 422


def test_req_08_ac1_delete_subdivision_positive(client, register_student):
    _user(client, register_student, "req08a@example.com", "req08a")
    subject = _subject(client, "Borrar Sub")
    subdivision = _subdivision(client, subject["id"], "Temporal")
    response = client.delete(f"{BASE}/subdivisions/{subdivision['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"{BASE}/materias/{subject['id']}/subdivisiones").json() == []


def test_req_08_ac2_cascade_delete_children(client, register_student):
    _user(client, register_student, "req08b@example.com", "req08b")
    subject = _subject(client, "Cascada Sub")
    parent = _subdivision(client, subject["id"], "Padre")
    child = _subdivision(client, subject["id"], "Hija", parent["id"])
    grandchild = _subdivision(client, subject["id"], "Nieta", child["id"])
    response = client.delete(f"{BASE}/subdivisions/{parent['id']}")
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


def test_req_08_ac3_foreign_owner_forbidden(client, register_student):
    _user(client, register_student, "req08c@example.com", "req08c")
    subject = _subject(client, "Ajena 8")
    subdivision = _subdivision(client, subject["id"], "Sub ajena")
    _user(client, register_student, "req08d@example.com", "req08d")
    response = client.delete(f"{BASE}/subdivisions/{subdivision['id']}")
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_08_ac4_not_found_negative(client, register_student):
    _user(client, register_student, "req08e@example.com", "req08e")
    response = client.delete(f"{BASE}/subdivisions/{uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "La subdivisión no existe"


def test_req_08_ac5_unauthenticated_unauthorized(client):
    response = client.delete(f"{BASE}/subdivisions/{uuid.uuid4()}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes iniciar sesión"


def test_req_08_ac6_siblings_preserved(client, register_student):
    _user(client, register_student, "req08f@example.com", "req08f")
    subject = _subject(client, "Hermanas")
    first = _subdivision(client, subject["id"], "Uno")
    second = _subdivision(client, subject["id"], "Dos")
    response = client.delete(f"{BASE}/subdivisions/{first['id']}")
    assert response.status_code == 204
    tree = client.get(f"{BASE}/materias/{subject['id']}/subdivisiones").json()
    assert [item["id"] for item in tree] == [second["id"]]


def test_req_11_ac1_structure_only_returns_own_resources(client, register_student):
    _user(client, register_student, "req11a@example.com", "req11a")
    own_subject = _subject(client, "Propia 11")
    own_sub = _subdivision(client, own_subject["id"], "Sub propia")
    _user(client, register_student, "req11b@example.com", "req11b")
    other_subject = _subject(client, "Ajena 11")
    _subdivision(client, other_subject["id"], "Sub ajena")
    structure = client.get(f"{BASE}/structure").json()
    assert [item["id"] for item in structure] == [other_subject["id"]]
    assert structure[0]["subdivisions"][0]["nombre"] == "Sub ajena"
    ids = {item["id"] for item in structure}
    assert own_subject["id"] not in ids
    assert own_sub["id"] not in ids


def test_req_11_ac2_get_foreign_subject_or_subdivision_returns_403(client, register_student):
    _user(client, register_student, "req11c@example.com", "req11c")
    foreign_subject = _subject(client, "Secreta")
    foreign_sub = _subdivision(client, foreign_subject["id"], "Secreta sub")
    _user(client, register_student, "req11d@example.com", "req11d")
    response = client.get(f"{BASE}/subjects/{foreign_subject['id']}")
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"
    tree = client.get(f"{BASE}/materias/{foreign_subject['id']}/subdivisiones")
    assert tree.status_code == 403
    patch = client.patch(
        f"{BASE}/subdivisions/{foreign_sub['id']}", json={"nombre": "Hack"}
    )
    assert patch.status_code == 403


def test_req_11_ac3_create_on_foreign_subject_returns_403(client, register_student):
    _user(client, register_student, "req11e@example.com", "req11e")
    foreign_subject = _subject(client, "Destino ajeno")
    foreign_sub = _subdivision(client, foreign_subject["id"], "Padre ajeno")
    _user(client, register_student, "req11f@example.com", "req11f")
    own_subject = _subject(client, "Propia destino")
    response = client.post(
        f"{BASE}/materias/{foreign_subject['id']}/subdivisiones",
        json={"nombre": "Nueva"},
    )
    assert response.status_code == 403
    child = client.post(
        f"{BASE}/materias/{own_subject['id']}/subdivisiones",
        json={"nombre": "Nueva hija", "padre_id": foreign_sub["id"]},
    )
    assert child.status_code == 403


def test_req_11_ac4_edit_foreign_subject_or_subdivision_returns_403(client, register_student):
    _user(client, register_student, "req11g@example.com", "req11g")
    foreign_subject = _subject(client, "Edición ajena")
    foreign_sub = _subdivision(client, foreign_subject["id"], "Sub edición ajena")
    _user(client, register_student, "req11h@example.com", "req11h")
    subject_resp = client.patch(
        f"{BASE}/subjects/{foreign_subject['id']}", json={"nombre": "Hack"}
    )
    subdivision_resp = client.patch(
        f"{BASE}/subdivisions/{foreign_sub['id']}", json={"nombre": "Hack"}
    )
    criterion_resp = client.patch(
        f"{BASE}/materias/{foreign_subject['id']}/criterio",
        json={"criterio_subdivision": "meses"},
    )
    for response in (subject_resp, subdivision_resp, criterion_resp):
        assert response.status_code == 403
        assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_11_ac5_reorder_foreign_resources_returns_403(client, register_student):
    _user(client, register_student, "req11i@example.com", "req11i")
    foreign_subject = _subject(client, "Reorden ajena")
    foreign_sub = _subdivision(client, foreign_subject["id"], "Sub reorden ajena")
    _user(client, register_student, "req11j@example.com", "req11j")
    subject_resp = client.put(
        f"{BASE}/subjects/reorder", json={"ids": [foreign_subject["id"]]}
    )
    subdivision_resp = client.put(
        f"{BASE}/subdivisions/reorder", json={"ids": [foreign_sub["id"]]}
    )
    for response in (subject_resp, subdivision_resp):
        assert response.status_code == 403
        assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_11_ac6_delete_foreign_resources_returns_403(client, register_student):
    _user(client, register_student, "req11k@example.com", "req11k")
    foreign_subject = _subject(client, "Borrado ajeno")
    foreign_sub = _subdivision(client, foreign_subject["id"], "Sub borrado ajeno")
    _user(client, register_student, "req11l@example.com", "req11l")
    subject_resp = client.delete(f"{BASE}/subjects/{foreign_subject['id']}")
    subdivision_resp = client.delete(f"{BASE}/subdivisions/{foreign_sub['id']}")
    for response in (subject_resp, subdivision_resp):
        assert response.status_code == 403
        assert response.json()["detail"] == "No tienes permiso para acceder a esos datos"


def test_req_11_ac7_request_without_session_returns_401(client):
    checks = [
        client.get(f"{BASE}/structure"),
        client.get(f"{BASE}/materias"),
        client.post(f"{BASE}/materias", json={"nombre": "X"}),
        client.post(f"{BASE}/subjects", json={"nombre": "X"}),
        client.patch(f"{BASE}/subjects/{uuid.uuid4()}", json={"nombre": "X"}),
        client.patch(f"{BASE}/subdivisions/{uuid.uuid4()}", json={"nombre": "X"}),
        client.put(f"{BASE}/subjects/reorder", json={"ids": [str(uuid.uuid4())]}),
        client.put(f"{BASE}/subdivisions/reorder", json={"ids": [str(uuid.uuid4())]}),
        client.delete(f"{BASE}/subjects/{uuid.uuid4()}"),
        client.delete(f"{BASE}/subdivisions/{uuid.uuid4()}"),
    ]
    for response in checks:
        assert response.status_code == 401, response.text


def test_req_11_ac8_all_resources_bound_to_owner_student_id(client, register_student):
    student = _user(client, register_student, "req11m@example.com", "req11m")
    subject = _subject(client, "Propiedad")
    subdivision = _subdivision(client, subject["id"], "Propiedad sub")
    from backend.database import SessionLocal
    from backend.estructura_acad_mica_materias_y_subdivisiones.models import (
        Subdivision,
        Subject,
    )

    db = SessionLocal()
    try:
        subject_row = db.get(Subject, uuid.UUID(subject["id"]))
        subdivision_row = db.get(Subdivision, uuid.UUID(subdivision["id"]))
        assert str(subject_row.student_id) == student["id"]
        assert str(subdivision_row.student_id) == student["id"]
        assert str(subdivision_row.subject_id) == subject["id"]
    finally:
        db.close()
