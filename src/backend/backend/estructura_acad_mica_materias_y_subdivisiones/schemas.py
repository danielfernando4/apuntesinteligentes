from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

PREDEFINED_CRITERIA = ("capitulos", "unidades", "meses", "subtemas")


def is_predefined_criterion(value: str) -> bool:
    return value in PREDEFINED_CRITERIA


def normalize_criterion_value(value: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError("El criterio de subdivisión es obligatorio")
    if len(normalized) > 200:
        raise ValueError("El criterio de subdivisión es demasiado largo")
    if is_predefined_criterion(normalized):
        return normalized
    return normalized


class SubjectCreate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    name: str = Field(max_length=200)

    @model_validator(mode="before")
    @classmethod
    def accept_spanish_key(cls, data):
        if isinstance(data, dict) and "name" not in data and "nombre" in data:
            return {**data, "name": data["nombre"]}
        return data

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("El nombre de la materia es obligatorio")
        normalized = value.strip()
        if len(normalized) > 200:
            raise ValueError("El nombre de la materia es demasiado largo")
        return normalized


class SubjectUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    name: str | None = Field(default=None)
    subdivision_criterion: str | None = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def accept_spanish_keys(cls, data):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        if "name" not in normalized and "nombre" in normalized:
            normalized["name"] = normalized["nombre"]
        if "subdivision_criterion" not in normalized and "criterio_subdivision" in normalized:
            normalized["subdivision_criterion"] = normalized["criterio_subdivision"]
        return normalized

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("El nombre es obligatorio")  # noqa: TRY004
        if value.strip() == "":
            raise ValueError("El nombre es obligatorio")
        normalized = value.strip()
        if len(normalized) > 200:
            raise ValueError("El nombre es demasiado largo")
        return normalized

    @field_validator("subdivision_criterion", mode="before")
    @classmethod
    def normalize_criterion(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("El criterio de subdivisión no es válido")  # noqa: TRY004
        normalized = value.strip()
        if normalized == "":
            return None
        return normalize_criterion_value(normalized)


class SubjectCriterionUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    subdivision_criterion: str

    @model_validator(mode="before")
    @classmethod
    def accept_spanish_key(cls, data):
        if isinstance(data, dict) and "subdivision_criterion" not in data:
            for key in ("criterio_subdivision", "criterion"):
                if key in data:
                    return {**data, "subdivision_criterion": data[key]}
        return data

    @field_validator("subdivision_criterion", mode="before")
    @classmethod
    def validate_criterion(cls, value):
        if not isinstance(value, str):
            raise ValueError("El criterio de subdivisión es obligatorio")  # noqa: TRY004
        normalized = value.strip()
        if not normalized:
            raise ValueError("El criterio de subdivisión es obligatorio")
        return normalize_criterion_value(normalized)


class SubdivisionCreate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    name: str = Field(max_length=200)
    parent_id: UUID | None = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def accept_spanish_keys(cls, data):
        if not isinstance(data, dict):
            return data
        normalized = dict(data)
        if "name" not in normalized and "nombre" in normalized:
            normalized["name"] = normalized["nombre"]
        if "parent_id" not in normalized and "padre_id" in normalized:
            normalized["parent_id"] = normalized["padre_id"]
        return normalized

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("El nombre de la subdivisión es obligatorio")
        normalized = value.strip()
        if len(normalized) > 200:
            raise ValueError("El nombre de la subdivisión es demasiado largo")
        return normalized


class SubdivisionUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    name: str | None = Field(default=None)

    @model_validator(mode="before")
    @classmethod
    def accept_spanish_key(cls, data):
        if isinstance(data, dict) and "name" not in data and "nombre" in data:
            return {**data, "name": data["nombre"]}
        return data

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("El nombre es obligatorio")  # noqa: TRY004
        if value.strip() == "":
            raise ValueError("El nombre es obligatorio")
        normalized = value.strip()
        if len(normalized) > 200:
            raise ValueError("El nombre es demasiado largo")
        return normalized


class ReorderRequest(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    ids: list[UUID]

    @model_validator(mode="before")
    @classmethod
    def accept_spanish_key(cls, data):
        if isinstance(data, dict) and "ids" not in data:
            for key in ("orden", "order"):
                if key in data:
                    return {**data, "ids": data[key]}
        return data

    @field_validator("ids", mode="before")
    @classmethod
    def validate_ids(cls, value):
        if not isinstance(value, list) or len(value) == 0:
            raise ValueError("El orden proporcionado no es válido")
        return value

    @model_validator(mode="after")
    def validate_unique(self):
        if len(set(self.ids)) != len(self.ids):
            raise ValueError("El orden proporcionado no es válido")
        return self


class SubjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    student_id: UUID | None = None
    nombre: str
    criterio_subdivision: str | None = None
    orden: int
    creada_en: datetime
    actualizada_en: datetime | None = None
    name: str | None = None
    subdivision_criterion: str | None = None
    position: int | None = None
    created_at: datetime | None = None

    @model_validator(mode="after")
    def populate_aliases(self):
        if self.name is None:
            self.name = self.nombre
        if self.subdivision_criterion is None:
            self.subdivision_criterion = self.criterio_subdivision
        if self.position is None:
            self.position = self.orden
        if self.created_at is None:
            self.created_at = self.creada_en
        return self


class SubdivisionNode(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nombre: str
    materia_id: UUID | None = None
    subject_id: UUID | None = None
    padre_id: UUID | None = None
    parent_id: UUID | None = None
    orden: int = 0
    position: int | None = None
    children: list["SubdivisionNode"] = Field(default_factory=list)
    name: str | None = None

    @model_validator(mode="after")
    def populate_aliases(self):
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
        if self.name is None:
            self.name = self.nombre
        return self


class SubdivisionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nombre: str
    materia_id: UUID
    subject_id: UUID | None = None
    padre_id: UUID | None = None
    parent_id: UUID | None = None
    orden: int
    position: int | None = None
    name: str | None = None

    @model_validator(mode="after")
    def populate_aliases(self):
        if self.subject_id is None:
            self.subject_id = self.materia_id
        if self.parent_id is None:
            self.parent_id = self.padre_id
        if self.padre_id is None:
            self.padre_id = self.parent_id
        if self.position is None:
            self.position = self.orden
        if self.name is None:
            self.name = self.nombre
        return self


class SubjectDetail(SubjectRead):
    subdivisions: list[SubdivisionNode] = Field(default_factory=list)
    subdivisiones: list[SubdivisionNode] = Field(default_factory=list)

    @model_validator(mode="after")
    def sync_subdivision_aliases(self):
        if not self.subdivisions and self.subdivisiones:
            self.subdivisions = self.subdivisiones
        if not self.subdivisiones and self.subdivisions:
            self.subdivisiones = self.subdivisions
        return self


class SubdivisionListOut(BaseModel):
    subject_id: UUID
    subdivisions: list[SubdivisionNode] = Field(default_factory=list)
