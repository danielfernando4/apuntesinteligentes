import hashlib
import hmac
import os
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante.models import Session, Student
from backend.database import get_db

SESSION_TTL_HOURS = 24


def _scrypt_n() -> int:
    testing = os.environ.get("TESTING")
    env = os.environ.get("ENVIRONMENT", "").lower()
    if testing == "1" or env in {"test", "testing"}:
        return 2**10
    return 2**14


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    n = _scrypt_n()
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=8, p=1, dklen=32)
    return f"scrypt${n}$8$1${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, n_raw, r_raw, p_raw, salt_hex, hash_hex = stored_hash.split("$")
        if scheme != "scrypt":
            return False
        n = int(n_raw)
        r = int(r_raw)
        p = int(p_raw)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, AttributeError):
        return False
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=len(expected))
    return hmac.compare_digest(derived, expected)


def generate_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def utcnow() -> datetime:
    return datetime.now(UTC)


def session_expiry() -> datetime:
    return utcnow() + timedelta(hours=SESSION_TTL_HOURS)


def cookie_security(request: Request) -> tuple[bool, str]:
    env = os.environ.get("ENVIRONMENT", "").lower()
    secure = env == "production" or request.url.scheme == "https"
    samesite = "none" if secure else "lax"
    return secure, samesite


def extract_token(request: Request) -> str | None:
    token = request.cookies.get("session_token")
    if token:
        return token
    auth = request.headers.get("Authorization")
    if auth and auth.lower().startswith("bearer "):
        return auth[7:].strip() or None
    return None


def _load_session(request: Request, db: OrmSession) -> tuple[Student, Session, str | None]:
    token = extract_token(request)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe autenticarse")
    token_hash = hash_token(token)
    session = db.query(Session).filter(Session.token_hash == token_hash).first()
    if session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión nuevamente")
    now = utcnow()
    session_expires = session.expires_at
    if session_expires.tzinfo is None:
        session_expires = session_expires.replace(tzinfo=UTC)
    if session.revoked_at is not None or session_expires <= now:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión nuevamente")
    student = db.get(Student, session.student_id)
    if student is None or student.user_type != "estudiante":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión nuevamente")
    return student, session, token


def get_current_auth(request: Request, db: OrmSession = Depends(get_db)) -> tuple[Student, Session]:
    student, session, _ = _load_session(request, db)
    return student, session


def get_current_session(request: Request, db: OrmSession = Depends(get_db)) -> tuple[Student, Session]:
    token = extract_token(request)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión")
    token_hash = hash_token(token)
    session = db.query(Session).filter(Session.token_hash == token_hash).first()
    if session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión")
    student = db.get(Student, session.student_id)
    if student is None or student.user_type != "estudiante":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión")
    if session.revoked_at is not None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión")
    session_expires = session.expires_at
    if session_expires.tzinfo is None:
        session_expires = session_expires.replace(tzinfo=UTC)
    if session_expires <= utcnow():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Debe iniciar sesión")
    return student, session


def require_self(student_id: UUID | str, current: Student) -> None:
    try:
        target = student_id if isinstance(student_id, UUID) else UUID(str(student_id))
    except (ValueError, AttributeError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado: no tienes permiso para acceder a esos datos",
        ) from None
    if target != current.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado: no tienes permiso para acceder a esos datos",
        )
