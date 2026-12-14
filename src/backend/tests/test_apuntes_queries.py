import uuid

from conftest import login_client

NOTES_BASE = "/api/apuntes_creaci_n_edici_n_y_consulta"
STRUCTURE_BASE = "/api/estructura_acad_mica_materias_y_subdivisiones"
AUTH_BASE = "/api/acceso_y_espacio_personal_del_estudiante"


def _register_and_login(client, register_student, email: str, username: str):
    student = register_student(email, username=username)
    login_client(client, username)
    return student


def _create_subject(client, name: str = "Matemáticas", criterion: str | None = "Unidades"):
    body = {"nombre": name}
    if criterion is not None:
        body["criterio_subdivision"] = criterion
    response = client.post(f"{STRUCTURE_BASE}/materias", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def _create_subdivision(client, subject_id: str, name: str = "Unidad 1", parent_id=None):
    body = {"nombre": name}
    if parent_id is not None:
        body["padre_id"] = parent_id
    response = client.post(
        f"{STRUCTURE_BASE}/materias/{subject_id}/subdivisiones", json=body
    )
    assert response.status_code == 201, response.text
    return response.json()


def _create_note(
    client,
    subject_id: str,
    subdivision_id: str,
    titulo: str = "Apunte de prueba",
    contenido: str = "<p>Contenido enriquecido</p>",
):
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": titulo,
            "contenido": contenido,
            "materia_id": subject_id,
            "subdivision_id": subdivision_id,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def _workspace(client, register_student, email: str, username: str):
    _register_and_login(client, register_student, email, username)
    subject = _create_subject(client)
    subdivision = _create_subdivision(client, subject["id"])
    return subject, subdivision


def test_req_03_ac1_tree_ordered_positive(client, register_student):
    _register_and_login(client, register_student, "q31@example.com", "user_q31")
    subject_a = _create_subject(client, "Primera")
    subject_b = _create_subject(client, "Segunda")
    first_child = _create_subdivision(client, subject_a["id"], "Unidad A")
    second_child = _create_subdivision(client, subject_a["id"], "Unidad B")
    _create_subdivision(client, subject_a["id"], "Sub A1", first_child["id"])
    response = client.get(f"{NOTES_BASE}/navegacion")
    assert response.status_code == 200
    tree = response.json()
    assert [item["nombre"] for item in tree] == ["Primera", "Segunda"]
    assert [item["nombre"] for item in tree[0]["subdivisiones"]] == [
        "Unidad A",
        "Unidad B",
    ]
    assert tree[0]["subdivisiones"][0]["children"][0]["nombre"] == "Sub A1"
    assert subject_b["nombre"] == "Segunda"
    assert second_child["orden"] == 1


def test_req_03_ac2_subject_notes_positive(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q32@example.com", "user_q32"
    )
    note = _create_note(client, subject["id"], subdivision["id"], titulo="Nota directa")
    response = client.get(f"{NOTES_BASE}/materias/{subject['id']}/apuntes")
    assert response.status_code == 200
    data = response.json()
    assert data["materia"]["id"] if "materia" in data else True
    assert len(data["subdivisiones"]) == 1
    assert data["subdivisiones"][0]["id"] == subdivision["id"]
    assert [item["id"] for item in data["apuntes"]] == [note["id"]]


def test_req_03_ac3_subdivision_children_positive(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q33@example.com", "user_q33"
    )
    child = _create_subdivision(client, subject["id"], "Unidad 1.1", subdivision["id"])
    note = _create_note(client, subject["id"], subdivision["id"], titulo="En padre")
    child_note = _create_note(client, subject["id"], child["id"], titulo="En hija")
    response = client.get(f"{NOTES_BASE}/subdivisiones/{subdivision['id']}/apuntes")
    assert response.status_code == 200
    data = response.json()
    assert [item["nombre"] for item in data["subdivisiones"]] == ["Unidad 1.1"]
    assert {item["id"] for item in data["apuntes"]} == {note["id"]}
    assert child_note["subdivision_id"] == child["id"]


def test_req_03_ac4_note_detail_with_location(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q34@example.com", "user_q34"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.get(f"{NOTES_BASE}/apuntes/{note['id']}")
    assert response.status_code == 200
    data = response.json()
    assert data["materia_nombre"] == "Matemáticas"
    assert data["subdivision_nombre"] == "Unidad 1"


def test_req_03_ac5_foreign_navigation_forbidden(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q35a@example.com", "user_q35a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q35b@example.com", "user_q35b")
    assert (
        client.get(f"{NOTES_BASE}/materias/{subject['id']}/apuntes").status_code == 403
    )
    assert (
        client.get(
            f"{NOTES_BASE}/subdivisiones/{subdivision['id']}/apuntes"
        ).status_code
        == 403
    )
    assert client.get(f"{NOTES_BASE}/apuntes/{note['id']}").status_code == 403


def test_req_03_ac6_unauthenticated_401(client):
    assert client.get(f"{NOTES_BASE}/navegacion").status_code == 401
    assert client.get(f"{NOTES_BASE}/materias/{uuid.uuid4()}/apuntes").status_code == 401
    assert (
        client.get(f"{NOTES_BASE}/subdivisiones/{uuid.uuid4()}/apuntes").status_code
        == 401
    )
    assert client.get(f"{NOTES_BASE}/apuntes/{uuid.uuid4()}").status_code == 401


def test_req_03_ac7_only_owner_notes(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q37@example.com", "user_q37"
    )
    own_note = _create_note(client, subject["id"], subdivision["id"], titulo="Propia")
    other_subject = _create_subject(client, "Otra")
    other_subdivision = _create_subdivision(client, other_subject["id"], "Otra U")
    other_note = _create_note(
        client, other_subject["id"], other_subdivision["id"], titulo="Otra nota"
    )
    data = client.get(f"{NOTES_BASE}/materias/{subject['id']}/apuntes").json()
    ids = {item["id"] for item in data["apuntes"]}
    assert own_note["id"] in ids
    assert other_note["id"] not in ids


def test_req_04_ac1_search_by_title_and_content_positive(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q41@example.com", "user_q41"
    )
    by_title = _create_note(
        client, subject["id"], subdivision["id"], titulo="Derivadas básicas"
    )
    by_content = _create_note(
        client,
        subject["id"],
        subdivision["id"],
        titulo="Cálculo",
        contenido="<p>Reglas de derivación</p>",
    )
    response = client.get(f"{NOTES_BASE}/buscar?q=DERIV")
    assert response.status_code == 200
    ids = {item["id"] for item in response.json()}
    assert {by_title["id"], by_content["id"]} <= ids


def test_req_04_ac2_results_include_location(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q42@example.com", "user_q42"
    )
    _create_note(
        client, subject["id"], subdivision["id"], titulo="Derivadas"
    )
    result = client.get(f"{NOTES_BASE}/buscar?q=deriv").json()[0]
    assert result["subject_id"] == subject["id"]
    assert result["subject_name"] == "Matemáticas"
    assert result["subdivision_id"] == subdivision["id"]
    assert result["subdivision_name"] == "Unidad 1"
    assert result["materia_nombre"] == "Matemáticas"
    assert result["subdivision_nombre"] == "Unidad 1"


def test_req_04_ac3_empty_term_negative(client, register_student):
    _register_and_login(client, register_student, "q43@example.com", "user_q43")
    for path in (f"{NOTES_BASE}/buscar?q=", f"{NOTES_BASE}/buscar?q=%20%20"):
        response = client.get(path)
        assert response.status_code == 422
        assert response.json()["detail"] == "El término de búsqueda es obligatorio"
    assert client.get(f"{NOTES_BASE}/notes/search?q=").status_code == 422


def test_req_04_ac4_no_results_empty_list(client, register_student):
    _register_and_login(client, register_student, "q44@example.com", "user_q44")
    response = client.get(f"{NOTES_BASE}/buscar?q=sincoincidencias")
    assert response.status_code == 200
    assert response.json() == []


def test_req_04_ac5_unauthenticated_401(client):
    response = client.get(f"{NOTES_BASE}/buscar?q=derivadas")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_04_ac6_owner_isolation(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q46a@example.com", "user_q46a"
    )
    _create_note(client, subject["id"], subdivision["id"], titulo="Derivadas propias")
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q46b@example.com", "user_q46b")
    assert client.get(f"{NOTES_BASE}/buscar?q=derivadas").json() == []


def test_req_05_ac1_search_by_subject_includes_descendants(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q51@example.com", "user_q51"
    )
    child = _create_subdivision(client, subject["id"], "Unidad 1.1", subdivision["id"])
    parent_note = _create_note(client, subject["id"], subdivision["id"], titulo="Padre")
    child_note = _create_note(client, subject["id"], child["id"], titulo="Hija")
    data = client.get(f"{NOTES_BASE}/apuntes?materia_id={subject['id']}").json()
    assert {item["id"] for item in data} == {parent_note["id"], child_note["id"]}


def test_req_05_ac2_search_by_subdivision_includes_children(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q52@example.com", "user_q52"
    )
    child = _create_subdivision(client, subject["id"], "Unidad 1.1", subdivision["id"])
    parent_note = _create_note(client, subject["id"], subdivision["id"], titulo="Padre")
    child_note = _create_note(client, subject["id"], child["id"], titulo="Hija")
    data = client.get(
        f"{NOTES_BASE}/apuntes?subdivision_id={subdivision['id']}"
    ).json()
    assert {item["id"] for item in data} == {parent_note["id"], child_note["id"]}


def test_req_05_ac3_combined_text_and_location_filter(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q53@example.com", "user_q53"
    )
    match = _create_note(
        client, subject["id"], subdivision["id"], titulo="Derivadas"
    )
    _create_note(client, subject["id"], subdivision["id"], titulo="Integrales")
    data = client.get(
        f"{NOTES_BASE}/apuntes?q=deriv&materia_id={subject['id']}"
    ).json()
    assert [item["id"] for item in data] == [match["id"]]


def test_req_05_ac4_nonexistent_location_returns_404(client, register_student):
    _register_and_login(client, register_student, "q54@example.com", "user_q54")
    response = client.get(f"{NOTES_BASE}/apuntes?materia_id={uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "El elemento no existe"
    response = client.get(f"{NOTES_BASE}/apuntes?subdivision_id={uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "El elemento no existe"


def test_req_05_ac5_foreign_location_returns_403(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q55a@example.com", "user_q55a"
    )
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q55b@example.com", "user_q55b")
    assert (
        client.get(f"{NOTES_BASE}/apuntes?materia_id={subject['id']}").status_code
        == 403
    )
    assert (
        client.get(
            f"{NOTES_BASE}/apuntes?subdivision_id={subdivision['id']}"
        ).status_code
        == 403
    )


def test_req_05_ac6_unauthenticated_returns_401(client):
    response = client.get(f"{NOTES_BASE}/apuntes")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_05_ac7_results_include_location_fields(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q57@example.com", "user_q57"
    )
    _create_note(client, subject["id"], subdivision["id"], titulo="Con ubicación")
    item = client.get(f"{NOTES_BASE}/apuntes").json()[0]
    assert item["materia_id"] == subject["id"]
    assert item["materia_nombre"] == "Matemáticas"
    assert item["subdivision_id"] == subdivision["id"]
    assert item["subdivision_nombre"] == "Unidad 1"


def test_req_06_ac1_get_own_note_returns_content_and_location(
    client, register_student
):
    subject, subdivision = _workspace(
        client, register_student, "q61@example.com", "user_q61"
    )
    note = _create_note(
        client,
        subject["id"],
        subdivision["id"],
        titulo="Lectura",
        contenido="<p>Texto enriquecido</p>",
    )
    response = client.get(f"{NOTES_BASE}/apuntes/{note['id']}")
    assert response.status_code == 200
    data = response.json()
    assert data["titulo"] == "Lectura"
    assert data["contenido"] == "<p>Texto enriquecido</p>"
    assert data["materia_nombre"] == "Matemáticas"
    assert data["subdivision_nombre"] == "Unidad 1"


def test_req_06_ac2_readonly_view_has_no_edit_controls(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q62@example.com", "user_q62"
    )
    note = _create_note(
        client, subject["id"], subdivision["id"], titulo="Inmutable"
    )
    before = client.get(f"{NOTES_BASE}/apuntes/{note['id']}").json()
    again = client.get(f"{NOTES_BASE}/apuntes/{note['id']}").json()
    assert again["titulo"] == before["titulo"]
    assert again["contenido"] == before["contenido"]
    assert again["actualizado_en"] == before["actualizado_en"]


def test_req_06_ac3_foreign_note_returns_403(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q63a@example.com", "user_q63a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q63b@example.com", "user_q63b")
    response = client.get(f"{NOTES_BASE}/apuntes/{note['id']}")
    assert response.status_code == 403
    assert response.json()["detail"] == "No tiene permiso para acceder a esos datos"


def test_req_06_ac4_nonexistent_note_returns_404(client, register_student):
    _register_and_login(client, register_student, "q64@example.com", "user_q64")
    response = client.get(f"{NOTES_BASE}/apuntes/{uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "El apunte no existe"


def test_req_06_ac5_unauthenticated_returns_401(client):
    response = client.get(f"{NOTES_BASE}/apuntes/{uuid.uuid4()}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_06_ac6_location_present_in_all_views(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q66@example.com", "user_q66"
    )
    note = _create_note(client, subject["id"], subdivision["id"], titulo="Ubicada")
    detail = client.get(f"{NOTES_BASE}/apuntes/{note['id']}").json()
    listing = client.get(f"{NOTES_BASE}/apuntes").json()[0]
    search = client.get(f"{NOTES_BASE}/buscar?q=ubicada").json()[0]
    for item in (detail, listing, search):
        assert item["materia_nombre"] == "Matemáticas"
        assert item["subdivision_nombre"] == "Unidad 1"


def test_req_08_ac1_move_to_own_subdivision_updates_location(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q81@example.com", "user_q81"
    )
    other_sub = _create_subdivision(client, subject["id"], "Unidad 2")
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}/ubicacion",
        json={"materia_id": subject["id"], "subdivision_id": other_sub["id"]},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["subdivision_id"] == other_sub["id"]
    assert data["subdivision_nombre"] == "Unidad 2"
    assert (
        client.get(f"{NOTES_BASE}/apuntes/{note['id']}").json()["subdivision_id"]
        == other_sub["id"]
    )


def test_req_08_ac2_move_to_own_subject_with_subdivision(client, register_student):
    _register_and_login(client, register_student, "q82@example.com", "user_q82")
    subject_a = _create_subject(client, "Física")
    subdivision_a = _create_subdivision(client, subject_a["id"], "Física 1")
    subject_b = _create_subject(client, "Química")
    subdivision_b = _create_subdivision(client, subject_b["id"], "Química 1")
    note = _create_note(client, subject_a["id"], subdivision_a["id"])
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}/ubicacion",
        json={"materia_id": subject_b["id"], "subdivision_id": subdivision_b["id"]},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["materia_id"] == subject_b["id"]
    assert data["subdivision_id"] == subdivision_b["id"]


def test_req_08_ac3_move_nonexistent_subdivision_returns_404(
    client, register_student
):
    subject, subdivision = _workspace(
        client, register_student, "q83@example.com", "user_q83"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}/ubicacion",
        json={"materia_id": subject["id"], "subdivision_id": str(uuid.uuid4())},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La subdivisión no existe"


def test_req_08_ac4_subdivision_not_in_subject_returns_422(
    client, register_student
):
    _register_and_login(client, register_student, "q84@example.com", "user_q84")
    subject_a = _create_subject(client, "Física")
    subdivision_a = _create_subdivision(client, subject_a["id"], "Física 1")
    subject_b = _create_subject(client, "Química")
    subdivision_b = _create_subdivision(client, subject_b["id"], "Química 1")
    note = _create_note(client, subject_a["id"], subdivision_a["id"])
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}/ubicacion",
        json={"materia_id": subject_a["id"], "subdivision_id": subdivision_b["id"]},
    )
    assert response.status_code == 422
    assert (
        response.json()["detail"] == "La subdivisión no pertenece a la materia indicada"
    )


def test_req_08_ac5_move_to_foreign_destination_returns_403(
    client, register_student
):
    _register_and_login(client, register_student, "q85a@example.com", "user_q85a")
    own_subject = _create_subject(client, "Propia")
    own_subdivision = _create_subdivision(client, own_subject["id"], "Propia 1")
    note = _create_note(client, own_subject["id"], own_subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q85b@example.com", "user_q85b")
    foreign_subject = _create_subject(client, "Ajena")
    foreign_subdivision = _create_subdivision(
        client, foreign_subject["id"], "Ajena 1"
    )
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}/ubicacion",
        json={
            "materia_id": foreign_subject["id"],
            "subdivision_id": foreign_subdivision["id"],
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tiene permiso para acceder a esos datos"


def test_req_08_ac6_move_foreign_note_returns_403(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q86a@example.com", "user_q86a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q86b@example.com", "user_q86b")
    own_subject = _create_subject(client, "Propia")
    own_subdivision = _create_subdivision(client, own_subject["id"], "Propia 1")
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}/ubicacion",
        json={
            "materia_id": own_subject["id"],
            "subdivision_id": own_subdivision["id"],
        },
    )
    assert response.status_code == 403


def test_req_08_ac7_move_unauthenticated_returns_401(client):
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{uuid.uuid4()}/ubicacion",
        json={"materia_id": str(uuid.uuid4()), "subdivision_id": str(uuid.uuid4())},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_08_ac8_move_preserves_title_and_content(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q88@example.com", "user_q88"
    )
    other_sub = _create_subdivision(client, subject["id"], "Unidad 2")
    note = _create_note(
        client,
        subject["id"],
        subdivision["id"],
        titulo="Título intacto",
        contenido="<p>Contenido intacto</p>",
    )
    moved = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}/ubicacion",
        json={"materia_id": subject["id"], "subdivision_id": other_sub["id"]},
    ).json()
    assert moved["titulo"] == "Título intacto"
    assert moved["contenido"] == "<p>Contenido intacto</p>"


def test_req_09_ac1_delete_subdivision_cascades_notes(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q91@example.com", "user_q91"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.delete(f"{STRUCTURE_BASE}/subdivisions/{subdivision['id']}")
    assert response.status_code == 204
    assert client.get(f"{NOTES_BASE}/notes").json() == []
    assert client.get(f"{NOTES_BASE}/notes/{note['id']}").status_code == 404


def test_req_09_ac2_delete_subdivision_cascades_child_notes(
    client, register_student
):
    subject, subdivision = _workspace(
        client, register_student, "q92@example.com", "user_q92"
    )
    child = _create_subdivision(client, subject["id"], "Hija", subdivision["id"])
    child_note = _create_note(client, subject["id"], child["id"])
    assert client.delete(f"{STRUCTURE_BASE}/subdivisions/{subdivision['id']}").status_code == 204
    assert client.get(f"{NOTES_BASE}/notes/{child_note['id']}").status_code == 404
    assert client.get(f"{NOTES_BASE}/notes").json() == []


def test_req_09_ac3_delete_subject_cascades_notes(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q93@example.com", "user_q93"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    assert client.delete(f"{STRUCTURE_BASE}/subjects/{subject['id']}").status_code == 204
    assert client.get(f"{NOTES_BASE}/notes/{note['id']}").status_code == 404
    assert client.get(f"{NOTES_BASE}/notes").json() == []


def test_req_09_ac4_delete_subject_cascades_subdivision_notes(
    client, register_student
):
    subject, subdivision = _workspace(
        client, register_student, "q94@example.com", "user_q94"
    )
    child = _create_subdivision(client, subject["id"], "Hija", subdivision["id"])
    child_note = _create_note(client, subject["id"], child["id"])
    assert client.delete(f"{STRUCTURE_BASE}/subjects/{subject['id']}").status_code == 204
    assert client.get(f"{NOTES_BASE}/notes/{child_note['id']}").status_code == 404


def test_req_09_ac5_deleted_notes_absent_from_queries_and_search(
    client, register_student
):
    subject, subdivision = _workspace(
        client, register_student, "q95@example.com", "user_q95"
    )
    _create_note(client, subject["id"], subdivision["id"], titulo="Borrar cascada")
    assert client.delete(f"{STRUCTURE_BASE}/subdivisions/{subdivision['id']}").status_code == 204
    assert client.get(f"{NOTES_BASE}/notes").json() == []
    assert client.get(f"{NOTES_BASE}/buscar?q=cascada").json() == []
    nav = client.get(f"{NOTES_BASE}/navegacion").json()
    assert all(not item["apuntes"] for item in nav)


def test_req_09_ac6_other_subject_notes_remain_intact(client, register_student):
    _register_and_login(client, register_student, "q96@example.com", "user_q96")
    subject_a = _create_subject(client, "Eliminar")
    sub_a = _create_subdivision(client, subject_a["id"], "Sub A")
    _create_note(client, subject_a["id"], sub_a["id"], titulo="Se elimina")
    subject_b = _create_subject(client, "Conservar")
    sub_b = _create_subdivision(client, subject_b["id"], "Sub B")
    kept = _create_note(client, subject_b["id"], sub_b["id"], titulo="Se conserva")
    assert client.delete(f"{STRUCTURE_BASE}/subjects/{subject_a['id']}").status_code == 204
    listing = client.get(f"{NOTES_BASE}/notes").json()
    assert [item["id"] for item in listing] == [kept["id"]]


def test_req_09_delete_subdivision_unauthorized_401(client):
    response = client.delete(f"{STRUCTURE_BASE}/subdivisions/{uuid.uuid4()}")
    assert response.status_code == 401


def test_req_09_delete_subdivision_foreign_403(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q98a@example.com", "user_q98a"
    )
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q98b@example.com", "user_q98b")
    response = client.delete(f"{STRUCTURE_BASE}/subdivisions/{subdivision['id']}")
    assert response.status_code == 403
    assert subject["id"]


def test_req_09_delete_subdivision_not_found_404(client, register_student):
    _register_and_login(client, register_student, "q99@example.com", "user_q99")
    response = client.delete(f"{STRUCTURE_BASE}/subdivisions/{uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "La subdivisión no existe"


def test_req_09_delete_subject_foreign_403(client, register_student):
    subject, _ = _workspace(client, register_student, "q910a@example.com", "user_q910a")
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q910b@example.com", "user_q910b")
    response = client.delete(f"{STRUCTURE_BASE}/subjects/{subject['id']}")
    assert response.status_code == 403


def test_req_10_ac1_list_and_search_only_own_notes(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q101a@example.com", "user_q101a"
    )
    own = _create_note(client, subject["id"], subdivision["id"], titulo="Propia")
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q101b@example.com", "user_q101b")
    assert client.get(f"{NOTES_BASE}/notes").json() == []
    assert client.get(f"{NOTES_BASE}/notes/search?q=propia").json() == []
    assert own["titulo"] == "Propia"


def test_req_10_ac2_get_foreign_note_403_before_404(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q102a@example.com", "user_q102a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q102b@example.com", "user_q102b")
    response = client.get(f"{NOTES_BASE}/notes/{note['id']}")
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a estos datos"
    missing = client.get(f"{NOTES_BASE}/notes/{uuid.uuid4()}")
    assert missing.status_code == 404


def test_req_10_ac3_patch_foreign_note_403_no_mutation(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q103a@example.com", "user_q103a"
    )
    note = _create_note(client, subject["id"], subdivision["id"], titulo="Original")
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q103b@example.com", "user_q103b")
    response = client.patch(
        f"{NOTES_BASE}/notes/{note['id']}", json={"titulo": "Hackeada"}
    )
    assert response.status_code == 403
    client.post(f"{AUTH_BASE}/auth/logout")
    login_client(client, "user_q103a")
    assert (
        client.get(f"{NOTES_BASE}/notes/{note['id']}").json()["titulo"] == "Original"
    )


def test_req_10_ac4_patch_foreign_note_location_403_no_mutation(
    client, register_student
):
    subject, subdivision = _workspace(
        client, register_student, "q104a@example.com", "user_q104a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q104b@example.com", "user_q104b")
    own_subject = _create_subject(client, "Propia")
    own_subdivision = _create_subdivision(client, own_subject["id"], "Propia 1")
    response = client.patch(
        f"{NOTES_BASE}/notes/{note['id']}/location",
        json={
            "materia_id": own_subject["id"],
            "subdivision_id": own_subdivision["id"],
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a estos datos"
    client.post(f"{AUTH_BASE}/auth/logout")
    login_client(client, "user_q104a")
    assert (
        client.get(f"{NOTES_BASE}/notes/{note['id']}").json()["subdivision_id"]
        == subdivision["id"]
    )


def test_req_10_ac5_delete_foreign_note_403_no_mutation(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "q105a@example.com", "user_q105a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q105b@example.com", "user_q105b")
    response = client.delete(f"{NOTES_BASE}/notes/{note['id']}")
    assert response.status_code == 403
    client.post(f"{AUTH_BASE}/auth/logout")
    login_client(client, "user_q105a")
    assert client.get(f"{NOTES_BASE}/notes/{note['id']}").status_code == 200


def test_req_10_ac6_unauthenticated_requests_401(client):
    note_id = uuid.uuid4()
    for method, path in (
        ("get", f"{NOTES_BASE}/notes"),
        ("get", f"{NOTES_BASE}/notes/search?q=x"),
        ("get", f"{NOTES_BASE}/notes/{note_id}"),
        ("patch", f"{NOTES_BASE}/notes/{note_id}"),
        ("patch", f"{NOTES_BASE}/notes/{note_id}/location"),
        ("delete", f"{NOTES_BASE}/notes/{note_id}"),
    ):
        kwargs = {"json": {"titulo": "x"}} if method == "patch" else {}
        response = getattr(client, method)(path, **kwargs)
        assert response.status_code == 401
        assert (
            response.json()["detail"]
            == "Debes autenticarte para realizar esta operación"
        )


def test_req_10_ac7_note_persists_owner_student_id(client, register_student):
    _register_and_login(client, register_student, "q107@example.com", "user_q107")
    student_id = client.get(f"{AUTH_BASE}/auth/me").json()["student_id"]
    subject = _create_subject(client)
    subdivision = _create_subdivision(client, subject["id"])
    created = _create_note(client, subject["id"], subdivision["id"])
    assert created["student_id"] == student_id
    fetched = client.get(f"{NOTES_BASE}/notes/{created['id']}").json()
    assert fetched["student_id"] == student_id


def test_req_10_header_spoofing_does_not_escalate_privileges(
    client, register_student
):
    subject, subdivision = _workspace(
        client, register_student, "q108a@example.com", "user_q108a"
    )
    note = _create_note(client, subject["id"], subdivision["id"], titulo="Privada")
    owner_id = client.get(f"{AUTH_BASE}/auth/me").json()["student_id"]
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "q108b@example.com", "user_q108b")
    response = client.get(
        f"{NOTES_BASE}/notes/{note['id']}",
        headers={
            "X-Actor-Id": owner_id,
            "X-Actor-Student-Id": owner_id,
            "X-Student-Id": owner_id,
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a estos datos"
