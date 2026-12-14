from uuid import UUID

from sqlalchemy.orm import Session as OrmSession

from backend.acceso_y_espacio_personal_del_estudiante.models import AuditLog


def log_audit(db: OrmSession, student_id: UUID | None, action: str, metadata: dict | None = None) -> None:
    db.add(AuditLog(student_id=student_id, action=action, audit_metadata=metadata or {}))
