from uuid import UUID

import sqlalchemy as sa
from fastapi import HTTPException, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante.models import AuditLog
from backend.apuntes_creaci_n_edici_n_y_consulta import schemas
from backend.apuntes_creaci_n_edici_n_y_consulta.models import Note
from backend.estructura_acad_mica_materias_y_subdivisiones.models import (
    Subdivision,
    Subject,
)

FORBIDDEN_DETAIL = "No tiene permiso para acceder a esos datos"
FORBIDDEN_DETAIL_PLURAL = "No tienes permiso para acceder a estos datos"
UNAUTHENTICATED_DETAIL = "Debe autenticarse"
UNAUTHENTICATED_DETAIL_PLURAL = "Debes autenticarte para realizar esta operación"
NOTE_NOT_FOUND_DETAIL = "El apunte no existe"
SUBDIVISION_NOT_FOUND_DETAIL = "La subdivisión no existe"
SUBJECT_NOT_FOUND_DETAIL = "La materia no existe"
SUBJECT_REQUIRED_DETAIL = "La materia es obligatoria"
SUBDIVISION_REQUIRED_DETAIL = "La subdivisión es obligatoria"
TITLE_REQUIRED_DETAIL = "El título del apunte es obligatorio"
CONTENT_REQUIRED_DETAIL = "El contenido del apunte es obligatorio"
MISMATCH_DETAIL = "La subdivisión no pertenece a la materia indicada"
ELEMENT_NOT_FOUND_DETAIL = "El elemento no existe"
QUERY_REQUIRED_DETAIL = "El término de búsqueda es obligatorio"


def log_audit(
    db: OrmSession,
    student_id: UUID,
    action: str,
    metadata: dict | None = None,
) -> None:
    db.add(
        AuditLog(
            student_id=student_id,
            action=action,
            audit_metadata=metadata or {},
        )
    )


def get_owned_subject(
    db: OrmSession,
    subject_id: UUID,
    student_id: UUID,
    not_found_detail: str = SUBJECT_NOT_FOUND_DETAIL,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> Subject:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=not_found_detail
        )
    if subject.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )
    return subject


def get_owned_subdivision(
    db: OrmSession,
    subdivision_id: UUID,
    student_id: UUID,
    not_found_detail: str = SUBDIVISION_NOT_FOUND_DETAIL,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> Subdivision:
    subdivision = db.get(Subdivision, subdivision_id)
    if subdivision is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=not_found_detail
        )
    if subdivision.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )
    return subdivision


def get_owned_note(
    db: OrmSession,
    note_id: UUID,
    student_id: UUID,
    not_found_detail: str = NOTE_NOT_FOUND_DETAIL,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> Note:
    note = db.get(Note, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=not_found_detail
        )
    if note.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )
    return note


def validate_subdivision_belongs_to_subject(
    subdivision: Subdivision, subject: Subject
) -> None:
    if subdivision.subject_id != subject.id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=MISMATCH_DETAIL,
        )


def collect_descendant_subdivision_ids(db: OrmSession, root_id: UUID) -> set[UUID]:
    result: set[UUID] = {root_id}
    frontier: set[UUID] = {root_id}
    while frontier:
        rows = (
            db.query(Subdivision.id)
            .filter(Subdivision.parent_id.in_(frontier))
            .all()
        )
        next_frontier: set[UUID] = set()
        for (child_id,) in rows:
            if child_id not in result:
                result.add(child_id)
                next_frontier.add(child_id)
        frontier = next_frontier
    return result


def _location_maps(
    db: OrmSession, student_id: UUID
) -> tuple[dict[UUID, str], dict[UUID, str]]:
    subject_rows = (
        db.query(Subject.id, Subject.name).filter(Subject.student_id == student_id).all()
    )
    subdivision_rows = (
        db.query(Subdivision.id, Subdivision.name)
        .filter(Subdivision.student_id == student_id)
        .all()
    )
    subjects = {row[0]: row[1] for row in subject_rows}
    subdivisions = {row[0]: row[1] for row in subdivision_rows}
    return subjects, subdivisions


def serialize_note(db: OrmSession, note: Note) -> schemas.NoteOut:
    subject = db.get(Subject, note.subject_id)
    subdivision = db.get(Subdivision, note.subdivision_id)
    return schemas.parse_note_out(
        note,
        subject_name=subject.name if subject is not None else "",
        subdivision_name=subdivision.name if subdivision is not None else "",
    )


def serialize_notes(db: OrmSession, notes: list[Note]) -> list[schemas.NoteOut]:
    if not notes:
        return []
    student_id = notes[0].student_id
    subjects, subdivisions = _location_maps(db, student_id)
    return [
        schemas.parse_note_out(
            note,
            subject_name=subjects.get(note.subject_id),
            subdivision_name=subdivisions.get(note.subdivision_id),
        )
        for note in notes
    ]


def _query_notes(db: OrmSession, student_id: UUID):
    return db.query(Note).filter(Note.student_id == student_id)


def _apply_text_filter(query, q: str | None):
    if q is None:
        return query
    cleaned = q.strip()
    if not cleaned:
        return query
    pattern = f"%{cleaned}%"
    return query.filter(
        sa.or_(
            Note.titulo.ilike(pattern),
            Note.contenido.ilike(pattern),
        )
    )


def search_notes(
    db: OrmSession,
    student_id: UUID,
    q: str | None = None,
    subject_id: UUID | None = None,
    subdivision_id: UUID | None = None,
) -> list[schemas.NoteOut]:
    query = _query_notes(db, student_id)
    query = _apply_text_filter(query, q)

    subject_obj: Subject | None = None
    subdivision_obj: Subdivision | None = None

    if subject_id is not None:
        subject_obj = db.get(Subject, subject_id)
        if subject_obj is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ELEMENT_NOT_FOUND_DETAIL,
            )
        if subject_obj.student_id != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL
            )
        query = query.filter(Note.subject_id == subject_obj.id)

    if subdivision_id is not None:
        subdivision_obj = db.get(Subdivision, subdivision_id)
        if subdivision_obj is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ELEMENT_NOT_FOUND_DETAIL,
            )
        if subdivision_obj.student_id != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL
            )
        if subject_obj is not None:
            validate_subdivision_belongs_to_subject(subdivision_obj, subject_obj)
        descendant_ids = collect_descendant_subdivision_ids(db, subdivision_obj.id)
        query = query.filter(Note.subdivision_id.in_(descendant_ids))
        if subject_obj is not None:
            query = query.filter(Note.subject_id == subject_obj.id)

    notes = query.order_by(Note.creado_en.desc(), Note.id.asc()).all()
    return serialize_notes(db, notes)


def list_notes(
    db: OrmSession,
    student_id: UUID,
    q: str | None = None,
    subject_id: UUID | None = None,
    subdivision_id: UUID | None = None,
) -> list[schemas.NoteOut]:
    return search_notes(
        db,
        student_id,
        q=q,
        subject_id=subject_id,
        subdivision_id=subdivision_id,
    )


def _validate_create_subject_and_subdivision(
    db: OrmSession,
    student_id: UUID,
    subject_id: UUID,
    subdivision_id: UUID,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> tuple[Subject, Subdivision]:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SUBJECT_NOT_FOUND_DETAIL,
        )
    if subject.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )
    subdivision = db.get(Subdivision, subdivision_id)
    if subdivision is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SUBDIVISION_NOT_FOUND_DETAIL,
        )
    if subdivision.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )
    if subdivision.subject_id != subject.id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=MISMATCH_DETAIL,
        )
    return subject, subdivision


def _validate_spoofed_student(
    payload_student_id: UUID | None,
    student_id: UUID,
    forbidden_detail: str,
) -> None:
    if payload_student_id is not None and payload_student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )


def create_note(
    db: OrmSession,
    student_id: UUID,
    data: schemas.NoteCreate,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> schemas.NoteOut:
    _validate_spoofed_student(data.student_id, student_id, forbidden_detail)
    if data.materia_id is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=SUBJECT_REQUIRED_DETAIL,
        )
    if data.subdivision_id is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=SUBDIVISION_REQUIRED_DETAIL,
        )
    subject, subdivision = _validate_create_subject_and_subdivision(
        db,
        student_id,
        data.materia_id,
        data.subdivision_id,
        forbidden_detail=forbidden_detail,
    )
    note = Note(
        student_id=student_id,
        subject_id=subject.id,
        subdivision_id=subdivision.id,
        titulo=data.titulo,
        contenido=data.contenido,
    )
    db.add(note)
    db.flush()
    log_audit(
        db,
        student_id,
        "note_created",
        {
            "note_id": str(note.id),
            "subject_id": str(subject.id),
            "subdivision_id": str(subdivision.id),
        },
    )
    db.commit()
    db.refresh(note)
    return schemas.parse_note_out(note, subject.name, subdivision.name)


def update_note(
    db: OrmSession,
    note_id: UUID,
    student_id: UUID,
    data: schemas.NoteUpdate,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> schemas.NoteOut:
    note = get_owned_note(
        db, note_id, student_id, forbidden_detail=forbidden_detail
    )
    _validate_spoofed_student(data.student_id, student_id, forbidden_detail)
    fields = data.model_fields_set
    if "titulo" in fields:
        if data.titulo is None or not data.titulo.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=TITLE_REQUIRED_DETAIL,
            )
        note.titulo = data.titulo.strip()
    if "contenido" in fields:
        if data.contenido is None or not data.contenido.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=CONTENT_REQUIRED_DETAIL,
            )
        note.contenido = data.contenido.strip()
    note.actualizado_en = schemas_fix_utc()
    db.flush()
    log_audit(
        db,
        student_id,
        "note_updated",
        {"note_id": str(note.id), "subject_id": str(note.subject_id)},
    )
    db.commit()
    db.refresh(note)
    return serialize_note(db, note)


def delete_note(
    db: OrmSession,
    note_id: UUID,
    student_id: UUID,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> None:
    note = get_owned_note(
        db, note_id, student_id, forbidden_detail=forbidden_detail
    )
    subject_id = note.subject_id
    subdivision_id = note.subdivision_id
    db.delete(note)
    db.flush()
    log_audit(
        db,
        student_id,
        "note_deleted",
        {
            "note_id": str(note_id),
            "subject_id": str(subject_id),
            "subdivision_id": str(subdivision_id),
        },
    )
    db.commit()


def move_note(
    db: OrmSession,
    note_id: UUID,
    student_id: UUID,
    data: schemas.NoteLocationUpdate,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> schemas.NoteOut:
    note = get_owned_note(
        db, note_id, student_id, forbidden_detail=forbidden_detail
    )
    _validate_spoofed_student(data.student_id, student_id, forbidden_detail)
    subject = db.get(Subject, data.materia_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SUBJECT_NOT_FOUND_DETAIL,
        )
    if subject.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )
    subdivision = db.get(Subdivision, data.subdivision_id)
    if subdivision is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=SUBDIVISION_NOT_FOUND_DETAIL,
        )
    if subdivision.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=forbidden_detail
        )
    if subdivision.subject_id != subject.id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=MISMATCH_DETAIL,
        )
    note.subject_id = subject.id
    note.subdivision_id = subdivision.id
    note.actualizado_en = schemas_fix_utc()
    db.flush()
    log_audit(
        db,
        student_id,
        "note_moved",
        {
            "note_id": str(note.id),
            "subject_id": str(subject.id),
            "subdivision_id": str(subdivision.id),
        },
    )
    db.commit()
    db.refresh(note)
    return schemas.parse_note_out(note, subject.name, subdivision.name)


def schemas_fix_utc():
    from datetime import UTC, datetime

    return datetime.now(UTC)


def get_note_detail(
    db: OrmSession,
    note_id: UUID,
    student_id: UUID,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> schemas.NoteOut:
    note = get_owned_note(
        db, note_id, student_id, forbidden_detail=forbidden_detail
    )
    return serialize_note(db, note)


def _build_subdivision_children_map(
    subdivisions: list[Subdivision],
) -> dict[UUID | None, list[Subdivision]]:
    ordered = sorted(subdivisions, key=lambda s: (s.position, str(s.id)))
    children_map: dict[UUID | None, list[Subdivision]] = {}
    for item in ordered:
        children_map.setdefault(item.parent_id, []).append(item)
    return children_map


def _build_nav_subdivision_nodes(
    children_map: dict[UUID | None, list[Subdivision]],
    parent_id: UUID | None,
    notes_by_subdivision: dict[UUID, list[schemas.NoteOut]],
) -> list[schemas.NavigationSubdivisionNode]:
    nodes: list[schemas.NavigationSubdivisionNode] = []
    for item in children_map.get(parent_id, []):
        children = _build_nav_subdivision_nodes(
            children_map, item.id, notes_by_subdivision
        )
        direct_notes = notes_by_subdivision.get(item.id, [])
        nodes.append(
            schemas.NavigationSubdivisionNode(
                id=item.id,
                subdivision_id=item.id,
                nombre=item.name,
                name=item.name,
                materia_id=item.subject_id,
                subject_id=item.subject_id,
                padre_id=item.parent_id,
                parent_id=item.parent_id,
                orden=item.position,
                position=item.position,
                subdivisiones=children,
                subdivisions=children,
                children=children,
                apuntes=direct_notes,
                notes=direct_notes,
            )
        )
    return nodes


def _group_notes_by_subdivision(
    db: OrmSession, student_id: UUID
) -> tuple[dict[UUID, list[schemas.NoteOut]], dict[UUID, list[schemas.NoteOut]]]:
    notes = (
        db.query(Note)
        .filter(Note.student_id == student_id)
        .order_by(Note.creado_en.desc(), Note.id.asc())
        .all()
    )
    serialized = serialize_notes(db, notes)
    by_subdivision: dict[UUID, list[schemas.NoteOut]] = {}
    by_subject: dict[UUID, list[schemas.NoteOut]] = {}
    for note, out in zip(notes, serialized, strict=False):
        by_subdivision.setdefault(note.subdivision_id, []).append(out)
        by_subject.setdefault(note.subject_id, []).append(out)
    return by_subdivision, by_subject


def build_navigation_tree(
    db: OrmSession, student_id: UUID
) -> list[schemas.NavigationSubjectNode]:
    subjects = (
        db.query(Subject)
        .filter(Subject.student_id == student_id)
        .order_by(Subject.position.asc(), Subject.id.asc())
        .all()
    )
    subdivisions = (
        db.query(Subdivision)
        .filter(Subdivision.student_id == student_id)
        .order_by(Subdivision.position.asc(), Subdivision.id.asc())
        .all()
    )
    grouped: dict[UUID, list[Subdivision]] = {}
    for subdivision in subdivisions:
        grouped.setdefault(subdivision.subject_id, []).append(subdivision)
    notes_by_subdivision, notes_by_subject = _group_notes_by_subdivision(
        db, student_id
    )
    result: list[schemas.NavigationSubjectNode] = []
    for subject in subjects:
        children_map = _build_subdivision_children_map(grouped.get(subject.id, []))
        nav_subdivisions = _build_nav_subdivision_nodes(
            children_map, None, notes_by_subdivision
        )
        direct_notes = notes_by_subject.get(subject.id, [])
        result.append(
            schemas.NavigationSubjectNode(
                id=subject.id,
                materia_id=subject.id,
                subject_id=subject.id,
                nombre=subject.name,
                name=subject.name,
                criterio_subdivision=subject.subdivision_criterion,
                orden=subject.position,
                position=subject.position,
                subdivisiones=nav_subdivisions,
                subdivisions=nav_subdivisions,
                children=nav_subdivisions,
                apuntes=direct_notes,
                notes=direct_notes,
            )
        )
    return result


def get_subject_notes(
    db: OrmSession,
    subject_id: UUID,
    student_id: UUID,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> schemas.SubjectNotesOut:
    subject = get_owned_subject(
        db, subject_id, student_id, forbidden_detail=forbidden_detail
    )
    subdivisions = (
        db.query(Subdivision)
        .filter(
            Subdivision.subject_id == subject.id,
            Subdivision.student_id == student_id,
        )
        .order_by(Subdivision.position.asc(), Subdivision.id.asc())
        .all()
    )
    notes = (
        db.query(Note)
        .filter(
            Note.student_id == student_id, Note.subject_id == subject.id
        )
        .order_by(Note.creado_en.desc(), Note.id.asc())
        .all()
    )
    serialized = serialize_notes(db, notes)
    by_subdivision: dict[UUID, list[schemas.NoteOut]] = {}
    for note, out in zip(notes, serialized, strict=False):
        by_subdivision.setdefault(note.subdivision_id, []).append(out)
    children_map = _build_subdivision_children_map(subdivisions)
    nav_subdivisions = _build_nav_subdivision_nodes(
        children_map, None, by_subdivision
    )
    return schemas.SubjectNotesOut(
        materia_id=subject.id,
        subject_id=subject.id,
        materia_nombre=subject.name,
        subdivisiones=nav_subdivisions,
        subdivisions=nav_subdivisions,
        children=nav_subdivisions,
        apuntes=serialized,
        notes=serialized,
    )


def get_subdivision_notes(
    db: OrmSession,
    subdivision_id: UUID,
    student_id: UUID,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> schemas.SubdivisionNotesOut:
    subdivision = get_owned_subdivision(
        db, subdivision_id, student_id, forbidden_detail=forbidden_detail
    )
    all_subdivisions = (
        db.query(Subdivision)
        .filter(
            Subdivision.subject_id == subdivision.subject_id,
            Subdivision.student_id == student_id,
        )
        .order_by(Subdivision.position.asc(), Subdivision.id.asc())
        .all()
    )
    children_map = _build_subdivision_children_map(all_subdivisions)
    notes = (
        db.query(Note)
        .filter(
            Note.student_id == student_id,
            Note.subdivision_id == subdivision.id,
        )
        .order_by(Note.creado_en.desc(), Note.id.asc())
        .all()
    )
    serialized = serialize_notes(db, notes)
    subject_notes = (
        db.query(Note)
        .filter(
            Note.student_id == student_id,
            Note.subject_id == subdivision.subject_id,
        )
        .order_by(Note.creado_en.desc(), Note.id.asc())
        .all()
    )
    subject_serialized = serialize_notes(db, subject_notes)
    notes_by_subdivision: dict[UUID, list[schemas.NoteOut]] = {}
    for note, out in zip(subject_notes, subject_serialized, strict=False):
        notes_by_subdivision.setdefault(note.subdivision_id, []).append(out)
    child_nodes = _build_nav_subdivision_nodes(
        children_map, subdivision.id, notes_by_subdivision
    )
    return schemas.SubdivisionNotesOut(
        id=subdivision.id,
        subdivision_id=subdivision.id,
        nombre=subdivision.name,
        materia_id=subdivision.subject_id,
        subject_id=subdivision.subject_id,
        padre_id=subdivision.parent_id,
        parent_id=subdivision.parent_id,
        subdivisiones=child_nodes,
        subdivisions=child_nodes,
        children=child_nodes,
        apuntes=serialized,
        notes=serialized,
    )


def search_notes_strict(
    db: OrmSession,
    student_id: UUID,
    q: str | None,
    forbidden_detail: str = FORBIDDEN_DETAIL,
) -> list[schemas.NoteOut]:
    if q is None or not q.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=QUERY_REQUIRED_DETAIL,
        )
    return search_notes(db, student_id, q=q.strip())
