from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante.models import Session, Student
from backend.acceso_y_espacio_personal_del_estudiante.security import get_current_auth
from backend.apuntes_creaci_n_edici_n_y_consulta import schemas, services
from backend.database import get_db

router = APIRouter(tags=["Apuntes: Creación, Edición y Consulta"])


def _student(auth: tuple[Student, Session]) -> Student:
    return auth[0]


def _auth_with_detail(
    request: Request,
    db: OrmSession,
    detail: str,
) -> tuple[Student, Session]:
    try:
        return get_current_auth(request, db)
    except HTTPException as exc:
        if exc.status_code == status.HTTP_401_UNAUTHORIZED:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=detail,
            ) from exc
        raise


def require_notes_auth(
    request: Request,
    db: OrmSession = Depends(get_db),
) -> tuple[Student, Session]:
    return _auth_with_detail(
        request, db, services.UNAUTHENTICATED_DETAIL_PLURAL
    )


def require_apuntes_auth(
    request: Request,
    db: OrmSession = Depends(get_db),
) -> tuple[Student, Session]:
    return _auth_with_detail(
        request, db, services.UNAUTHENTICATED_DETAIL
    )


@router.post(
    "/apuntes",
    response_model=schemas.NoteOut,
    status_code=status.HTTP_201_CREATED,
)
def create_apunte(
    payload: schemas.NoteCreate,
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.create_note(
        db,
        _student(auth).id,
        payload,
        forbidden_detail=services.FORBIDDEN_DETAIL,
    )


@router.post(
    "/notes",
    response_model=schemas.NoteOut,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def create_note_alias(
    payload: schemas.NoteCreate,
    auth: tuple[Student, Session] = Depends(require_notes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.create_note(
        db,
        _student(auth).id,
        payload,
        forbidden_detail=services.FORBIDDEN_DETAIL_PLURAL,
    )


@router.get("/apuntes", response_model=list[schemas.NoteOut])
def list_apuntes(
    q: str | None = Query(default=None),
    materia_id: UUID | None = Query(default=None),
    subject_id: UUID | None = Query(default=None),
    subdivision_id: UUID | None = Query(default=None),
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    if q is not None and not q.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=services.QUERY_REQUIRED_DETAIL,
        )
    subject_filter = materia_id or subject_id
    return services.list_notes(
        db,
        _student(auth).id,
        q=q,
        subject_id=subject_filter,
        subdivision_id=subdivision_id,
    )


@router.get(
    "/notes",
    response_model=list[schemas.NoteOut],
    include_in_schema=False,
)
def list_notes_alias(
    q: str | None = Query(default=None),
    materia_id: UUID | None = Query(default=None),
    subject_id: UUID | None = Query(default=None),
    subdivision_id: UUID | None = Query(default=None),
    auth: tuple[Student, Session] = Depends(require_notes_auth),
    db: OrmSession = Depends(get_db),
):
    if q is not None and not q.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=services.QUERY_REQUIRED_DETAIL,
        )
    subject_filter = materia_id or subject_id
    return services.list_notes(
        db,
        _student(auth).id,
        q=q,
        subject_id=subject_filter,
        subdivision_id=subdivision_id,
    )


@router.get("/buscar", response_model=list[schemas.NoteOut])
def buscar_apuntes(
    q: str | None = Query(default=None),
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.search_notes_strict(db, _student(auth).id, q)


@router.get(
    "/apuntes/buscar",
    response_model=list[schemas.NoteOut],
    include_in_schema=False,
)
def buscar_apuntes_alias(
    q: str | None = Query(default=None),
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.search_notes_strict(db, _student(auth).id, q)


@router.get(
    "/notes/search",
    response_model=list[schemas.NoteOut],
    include_in_schema=False,
)
def buscar_notes_alias(
    q: str | None = Query(default=None),
    auth: tuple[Student, Session] = Depends(require_notes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.search_notes_strict(db, _student(auth).id, q)


@router.get("/navegacion", response_model=list[schemas.NavigationSubjectNode])
def navegacion(
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.build_navigation_tree(db, _student(auth).id)


@router.get(
    "/materias/{subject_id}/apuntes",
    response_model=schemas.SubjectNotesOut,
)
def apuntes_de_materia(
    subject_id: UUID,
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_subject_notes(db, subject_id, _student(auth).id)


@router.get(
    "/subdivisiones/{subdivision_id}/apuntes",
    response_model=schemas.SubdivisionNotesOut,
)
def apuntes_de_subdivision(
    subdivision_id: UUID,
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_subdivision_notes(db, subdivision_id, _student(auth).id)


@router.get("/apuntes/{note_id}", response_model=schemas.NoteOut)
def get_apunte(
    note_id: UUID,
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_note_detail(
        db,
        note_id,
        _student(auth).id,
        forbidden_detail=services.FORBIDDEN_DETAIL,
    )


@router.get(
    "/notes/{note_id}",
    response_model=schemas.NoteOut,
    include_in_schema=False,
)
def get_note_alias(
    note_id: UUID,
    auth: tuple[Student, Session] = Depends(require_notes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_note_detail(
        db,
        note_id,
        _student(auth).id,
        forbidden_detail=services.FORBIDDEN_DETAIL_PLURAL,
    )


@router.patch("/apuntes/{note_id}", response_model=schemas.NoteOut)
def update_apunte(
    note_id: UUID,
    payload: schemas.NoteUpdate,
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.update_note(
        db,
        note_id,
        _student(auth).id,
        payload,
        forbidden_detail=services.FORBIDDEN_DETAIL,
    )


@router.patch(
    "/notes/{note_id}",
    response_model=schemas.NoteOut,
    include_in_schema=False,
)
def update_note_alias(
    note_id: UUID,
    payload: schemas.NoteUpdate,
    auth: tuple[Student, Session] = Depends(require_notes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.update_note(
        db,
        note_id,
        _student(auth).id,
        payload,
        forbidden_detail=services.FORBIDDEN_DETAIL_PLURAL,
    )


@router.patch(
    "/apuntes/{note_id}/ubicacion",
    response_model=schemas.NoteOut,
)
def move_apunte(
    note_id: UUID,
    payload: schemas.NoteLocationUpdate,
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.move_note(
        db,
        note_id,
        _student(auth).id,
        payload,
        forbidden_detail=services.FORBIDDEN_DETAIL,
    )


@router.patch(
    "/notes/{note_id}/location",
    response_model=schemas.NoteOut,
    include_in_schema=False,
)
def move_note_alias(
    note_id: UUID,
    payload: schemas.NoteLocationUpdate,
    auth: tuple[Student, Session] = Depends(require_notes_auth),
    db: OrmSession = Depends(get_db),
):
    return services.move_note(
        db,
        note_id,
        _student(auth).id,
        payload,
        forbidden_detail=services.FORBIDDEN_DETAIL_PLURAL,
    )


@router.delete(
    "/apuntes/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_apunte(
    note_id: UUID,
    auth: tuple[Student, Session] = Depends(require_apuntes_auth),
    db: OrmSession = Depends(get_db),
):
    services.delete_note(
        db,
        note_id,
        _student(auth).id,
        forbidden_detail=services.FORBIDDEN_DETAIL,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/notes/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    include_in_schema=False,
)
def delete_note_alias(
    note_id: UUID,
    auth: tuple[Student, Session] = Depends(require_notes_auth),
    db: OrmSession = Depends(get_db),
):
    services.delete_note(
        db,
        note_id,
        _student(auth).id,
        forbidden_detail=services.FORBIDDEN_DETAIL_PLURAL,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
