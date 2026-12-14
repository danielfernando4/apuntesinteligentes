import uuid

from conftest import login_client

NOTES_BASE = "/api/apuntes_creaci_n_edici_n_y_consulta"
STRUCTURE_BASE = "/api/estructura_acad_mica_materias_y_subdivisiones"
AUTH_BASE = "/api/acceso_y_espacio_personal_del_estudiante"


def _register_and_login(client, register_student, email: str, username: str):
    student = register_student(email, username=username)
    login_client(client, username)
    return student


def _create_subject(client, name: str = "Matemáticas"):
    response = client.post(
        f"{STRUCTURE_BASE}/materias",
        json={"nombre": name, "criterio_subdivision": "Unidades"},
    )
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


def test_req_01_ac1_create_note_positive(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n1@example.com", "user_n1"
    )
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Derivadas",
            "contenido": "<p>Reglas de derivación</p>",
            "materia_id": subject["id"],
            "subdivision_id": subdivision["id"],
        },
    )
    assert response.status_code == 201, response.text
    data = response.json()
    uuid.UUID(data["id"])
    assert data["titulo"] == "Derivadas"
    assert data["contenido"] == "<p>Reglas de derivación</p>"
    assert data["materia_id"] == subject["id"]
    assert data["subdivision_id"] == subdivision["id"]
    assert data["creado_en"]


def test_req_01_ac2_empty_title_negative(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n2@example.com", "user_n2"
    )
    for titulo in ("", "   "):
        response = client.post(
            f"{NOTES_BASE}/apuntes",
            json={
                "titulo": titulo,
                "contenido": "Contenido",
                "materia_id": subject["id"],
                "subdivision_id": subdivision["id"],
            },
        )
        assert response.status_code == 422
        assert response.json()["detail"] == "El título del apunte es obligatorio"
    assert client.get(f"{NOTES_BASE}/apuntes").json() == []


def test_req_01_ac3_empty_content_negative(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n3@example.com", "user_n3"
    )
    for contenido in ("", "   "):
        response = client.post(
            f"{NOTES_BASE}/apuntes",
            json={
                "titulo": "Título",
                "contenido": contenido,
                "materia_id": subject["id"],
                "subdivision_id": subdivision["id"],
            },
        )
        assert response.status_code == 422
        assert response.json()["detail"] == "El contenido del apunte es obligatorio"
    assert client.get(f"{NOTES_BASE}/apuntes").json() == []


def test_req_01_ac4_missing_subject_negative(client, register_student):
    _register_and_login(client, register_student, "n4@example.com", "user_n4")
    subject = _create_subject(client)
    subdivision = _create_subdivision(client, subject["id"])
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Título",
            "contenido": "Contenido",
            "subdivision_id": subdivision["id"],
        },
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "La materia es obligatoria"


def test_req_01_ac5_missing_subdivision_negative(client, register_student):
    _register_and_login(client, register_student, "n5@example.com", "user_n5")
    subject = _create_subject(client)
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Título",
            "contenido": "Contenido",
            "materia_id": subject["id"],
        },
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "La subdivisión es obligatoria"


def test_req_01_ac6_foreign_subject_forbidden(client, register_student):
    _register_and_login(client, register_student, "n6a@example.com", "user_n6a")
    foreign_subject = _create_subject(client)
    foreign_subdivision = _create_subdivision(client, foreign_subject["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "n6b@example.com", "user_n6b")
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Título",
            "contenido": "Contenido",
            "materia_id": foreign_subject["id"],
            "subdivision_id": foreign_subdivision["id"],
        },
    )
    assert response.status_code == 403
    assert (
        response.json()["detail"] == "No tiene permiso para acceder a esos datos"
    )
    missing = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Título",
            "contenido": "Contenido",
            "materia_id": str(uuid.uuid4()),
            "subdivision_id": foreign_subdivision["id"],
        },
    )
    assert missing.status_code == 404
    assert missing.json()["detail"] == "La materia no existe"


def test_req_01_ac7_missing_subdivision_not_found(client, register_student):
    _register_and_login(client, register_student, "n7@example.com", "user_n7")
    subject = _create_subject(client)
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Título",
            "contenido": "Contenido",
            "materia_id": subject["id"],
            "subdivision_id": str(uuid.uuid4()),
        },
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La subdivisión no existe"


def test_req_01_ac8_subdivision_subject_mismatch(client, register_student):
    _register_and_login(client, register_student, "n8@example.com", "user_n8")
    subject_a = _create_subject(client, "Física")
    subject_b = _create_subject(client, "Química")
    subdivision_b = _create_subdivision(client, subject_b["id"])
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Título",
            "contenido": "Contenido",
            "materia_id": subject_a["id"],
            "subdivision_id": subdivision_b["id"],
        },
    )
    assert response.status_code == 422
    assert (
        response.json()["detail"] == "La subdivisión no pertenece a la materia indicada"
    )


def test_req_01_ac9_unauthenticated_401(client):
    response = client.post(
        f"{NOTES_BASE}/apuntes",
        json={
            "titulo": "Título",
            "contenido": "Contenido",
            "materia_id": str(uuid.uuid4()),
            "subdivision_id": str(uuid.uuid4()),
        },
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_01_ac10_rich_text_preserved(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n10@example.com", "user_n10"
    )
    rich = "<h2>Derivadas</h2><p><strong>Regla</strong> de la cadena</p>"
    note = _create_note(
        client, subject["id"], subdivision["id"], titulo="Álgebra", contenido=rich
    )
    detail = client.get(f"{NOTES_BASE}/apuntes/{note['id']}")
    assert detail.status_code == 200
    assert detail.json()["contenido"] == rich


def test_req_01_ac11_owner_isolation(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n11a@example.com", "user_n11a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    assert note["student_id"]
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "n11b@example.com", "user_n11b")
    assert client.get(f"{NOTES_BASE}/apuntes").json() == []
    detail = client.get(f"{NOTES_BASE}/apuntes/{note['id']}")
    assert detail.status_code == 403


def test_req_02_ac1_update_note_positive(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n21@example.com", "user_n21"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}",
        json={"titulo": "Título actualizado", "contenido": "<p>Nuevo</p>"},
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["titulo"] == "Título actualizado"
    assert data["contenido"] == "<p>Nuevo</p>"
    detail = client.get(f"{NOTES_BASE}/apuntes/{note['id']}").json()
    assert detail["titulo"] == "Título actualizado"


def test_req_02_ac2_empty_title_negative(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n22@example.com", "user_n22"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    for titulo in ("", "   "):
        response = client.patch(
            f"{NOTES_BASE}/apuntes/{note['id']}", json={"titulo": titulo}
        )
        assert response.status_code == 422
        assert response.json()["detail"] == "El título del apunte es obligatorio"
    assert (
        client.get(f"{NOTES_BASE}/apuntes/{note['id']}").json()["titulo"]
        == note["titulo"]
    )


def test_req_02_ac3_empty_content_negative(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n23@example.com", "user_n23"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    for contenido in ("", "   "):
        response = client.patch(
            f"{NOTES_BASE}/apuntes/{note['id']}", json={"contenido": contenido}
        )
        assert response.status_code == 422
        assert response.json()["detail"] == "El contenido del apunte es obligatorio"
    assert (
        client.get(f"{NOTES_BASE}/apuntes/{note['id']}").json()["contenido"]
        == note["contenido"]
    )


def test_req_02_ac4_foreign_note_forbidden(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n24a@example.com", "user_n24a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "n24b@example.com", "user_n24b")
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}", json={"titulo": "Ajeno"}
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tiene permiso para acceder a esos datos"


def test_req_02_ac5_missing_note_not_found(client, register_student):
    _register_and_login(client, register_student, "n25@example.com", "user_n25")
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{uuid.uuid4()}", json={"titulo": "Título"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "El apunte no existe"


def test_req_02_ac6_unauthenticated_401(client):
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{uuid.uuid4()}", json={"titulo": "Título"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_02_ac7_location_preserved(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n27@example.com", "user_n27"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.patch(
        f"{NOTES_BASE}/apuntes/{note['id']}",
        json={
            "titulo": "Otro título",
            "materia_id": str(uuid.uuid4()),
            "subdivision_id": str(uuid.uuid4()),
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["materia_id"] == subject["id"]
    assert data["subdivision_id"] == subdivision["id"]


def test_req_07_ac1_delete_own_note_removes_from_queries(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n71@example.com", "user_n71"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.delete(f"{NOTES_BASE}/apuntes/{note['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"{NOTES_BASE}/apuntes/{note['id']}").status_code == 404
    assert client.get(f"{NOTES_BASE}/apuntes").json() == []
    assert client.get(f"{NOTES_BASE}/buscar?q=Apunte").json() == []


def test_req_07_ac2_delete_foreign_note_returns_403(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n72a@example.com", "user_n72a"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "n72b@example.com", "user_n72b")
    response = client.delete(f"{NOTES_BASE}/apuntes/{note['id']}")
    assert response.status_code == 403
    assert response.json()["detail"] == "No tiene permiso para acceder a esos datos"


def test_req_07_ac3_delete_nonexistent_note_returns_404(client, register_student):
    _register_and_login(client, register_student, "n73@example.com", "user_n73")
    response = client.delete(f"{NOTES_BASE}/apuntes/{uuid.uuid4()}")
    assert response.status_code == 404
    assert response.json()["detail"] == "El apunte no existe"


def test_req_07_ac4_delete_unauthenticated_returns_401(client):
    response = client.delete(f"{NOTES_BASE}/apuntes/{uuid.uuid4()}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debe autenticarse"


def test_req_07_ac5_delete_preserves_sibling_notes(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n75@example.com", "user_n75"
    )
    first = _create_note(client, subject["id"], subdivision["id"], titulo="Primero")
    second = _create_note(client, subject["id"], subdivision["id"], titulo="Segundo")
    assert client.delete(f"{NOTES_BASE}/apuntes/{first['id']}").status_code == 204
    listing = client.get(f"{NOTES_BASE}/apuntes").json()
    assert [item["id"] for item in listing] == [second["id"]]


def test_req_11_ac1_create_note_uses_session_identity(client, register_student):
    _register_and_login(client, register_student, "n111@example.com", "user_n111")
    student_id = client.get(f"{AUTH_BASE}/auth/me").json()["student_id"]
    subject = _create_subject(client)
    subdivision = _create_subdivision(client, subject["id"])
    response = client.post(
        f"{NOTES_BASE}/notes",
        json={
            "titulo": "Nota",
            "contenido": "Contenido",
            "materia_id": subject["id"],
            "subdivision_id": subdivision["id"],
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["student_id"] == student_id


def test_req_11_ac2_invalid_session_returns_401_no_mutation(client):
    client.cookies.set("session_token", "token-invalido")
    response = client.post(
        f"{NOTES_BASE}/notes",
        json={
            "titulo": "Nota",
            "contenido": "Contenido",
            "materia_id": str(uuid.uuid4()),
            "subdivision_id": str(uuid.uuid4()),
        },
    )
    assert response.status_code == 401


def test_req_11_ac3_same_identity_across_operations_in_session(client, register_student):
    _register_and_login(client, register_student, "n113@example.com", "user_n113")
    student_id = client.get(f"{AUTH_BASE}/auth/me").json()["student_id"]
    subject = _create_subject(client)
    subdivision = _create_subdivision(client, subject["id"])
    created = client.post(
        f"{NOTES_BASE}/notes",
        json={
            "titulo": "Nota",
            "contenido": "Contenido",
            "materia_id": subject["id"],
            "subdivision_id": subdivision["id"],
        },
    ).json()
    updated = client.patch(
        f"{NOTES_BASE}/notes/{created['id']}", json={"titulo": "Nota editada"}
    ).json()
    assert updated["student_id"] == student_id
    fetched = client.get(f"{NOTES_BASE}/notes/{created['id']}").json()
    assert fetched["student_id"] == student_id


def test_req_11_ac4_identity_consumed_from_local_auth_endpoint(client, register_student):
    _register_and_login(client, register_student, "n114@example.com", "user_n114")
    response = client.get(f"{AUTH_BASE}/auth/me")
    assert response.status_code == 200
    assert response.json()["username"] == "user_n114"
    assert client.get(f"{NOTES_BASE}/notes").status_code == 200


def test_req_11_ac5_structure_consumed_from_local_structure_endpoint(
    client, register_student
):
    _register_and_login(client, register_student, "n115@example.com", "user_n115")
    subject = _create_subject(client)
    _create_subdivision(client, subject["id"])
    assert client.get(f"{STRUCTURE_BASE}/materias").status_code == 200
    assert client.get(f"{NOTES_BASE}/navegacion").status_code == 200


def test_req_11_ac6_no_external_service_dependency(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n116@example.com", "user_n116"
    )
    created = _create_note(client, subject["id"], subdivision["id"])
    assert client.get(f"{NOTES_BASE}/apuntes/{created['id']}").status_code == 200


def test_req_11_create_note_foreign_subject_403(client, register_student):
    _register_and_login(client, register_student, "n11f1@example.com", "user_n11f1")
    foreign_subject = _create_subject(client)
    foreign_subdivision = _create_subdivision(client, foreign_subject["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "n11f2@example.com", "user_n11f2")
    response = client.post(
        f"{NOTES_BASE}/notes",
        json={
            "titulo": "Nota",
            "contenido": "Contenido",
            "materia_id": foreign_subject["id"],
            "subdivision_id": foreign_subdivision["id"],
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a estos datos"


def test_req_11_create_note_foreign_subdivision_403(client, register_student):
    _register_and_login(client, register_student, "n11d1@example.com", "user_n11d1")
    foreign_subject = _create_subject(client)
    foreign_subdivision = _create_subdivision(client, foreign_subject["id"])
    client.post(f"{AUTH_BASE}/auth/logout")
    _register_and_login(client, register_student, "n11d2@example.com", "user_n11d2")
    own_subject = _create_subject(client, "Propia")
    response = client.post(
        f"{NOTES_BASE}/notes",
        json={
            "titulo": "Nota",
            "contenido": "Contenido",
            "materia_id": own_subject["id"],
            "subdivision_id": foreign_subdivision["id"],
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a estos datos"


def test_req_11_create_note_spoofed_student_id_403(client, register_student):
    _register_and_login(client, register_student, "n11s1@example.com", "user_n11s1")
    subject = _create_subject(client)
    subdivision = _create_subdivision(client, subject["id"])
    response = client.post(
        f"{NOTES_BASE}/notes",
        json={
            "titulo": "Nota",
            "contenido": "Contenido",
            "materia_id": subject["id"],
            "subdivision_id": subdivision["id"],
            "student_id": str(uuid.uuid4()),
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "No tienes permiso para acceder a estos datos"
    assert client.get(f"{NOTES_BASE}/notes").json() == []


def test_req_11_patch_location_missing_subdivision_404(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n11l@example.com", "user_n11l"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    response = client.patch(
        f"{NOTES_BASE}/notes/{note['id']}/location",
        json={"materia_id": subject["id"], "subdivision_id": str(uuid.uuid4())},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "La subdivisión no existe"


def test_req_11_operation_after_logout_401(client, register_student):
    subject, subdivision = _workspace(
        client, register_student, "n11o@example.com", "user_n11o"
    )
    note = _create_note(client, subject["id"], subdivision["id"])
    assert client.post(f"{AUTH_BASE}/auth/logout").status_code == 204
    response = client.get(f"{NOTES_BASE}/notes/{note['id']}")
    assert response.status_code == 401
    assert response.json()["detail"] == "Debes autenticarte para realizar esta operación"
