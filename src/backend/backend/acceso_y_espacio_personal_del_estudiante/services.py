from datetime import UTC, datetime

from email_validator import EmailNotValidError, validate_email
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante import schemas
from backend.acceso_y_espacio_personal_del_estudiante.models import (
    Session,
    Student,
    StudentPreferences,
)
from backend.acceso_y_espacio_personal_del_estudiante.security import (
    hash_password,
    hash_token,
    session_expiry,
    utcnow,
    verify_password,
)
from backend.acceso_y_espacio_personal_del_estudiante.utils import log_audit


def normalize_email(email: str) -> str:
    return email.strip().lower()


def get_preferences(db: OrmSession, student_id) -> StudentPreferences:
    prefs = db.get(StudentPreferences, student_id)
    if prefs is None:
        prefs = StudentPreferences(student_id=student_id, theme="claro", language="es", note_format="markdown")
        db.add(prefs)
        db.flush()
    return prefs


def register_student(db: OrmSession, payload: schemas.RegisterRequest) -> Student:
    email = normalize_email(str(payload.email))
    existing = db.query(Student).filter(Student.email == email).first()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El correo ya está en uso")
    full_name = (payload.full_name or "").strip()
    student = Student(
        email=email,
        full_name=full_name,
        password_hash=hash_password(payload.password),
        user_type="estudiante",
    )
    db.add(student)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El correo ya está en uso") from None
    prefs = StudentPreferences(
        student_id=student.id,
        theme="claro",
        language="es",
        note_format="markdown",
    )
    db.add(prefs)
    log_audit(db, student.id, "register", {"email": email})
    db.commit()
    db.refresh(student)
    return student


def authenticate_student(db: OrmSession, email: str, password: str) -> Student:
    normalized = normalize_email(email)
    student = db.query(Student).filter(Student.email == normalized).first()
    if student is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales no válidas")
    if not verify_password(password, student.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales no válidas")
    return student


def create_session(db: OrmSession, student: Student) -> tuple[str, Session]:
    from backend.acceso_y_espacio_personal_del_estudiante.security import (
        generate_session_token,
    )

    raw_token = generate_session_token()
    session = Session(
        student_id=student.id,
        token_hash=hash_token(raw_token),
        expires_at=session_expiry(),
    )
    db.add(session)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No se pudo iniciar la sesión") from None
    log_audit(db, student.id, "login", {"session_id": str(session.id)})
    db.commit()
    db.refresh(session)
    return raw_token, session


def revoke_session(db: OrmSession, session: Session) -> None:
    session.revoked_at = utcnow()
    log_audit(db, session.student_id, "logout", {"session_id": str(session.id)})
    db.commit()


def update_profile(
    db: OrmSession, student: Student, payload: schemas.ProfileUpdateRequest
) -> Student:
    fields_set = payload.model_fields_set
    if "email" in fields_set:
        if payload.email is None or not str(payload.email).strip():
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="El correo no es válido")
        try:
            validated_email = validate_email(str(payload.email).strip(), check_deliverability=False)
        except EmailNotValidError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="El correo no es válido"
            ) from None
        new_email = normalize_email(validated_email.normalized)
        duplicate = (
            db.query(Student)
            .filter(Student.email == new_email, Student.id != student.id)
            .first()
        )
        if duplicate is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El correo ya está en uso")
        student.email = new_email
    if "full_name" in fields_set:
        student.full_name = (payload.full_name or "").strip()
    student.updated_at = datetime.now(UTC)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El correo ya está en uso") from None
    log_audit(db, student.id, "profile_update", {"fields": sorted(fields_set)})
    db.commit()
    db.refresh(student)
    return student


def update_preferences(
    db: OrmSession, student_id, payload: schemas.PreferencesUpdateRequest
) -> StudentPreferences:
    prefs = get_preferences(db, student_id)
    for field in payload.model_fields_set:
        value = getattr(payload, field)
        if value is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="El valor no es válido"
            )
        setattr(prefs, field, value)
    log_audit(db, student_id, "preferences_update", {"fields": sorted(payload.model_fields_set)})
    db.commit()
    db.refresh(prefs)
    return prefs


def build_space_summary(db: OrmSession, student: Student) -> schemas.SpaceSummaryOut:
    prefs = db.get(StudentPreferences, student.id)
    if prefs is None:
        prefs_out = schemas.PreferencesOut(theme="claro", language="es", note_format="markdown")
    else:
        prefs_out = schemas.PreferencesOut.model_validate(prefs)
    counts = {"materias": 0, "subdivisiones": 0, "apuntes": 0}
    return schemas.SpaceSummaryOut(
        student_id=student.id,
        email=student.email,
        full_name=student.full_name,
        user_type=student.user_type,
        preferences=prefs_out,
        counts=counts,
        materias=0,
        subdivisiones=0,
        apuntes=0,
    )
