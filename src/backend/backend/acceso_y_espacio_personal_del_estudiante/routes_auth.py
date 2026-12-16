from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante import schemas, services
from backend.acceso_y_espacio_personal_del_estudiante.models import Session, Student
from backend.acceso_y_espacio_personal_del_estudiante.security import (
    cookie_security,
    get_current_auth,
    get_session_for_logout,
)
from backend.database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])
setup_router = APIRouter(tags=["setup"])


def _set_session_cookie(request, response: Response, token: str) -> None:
    secure, samesite = cookie_security(request)
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=secure,
        samesite=samesite,
        path="/",
        max_age=60 * 60 * 24,
    )


def _clear_session_cookie(request, response: Response) -> None:
    secure, samesite = cookie_security(request)
    response.delete_cookie(
        key="session_token",
        path="/",
        httponly=True,
        secure=secure,
        samesite=samesite,
    )


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=schemas.StudentOut)
@router.post("/registro", status_code=status.HTTP_201_CREATED, response_model=schemas.StudentOut, include_in_schema=False)
def register(payload: schemas.RegisterRequest, db: OrmSession = Depends(get_db)):
    student = services.register_student(db, payload)
    return student


@router.post("/login", response_model=schemas.SessionOut)
def login(
    request: Request,
    response: Response,
    payload: schemas.LoginRequest,
    db: OrmSession = Depends(get_db),
):
    student = services.authenticate_student(db, payload.identifier, payload.password)
    raw_token, session = services.create_session(db, student)
    _set_session_cookie(request, response, raw_token)
    return schemas.SessionOut(
        student_id=student.id,
        email=student.email,
        username=student.username,
        academic_unit=student.academic_unit,
        full_name=student.full_name,
        user_type=student.user_type,
        expires_at=session.expires_at,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    current: tuple[Student, Session] = Depends(get_session_for_logout),
    db: OrmSession = Depends(get_db),
):
    _, session = current
    if session.revoked_at is None:
        services.revoke_session(db, session)
    _clear_session_cookie(request, response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.get("/me", response_model=schemas.SessionOut)
@router.get("/sesion", response_model=schemas.SessionOut, include_in_schema=False)
def current_session(current: tuple[Student, Session] = Depends(get_current_auth)):
    student, session = current
    return schemas.SessionOut(
        student_id=student.id,
        email=student.email,
        username=student.username,
        academic_unit=student.academic_unit,
        full_name=student.full_name,
        user_type=student.user_type,
        expires_at=session.expires_at,
    )


@setup_router.post("/setup", status_code=status.HTTP_201_CREATED, response_model=schemas.StudentOut)
def setup_seed_account(
    request: Request,
    response: Response,
    payload: schemas.SetupRequest,
    db: OrmSession = Depends(get_db),
):
    if db.query(Student).first() is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="La configuración inicial ya fue completada",
        )
    student = services.ensure_setup_student(
        db,
        str(payload.email),
        payload.password,
        payload.username,
        payload.academic_unit,
    )
    raw_token, _ = services.create_session(db, student)
    _set_session_cookie(request, response, raw_token)
    return student
