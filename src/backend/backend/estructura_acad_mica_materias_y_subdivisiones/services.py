from uuid import UUID

import sqlalchemy as sa
from fastapi import HTTPException, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante.models import AuditLog
from backend.estructura_acad_mica_materias_y_subdivisiones import schemas
from backend.estructura_acad_mica_materias_y_subdivisiones.models import (
    Subdivision,
    Subject,
)

FORBIDDEN_DETAIL = "No tienes permiso para acceder a esos datos"
INVALID_ORDER_DETAIL = "El orden proporcionado no es válido"


def _autoflush_disabled(db: OrmSession) -> None:
    db.autoflush = False


def _audit(db: OrmSession, student_id: UUID, action: str, metadata: dict | None = None) -> None:
    db.add(
        AuditLog(
            student_id=student_id,
            action=action,
            audit_metadata=metadata or {},
        )
    )


def _subject_read(subject: Subject) -> schemas.SubjectRead:
    return schemas.SubjectRead(
        id=subject.id,
        student_id=subject.student_id,
        nombre=subject.name,
        criterio_subdivision=subject.subdivision_criterion,
        orden=subject.position,
        creada_en=subject.created_at,
        actualizada_en=subject.updated_at,
    )


def _subdivision_read(subdivision: Subdivision) -> schemas.SubdivisionRead:
    return schemas.SubdivisionRead(
        id=subdivision.id,
        nombre=subdivision.name,
        materia_id=subdivision.subject_id,
        padre_id=subdivision.parent_id,
        orden=subdivision.position,
    )


def _node_write(subdivision: Subdivision, children_map: dict) -> schemas.SubdivisionNode:
    return schemas.SubdivisionNode(
        id=subdivision.id,
        nombre=subdivision.name,
        materia_id=subdivision.subject_id,
        padre_id=subdivision.parent_id,
        orden=subdivision.position,
        children=[_node_write(child, children_map) for child in children_map.get(subdivision.id, [])],
    )


def build_tree(subdivisions: list[Subdivision]) -> list[schemas.SubdivisionNode]:
    ordered = sorted(subdivisions, key=lambda s: (s.position, str(s.id)))
    children_map: dict = {}
    roots: list[Subdivision] = []
    for item in ordered:
        if item.parent_id is None:
            roots.append(item)
        else:
            children_map.setdefault(item.parent_id, []).append(item)
    return [_node_write(root, children_map) for root in roots]


def create_subject(db: OrmSession, student_id: UUID, data: schemas.SubjectCreate) -> schemas.SubjectRead:
    max_position = (
        db.query(sa.func.max(Subject.position))
        .filter(Subject.student_id == student_id)
        .scalar()
    )
    position = 0 if max_position is None else int(max_position) + 1
    subject = Subject(
        student_id=student_id,
        name=data.name,
        subdivision_criterion=None,
        position=position,
    )
    db.add(subject)
    db.flush()
    _audit(db, student_id, "subject_created", {"subject_id": str(subject.id), "name": subject.name})
    db.commit()
    db.refresh(subject)
    return _subject_read(subject)


def list_subjects(db: OrmSession, student_id: UUID) -> list[schemas.SubjectRead]:
    subjects = (
        db.query(Subject)
        .filter(Subject.student_id == student_id)
        .order_by(Subject.position.asc(), Subject.id.asc())
        .all()
    )
    return [_subject_read(subject) for subject in subjects]


def get_subject_or_403(db: OrmSession, subject_id: UUID, student_id: UUID) -> Subject:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="La materia no existe")
    if subject.student_id != student_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    return subject


def update_criterion(
    db: OrmSession, subject_id: UUID, student_id: UUID, data: schemas.SubjectCriterionUpdate
) -> schemas.SubjectRead:
    subject = get_subject_or_403(db, subject_id, student_id)
    criterion = schemas.normalize_criterion_value(data.subdivision_criterion)
    criterion_kind = (
        "predefined" if schemas.is_predefined_criterion(criterion) else "custom"
    )
    subject.subdivision_criterion = criterion
    _audit(
        db,
        student_id,
        "subject_criterion_updated",
        {
            "subject_id": str(subject.id),
            "criterion": subject.subdivision_criterion,
            "criterion_kind": criterion_kind,
        },
    )
    db.commit()
    db.refresh(subject)
    return _subject_read(subject)


def update_subject(
    db: OrmSession,
    subject_id: UUID,
    student_id: UUID,
    data: schemas.SubjectUpdate,
    not_found_detail: str = "El elemento no existe",
) -> schemas.SubjectRead:
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=not_found_detail)
    if subject.student_id != student_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    fields = data.model_fields_set
    if "name" in fields:
        if data.name is None or data.name.strip() == "":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="El nombre es obligatorio",
            )
        subject.name = data.name.strip()
    if "subdivision_criterion" in fields:
        criterion = data.subdivision_criterion
        if criterion is not None:
            criterion = schemas.normalize_criterion_value(criterion)
        subject.subdivision_criterion = criterion
    _audit(db, student_id, "subject_updated", {"subject_id": str(subject.id)})
    db.commit()
    db.refresh(subject)
    return _subject_read(subject)


def _delete_subdivision_tree(
    db: OrmSession, subdivision: Subdivision, student_id: UUID
) -> None:
    children = (
        db.query(Subdivision)
        .filter(Subdivision.parent_id == subdivision.id)
        .all()
    )
    for child in children:
        if child.student_id != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL
            )
    for child in children:
        _delete_subdivision_tree(db, child, student_id)
    db.delete(subdivision)


def delete_subject(db: OrmSession, subject_id: UUID, student_id: UUID) -> None:
    subject = get_subject_or_403(db, subject_id, student_id)
    foreign = (
        db.query(Subdivision)
        .filter(
            Subdivision.subject_id == subject.id,
            Subdivision.student_id != student_id,
        )
        .first()
    )
    if foreign is not None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    subdivisions = (
        db.query(Subdivision)
        .filter(
            Subdivision.subject_id == subject.id,
            Subdivision.student_id == student_id,
        )
        .all()
    )
    roots = [item for item in subdivisions if item.parent_id is None]
    for root in roots:
        _delete_subdivision_tree(db, root, student_id)
    db.flush()
    remaining = (
        db.query(Subdivision)
        .filter(
            Subdivision.subject_id == subject.id,
            Subdivision.student_id == student_id,
        )
        .all()
    )
    for item in remaining:
        db.delete(item)
    db.flush()
    _audit(db, student_id, "subject_deleted", {"subject_id": str(subject.id)})
    db.delete(subject)
    db.commit()


def create_subdivision(
    db: OrmSession,
    subject_id: UUID,
    student_id: UUID,
    data: schemas.SubdivisionCreate,
) -> schemas.SubdivisionRead:
    subject = get_subject_or_403(db, subject_id, student_id)
    parent_id = data.parent_id
    if parent_id is not None:
        parent = db.get(Subdivision, parent_id)
        if parent is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La subdivisión padre no existe",
            )
        if parent.student_id != student_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
        if parent.subject_id != subject.id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="La subdivisión padre no pertenece a la materia indicada",
            )
    sibling_query = db.query(sa.func.max(Subdivision.position)).filter(
        Subdivision.subject_id == subject.id,
        Subdivision.student_id == student_id,
    )
    if parent_id is None:
        sibling_query = sibling_query.filter(Subdivision.parent_id.is_(None))
    else:
        sibling_query = sibling_query.filter(Subdivision.parent_id == parent_id)
    max_position = sibling_query.scalar()
    position = 0 if max_position is None else int(max_position) + 1
    subdivision = Subdivision(
        subject_id=subject.id,
        student_id=student_id,
        parent_id=parent_id,
        name=data.name,
        position=position,
    )
    db.add(subdivision)
    db.flush()
    _audit(
        db,
        student_id,
        "subdivision_created",
        {"subdivision_id": str(subdivision.id), "subject_id": str(subject.id)},
    )
    db.commit()
    db.refresh(subdivision)
    return _subdivision_read(subdivision)


def _load_subject_subdivisions(db: OrmSession, subject: Subject, student_id: UUID) -> list[Subdivision]:
    return (
        db.query(Subdivision)
        .filter(
            Subdivision.subject_id == subject.id,
            Subdivision.student_id == student_id,
        )
        .order_by(Subdivision.position.asc(), Subdivision.id.asc())
        .all()
    )


def get_subject_subdivisions_tree(
    db: OrmSession, subject_id: UUID, student_id: UUID
) -> schemas.SubdivisionListOut:
    subject = get_subject_or_403(db, subject_id, student_id)
    subdivisions = _load_subject_subdivisions(db, subject, student_id)
    return schemas.SubdivisionListOut(
        subject_id=subject.id,
        subdivisions=build_tree(subdivisions),
    )


def get_subdivisions_tree_list(
    db: OrmSession, subject_id: UUID, student_id: UUID
) -> list[schemas.SubdivisionNode]:
    subject = get_subject_or_403(db, subject_id, student_id)
    subdivisions = _load_subject_subdivisions(db, subject, student_id)
    return build_tree(subdivisions)


def get_subject_detail(db: OrmSession, subject_id: UUID, student_id: UUID) -> schemas.SubjectDetail:
    subject = get_subject_or_403(db, subject_id, student_id)
    subdivisions = _load_subject_subdivisions(db, subject, student_id)
    tree = build_tree(subdivisions)
    return schemas.SubjectDetail(
        id=subject.id,
        student_id=subject.student_id,
        nombre=subject.name,
        criterio_subdivision=subject.subdivision_criterion,
        orden=subject.position,
        creada_en=subject.created_at,
        actualizada_en=subject.updated_at,
        subdivisions=tree,
        subdivisiones=tree,
    )


def get_structure(db: OrmSession, student_id: UUID) -> list[schemas.SubjectDetail]:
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
    for item in subdivisions:
        grouped.setdefault(item.subject_id, []).append(item)
    result: list[schemas.SubjectDetail] = []
    for subject in subjects:
        tree = build_tree(grouped.get(subject.id, []))
        result.append(
            schemas.SubjectDetail(
                id=subject.id,
                student_id=subject.student_id,
                nombre=subject.name,
                criterio_subdivision=subject.subdivision_criterion,
                orden=subject.position,
                creada_en=subject.created_at,
                actualizada_en=subject.updated_at,
                subdivisions=tree,
                subdivisiones=tree,
            )
        )
    return result


def update_subdivision(
    db: OrmSession,
    subdivision_id: UUID,
    student_id: UUID,
    data: schemas.SubdivisionUpdate,
    not_found_detail: str = "El elemento no existe",
) -> schemas.SubdivisionRead:
    subdivision = db.get(Subdivision, subdivision_id)
    if subdivision is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=not_found_detail)
    if subdivision.student_id != student_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    fields = data.model_fields_set
    if "name" in fields:
        if data.name is None or data.name.strip() == "":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="El nombre es obligatorio",
            )
        subdivision.name = data.name.strip()
    _audit(
        db,
        student_id,
        "subdivision_updated",
        {"subdivision_id": str(subdivision.id)},
    )
    db.commit()
    db.refresh(subdivision)
    return _subdivision_read(subdivision)


def delete_subdivision(db: OrmSession, subdivision_id: UUID, student_id: UUID) -> None:
    subdivision = db.get(Subdivision, subdivision_id)
    if subdivision is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La subdivisión no existe",
        )
    if subdivision.student_id != student_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    subject_id = subdivision.subject_id
    _delete_subdivision_tree(db, subdivision, student_id)
    db.flush()
    remaining = (
        db.query(Subdivision)
        .filter(Subdivision.subject_id == subject_id, Subdivision.student_id == student_id)
        .all()
    )
    for item in remaining:
        parent = db.get(Subdivision, item.parent_id) if item.parent_id else None
        if item.parent_id is not None and parent is None:
            db.delete(item)
    _audit(
        db,
        student_id,
        "subdivision_deleted",
        {"subdivision_id": str(subdivision_id), "subject_id": str(subject_id)},
    )
    db.commit()


def reorder_subjects(
    db: OrmSession, student_id: UUID, data: schemas.ReorderRequest
) -> list[schemas.SubjectRead]:
    ids = list(data.ids)
    if len(ids) == 0 or len(set(ids)) != len(ids):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    requested = db.query(Subject).filter(Subject.id.in_(ids)).all()
    by_id = {item.id: item for item in requested}
    for item in requested:
        if item.student_id != student_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    if len(by_id) != len(ids):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    owned_ids = {
        row[0]
        for row in db.query(Subject.id).filter(Subject.student_id == student_id).all()
    }
    if set(ids) != owned_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    ordered = [by_id[item_id] for item_id in ids]
    for index, subject in enumerate(ordered):
        subject.position = index
    _audit(db, student_id, "subjects_reordered", {"ids": [str(i) for i in ids]})
    db.commit()
    for subject in ordered:
        db.refresh(subject)
    return [_subject_read(subject) for subject in ordered]


def reorder_subdivisions(
    db: OrmSession, student_id: UUID, data: schemas.ReorderRequest
) -> list[schemas.SubdivisionRead]:
    ids = list(data.ids)
    if len(ids) == 0 or len(set(ids)) != len(ids):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    requested = db.query(Subdivision).filter(Subdivision.id.in_(ids)).all()
    by_id = {item.id: item for item in requested}
    for item in requested:
        if item.student_id != student_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    if len(by_id) != len(ids):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    ordered = [by_id[item_id] for item_id in ids]
    subject_ids = {item.subject_id for item in ordered}
    parent_ids = {item.parent_id for item in ordered}
    if len(subject_ids) != 1 or len(parent_ids) != 1:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    subject_id = next(iter(subject_ids))
    parent_id = next(iter(parent_ids))
    subject = db.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    if subject.student_id != student_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)
    if parent_id is not None:
        parent = db.get(Subdivision, parent_id)
        if parent is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=INVALID_ORDER_DETAIL,
            )
        if parent.student_id != student_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL
            )
        if parent.subject_id != subject_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=INVALID_ORDER_DETAIL,
            )
    siblings_query = db.query(Subdivision).filter(
        Subdivision.student_id == student_id,
        Subdivision.subject_id == subject_id,
    )
    if parent_id is None:
        siblings_query = siblings_query.filter(Subdivision.parent_id.is_(None))
    else:
        siblings_query = siblings_query.filter(Subdivision.parent_id == parent_id)
    sibling_ids = {item.id for item in siblings_query.all()}
    if set(ids) != sibling_ids:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=INVALID_ORDER_DETAIL,
        )
    for index, subdivision in enumerate(ordered):
        subdivision.position = index
    _audit(db, student_id, "subdivisions_reordered", {"ids": [str(i) for i in ids]})
    db.commit()
    for subdivision in ordered:
        db.refresh(subdivision)
    return [_subdivision_read(subdivision) for subdivision in ordered]
