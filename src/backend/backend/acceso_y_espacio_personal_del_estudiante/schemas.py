from datetime import datetime
from typing import Literal
from uuid import UUID

from email_validator import EmailNotValidError, validate_email
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

USERNAME_PATTERN = r"^[A-Za-z0-9_]{3,30}$"


def normalize_username_value(value: str | None) -> str:
    return (value or "").strip().lower()


def validate_username_value(value: str | None) -> str:
    import re

    normalized = normalize_username_value(value)
    if not normalized or not re.fullmatch(USERNAME_PATTERN, normalized):
        raise ValueError("El nombre de usuario no es válido")
    return normalized


def normalize_academic_unit_value(value: str | None) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return ""


class RegisterRequest(BaseModel):
    email: EmailStr = Field(max_length=254)
    username: str = Field(max_length=30)
    password: str = Field(min_length=8, max_length=128)
    academic_unit: str = Field(default="", max_length=50)
    full_name: str | None = Field(default=None, max_length=200)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email_input(cls, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("El correo no es válido")
        return value.strip().lower()

    @field_validator("username", mode="before")
    @classmethod
    def validate_username(cls, value):
        return validate_username_value(value if isinstance(value, str) else None)

    @field_validator("academic_unit", mode="before")
    @classmethod
    def normalize_academic_unit(cls, value):
        return normalize_academic_unit_value(value if isinstance(value, str) else None)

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
    identifier: str = Field(default="", max_length=254)
    email: str | None = Field(default=None, max_length=254)
    password: str = Field(default="", max_length=128)

    @field_validator("identifier", "email", "password", mode="before")
    @classmethod
    def coerce_login_text(cls, value):
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        raise ValueError("El identificador y la contraseña son obligatorios")

    @model_validator(mode="after")
    def validate_required_fields(self):
        identifier = self.identifier if isinstance(self.identifier, str) else ""
        email = self.email if isinstance(self.email, str) else ""
        password = self.password if isinstance(self.password, str) else ""
        resolved = identifier.strip() or email.strip()
        if not resolved or not password.strip():
            raise ValueError("El identificador y la contraseña son obligatorios")
        self.identifier = resolved
        self.password = password
        return self


class SetupRequest(BaseModel):
    email: EmailStr = Field(max_length=254)
    password: str = Field(min_length=8, max_length=128)
    username: str | None = Field(default=None, max_length=30)
    academic_unit: str = Field(default="secundaria", max_length=50)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_setup_email(cls, value):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("El correo no es válido")
        return value.strip().lower()

    @field_validator("username", mode="before")
    @classmethod
    def validate_setup_username(cls, value):
        if value is None:
            return None
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("El nombre de usuario no es válido")
        return validate_username_value(value)

    @field_validator("academic_unit", mode="before")
    @classmethod
    def normalize_setup_academic_unit(cls, value):
        return normalize_academic_unit_value(value if isinstance(value, str) else None)


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    username: str
    academic_unit: str
    full_name: str
    user_type: str
    created_at: datetime


class ProfileUpdateRequest(BaseModel):
    student_id: UUID | None = None
    email: str | None = Field(default=None, max_length=254)
    username: str | None = Field(default=None, max_length=30)
    academic_unit: str | None = Field(default=None, max_length=50)
    full_name: str | None = Field(default=None, max_length=200)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email_field(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            return value
        normalized = value.strip().lower()
        if normalized == "":
            return ""
        try:
            validated = validate_email(normalized, check_deliverability=False)
        except EmailNotValidError:
            raise ValueError("El correo no es válido") from None
        return validated.normalized.lower()

    @field_validator("username", mode="before")
    @classmethod
    def validate_username_field(cls, value):
        if value is None:
            return None
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("El nombre de usuario no es válido")
        return validate_username_value(value)

    @field_validator("academic_unit", mode="before")
    @classmethod
    def normalize_academic_unit_field(cls, value):
        if value is None:
            return None
        return normalize_academic_unit_value(value if isinstance(value, str) else None)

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
    student_id: UUID | None = None
    theme: Literal["claro", "oscuro"] | None = None
    language: Literal["es", "en"] | None = None
    note_format: Literal["texto", "markdown"] | None = None


class SessionOut(BaseModel):
    student_id: UUID
    email: str
    username: str
    academic_unit: str
    full_name: str
    user_type: str
    expires_at: datetime


class SpaceSummaryOut(BaseModel):
    student_id: UUID
    email: str
    username: str
    academic_unit: str
    full_name: str
    user_type: str
    preferences: PreferencesOut
    counts: dict[str, int]
    materias: int = 0
    subdivisiones: int = 0
    apuntes: int = 0
