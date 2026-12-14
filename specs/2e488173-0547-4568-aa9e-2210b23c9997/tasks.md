# Plan de Tareas: Apuntes: Creación, Edición y Consulta

## Fase 1: Infraestructura Base, Configuración y Modelos de Datos

### TASK-01: Modelo SQLAlchemy `Note` con FKs en cascada e índices
- **Requisito Satisfecho:** REQ-01, REQ-09, REQ-10, REQ-11
- **Archivo:** `src/backend/backend/apuntes_creaci_n_edici_n_y_consulta/models.py`
- **Capa:** models
- **Descripción:** Definir `Note(Base)` en tabla `notes` con `id` PK, `student_id` FK `students.id` NOT NULL `ondelete="CASCADE"`, `subject_id` FK `subjects.id` NOT NULL `ondelete="CASCADE"`, `subdivision_id` FK `subdivisions.id` NOT NULL `ondelete="CASCADE"`, `titulo` Text NOT NULL, `contenido` Text NOT NULL, `creado_en`/`actualizado_en` DateTime con `server_default=func.now()` y `onupdate=func.now()`. Índice compuesto `(student_id, subject_id, subdivision_id)`. Tipos portables SQLAlchemy 2.0 (sin dialectos).
- **Criterio de Aceptación:** `Note.__tablename__ == "notes"`, FKs con `ondelete="CASCADE"`, índice compuesto declarado en `__table_args__`.
- **Dependencias:** Ninguna

### TASK-02: Esquemas Pydantic v2 y helpers de validación
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-04, REQ-05, REQ-06, REQ-08
- **Archivo:** `src/backend/backend/apuntes_creaci_n_edici_n_y_consulta/schemas.py`
- **Capa:** schemas
- **Descripción:** `NoteCreate` (titulo, contenido, materia_id, subdivision_id con validators `strip` no vacío), `NoteUpdate` (titulo, contenido opcionales con validators), `NoteLocationUpdate` (materia_id, subdivision_id), `NoteOut` (id, titulo, contenido, materia_id, subdivision_id, materia_nombre, subdivision_nombre, creado_en, actualizado_en), `NoteListOut`, `NavigationNode` (materia + subdivisiones recursivas + apuntes directos). Mensajes de error en español: "El título del apunte es obligatorio", "El contenido del apunte es obligatorio", "La materia es obligatoria", "La subdivisión es obligatoria".
- **Criterio de Aceptación:** Validators rechazan strings vacíos/solo espacios con `ValueError`; `NoteOut` serializa todos los campos requeridos por contrato.
- **Dependencias:** TASK-01

### TASK-03: Servicio de dominio con verificación de propiedad y cascada
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10, REQ-11
- **Archivo:** `src/backend/backend/apuntes_creaci_n_edici_n_y_consulta/services.py`
- **Capa:** utils
- **Descripción:** Funciones: `get_owned_subject(db, subject_id, student_id)` → 403 si ajena, 404 si inexistente; `get_owned_subdivision(db, subdivision_id, student_id)`; `get_owned_note(db, note_id, student_id)` → 403 antes de 404; `validate_subdivision_belongs_to_subject(db, subdivision_id, subject_id)` → 422; `collect_descendant_subdivision_ids(db, root_id)` recursivo; `search_notes(db, student_id, q, subject_id, subdivision_id)` case-insensitive con `ilike` sobre titulo/contenido y filtro por descendientes; `build_navigation_tree(db, student_id)` ordenado por `position`; `log_audit(db, student_id, action, metadata)` reutilizando `AuditLog` existente.
- **Criterio de Aceptación:** Cada helper lanza `HTTPException` con `detail` exacto del contrato; `collect_descendant_subdivision_ids` retorna conjunto completo incluyendo raíz.
- **Dependencias:** TASK-01, TASK-02

## Fase 2: Lógica de Negocio y Endpoints API

### TASK-04: Router de creación, edición y eliminación de apuntes
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-07, REQ-10, REQ-11
- **Archivo:** `src/backend/backend/apuntes_creaci_n_edici_n_y_consulta/routes.py`
- **Capa:** routes
- **Descripción:** `APIRouter(prefix="/api/apuntes_creaci_n_edici_n_y_consulta", tags=["apuntes"])`. `POST /apuntes` (201, `get_current_auth`, valida materia/subdivisión propias, subdivisión pertenece a materia, asigna `student_id` de sesión, audita). `PATCH /apuntes/{id}` (200, solo titulo/contenido, preserva ubicación). `DELETE /apuntes/{id}` (204, físico). `PATCH /apuntes/{id}/ubicacion` (200, valida destino propio y pertenencia). Todos con `get_current_auth` → 401 "Debe autenticarse".
- **Criterio de Aceptación:** Endpoints devuelven códigos 201/200/204/401/403/404/422 según contrato; `student_id` nunca proviene del body.
- **Dependencias:** TASK-03

### TASK-05: Router de navegación, búsqueda y consulta
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-05, REQ-06, REQ-10
- **Archivo:** `src/backend/backend/apuntes_creaci_n_edici_n_y_consulta/routes.py`
- **Capa:** routes
- **Descripción:** Añadir al mismo router: `GET /navegacion` (árbol ordenado), `GET /materias/{id}/apuntes` (subdivisiones + apuntes directos, 403/404), `GET /subdivisiones/{id}/apuntes` (hijas + apuntes directos), `GET /apuntes/{id}` (detalle con materia_nombre/subdivision_nombre), `GET /buscar?q=` (422 si vacío, 200 lista vacía si sin coincidencias), `GET /apuntes?q=&materia_id=&subdivision_id=` (filtros combinados con descendientes). Todos filtran por `student_id` de sesión.
- **Criterio de Aceptación:** Todos los endpoints devuelven 401 sin sesión; búsqueda por materia incluye descendientes recursivos; `q` vacío retorna 422 "El término de búsqueda es obligatorio".
- **Dependencias:** TASK-04

### TASK-06: Registro del router en `main.py` y preservación de contrato global
- **Requisito Satisfecho:** REQ-11
- **Archivo:** `src/backend/backend/main.py`
- **Capa:** routes
- **Descripción:** Importar `router` de `apuntes_creaci_n_edici_n_y_consulta.routes` y `app.include_router(router)` una sola vez. Verificar que `GET /health` y `CORSMiddleware` permanecen intactos. No duplicar prefijos ni crear routers paralelos.
- **Criterio de Aceptación:** `app.routes` contiene el prefijo `/api/apuntes_creaci_n_edici_n_y_consulta` exactamente una vez; `/health` responde 200.
- **Dependencias:** TASK-05

## Fase 3: Interfaz de Usuario y Componentes Frontend

### TASK-07: Cliente API tipado y tipos del módulo
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-11
- **Archivo:** `src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/api.ts`
- **Capa:** ui
- **Descripción:** Tipos `Note`, `NoteCreateInput`, `NoteUpdateInput`, `NoteLocationInput`, `NavigationNode`, `SearchParams`. Funciones `listNotes`, `getNote`, `createNote`, `updateNote`, `deleteNote`, `moveNote`, `searchNotes`, `getNavigation`, `getSubjectNotes`, `getSubdivisionNotes`, `listSubjects`, `listSubdivisions` — todas usando `apiRequest` de `@/api/client` con `import.meta.env.VITE_API_URL`. Prohibido `http://localhost`.
- **Criterio de Aceptación:** `tsc --noEmit` sin errores; ninguna cadena `localhost` en el archivo.
- **Dependencias:** TASK-06

### TASK-08: Vista de listado, búsqueda y navegación jerárquica
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-05, REQ-10
- **Archivo:** `src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/NotesListPage.tsx`
- **Capa:** ui
- **Descripción:** Ruta `/espacio-personal/apuntes`. Árbol jerárquico `data-testid="apuntes-tree"` (consume `GET /navegacion`), formulario de búsqueda con término + selectores materia/subdivisión (consume `GET /apuntes`), tabla `data-testid="apuntes-list"` con título/materia/subdivisión, estado vacío `data-testid="apuntes-empty"`, botón "Nuevo apunte" navega a `/nuevo`. Enlace a `/buscar`.
- **Criterio de Aceptación:** Componente renderiza árbol, tabla y estados vacíos con testids exactos; usa `apiRequest` vía `api.ts`.
- **Dependencias:** TASK-07

### TASK-09: Vistas de creación y edición de apuntes
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-11
- **Archivo:** `src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/NoteFormPage.tsx`
- **Capa:** ui
- **Descripción:** Componente reutilizable para `/espacio-personal/apuntes/nuevo` y `/espacio-personal/apuntes/:apunteId/editar`. Campos título, editor de texto enriquecido (contentEditable o textarea con HTML), selector de materia (consume `GET /materias` de estructura académica) y selector de subdivisión dependiente (consume `GET /materias/{id}/subdivisiones`). Botón "Guardar apunte" (POST) o "Guardar cambios" (PATCH). Validación cliente de no vacío. En edición, ubicación deshabilitada.
- **Criterio de Aceptación:** Formulario envía payload correcto; selectores se cargan desde endpoints de estructura académica; errores 422/403 se muestran al usuario.
- **Dependencias:** TASK-07

### TASK-10: Vista de lectura, reorganización y eliminación
- **Requisito Satisfecho:** REQ-06, REQ-07, REQ-08, REQ-10
- **Archivo:** `src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/NoteDetailPage.tsx`
- **Capa:** ui
- **Descripción:** Ruta `/espacio-personal/apuntes/:apunteId`. Contenedor `data-testid="apunte-readonly"` sin controles de edición, `data-testid="apunte-ubicacion"` con materia y subdivisión. Botón "Editar" navega a `/editar`. Formulario `data-testid="apunte-move"` con selectores materia/subdivisión (PATCH `/ubicacion`). Botón `data-testid="apunte-delete"` con confirmación `data-testid="apunte-delete-confirm"` (DELETE) y redirección a `/apuntes`. Manejo de 403 mostrando error de permiso.
- **Criterio de Aceptación:** Modo lectura sin inputs editables; reorganización actualiza ubicación visible; eliminación redirige al listado.
- **Dependencias:** TASK-07

### TASK-11: Vista de búsqueda dedicada y registro de rutas en `App.tsx`
- **Requisito Satisfecho:** REQ-04, REQ-03
- **Archivo:** `src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/SearchPage.tsx`
- **Capa:** ui
- **Descripción:** Ruta `/espacio-personal/apuntes/buscar`. Campo de búsqueda + botón "Buscar" (consume `GET /buscar?q=`), listado `data-testid="busqueda-resultados"` con materia/subdivisión, estado vacío `data-testid="busqueda-vacia"` con texto "No se encontraron apuntes". Registrar todas las rutas del módulo en `src/frontend/src/App.tsx` bajo `AppLayout` y añadir enlace "Apuntes" en navegación de `AppLayout.tsx` (solo enlace, sin modificar lógica existente).
- **Criterio de Aceptación:** Rutas `/apuntes`, `/apuntes/nuevo`, `/apuntes/:apunteId`, `/apuntes/:apunteId/editar`, `/apuntes/buscar` registradas; enlace visible en layout.
- **Dependencias:** TASK-08, TASK-09, TASK-10

## Fase 4: Integración, Verificación y Pruebas Automatizadas

### TASK-12: Pruebas backend de creación, edición y eliminación
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-07, REQ-11
- **Archivo:** `src/backend/tests/test_apuntes_crud.py`
- **Capa:** tests
- **Descripción:** Pytest con `TestClient` y SQLite aislado (fixture `tmp_path`). Implementar exactamente: `test_req_01_ac1_create_note_positive`, `test_req_01_ac2_empty_title_negative`, `test_req_01_ac3_empty_content_negative`, `test_req_01_ac4_missing_subject_negative`, `test_req_01_ac5_missing_subdivision_negative`, `test_req_01_ac6_foreign_subject_forbidden`, `test_req_01_ac7_missing_subdivision_not_found`, `test_req_01_ac8_subdivision_subject_mismatch`, `test_req_01_ac9_unauthenticated_401`, `test_req_01_ac10_rich_text_preserved`, `test_req_01_ac11_owner_isolation`, `test_req_02_ac1_update_note_positive`, `test_req_02_ac2_empty_title_negative`, `test_req_02_ac3_empty_content_negative`, `test_req_02_ac4_foreign_note_forbidden`, `test_req_02_ac5_missing_note_not_found`, `test_req_02_ac6_unauthenticated_401`, `test_req_02_ac7_location_preserved`, `test_req_07_ac1_delete_own_note_removes_from_queries`, `test_req_07_ac2_delete_foreign_note_returns_403`, `test_req_07_ac3_delete_nonexistent_note_returns_404`, `test_req_07_ac4_delete_unauthenticated_returns_401`, `test_req_07_ac5_delete_preserves_sibling_notes`, `test_req_11_ac1_create_note_uses_session_identity`, `test_req_11_ac2_invalid_session_returns_401_no_mutation`, `test_req_11_ac3_same_identity_across_operations_in_session`, `test_req_11_ac4_identity_consumed_from_local_auth_endpoint`, `test_req_11_ac5_structure_consumed_from_local_structure_endpoint`, `test_req_11_ac6_no_external_service_dependency`, `test_req_11_create_note_foreign_subject_403`, `test_req_11_create_note_foreign_subdivision_403`, `test_req_11_create_note_spoofed_student_id_403`, `test_req_11_patch_location_missing_subdivision_404`, `test_req_11_operation_after_logout_401`.
- **Criterio de Aceptación:** Todos los tests pasan con `pytest`; cada uno verifica status + body + estado persistido.
- **Dependencias:** TASK-06

### TASK-13: Pruebas backend de navegación, búsqueda, lectura, reorganización y cascada
- **Requisito Satisfecho:** REQ-03, REQ-04, REQ-05, REQ-06, REQ-08, REQ-09, REQ-10
- **Archivo:** `src/backend/tests/test_apuntes_queries.py`
- **Capa:** tests
- **Descripción:** Implementar exactamente: `test_req_03_ac1_tree_ordered_positive`, `test_req_03_ac2_subject_notes_positive`, `test_req_03_ac3_subdivision_children_positive`, `test_req_03_ac4_note_detail_with_location`, `test_req_03_ac5_foreign_navigation_forbidden`, `test_req_03_ac6_unauthenticated_401`, `test_req_03_ac7_only_owner_notes`, `test_req_04_ac1_search_by_title_and_content_positive`, `test_req_04_ac2_results_include_location`, `test_req_04_ac3_empty_term_negative`, `test_req_04_ac4_no_results_empty_list`, `test_req_04_ac5_unauthenticated_401`, `test_req_04_ac6_owner_isolation`, `test_req_05_ac1_search_by_subject_includes_descendants`, `test_req_05_ac2_search_by_subdivision_includes_children`, `test_req_05_ac3_combined_text_and_location_filter`, `test_req_05_ac4_nonexistent_location_returns_404`, `test_req_05_ac5_foreign_location_returns_403`, `test_req_05_ac6_unauthenticated_returns_401`, `test_req_05_ac7_results_include_location_fields`, `test_req_06_ac1_get_own_note_returns_content_and_location`, `test_req_06_ac2_readonly_view_has_no_edit_controls`, `test_req_06_ac3_foreign_note_returns_403`, `test_req_06_ac4_nonexistent_note_returns_404`, `test_req_06_ac5_unauthenticated_returns_401`, `test_req_06_ac6_location_present_in_all_views`, `test_req_08_ac1_move_to_own_subdivision_updates_location`, `test_req_08_ac2_move_to_own_subject_with_subdivision`, `test_req_08_ac3_move_nonexistent_subdivision_returns_404`, `test_req_08_ac4_subdivision_not_in_subject_returns_422`, `test_req_08_ac5_move_to_foreign_destination_returns_403`, `test_req_08_ac6_move_foreign_note_returns_403`, `test_req_08_ac7_move_unauthenticated_returns_401`, `test_req_08_ac8_move_preserves_title_and_content`, `test_req_09_ac1_delete_subdivision_cascades_notes`, `test_req_09_ac2_delete_subdivision_cascades_child_notes`, `test_req_09_ac3_delete_subject_cascades_notes`, `test_req_09_ac4_delete_subject_cascades_subdivision_notes`, `test_req_09_ac5_deleted_notes_absent_from_queries_and_search`, `test_req_09_ac6_other_subject_notes_remain_intact`, `test_req_09_delete_subdivision_unauthorized_401`, `test_req_09_delete_subdivision_foreign_403`, `test_req_09_delete_subdivision_not_found_404`, `test_req_09_delete_subject_foreign_403`, `test_req_10_ac1_list_and_search_only_own_notes`, `test_req_10_ac2_get_foreign_note_403_before_404`, `test_req_10_ac3_patch_foreign_note_403_no_mutation`, `test_req_10_ac4_patch_foreign_note_location_403_no_mutation`, `test_req_10_ac5_delete_foreign_note_403_no_mutation`, `test_req_10_ac6_unauthenticated_requests_401`, `test_req_10_ac7_note_persists_owner_student_id`, `test_req_10_header_spoofing_does_not_escalate_privileges`.
- **Criterio de Aceptación:** Todos los tests pasan; cascadas verificadas con `DELETE` de materia/subdivisión y posterior `GET` retornando 404/lista vacía.
- **Dependencias:** TASK-06

### TASK-14: Pruebas frontend Vitest + Testing Library
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10, REQ-11
- **Archivo:** `src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/__tests__/apuntes.test.tsx`
- **Capa:** tests
- **Descripción:** Implementar exactamente: `test_ui_req_01_create_note_flow`, `test_ui_req_02_edit_note_flow`, `test_ui_req_03_hierarchical_navigation_flow`, `test_ui_req_04_search_flow`, `test_ui_req_05_search_form_flow`, `test_ui_req_06_readonly_view_flow`, `test_ui_req_07_delete_flow`, `test_ui_req_08_move_flow`, `test_ui_req_09_delete_subdivision_removes_notes_from_list`, `test_ui_req_10_foreign_note_detail_shows_permission_error`, `test_ui_req_11_create_note_flow_uses_authenticated_identity`. Mockear `@/api/client` con `vi.mock` (no la API real); usar `data-testid` exactos del contrato; verificar navegación y estados vacíos.
- **Criterio de Aceptación:** `bun run test` pasa todos los tests; cada flujo verifica interacción real con el DOM y llamada al cliente API.
- **Dependencias:** TASK-11

### TASK-15: Verificación de build y typecheck
- **Requisito Satisfecho:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-07, REQ-08, REQ-09, REQ-10, REQ-11
- **Archivo:** `src/frontend/package.json`
- **Capa:** tests
- **Descripción:** Ejecutar `tsc --noEmit` y `bun run build` en `src/frontend/`; ejecutar `pytest` en `src/backend/`. Verificar que no existan rutas prohibidas (`src/backend/models/`, `src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/`, etc.) ni referencias a `localhost` en código de producción. Confirmar que `App.tsx` registra todas las rutas del contrato y que `main.py` monta el router una sola vez.
- **Criterio de Aceptación:** Build frontend sin errores, `tsc --noEmit` sin errores, `pytest` verde, `grep -r "localhost" src/frontend/src/views/apuntes_creaci_n_edici_n_y_consulta/` sin resultados.
- **Dependencias:** TASK-12, TASK-13, TASK-14