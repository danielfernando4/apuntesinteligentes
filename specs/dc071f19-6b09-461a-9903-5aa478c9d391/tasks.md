# Plan de Tareas: Acceso y Espacio Personal del Estudiante

## Phase 1: Infraestructura Base, Configuración y Modelos de Datos

### TASK-01: Modelos SQLAlchemy de identidad, sesión, preferencias y auditoría
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-06, REQ-07, REQ-08
- **Archivo:** `src/backend/backend/acceso_y_espacio_personal_del_estudiante/models.py`
- **Capa:** models
- **Descripción:** Definir `Student` (id UUID PK, email VARCHAR único NOT NULL normalizado lowercase, full_name VARCHAR NOT NULL, password_hash NOT NULL, user_type VARCHAR default `'estudiante'` NOT NULL con CHECK, created_at, updated_at), `Session` (id UUID PK, student_id FK→students.id NOT NULL, token_hash VARCHAR UNIQUE NOT NULL, expires_at NOT NULL, revoked_at nullable, created_at), `StudentPreferences` (student_id PK/FK UNIQUE, theme ENUM `claro|oscuro` default `claro`, language ENUM `es|en` default `es`, note_format ENUM `texto|markdown` default `markdown`), `AuditLog` (id, student_id FK nullable, action VARCHAR, metadata JSON, created_at). Todos heredan de `backend.database.Base`; tipos portables (String, DateTime, Enum nativo SQLAlchemy).
- **Criterio de Aceptación:** `python -c "from backend.acceso_y_espacio_personal_del_estudiante.models import Student, Session, StudentPreferences, AuditLog"` importa sin error y `Base.metadata.tables` contiene las 4 tablas con constraints únicos y FKs.
- **Dependencias:** Ninguna

### TASK-02: Utilidades de seguridad (hash, tokens, dependencia de sesión)
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-08
- **Archivo:** `src/backend/backend/acceso_y_espacio_personal_del_estudiante/security.py`
- **Capa:** utils
- **Descripción:** Implementar `hash_password`/`verify_password` con `passlib[bcrypt]` (o `bcrypt` directo), `generate_session_token()` (secrets.token_urlsafe(32)), `hash_token()` (sha256), `SESSION_TTL_HOURS=24`. Dependencia FastAPI `get_current_session(request, db)` que lee cookie HttpOnly `session_token` (fallback header `Authorization: Bearer`), valida hash en `sessions`, comprueba `revoked_at IS NULL` y `expires_at > now`, devuelve `(student, session)` o lanza 401 con mensaje `"Debes iniciar sesión"`. Dependencia `require_self(student_id, current)` que lanza 403 `"No tienes permiso para acceder a esos datos"` si `student_id != current.id`.
- **Criterio de Aceptación:** Tests unitarios implícitos: `verify_password(hash_password("Abc12345"), "Abc12345") is True`; `get_current_session` con token inexistente/revocado/expirado lanza HTTPException 401.
- **Dependencias:** TASK-01

## Phase 2: Lógica de Negocio, Schemas y Endpoints API

### TASK-03: Schemas Pydantic v2 y helpers de auditoría
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-04, REQ-05, REQ-06, REQ-08
- **Archivo:** `src/backend/backend/acceso_y_espacio_personal_del_estudiante/schemas.py`
- **Capa:** schemas
- **Descripción:** Definir `RegisterRequest` (email: EmailStr, password: str min_length=8, full_name: str min_length=1), `LoginRequest` (email: EmailStr, password: str min_length=1), `StudentOut` (id, email, full_name, user_type, created_at — nunca password_hash), `ProfileUpdateRequest` (email: EmailStr | None, full_name: str | None), `PreferencesOut` y `PreferencesUpdateRequest` con `Literal["claro","oscuro"]`, `Literal["es","en"]`, `Literal["texto","markdown"]`, `SessionOut` (student_id, email, expires_at), `SpaceSummaryOut` (student_id, email, full_name, preferences, counts placeholder). Añadir helper `log_audit(db, student_id, action, metadata)` en `utils.py` del módulo.
- **Criterio de Aceptación:** `StudentOut.model_validate(student_orm)` no incluye `password_hash`; `PreferencesUpdateRequest(theme="azul")` lanza ValidationError.
- **Dependencias:** TASK-01

### TASK-04: Router de autenticación (registro, login, logout, sesión)
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-08
- **Archivo:** `src/backend/backend/acceso_y_espacio_personal_del_estudiante/routes_auth.py`
- **Capa:** routes
- **Descripción:** `APIRouter(prefix="/auth", tags=["auth"])`. `POST /register` (201): valida email único (409 `"El correo ya está en uso"`), normaliza lowercase, hashea password, crea `Student` + `StudentPreferences` por defecto, audita `register`, devuelve `StudentOut`. `POST /login` (200): busca por email lowercase, verifica password; si falla → 401 `"Credenciales no válidas"` (idéntico para email inexistente y password incorrecta); crea `Session` con token aleatorio, guarda hash, setea cookie HttpOnly `session_token` (SameSite=Lax, Secure en prod), audita `login`, devuelve `SessionOut`. `POST /logout` (204): requiere sesión, marca `revoked_at=now()` solo de la sesión actual, borra cookie, audita `logout`. `GET /sesion` (200): devuelve `SessionOut` del estudiante autenticado; 401 sin sesión.
- **Criterio de Aceptación:** Registro devuelve 201 sin `password_hash`; login con email inexistente y con password incorrecta devuelven 401 con body idéntico; logout invalida solo la sesión actual.
- **Dependencias:** TASK-02, TASK-03

### TASK-05: Router de perfil, preferencias y espacio personal
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06, REQ-07
- **Archivo:** `src/backend/backend/acceso_y_espacio_personal_del_estudiante/routes_profile.py`
- **Capa:** routes
- **Descripción:** `APIRouter(tags=["profile"])`. `GET /profile` y `GET /perfil` (alias) → `StudentOut` del autenticado. `GET /profile/{student_id}` → 403 si `student_id != current.id` (antes de buscar existencia), 404 solo si autorizado y no existe. `PATCH /perfil` → actualiza `full_name`/`email` del autenticado; email duplicado → 409; email inválido → 422; actualiza `updated_at`; audita `profile_update`. `GET /preferencias` → `PreferencesOut`; `PATCH /preferencias` → valida Literals (422 si no admitido), persiste, audita `preferences_update`. `GET /espacio` → `SpaceSummaryOut` del autenticado (datos propios + preferencias + contadores placeholder 0). `GET /espacio/{student_id}` → 403 si no coincide, 401 sin sesión.
- **Criterio de Aceptación:** Todos los endpoints devuelven 401 sin cookie; `GET /profile/{otro_id}` devuelve 403; `PATCH /perfil` con email duplicado devuelve 409.
- **Dependencias:** TASK-02, TASK-03

### TASK-06: Registro del router en main.py y CORS
- **Requisito Satisfecho:** REQ-08
- **Archivo:** `src/backend/backend/main.py`
- **Capa:** routes
- **Descripción:** Importar `routes_auth.router` y `routes_profile.router`, incluirlos una sola vez con `prefix="/api/acceso_y_espacio_personal_del_estudiante"`. Mantener `GET /health` funcional y `CORSMiddleware` con `allow_credentials=True` y orígenes desde `FRONTEND_ORIGIN` env (default `http://localhost:5173`). No duplicar prefijos ni crear routers adicionales.
- **Criterio de Aceptación:** `GET /health` → 200; `POST /api/acceso_y_espacio_personal_del_estudiante/auth/register` responde 201 con payload válido; `app.routes` contiene cada router exactamente una vez.
- **Dependencias:** TASK-04, TASK-05

## Phase 3: Interfaz de Usuario y Componentes Frontend

### TASK-07: Cliente API tipado y contexto de sesión
- **Requisito Satisfecho:** REQ-02, REQ-03, REQ-08
- **Archivo:** `src/frontend/src/api/client.ts` y `src/frontend/src/views/acceso_y_espacio_personal_del_estudiante/AuthContext.tsx`
- **Capa:** ui
- **Descripción:** `apiRequest<T>(path, options)` usando `import.meta.env.VITE_API_URL`, `credentials: 'include'`, parseo JSON, lanza `ApiError(status, message)` con mensaje del backend. `AuthContext` con `useAuth()`: estado `{student, loading}`, métodos `login`, `register`, `logout`, `refresh` (llama `GET /auth/sesion` al montar). Nunca usa localStorage para identidad; solo cookie HttpOnly.
- **Criterio de Aceptación:** `apiRequest` no contiene `localhost` ni puertos hardcodeados; `useAuth().refresh()` con 401 deja `student=null`.
- **Dependencias:** TASK-06

### TASK-08: Vistas de registro y login
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-08
- **Archivo:** `src/frontend/src/views/acceso_y_espacio_personal_del_estudiante/RegisterPage.tsx` y `LoginPage.tsx`
- **Capa:** ui
- **Descripción:** `RegisterPage` (ruta `/registro`): inputs `data-testid="registro-email"`, `"registro-password"`, `"registro-nombre"`, botón `"registro-submit"` ("Crear cuenta"), mensaje `"registro-mensaje"`. Valida email y password ≥8 en cliente; consume `POST /auth/register`; en éxito navega a `/login` con mensaje de confirmación; errores 409/422 muestran mensajes en español. `LoginPage` (ruta `/login`): inputs `"login-email"`, `"login-password"`, botón `"login-submit"` ("Iniciar sesión"), mensaje `"login-mensaje"`; 401 muestra `"Credenciales no válidas"`; éxito navega a `/espacio-personal`.
- **Criterio de Aceptación:** Formularios renderizan con testids; submit con credenciales inválidas muestra mensaje único; submit válido navega a la ruta esperada.
- **Dependencias:** TASK-07

### TASK-09: Vistas de espacio personal, perfil y preferencias
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-05, REQ-06, REQ-07
- **Archivo:** `src/frontend/src/views/acceso_y_espacio_personal_del_estudiante/SpacePage.tsx`, `ProfilePage.tsx`, `PreferencesPage.tsx`
- **Capa:** ui
- **Descripción:** `SpacePage` (`/espacio-personal`): guard de sesión (redirige a `/login` con mensaje `"Debes iniciar sesión"` si 401); consume `GET /espacio`; contenedor `data-testid="espacio-panel"`, estado vacío `"espacio-vacio"`, botón `"logout-button"` ("Cerrar sesión") que llama `POST /auth/logout` y navega a `/login`. `ProfilePage` (`/espacio-personal/perfil`): consume `GET /perfil`, formulario con `"perfil-email"`, `"perfil-nombre"`, botón `"perfil-guardar"`, mensaje `"perfil-mensaje"`; `PATCH /perfil`; 409/422 muestran error. `PreferencesPage` (`/espacio-personal/preferencias`): selects `"pref-tema"`, `"pref-idioma"`, `"pref-formato"`, botón `"pref-guardar"`, mensaje `"pref-mensaje"`; `GET`/`PATCH /preferencias`.
- **Criterio de Aceptación:** Todas las vistas tienen testids estables; sin sesión redirigen a `/login`; guardar perfil/preferencias refleja cambios tras recarga.
- **Dependencias:** TASK-07

### TASK-10: Enrutado y navegación en App.tsx
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08
- **Archivo:** `src/frontend/src/App.tsx`
- **Capa:** ui
- **Descripción:** Envolver app en `AuthProvider`. Definir rutas: `/registro`, `/login`, `/espacio-personal`, `/espacio-personal/perfil`, `/espacio-personal/preferencias`; redirección raíz `/` → `/login` si no autenticado o `/espacio-personal` si autenticado. Layout autenticado con navegación a perfil, preferencias y logout. Guard de rutas privadas usando `useAuth()`.
- **Criterio de Aceptación:** Navegar a `/espacio-personal` sin sesión redirige a `/login`; con sesión muestra `espacio-panel`; enlaces de navegación funcionan.
- **Dependencias:** TASK-08, TASK-09

## Phase 4: Integración, Verificación y Pruebas Automatizadas

### TASK-11: Pruebas backend de autenticación (REQ-01, REQ-02, REQ-03, REQ-08)
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-08
- **Archivo:** `src/backend/tests/test_auth.py`
- **Capa:** tests
- **Descripción:** Fixture `client` con `TestClient` y SQLite temporal (tmp_path multiplataforma) usando `Base.metadata.create_all` solo en tests. Implementar exactamente: `test_req_01_ac1_register_positive`, `test_req_01_ac2_duplicate_email_negative`, `test_req_01_ac3_invalid_email_negative`, `test_req_01_ac4_empty_password_negative`, `test_req_01_ac5_password_not_exposed`, `test_req_01_ac6_user_type_estudiante`, `test_req_02_ac1_login_positive`, `test_req_02_ac2_unknown_email_negative`, `test_req_02_ac3_wrong_password_negative`, `test_req_02_ac4_empty_fields_negative`, `test_req_02_ac5_session_identifies_student`, `test_req_02_ac6_identical_error_message`, `test_req_03_ac1_logout_invalidates_session`, `test_req_03_ac2_access_after_logout_denied`, `test_req_03_ac3_logout_only_current_session`, `test_req_03_ac4_logout_from_any_device`, `test_req_08_ac1_session_returns_student_id`, `test_req_08_ac2_unauthenticated_dependent_rejected`, `test_req_08_ac3_session_identity_consistent`, `test_req_08_ac4_local_secure_endpoints_no_external_dependency`.
- **Criterio de Aceptación:** `pytest src/backend/tests/test_auth.py` pasa 100%; cada test verifica status + body + estado persistido (o ausencia de efecto en negativos).
- **Dependencias:** TASK-06

### TASK-12: Pruebas backend de perfil, preferencias y aislamiento (REQ-04, REQ-05, REQ-06, REQ-07)
- **Requisito Satisfecho:** REQ-04, REQ-05, REQ-06, REQ-07
- **Archivo:** `src/backend/tests/test_profile_space.py`
- **Capa:** tests
- **Descripción:** Implementar exactamente: `test_req_04_ac1_profile_positive`, `test_req_04_ac2_profile_unauthenticated_negative`, `test_req_04_ac3_profile_other_user_forbidden`, `test_req_05_ac1_update_profile_positive`, `test_req_05_ac2_duplicate_email_conflict`, `test_req_05_ac3_invalid_email_format`, `test_req_05_ac4_unauthenticated_update_rejected`, `test_req_05_ac5_cannot_update_other_profile`, `test_req_06_ac1_get_preferences_positive`, `test_req_06_ac2_update_preferences_persisted`, `test_req_06_ac3_invalid_preference_value_rejected`, `test_req_06_ac4_unauthenticated_preferences_rejected`, `test_req_06_ac5_preferences_isolated_between_students`, `test_req_07_ac1_own_space_only`, `test_req_07_ac2_foreign_space_forbidden`, `test_req_07_ac3_unauthenticated_space_rejected`, `test_req_07_ac4_entities_scoped_to_owner`. Cada test crea 2 estudiantes para verificar aislamiento; verifica 403 antes de 404.
- **Criterio de Aceptación:** `pytest src/backend/tests/test_profile_space.py` pasa 100%; ningún test usa `X-Actor-*` ni localStorage.
- **Dependencias:** TASK-06

### TASK-13: Pruebas frontend Vitest + Testing Library
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08
- **Archivo:** `src/frontend/src/views/acceso_y_espacio_personal_del_estudiante/__tests__/auth.test.tsx` y `space.test.tsx`
- **Capa:** tests
- **Descripción:** `auth.test.tsx`: `test_ui_req_01_register_flow`, `test_ui_req_02_login_flow`, `test_ui_req_03_logout_flow`, `test_ui_req_08_login_logout_flow` (mock de `apiRequest` con `vi.mock('@/api/client')`). `space.test.tsx`: `test_ui_req_04_profile_view_flow`, `test_ui_req_05_profile_update_flow`, `test_ui_req_06_preferences_flow`, `test_ui_req_07_space_isolation_flow`. Verificar renderizado de testids, envío de formularios, mensajes de error/éxito y redirecciones.
- **Criterio de Aceptación:** `bun run test` (o `vitest run`) pasa 100%; cada test usa `data-testid` estables y no simula la API real en flujos E2E.
- **Dependencias:** TASK-10

### TASK-14: Verificación de build y typecheck
- **Requisito Satisfecho:** REQ-08
- **Archivo:** `src/frontend/package.json` (scripts) y verificación de `src/backend/pyproject.toml`
- **Capa:** tests
- **Descripción:** Ejecutar `tsc --noEmit` y `bun run build` en frontend; `pytest` completo en backend. Confirmar que no existen rutas prohibidas (`src/backend/backend/database.py`, `src/backend/models/`, `src/frontend/src/views/acceso_y_espacio_personal_del_estudiante/`, etc.) ni `localhost` hardcodeado en `src/frontend/src/`. Confirmar que `Base.metadata.create_all` no se usa en código de producción (solo en tests).
- **Criterio de Aceptación:** `tsc --noEmit` sin errores; `bun run build` genera `dist/`; `pytest` verde; `grep -r "localhost" src/frontend/src/` sin coincidencias fuera de `.env.example`.
- **Dependencias:** TASK-11, TASK-12, TASK-13