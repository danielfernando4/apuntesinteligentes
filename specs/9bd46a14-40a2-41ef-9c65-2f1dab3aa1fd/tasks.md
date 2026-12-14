# Plan de Tareas: Estructura Académica: Materias y Subdivisiones

## Phase 1: Infraestructura Base, Configuración y Modelos de Datos

### TASK-01: Modelos SQLAlchemy de Materias y Subdivisiones
- **Requisito Satisfecho:** REQ-01, REQ-03, REQ-04, REQ-09, REQ-11, REQ-12
- **Archivo:** `src/backend/backend/estructura_acad_mica_materias_y_subdivisiones/models.py`
- **Capa:** models
- **Descripción:** Definir `Subject` (tabla `subjects`: id PK, student_id FK `students.id` NOT NULL, name NOT NULL, subdivision_criterion TEXT NULL, position INTEGER NOT NULL default 0, created_at, updated_at) y `Subdivision` (tabla `subdivisions`: id PK, subject_id FK `subjects.id` ON DELETE CASCADE NOT NULL, student_id FK `students.id` NOT NULL, parent_id FK `subdivisions.id` ON DELETE CASCADE NULL, name NOT NULL, position INTEGER NOT NULL default 0, created_at, updated_at). Heredar de `backend.database.Base`. Índices en `student_id`, `subject_id`, `parent_id`. Relaciones `children` con `cascade="all, delete-orphan"` y `remote_side` para jerarquía recursiva. Tipos portables SQLAlchemy 2.0 (`String`, `Integer`, `DateTime`, `Text`).
- **Criterio de Aceptación:** `Base.metadata` registra ambas tablas con FKs, cascadas e índices; importables sin errores.
- **Dependencias:** Ninguna

### TASK-02: Esquemas Pydantic v2
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-10
- **Archivo:** `src/backend/backend/estructura_acad_mica_materias_y_subdivisiones/schemas.py`
- **Capa:** schemas
- **Descripción:** Definir `SubjectCreate` (name con validador trim no vacío → 422 "El nombre de la materia es obligatorio"), `SubjectUpdate` (name opcional, subdivision_criterion opcional), `SubjectCriterionUpdate` (criterion trim no vacío), `SubjectRead` (id, name, subdivision_criterion, position, created_at), `SubdivisionCreate` (name trim no vacío, parent_id opcional), `SubdivisionUpdate` (name opcional), `SubdivisionRead` (id, name, subject_id, parent_id, position), `SubdivisionNode` recursivo con `children: list[SubdivisionNode]`, `SubjectDetail` (SubjectRead + `subdivisions: list[SubdivisionNode]`), `ReorderRequest` (`ids: list[int]`). Prohibir `student_id` en payloads de creación.
- **Criterio de Aceptación:** Validaciones Pydantic rechazan nombres vacíos/espacios con 422; `SubdivisionNode` serializa árbol multinivel.
- **Dependencias:** TASK-01

## Phase 2: Lógica de Negocio, Esquemas y Endpoints API

### TASK-03: Servicios de lógica de negocio
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10, REQ-11
- **Archivo:** `src/backend/backend/estructura_acad_mica_materias_y_subdivisiones/services.py`
- **Capa:** utils
- **Descripción:** Funciones: `create_subject(db, student_id, data)` asigna `position = max+1`; `list_subjects(db, student_id)` ordena por `position ASC, id ASC`; `get_subject_or_403(db, subject_id, student_id)` devuelve 403 si existe pero ajeno, 404 si no existe; `update_subject`, `update_criterion`, `delete_subject` (cascada vía ORM); `create_subdivision(db, subject_id, student_id, data)` valida `parent_id` pertenece a misma materia y mismo estudiante (403/404/422 según corresponda); `build_tree(subdivisions)` construye árbol recursivo ordenado por `position ASC, id ASC`; `reorder_subjects(db, student_id, ids)` valida pertenencia total (403 si algún id ajeno) y actualiza `position`; `reorder_subdivisions(db, student_id, ids)` valida pertenencia y mismo `parent_id`/`subject_id`; `delete_subdivision` cascada hijas.
- **Criterio de Aceptación:** Cada función aplica filtro por `student_id` de sesión y devuelve códigos 403/404/422 correctos.
- **Dependencias:** TASK-01, TASK-02

### TASK-04: Router FastAPI con endpoints de materias
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-05, REQ-06, REQ-07, REQ-09, REQ-10, REQ-11, REQ-12
- **Archivo:** `src/backend/backend/estructura_acad_mica_materias_y_subdivisiones/routes.py`
- **Capa:** routes
- **Descripción:** `APIRouter(prefix="/api/estructura_acad_mica_materias_y_subdivisiones", tags=["estructura-academica"])`. Dependencia `get_current_auth` de `acceso_y_espacio_personal_del_estudiante.security` en todos los endpoints (401 "Debes autenticarte para realizar esta operación"). Endpoints: `POST /materias` (201), `GET /materias` (200), `PATCH /materias/{id}/criterio` (200), `PATCH /subjects/{subject_id}` (200), `DELETE /subjects/{subject_id}` (204), `PUT /subjects/reorder` (200), `GET /structure` (200), `GET /subjects/{subject_id}` (200). Todos delegan a `services.py`; 403 "No tienes permiso para acceder a esos datos" antes de 404.
- **Criterio de Aceptación:** Endpoints responden con códigos y `detail` en español según contrato; `student_id` proviene solo de la sesión.
- **Dependencias:** TASK-03

### TASK-05: Router FastAPI con endpoints de subdivisiones
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-10, REQ-11, REQ-12
- **Archivo:** `src/backend/backend/estructura_acad_mica_materias_y_subdivisiones/routes.py`
- **Capa:** routes
- **Descripción:** Añadir al mismo router: `POST /materias/{id}/subdivisiones` (201, valida `parent_id`), `GET /materias/{id}/subdivisiones` (200 árbol), `PATCH /subdivisions/{subdivision_id}` (200), `DELETE /subdivisions/{subdivision_id}` (204 cascada), `PUT /subdivisions/reorder` (200). Todos con `get_current_auth` y verificación de propiedad.
- **Criterio de Aceptación:** Endpoints de subdivisiones cumplen contrato de códigos y cascadas; árbol anidado multinivel serializado.
- **Dependencias:** TASK-04

### TASK-06: Registro del router en main.py
- **Requisito Satisfecho:** REQ-12
- **Archivo:** `src/backend/backend/main.py`
- **Capa:** routes
- **Descripción:** Importar `router` de `estructura_acad_mica_materias_y_subdivisiones.routes` y registrarlo con `app.include_router(router)` una sola vez. Preservar `GET /health` y `CORSMiddleware` existentes. No duplicar prefijos.
- **Criterio de Aceptación:** `GET /api/estructura_acad_mica_materias_y_subdivisiones/structure` responde 401 sin sesión; `/health` sigue 200.
- **Dependencias:** TASK-05

## Phase 3: Interfaz de Usuario y Componentes Frontend

### TASK-07: Cliente API tipado y tipos del módulo
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/frontend/src/views/estructura_acad_mica_materias_y_subdivisiones/api.ts`
- **Capa:** ui
- **Descripción:** Definir tipos `Subject`, `SubdivisionNode`, `SubjectDetail`, `ReorderRequest`. Funciones tipadas que usan `apiRequest` de `@/api/client` (prohibido `http://localhost`): `listSubjects`, `createSubject`, `updateCriterion`, `updateSubject`, `deleteSubject`, `reorderSubjects`, `getStructure`, `getSubjectDetail`, `createSubdivision`, `listSubdivisions`, `updateSubdivision`, `deleteSubdivision`, `reorderSubdivisions`. Todas apuntan al prefijo `/api/estructura_acad_mica_materias_y_subdivisiones`.
- **Criterio de Aceptación:** `tsc --noEmit` sin errores; todas las llamadas usan `apiRequest` con `VITE_API_URL`.
- **Dependencias:** TASK-06

### TASK-08: Vista de estructura académica (listado y creación de materias)
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-10, REQ-11, REQ-12
- **Archivo:** `src/frontend/src/views/estructura_acad_mica_materias_y_subdivisiones/StructurePage.tsx`
- **Capa:** ui
- **Descripción:** Página en ruta `/espacio-personal/estructura-academica`. Formulario `data-testid="create-subject-form"` con input nombre y botón crear → `POST /materias`. Lista `data-testid="academic-structure-list"` consume `GET /structure`; cada materia muestra badge de criterio y enlace a detalle. Estado vacío `data-testid="structure-empty-state"`. Selector de criterio `data-testid="criterion-select"` consume `PATCH /materias/{id}/criterio`. Botones `data-testid="rename-subject-button"`, `data-testid="edit-subject-button"`, `data-testid="delete-subject-button"` con confirmación `data-testid="delete-subject-confirm"` y mensaje `data-testid="subject-deleted-message"`. Botones `data-testid="move-subject-up"`/`"move-subject-down"` consumen `PUT /subjects/reorder`. Manejo de 401 → redirige a `/login` con `data-testid="auth-required-message"`; 403 → `data-testid="permission-error"`.
- **Criterio de Aceptación:** Flujos de crear, renombrar, editar, reordenar y eliminar materia operativos con testids estables; errores 401/403 visibles.
- **Dependencias:** TASK-07

### TASK-09: Vista de detalle de materia con árbol de subdivisiones
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-10
- **Archivo:** `src/frontend/src/views/estructura_acad_mica_materias_y_subdivisiones/SubjectDetailPage.tsx`
- **Capa:** ui
- **Descripción:** Página en ruta `/espacio-personal/estructura-academica/materias/:materiaId`. Contenedor `data-testid="subject-detail"` consume `GET /subjects/{id}`. Formulario `data-testid="create-subdivision-form"` con input nombre y selector `data-testid="parent-subdivision-select"` (opcional) → `POST /materias/{id}/subdivisiones`. Árbol `data-testid="subdivisiones-list"` renderiza jerarquía anidada recursivamente. Por nodo: `data-testid="rename-subdivision-button"`, `data-testid="edit-subdivision-button"`, `data-testid="delete-subdivision-button"` con confirmación `data-testid="confirm-delete-subdivision"`, `data-testid="move-subdivision-up"`/`"move-subdivision-down"` → `PUT /subdivisions/reorder`. Manejo 401/403 igual que TASK-08.
- **Criterio de Aceptación:** Creación de subdivisiones hijas y nietas visible en árbol; renombrado, edición, reordenamiento y eliminación en cascada operativos.
- **Dependencias:** TASK-07

### TASK-10: Integración de rutas y navegación en App.tsx
- **Requisito Satisfecho:** REQ-01, REQ-10, REQ-11, REQ-12
- **Archivo:** `src/frontend/src/App.tsx`
- **Capa:** ui
- **Descripción:** Registrar rutas `/espacio-personal/estructura-academica` → `StructurePage` y `/espacio-personal/estructura-academica/materias/:materiaId` → `SubjectDetailPage` dentro del layout autenticado existente (`AppLayout` de `acceso_y_espacio_personal_del_estudiante`). Añadir enlace de navegación "Estructura Académica" en el menú del `AppLayout` (sin modificar el archivo `AppLayout.tsx`; usar prop o children si existe, o añadir enlace desde `StructurePage`). Guardia de sesión: si `useAuth` no autenticado, redirigir a `/login`.
- **Criterio de Aceptación:** Rutas accesibles tras login; sin sesión redirige a `/login`; enlace visible en navegación.
- **Dependencias:** TASK-08, TASK-09

## Phase 4: Integración, Verificación y Pruebas Automatizadas

### TASK-11: Pruebas backend de materias y criterios
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-05, REQ-06, REQ-09, REQ-10, REQ-11, REQ-12
- **Archivo:** `src/backend/tests/test_estructura_materias.py`
- **Capa:** tests
- **Descripción:** Pytest con `TestClient` y SQLite aislado (fixture `tmp_path`, sin `/tmp` fijo). Cubrir exactamente: `test_req_01_ac1_create_materia_positive`, `test_req_01_ac2_nombre_vacio_negative`, `test_req_01_ac3_sin_sesion_negative`, `test_req_01_ac4_materia_aparece_en_listado`, `test_req_01_ac5_aislamiento_por_estudiante`, `test_req_02_ac1_criterio_predefinido_positive`, `test_req_02_ac2_criterio_libre_positive`, `test_req_02_ac3_materia_ajena_negative`, `test_req_02_ac4_sin_sesion_negative`, `test_req_02_ac5_criterio_unico_actualizable`, `test_req_05_ac1_rename_subject_positive`, `test_req_05_ac3_empty_name_negative`, `test_req_05_ac4_foreign_owner_forbidden`, `test_req_05_ac5_unauthenticated_unauthorized`, `test_req_05_ac6_hierarchy_and_position_preserved`, `test_req_06_ac1_edit_subject_positive`, `test_req_06_ac3_foreign_owner_forbidden`, `test_req_06_ac4_not_found_negative`, `test_req_06_ac5_unauthenticated_unauthorized`, `test_req_09_ac1_delete_own_subject_removes_from_queries`, `test_req_09_ac2_delete_subject_cascades_subdivisions`, `test_req_09_ac3_delete_foreign_subject_returns_403_no_mutation`, `test_req_09_ac4_delete_missing_subject_returns_404`, `test_req_09_ac5_delete_without_session_returns_401`, `test_req_09_ac6_delete_preserves_other_subjects`, `test_req_10_ac1_get_structure_returns_subjects_with_hierarchy`, `test_req_10_ac2_get_own_subject_returns_full_subdivisions`, `test_req_10_ac3_get_foreign_subject_returns_403`, `test_req_10_ac4_get_missing_subject_returns_404`, `test_req_10_ac5_get_structure_without_session_returns_401`, `test_req_10_ac6_structure_respects_student_defined_order`, `test_req_12_ac1_create_subject_assigns_session_student_id`, `test_req_12_ac2_create_with_invalid_session_returns_401`, `test_req_12_ac3_multiple_operations_keep_same_student_identity`, `test_req_12_ac4_identity_consumed_from_local_auth_endpoints`. Cada test positivo verifica status + cuerpo + estado persistido; negativos verifican código + ausencia de mutación.
- **Criterio de Aceptación:** Todos los tests pasan con `pytest`; cubren 100% de AC de REQ-01, 02, 05, 06, 09, 10, 12.
- **Dependencias:** TASK-06

### TASK-12: Pruebas backend de subdivisiones, jerarquía, reordenamiento y aislamiento
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-07, REQ-08, REQ-11
- **Archivo:** `src/backend/tests/test_estructura_subdivisiones.py`
- **Capa:** tests
- **Descripción:** Cubrir exactamente: `test_req_03_ac1_create_subdivision_positive`, `test_req_03_ac2_nombre_vacio_negative`, `test_req_03_ac3_materia_ajena_negative`, `test_req_03_ac4_sin_sesion_negative`, `test_req_03_ac5_subdivision_aparece_en_estructura`, `test_req_03_ac6_multiples_subdivisiones_una_materia`, `test_req_04_ac1_create_hija_positive`, `test_req_04_ac2_padre_otra_materia_negative`, `test_req_04_ac3_padre_inexistente_negative`, `test_req_04_ac4_padre_otro_estudiante_negative`, `test_req_04_ac5_multinivel_sin_limite`, `test_req_05_ac2_rename_subdivision_positive`, `test_req_06_ac2_edit_subdivision_positive`, `test_req_06_ac6_hierarchy_preserved`, `test_req_07_ac1_reorder_subjects_positive`, `test_req_07_ac2_reorder_subdivisions_positive`, `test_req_07_ac3_foreign_owner_forbidden`, `test_req_07_ac4_unauthenticated_unauthorized`, `test_req_07_ac5_parent_isolation_preserved`, `test_req_08_ac1_delete_subdivision_positive`, `test_req_08_ac2_cascade_delete_children`, `test_req_08_ac3_foreign_owner_forbidden`, `test_req_08_ac4_not_found_negative`, `test_req_08_ac5_unauthenticated_unauthorized`, `test_req_08_ac6_siblings_preserved`, `test_req_11_ac1_structure_only_returns_own_resources`, `test_req_11_ac2_get_foreign_subject_or_subdivision_returns_403`, `test_req_11_ac3_create_on_foreign_subject_returns_403`, `test_req_11_ac4_edit_foreign_subject_or_subdivision_returns_403`, `test_req_11_ac5_reorder_foreign_resources_returns_403`, `test_req_11_ac6_delete_foreign_resources_returns_403`, `test_req_11_ac7_request_without_session_returns_401`, `test_req_11_ac8_all_resources_bound_to_owner_student_id`.
- **Criterio de Aceptación:** Todos los tests pasan; cascadas y aislamiento verificados con estado persistido.
- **Dependencias:** TASK-06

### TASK-13: Pruebas frontend de estructura académica
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10, REQ-11, REQ-12
- **Archivo:** `src/frontend/src/views/estructura_acad_mica_materias_y_subdivisiones/__tests__/structure.test.tsx`
- **Capa:** tests
- **Descripción:** Vitest + Testing Library con `vi.mock('@/api/client')`. Cubrir: `test_ui_req_01_crear_materia_flow`, `test_ui_req_02_definir_criterio_flow`, `test_ui_req_03_crear_subdivision_flow`, `test_ui_req_04_crear_jerarquia_flow`, `test_ui_req_05_rename_flow`, `test_ui_req_06_edit_flow`, `test_ui_req_07_reorder_flow`, `test_ui_req_08_delete_flow`, `test_ui_req_09_delete_subject_flow`, `test_ui_req_10_structure_list_and_detail_flow`, `test_ui_req_11_permission_error_display_flow`, `test_ui_req_12_create_subject_and_subdivision_flow`. Verificar renderizado de testids, llamadas a `apiRequest` con URLs correctas, manejo de 401/403.
- **Criterio de Aceptación:** Todos los tests pasan con `bun run test`; cubren flujos críticos y guardias de sesión/permisos.
- **Dependencias:** TASK-08, TASK-09, TASK-10

### TASK-14: Verificación de build y typecheck
- **Requisito Satisfecho:** REQ-01, REQ-10, REQ-12
- **Archivo:** `src/frontend/package.json`
- **Capa:** tests
- **Descripción:** Ejecutar `tsc --noEmit` y `bun run build` en `src/frontend/`; corregir errores de tipos o build si aparecen. Verificar que `pytest` en `src/backend/` pasa completo. No iniciar servidores en background.
- **Criterio de Aceptación:** `tsc --noEmit` sin errores, `bun run build` exitoso, `pytest` verde.
- **Dependencias:** TASK-11, TASK-12, TASK-13