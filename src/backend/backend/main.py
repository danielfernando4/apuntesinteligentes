import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.acceso_y_espacio_personal_del_estudiante.routes import (
    router as acceso_y_espacio_personal_del_estudiante_router,
)
from backend.acceso_y_espacio_personal_del_estudiante.routes_auth import (
    router as auth_root_router,
)
from backend.acceso_y_espacio_personal_del_estudiante.routes_auth import setup_router

app = FastAPI(title="ApuntesInteligentes")

origins = [o.strip() for o in os.getenv("BACKEND_CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",") if o.strip()]
origin_regex = os.getenv("BACKEND_CORS_ORIGIN_REGEX", "").strip() or None
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=origin_regex,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


def _spanish_validation_detail(request: Request, exc: RequestValidationError) -> str:
    errors = exc.errors()
    path = request.url.path.rstrip("/")
    is_login = path.endswith("/auth/login")
    if not errors:
        return "Los datos proporcionados no son válidos"
    if is_login:
        for err in errors:
            loc = err.get("loc", [])
            field = str(loc[-1]) if loc else ""
            raw = err.get("input")
            if field in {"identifier", "email", "password"} and (
                raw is None or (isinstance(raw, str) and raw.strip() == "")
            ):
                return "El identificador y la contraseña son obligatorios"
            if err.get("type") == "missing" and field in {"identifier", "email", "password"}:
                return "El identificador y la contraseña son obligatorios"
        return "El identificador y la contraseña son obligatorios"
    first = errors[0]
    loc = first.get("loc", [])
    field = str(loc[-1]) if loc else ""
    err_type = str(first.get("type", ""))
    msg = str(first.get("msg", ""))
    if msg.startswith("Value error, "):
        return msg[len("Value error, "):]
    if field == "username" or "username" in err_type:
        return "El nombre de usuario no es válido"
    if field == "academic_unit" or "academic_unit" in err_type:
        if err_type == "string_too_long":
            return "La unidad académica es demasiado larga"
        return "Los datos proporcionados no son válidos"
    if field == "email" or "email" in err_type:
        return "El correo no es válido"
    if field in {"theme", "language", "note_format"} or err_type == "literal_error":
        return "El valor no es válido"
    if field == "password":
        if err_type == "string_too_short":
            return "La contraseña debe tener al menos 8 caracteres"
        return "La contraseña es obligatoria"
    if err_type == "missing":
        if field == "email":
            return "El correo es obligatorio"
        if field == "full_name":
            return "El nombre es obligatorio"
        return f"El campo {field} es obligatorio"
    if err_type == "string_too_short":
        return f"El campo {field} es demasiado corto"
    if err_type == "string_too_long":
        return f"El campo {field} es demasiado largo"
    return "Los datos proporcionados no son válidos"


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": _spanish_validation_detail(request, exc)},
    )


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(setup_router)
app.include_router(auth_root_router, include_in_schema=False)


app.include_router(
    acceso_y_espacio_personal_del_estudiante_router,
    prefix="/api/acceso_y_espacio_personal_del_estudiante",
    tags=["Acceso y Espacio Personal del Estudiante"],
)
