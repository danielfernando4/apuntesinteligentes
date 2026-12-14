from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante import schemas, services
from backend.acceso_y_espacio_personal_del_estudiante.models import Student
from backend.acceso_y_espacio_personal_del_estudiante.security import (
    get_current_auth,
    require_self,
)
from backend.database import get_db

router = APIRouter(tags=["profile"])


@router.get("/profile", response_model=schemas.StudentOut)
@router.get("/perfil", response_model=schemas.StudentOut, include_in_schema=False)
def get_profile(current: tuple[Student, object] = Depends(get_current_auth)):
    student, _ = current
    return student


@router.get("/profile/{student_id}", response_model=schemas.StudentOut)
def get_profile_by_id(
    student_id: str,
    current: tuple[Student, object] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    student, _ = current
    require_self(student_id, student)
    found = db.get(Student, UUID(str(student_id)))
    if found is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perfil no encontrado")
    return found


@router.patch("/perfil", response_model=schemas.StudentOut)
@router.patch("/profile", response_model=schemas.StudentOut, include_in_schema=False)
def update_profile(
    payload: schemas.ProfileUpdateRequest,
    current: tuple[Student, object] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    student, _ = current
    require_self(payload.student_id or student.id, student)
    return services.update_profile(db, student, payload)


@router.get("/preferencias", response_model=schemas.PreferencesOut)
@router.get("/preferences", response_model=schemas.PreferencesOut, include_in_schema=False)
def get_preferences(
    current: tuple[Student, object] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    student, _ = current
    prefs = db.get(services.StudentPreferences, student.id)
    if prefs is None:
        return schemas.PreferencesOut(theme="claro", language="es", note_format="markdown")
    return prefs


@router.get("/preferencias/{student_id}", response_model=schemas.PreferencesOut)
def get_preferences_by_id(
    student_id: str,
    current: tuple[Student, object] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    student, _ = current
    require_self(student_id, student)
    found = db.get(Student, UUID(str(student_id)))
    if found is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Preferencias no encontradas")
    prefs = db.get(services.StudentPreferences, found.id)
    if prefs is None:
        return schemas.PreferencesOut(theme="claro", language="es", note_format="markdown")
    return prefs


@router.patch("/preferencias", response_model=schemas.PreferencesOut)
@router.patch("/preferences", response_model=schemas.PreferencesOut, include_in_schema=False)
def update_preferences(
    payload: schemas.PreferencesUpdateRequest,
    current: tuple[Student, object] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    student, _ = current
    require_self(payload.student_id or student.id, student)
    return services.update_preferences(db, student.id, payload)


@router.get("/espacio", response_model=schemas.SpaceSummaryOut)
def get_space(
    current: tuple[Student, object] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    student, _ = current
    return services.build_space_summary(db, student)


@router.get("/espacio/{student_id}", response_model=schemas.SpaceSummaryOut)
def get_space_by_id(
    student_id: str,
    current: tuple[Student, object] = Depends(get_current_auth),
    db: OrmSession = Depends(get_db),
):
    student, _ = current
    require_self(student_id, student)
    found = db.get(Student, UUID(str(student_id)))
    if found is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recurso no encontrado")
    return services.build_space_summary(db, found)
