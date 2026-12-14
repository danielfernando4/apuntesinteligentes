from uuid import UUID

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante.models import Session, Student
from backend.acceso_y_espacio_personal_del_estudiante.security import get_current_auth
from backend.database import get_db
from backend.estructura_acad_mica_materias_y_subdivisiones import schemas, services

router = APIRouter(
    tags=["Estructura Académica: Materias y Subdivisiones"],
)


def _student(auth: tuple[Student, Session]) -> Student:
    return auth[0]


@router.post("/materias", response_model=schemas.SubjectRead, status_code=status.HTTP_201_CREATED)
def create_materia(
    payload: schemas.SubjectCreate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.create_subject(db, _student(auth).id, payload)


@router.post("/subjects", response_model=schemas.SubjectRead, status_code=status.HTTP_201_CREATED)
def create_subject(
    payload: schemas.SubjectCreate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.create_subject(db, _student(auth).id, payload)


@router.get("/materias", response_model=list[schemas.SubjectRead])
def list_materias(
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.list_subjects(db, _student(auth).id)


@router.get("/structure", response_model=list[schemas.SubjectDetail])
def get_structure(
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_structure(db, _student(auth).id)


@router.put("/subjects/reorder", response_model=list[schemas.SubjectRead])
def reorder_subjects(
    payload: schemas.ReorderRequest,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.reorder_subjects(db, _student(auth).id, payload)


@router.put("/subdivisions/reorder", response_model=list[schemas.SubdivisionRead])
def reorder_subdivisions(
    payload: schemas.ReorderRequest,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.reorder_subdivisions(db, _student(auth).id, payload)


@router.get("/subjects/{subject_id}", response_model=schemas.SubjectDetail)
def get_subject(
    subject_id: UUID,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_subject_detail(db, subject_id, _student(auth).id)


@router.patch("/subjects/{subject_id}", response_model=schemas.SubjectRead)
def patch_subject(
    subject_id: UUID,
    payload: schemas.SubjectUpdate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.update_subject(
        db, subject_id, _student(auth).id, payload, not_found_detail="El elemento no existe"
    )


@router.delete("/subjects/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(
    subject_id: UUID,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    services.delete_subject(db, subject_id, _student(auth).id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/materias/{subject_id}/criterio", response_model=schemas.SubjectRead)
def patch_materia_criterio(
    subject_id: UUID,
    payload: schemas.SubjectCriterionUpdate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.update_criterion(db, subject_id, _student(auth).id, payload)


@router.patch("/materias/{subject_id}", response_model=schemas.SubjectRead)
def patch_materia(
    subject_id: UUID,
    payload: schemas.SubjectUpdate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.update_subject(
        db, subject_id, _student(auth).id, payload, not_found_detail="El elemento no existe"
    )


@router.post(
    "/materias/{subject_id}/subdivisiones",
    response_model=schemas.SubdivisionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_materia_subdivision(
    subject_id: UUID,
    payload: schemas.SubdivisionCreate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.create_subdivision(db, subject_id, _student(auth).id, payload)


@router.post(
    "/subjects/{subject_id}/subdivisions",
    response_model=schemas.SubdivisionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_subject_subdivision(
    subject_id: UUID,
    payload: schemas.SubdivisionCreate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.create_subdivision(db, subject_id, _student(auth).id, payload)


@router.get(
    "/materias/{subject_id}/subdivisiones",
    response_model=list[schemas.SubdivisionNode],
)
def get_materia_subdivisiones(
    subject_id: UUID,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_subdivisions_tree_list(db, subject_id, _student(auth).id)


@router.get(
    "/subjects/{subject_id}/subdivisions",
    response_model=list[schemas.SubdivisionNode],
)
def get_subject_subdivisions(
    subject_id: UUID,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.get_subdivisions_tree_list(db, subject_id, _student(auth).id)


@router.patch("/subdivisions/{subdivision_id}", response_model=schemas.SubdivisionRead)
def patch_subdivision(
    subdivision_id: UUID,
    payload: schemas.SubdivisionUpdate,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    return services.update_subdivision(
        db, subdivision_id, _student(auth).id, payload, not_found_detail="El elemento no existe"
    )


@router.delete("/subdivisions/{subdivision_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subdivision(
    subdivision_id: UUID,
    auth: tuple[Student, Session] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    services.delete_subdivision(db, subdivision_id, _student(auth).id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
