import uuid
from datetime import UTC, datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class Note(Base):
    __tablename__ = "notes"
    __table_args__ = (
        sa.Index(
            "ix_notes_student_subject_subdivision",
            "student_id",
            "subject_id",
            "subdivision_id",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey(
            "students.id", ondelete="CASCADE", name="fk_notes_student_id_students"
        ),
        nullable=False,
        index=True,
    )
    subject_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey(
            "subjects.id", ondelete="CASCADE", name="fk_notes_subject_id_subjects"
        ),
        nullable=False,
        index=True,
    )
    subdivision_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey(
            "subdivisions.id",
            ondelete="CASCADE",
            name="fk_notes_subdivision_id_subdivisions",
        ),
        nullable=False,
        index=True,
    )
    titulo: Mapped[str] = mapped_column(sa.Text, nullable=False)
    contenido: Mapped[str] = mapped_column(sa.Text, nullable=False)
    creado_en: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, server_default=sa.func.now()
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        nullable=False,
        default=utcnow,
        onupdate=utcnow,
        server_default=sa.func.now(),
    )

    materia_id = sa.orm.synonym("subject_id")
    title = sa.orm.synonym("titulo")
    content = sa.orm.synonym("contenido")
    created_at = sa.orm.synonym("creado_en")
    updated_at = sa.orm.synonym("actualizado_en")
