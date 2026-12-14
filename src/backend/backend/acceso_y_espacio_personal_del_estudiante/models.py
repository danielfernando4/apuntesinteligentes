import uuid
from datetime import UTC, datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        sa.CheckConstraint("user_type = 'estudiante'", name="ck_students_user_type_estudiante"),
    )

    id: Mapped[uuid.UUID] = mapped_column(sa.Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(sa.String(254), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(sa.String(30), unique=True, index=True, nullable=False)
    academic_unit: Mapped[str | None] = mapped_column(sa.String(50), nullable=True)
    full_name: Mapped[str] = mapped_column(sa.String(200), nullable=False, default="")
    password_hash: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    user_type: Mapped[str] = mapped_column(sa.String(20), nullable=False, default="estudiante")
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    sessions: Mapped[list["Session"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    preferences: Mapped["StudentPreferences | None"] = relationship(
        back_populates="student", uselist=False, cascade="all, delete-orphan"
    )


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[uuid.UUID] = mapped_column(sa.Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True), sa.ForeignKey("students.id", ondelete="CASCADE", name="fk_sessions_student_id_students"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(sa.String(64), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    student: Mapped[Student] = relationship(back_populates="sessions")


class StudentPreferences(Base):
    __tablename__ = "student_preferences"

    student_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("students.id", ondelete="CASCADE", name="fk_student_preferences_student_id_students"),
        primary_key=True,
        nullable=False,
    )
    theme: Mapped[str] = mapped_column(sa.String(20), nullable=False, default="claro")
    language: Mapped[str] = mapped_column(sa.String(10), nullable=False, default="es")
    note_format: Mapped[str] = mapped_column(sa.String(20), nullable=False, default="markdown")

    student: Mapped[Student] = relationship(back_populates="preferences")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(sa.Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID | None] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("students.id", ondelete="SET NULL", name="fk_audit_logs_student_id_students"),
        nullable=True,
        index=True,
    )
    action: Mapped[str] = mapped_column(sa.String(50), nullable=False)
    audit_metadata: Mapped[dict | None] = mapped_column("metadata", sa.JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
