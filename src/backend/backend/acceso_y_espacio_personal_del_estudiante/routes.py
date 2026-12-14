from fastapi import APIRouter

from backend.acceso_y_espacio_personal_del_estudiante.routes_auth import (
    router as auth_router,
)
from backend.acceso_y_espacio_personal_del_estudiante.routes_auth import (
    setup_router,
)
from backend.acceso_y_espacio_personal_del_estudiante.routes_profile import (
    router as profile_router,
)

router = APIRouter()
router.include_router(auth_router)
router.include_router(profile_router)
router.include_router(setup_router)
