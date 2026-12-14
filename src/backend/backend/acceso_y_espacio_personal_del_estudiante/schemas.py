from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


class RegisterRequest(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=200)

    @field_validator("password", mode="before")
    @classmethod
    def validate_password_present(cls, value):
        if value is None:
            raise ValueError("La contraseña es obligatoria")
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("La contraseña es obligatoria")
        if isinstance(value, str) and len(value) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return value

    @field_validator("full_name", mode="before")
    @classmethod
    def normalize_full_name(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            return value.strip()
        return value


class LoginRequest(BaseModel):
    email: str = Field(default="", max_length=254)
    password: str = Field(default="", max_length=128)

    @model_validator(mode="after")
    def validate_required_fields(self):
        if not self.email.strip() or not self.password.strip():
            raise ValueError("Correo y contraseña son obligatorios")
        return self


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    full_name: str
    user_type: str
    created_at: datetime


class ProfileUpdateRequest(BaseModel):
    email: str | None = Field(default=None, max_length=254)
    full_name: str | None = Field(default=None, max_length=200)

    @field_validator("full_name", mode="before")
    @classmethod
    def normalize_full_name(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            return value.strip()
        return value


class PreferencesOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    theme: str
    language: str
    note_format: str


class PreferencesUpdateRequest(BaseModel):
    theme: Literal["claro", "oscuro"] | None = None
    language: Literal["es", "en"] | None = None
    note_format: Literal["texto", "markdown"] | None = None


class SessionOut(BaseModel):
    student_id: UUID
    email: str
    full_name: str
    user_type: str
    expires_at: datetime


class SpaceSummaryOut(BaseModel):
    student_id: UUID
    email: str
    full_name: str
    user_type: str
    preferences: PreferencesOut
    counts: dict[str, int]
    materias: int = 0
    subdivisiones: int = 0
    apuntes: int = 0
