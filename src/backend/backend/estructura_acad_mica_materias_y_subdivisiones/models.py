import uuid
from datetime import UTC, datetime

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym

from backend.database import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


class Subject(Base):
    __tablename__ = "subjects"
    __table_args__ = (
        sa.Index("ix_subjects_student_id_position", "student_id", "position"),
    )

    id: Mapped[uuid.UUID] = mapped_column(sa.Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("students.id", ondelete="CASCADE", name="fk_subjects_student_id_students"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(sa.String(200), nullable=False)
    subdivision_criterion: Mapped[str | None] = mapped_column(sa.String(200), nullable=True)
    position: Mapped[int] = mapped_column(sa.Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    subdivisions: Mapped[list["Subdivision"]] = relationship(
        back_populates="subject",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    nombre = synonym("name")
    criterio_subdivision = synonym("subdivision_criterion")
    orden = synonym("position")
    creada_en = synonym("created_at")
    actualizada_en = synonym("updated_at")


class Subdivision(Base):
    __tablename__ = "subdivisions"
    __table_args__ = (
        sa.Index("ix_subdivisions_subject_id_parent_id", "subject_id", "parent_id"),
        sa.Index("ix_subdivisions_student_id_position", "student_id", "position"),
    )

    id: Mapped[uuid.UUID] = mapped_column(sa.Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subject_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("subjects.id", ondelete="CASCADE", name="fk_subdivisions_subject_id_subjects"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("students.id", ondelete="CASCADE", name="fk_subdivisions_student_id_students"),
        nullable=False,
        index=True,
    )
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        sa.Uuid(as_uuid=True),
        sa.ForeignKey("subdivisions.id", ondelete="CASCADE", name="fk_subdivisions_parent_id_subdivisions"),
        nullable=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(sa.String(200), nullable=False)
    position: Mapped[int] = mapped_column(sa.Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    subject: Mapped[Subject] = relationship(back_populates="subdivisions")
    parent: Mapped["Subdivision | None"] = relationship(
        "Subdivision",
        remote_side="Subdivision.id",
        back_populates="children",
    )
    children: Mapped[list["Subdivision"]] = relationship(
        "Subdivision",
        back_populates="parent",
        cascade="all, delete-orphan",
        single_parent=True,
        passive_deletes=True,
    )

    nombre = synonym("name")
    materia_id = synonym("subject_id")
    padre_id = synonym("parent_id")
    orden = synonym("position")
    creada_en = synonym("created_at")
    actualizada_en = synonym("updated_at")
