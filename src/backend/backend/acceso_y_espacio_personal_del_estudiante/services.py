from datetime import UTC, datetime

from email_validator import EmailNotValidError, validate_email
from fastapi import HTTPException, status
from sqlalchemy import or_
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


def normalize_username(username: str) -> str:
    return username.strip().lower()


def _duplicate_registration_detail(db: OrmSession, email: str, username: str) -> str:
    if db.query(Student).filter(Student.email == email).first() is not None:
        return "El correo ya está en uso"
    if db.query(Student).filter(Student.username == username).first() is not None:
        return "El nombre de usuario ya está en uso"
    return "El correo ya está en uso"


def _validate_email_or_422(value: str) -> str:
    try:
        validated = validate_email(str(value).strip(), check_deliverability=False)
    except EmailNotValidError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="El correo no es válido"
        ) from None
    return normalize_email(validated.normalized)


def _validate_academic_unit_or_422(value: str | None) -> str:
    normalized = schemas.normalize_academic_unit_value(value)
    if len(normalized) > 50:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="La unidad académica es demasiado larga"
        )
    return normalized


def register_student(db: OrmSession, payload: schemas.RegisterRequest) -> Student:
    email = _validate_email_or_422(str(payload.email))
    username = normalize_username(payload.username)
    if db.query(Student).filter(Student.email == email).first() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El correo ya está en uso")
    if db.query(Student).filter(Student.username == username).first() is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El nombre de usuario ya está en uso")
    full_name = (payload.full_name or "").strip()
    academic_unit = _validate_academic_unit_or_422(payload.academic_unit)
    student = Student(
        email=email,
        username=username,
        academic_unit=academic_unit,
        full_name=full_name,
        password_hash=hash_password(payload.password),
        user_type="estudiante",
    )
    db.add(student)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        detail = _duplicate_registration_detail(db, email, username)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail) from None
    prefs = StudentPreferences(
        student_id=student.id,
        theme="claro",
        language="es",
        note_format="markdown",
    )
    db.add(prefs)
    log_audit(db, student.id, "register", {"email": email, "username": username})
    db.commit()
    db.refresh(student)
    return student


def _derive_setup_username(db: OrmSession, email: str) -> str:
    import re

    local = email.split("@", 1)[0].lower()
    base = re.sub(r"[^a-z0-9_]", "_", local) or "user"
    if len(base) < 3:
        base = f"user_{base}"
    base = base[:30]
    candidate = base
    suffix = 2
    while db.query(Student).filter(Student.username == candidate).first() is not None:
        tail = f"_{suffix}"
        candidate = f"{base[: 30 - len(tail)]}{tail}"
        suffix += 1
    return candidate


def ensure_setup_student(
    db: OrmSession,
    email: str,
    password: str,
    username: str | None = None,
    academic_unit: str = "secundaria",
) -> Student:
    normalized_email = normalize_email(email)
    normalized_unit = _validate_academic_unit_or_422(academic_unit)
    student = db.query(Student).filter(Student.email == normalized_email).first()
    if student is None:
        chosen_username = normalize_username(username) if username else _derive_setup_username(db, normalized_email)
        if db.query(Student).filter(Student.username == chosen_username).first() is not None:
            chosen_username = _derive_setup_username(db, normalized_email)
        student = Student(
            email=normalized_email,
            username=chosen_username,
            academic_unit=normalized_unit,
            full_name="",
            password_hash=hash_password(password),
            user_type="estudiante",
        )
        db.add(student)
        db.flush()
        prefs = StudentPreferences(
            student_id=student.id,
            theme="claro",
            language="es",
            note_format="markdown",
        )
        db.add(prefs)
        log_audit(db, student.id, "register", {"email": normalized_email, "username": chosen_username})
    else:
        student.password_hash = hash_password(password)
        if username:
            candidate = normalize_username(username)
            conflict = (
                db.query(Student)
                .filter(Student.username == candidate, Student.id != student.id)
                .first()
            )
            if conflict is None:
                student.username = candidate
        if normalized_unit:
            student.academic_unit = normalized_unit
        if db.get(StudentPreferences, student.id) is None:
            db.add(StudentPreferences(student_id=student.id, theme="claro", language="es", note_format="markdown"))
    db.commit()
    db.refresh(student)
    return student


def authenticate_student(db: OrmSession, identifier: str, password: str) -> Student:
    normalized = normalize_email(identifier)
    normalized_username = normalize_username(identifier)
    if not normalized or not str(password or "").strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="El identificador y la contraseña son obligatorios",
        )
    student = (
        db.query(Student)
        .filter(or_(Student.email == normalized, Student.username == normalized_username))
        .first()
    )
    if student is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Las credenciales no son válidas")
    if not verify_password(password, student.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Las credenciales no son válidas")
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
    fields_set = payload.model_fields_set - {"student_id"}
    if "email" in fields_set and payload.email is not None and str(payload.email).strip():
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
    if "username" in fields_set:
        if payload.username is None or not str(payload.username).strip():
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="El nombre de usuario no es válido")
        try:
            new_username = schemas.validate_username_value(payload.username)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from None
        duplicate_username = (
            db.query(Student)
            .filter(Student.username == new_username, Student.id != student.id)
            .first()
        )
        if duplicate_username is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El nombre de usuario ya está en uso")
        student.username = new_username
    if "academic_unit" in fields_set:
        student.academic_unit = _validate_academic_unit_or_422(payload.academic_unit)
    if "full_name" in fields_set:
        student.full_name = (payload.full_name or "").strip()
    student.updated_at = datetime.now(UTC)
    attempted_email = student.email
    attempted_username = student.username
    student_id = student.id
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        detail = "El correo ya está en uso"
        if "username" in fields_set and (
            db.query(Student)
            .filter(Student.username == attempted_username, Student.id != student_id)
            .first()
            is not None
        ):
            detail = "El nombre de usuario ya está en uso"
        elif "email" in fields_set and (
            db.query(Student)
            .filter(Student.email == attempted_email, Student.id != student_id)
            .first()
            is not None
        ):
            detail = "El correo ya está en uso"
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail) from None
    log_audit(db, student.id, "profile_update", {"fields": sorted(fields_set)})
    db.commit()
    db.refresh(student)
    return student


def update_preferences(
    db: OrmSession, student_id, payload: schemas.PreferencesUpdateRequest
) -> StudentPreferences:
    prefs = get_preferences(db, student_id)
    fields_set = payload.model_fields_set - {"student_id"}
    for field in fields_set:
        value = getattr(payload, field)
        if value is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="El valor no es válido"
            )
        setattr(prefs, field, value)
    log_audit(db, student_id, "preferences_update", {"fields": sorted(fields_set)})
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
        username=student.username,
        academic_unit=student.academic_unit,
        full_name=student.full_name,
        user_type=student.user_type,
        preferences=prefs_out,
        counts=counts,
        materias=0,
        subdivisiones=0,
        apuntes=0,
    )
