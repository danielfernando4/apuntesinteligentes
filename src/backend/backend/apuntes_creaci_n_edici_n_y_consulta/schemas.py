from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

TITLE_REQUIRED = "El título del apunte es obligatorio"
CONTENT_REQUIRED = "El contenido del apunte es obligatorio"
SUBJECT_REQUIRED = "La materia es obligatoria"
SUBDIVISION_REQUIRED = "La subdivisión es obligatoria"


def _validate_required_text(value, message: str) -> str:
    if not isinstance(value, str):
        raise ValueError(message)  # noqa: TRY004
    normalized = value.strip()
    if not normalized:
        raise ValueError(message)
    return normalized


def _coerce_optional_uuid(value):
    if value is None:
        return None
    if isinstance(value, UUID):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if stripped == "":
            return None
        try:
            return UUID(stripped)
        except ValueError:
            return value
    return value


class NoteCreate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    titulo: str = Field(default=None)
    contenido: str = Field(default=None)
    materia_id: UUID | None = Field(default=None)
    subdivision_id: UUID | None = Field(default=None)
    student_id: UUID | None = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def normalize_payload(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Los datos proporcionados no son válidos")  # noqa: TRY004
        normalized = dict(data)
        if "titulo" not in normalized and "title" in normalized:
            normalized["titulo"] = normalized["title"]
        if "contenido" not in normalized and "content" in normalized:
            normalized["contenido"] = normalized["content"]
        if "materia_id" not in normalized and "subject_id" in normalized:
            normalized["materia_id"] = normalized["subject_id"]
        normalized["titulo"] = _validate_required_text(
            normalized.get("titulo"), TITLE_REQUIRED
        )
        normalized["contenido"] = _validate_required_text(
            normalized.get("contenido"), CONTENT_REQUIRED
        )
        raw_subject = normalized.get("materia_id")
        if raw_subject is None or (isinstance(raw_subject, str) and not raw_subject.strip()):
            raise ValueError(SUBJECT_REQUIRED)
        normalized["materia_id"] = _coerce_optional_uuid(raw_subject)
        raw_subdivision = normalized.get("subdivision_id")
        if raw_subdivision is None or (
            isinstance(raw_subdivision, str) and not raw_subdivision.strip()
        ):
            raise ValueError(SUBDIVISION_REQUIRED)
        normalized["subdivision_id"] = _coerce_optional_uuid(raw_subdivision)
        if "student_id" in normalized:
            normalized["student_id"] = _coerce_optional_uuid(normalized.get("student_id"))
        return normalized


class NoteUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    titulo: str | None = Field(default=None)
    contenido: str | None = Field(default=None)
    student_id: UUID | None = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def normalize_payload(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Los datos proporcionados no son válidos")  # noqa: TRY004
        normalized = dict(data)
        if "titulo" not in normalized and "title" in normalized:
            normalized["titulo"] = normalized["title"]
        if "contenido" not in normalized and "content" in normalized:
            normalized["contenido"] = normalized["content"]
        if "titulo" in normalized and normalized["titulo"] is not None:
            normalized["titulo"] = _validate_required_text(
                normalized["titulo"], TITLE_REQUIRED
            )
        if "contenido" in normalized and normalized["contenido"] is not None:
            normalized["contenido"] = _validate_required_text(
                normalized["contenido"], CONTENT_REQUIRED
            )
        if "student_id" in normalized:
            normalized["student_id"] = _coerce_optional_uuid(normalized.get("student_id"))
        return normalized


class NoteLocationUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    materia_id: UUID | None = Field(default=None)
    subdivision_id: UUID | None = Field(default=None)
    subject_id: UUID | None = Field(default=None)
    student_id: UUID | None = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def normalize_payload(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Los datos proporcionados no son válidos")  # noqa: TRY004
        normalized = dict(data)
        if "materia_id" not in normalized and "subject_id" in normalized:
            normalized["materia_id"] = normalized["subject_id"]
        raw_subject = normalized.get("materia_id")
        if raw_subject is None or (isinstance(raw_subject, str) and not raw_subject.strip()):
            raise ValueError(SUBJECT_REQUIRED)
        normalized["materia_id"] = _coerce_optional_uuid(raw_subject)
        raw_subdivision = normalized.get("subdivision_id")
        if raw_subdivision is None or (
            isinstance(raw_subdivision, str) and not raw_subdivision.strip()
        ):
            raise ValueError(SUBDIVISION_REQUIRED)
        normalized["subdivision_id"] = _coerce_optional_uuid(raw_subdivision)
        if "student_id" in normalized:
            normalized["student_id"] = _coerce_optional_uuid(normalized.get("student_id"))
        return normalized


class LocationInfo(BaseModel):
    id: UUID
    nombre: str


class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    student_id: UUID | None = None
    titulo: str
    contenido: str
    materia_id: UUID
    subject_id: UUID | None = None
    subdivision_id: UUID
    subdivision_name: str | None = None
    subject_name: str | None = None
    materia_nombre: str | None = None
    subdivision_nombre: str | None = None
    creado_en: datetime
    actualizado_en: datetime
    created_at: datetime | None = None
    updated_at: datetime | None = None
    materia: LocationInfo | None = None
    subdivision: LocationInfo | None = None

    @model_validator(mode="after")
    def populate_aliases(self):
        if self.subject_id is None:
            self.subject_id = self.materia_id
        if self.created_at is None:
            self.created_at = self.creado_en
        if self.updated_at is None:
            self.updated_at = self.actualizado_en
        if self.subject_name is None:
            self.subject_name = self.materia_nombre
        if self.materia_nombre is None:
            self.materia_nombre = self.subject_name
        if self.subdivision_name is None:
            self.subdivision_name = self.subdivision_nombre
        if self.subdivision_nombre is None:
            self.subdivision_nombre = self.subdivision_name
        if self.materia is None:
            self.materia = LocationInfo(id=self.materia_id, nombre=self.materia_nombre or "")
        if self.subdivision is None:
            self.subdivision = LocationInfo(
                id=self.subdivision_id, nombre=self.subdivision_nombre or ""
            )
        return self


class NoteListOut(BaseModel):
    apuntes: list[NoteOut] = Field(default_factory=list)
    notes: list[NoteOut] = Field(default_factory=list)

    @model_validator(mode="after")
    def sync_aliases(self):
        if not self.apuntes and self.notes:
            self.apuntes = self.notes
        if not self.notes and self.apuntes:
            self.notes = self.apuntes
        return self


class NavigationSubdivisionNode(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    subdivision_id: UUID | None = None
    nombre: str
    name: str | None = None
    materia_id: UUID | None = None
    subject_id: UUID | None = None
    padre_id: UUID | None = None
    parent_id: UUID | None = None
    orden: int = 0
    position: int | None = None
    subdivisiones: list["NavigationSubdivisionNode"] = Field(default_factory=list)
    subdivisions: list["NavigationSubdivisionNode"] = Field(default_factory=list)
    children: list["NavigationSubdivisionNode"] = Field(default_factory=list)
    apuntes: list[NoteOut] = Field(default_factory=list)
    notes: list[NoteOut] = Field(default_factory=list)

    @model_validator(mode="after")
    def sync_aliases(self):
        if self.subdivision_id is None:
            self.subdivision_id = self.id
        if self.name is None:
            self.name = self.nombre
        if self.subject_id is None:
            self.subject_id = self.materia_id
        if self.materia_id is None:
            self.materia_id = self.subject_id
        if self.parent_id is None:
            self.parent_id = self.padre_id
        if self.padre_id is None:
            self.padre_id = self.parent_id
        if self.position is None:
            self.position = self.orden
        if not self.subdivisions and self.subdivisiones:
            self.subdivisions = self.subdivisiones
        if not self.subdivisiones and self.subdivisions:
            self.subdivisiones = self.subdivisions
        if not self.children and self.subdivisiones:
            self.children = self.subdivisiones
        if not self.subdivisiones and self.children:
            self.subdivisiones = self.children
        if not self.subdivisions and self.children:
            self.subdivisions = self.children
        if not self.notes and self.apuntes:
            self.notes = self.apuntes
        if not self.apuntes and self.notes:
            self.apuntes = self.notes
        return self


class NavigationSubjectNode(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    materia_id: UUID | None = None
    subject_id: UUID | None = None
    nombre: str
    name: str | None = None
    criterio_subdivision: str | None = None
    orden: int = 0
    position: int | None = None
    subdivisiones: list[NavigationSubdivisionNode] = Field(default_factory=list)
    subdivisions: list[NavigationSubdivisionNode] = Field(default_factory=list)
    children: list[NavigationSubdivisionNode] = Field(default_factory=list)
    apuntes: list[NoteOut] = Field(default_factory=list)
    notes: list[NoteOut] = Field(default_factory=list)

    @model_validator(mode="after")
    def sync_aliases(self):
        if self.materia_id is None:
            self.materia_id = self.id
        if self.subject_id is None:
            self.subject_id = self.id
        if self.name is None:
            self.name = self.nombre
        if self.position is None:
            self.position = self.orden
        if not self.subdivisions and self.subdivisiones:
            self.subdivisions = self.subdivisiones
        if not self.subdivisiones and self.subdivisions:
            self.subdivisiones = self.subdivisions
        if not self.children and self.subdivisiones:
            self.children = self.subdivisiones
        if not self.subdivisiones and self.children:
            self.subdivisiones = self.children
        if not self.subdivisions and self.children:
            self.subdivisions = self.children
        if not self.notes and self.apuntes:
            self.notes = self.apuntes
        if not self.apuntes and self.notes:
            self.apuntes = self.notes
        return self


class NavigationNode(NavigationSubjectNode):
    pass


class SubjectNotesOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    materia_id: UUID
    subject_id: UUID | None = None
    materia_nombre: str
    subdivisiones: list[NavigationSubdivisionNode] = Field(default_factory=list)
    subdivisions: list[NavigationSubdivisionNode] = Field(default_factory=list)
    children: list[NavigationSubdivisionNode] = Field(default_factory=list)
    apuntes: list[NoteOut] = Field(default_factory=list)
    notes: list[NoteOut] = Field(default_factory=list)

    @model_validator(mode="after")
    def sync_aliases(self):
        if self.subject_id is None:
            self.subject_id = self.materia_id
        if not self.subdivisions and self.subdivisiones:
            self.subdivisions = self.subdivisiones
        if not self.subdivisiones and self.subdivisions:
            self.subdivisiones = self.subdivisions
        if not self.children and self.subdivisiones:
            self.children = self.subdivisiones
        if not self.subdivisiones and self.children:
            self.subdivisiones = self.children
        if not self.subdivisions and self.children:
            self.subdivisions = self.children
        if not self.notes and self.apuntes:
            self.notes = self.apuntes
        if not self.apuntes and self.notes:
            self.apuntes = self.notes
        return self


class SubdivisionNotesOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: UUID
    subdivision_id: UUID | None = None
    nombre: str
    materia_id: UUID
    subject_id: UUID | None = None
    padre_id: UUID | None = None
    parent_id: UUID | None = None
    subdivisiones: list[NavigationSubdivisionNode] = Field(default_factory=list)
    subdivisions: list[NavigationSubdivisionNode] = Field(default_factory=list)
    children: list[NavigationSubdivisionNode] = Field(default_factory=list)
    apuntes: list[NoteOut] = Field(default_factory=list)
    notes: list[NoteOut] = Field(default_factory=list)

    @model_validator(mode="after")
    def sync_aliases(self):
        if self.subdivision_id is None:
            self.subdivision_id = self.id
        if self.subject_id is None:
            self.subject_id = self.materia_id
        if self.parent_id is None:
            self.parent_id = self.padre_id
        if self.padre_id is None:
            self.padre_id = self.parent_id
        if not self.subdivisions and self.subdivisiones:
            self.subdivisions = self.subdivisiones
        if not self.subdivisiones and self.subdivisions:
            self.subdivisiones = self.subdivisions
        if not self.children and self.subdivisiones:
            self.children = self.subdivisiones
        if not self.subdivisiones and self.children:
            self.subdivisiones = self.children
        if not self.subdivisions and self.children:
            self.subdivisions = self.children
        if not self.notes and self.apuntes:
            self.notes = self.apuntes
        if not self.apuntes and self.notes:
            self.apuntes = self.notes
        return self


class NoteSearchOut(NoteListOut):
    pass


class NoteCreateResponse(NoteOut):
    pass


def parse_note_out(
    note,
    subject_name: str | None = None,
    subdivision_name: str | None = None,
) -> NoteOut:
    return NoteOut(
        id=note.id,
        student_id=note.student_id,
        titulo=note.titulo,
        contenido=note.contenido,
        materia_id=note.subject_id,
        subject_id=note.subject_id,
        subdivision_id=note.subdivision_id,
        materia_nombre=subject_name,
        subject_name=subject_name,
        subdivision_nombre=subdivision_name,
        subdivision_name=subdivision_name,
        creado_en=note.creado_en,
        actualizado_en=note.actualizado_en,
        created_at=note.creado_en,
        updated_at=note.actualizado_en,
        materia=LocationInfo(id=note.subject_id, nombre=subject_name or ""),
        subdivision=LocationInfo(id=note.subdivision_id, nombre=subdivision_name or ""),
    )


__all__ = [
    "CONTENT_REQUIRED",
    "SUBDIVISION_REQUIRED",
    "SUBJECT_REQUIRED",
    "TITLE_REQUIRED",
    "LocationInfo",
    "NavigationNode",
    "NavigationSubdivisionNode",
    "NavigationSubjectNode",
    "NoteCreate",
    "NoteCreateResponse",
    "NoteListOut",
    "NoteLocationUpdate",
    "NoteOut",
    "NoteSearchOut",
    "NoteUpdate",
    "SubdivisionNotesOut",
    "SubjectNotesOut",
    "parse_note_out",
]
