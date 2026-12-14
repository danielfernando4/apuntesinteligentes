# Contrato técnico: estructura_acad_mica_materias_y_subdivisiones

## REQ-01: Permitir que el estudiante autenticado cree materias como contenedores principales de su estructura académica.
### Criterios de aceptación (obligatorios)
- AC-1: Al crear materia con nombre válido, se asigna id único y se asocia al estudiante.
- AC-2: Nombre vacío o solo espacios se rechaza con mensaje de nombre obligatorio.
- AC-3: Sin sesión válida se rechaza la creación e informa que debe autenticarse.
- AC-4: La materia creada aparece en consultas posteriores de la estructura del estudiante.
- AC-5: Toda materia queda asociada al estudiante propietario; otro usuario no puede consultarla ni modificarla.
### Cobertura UI obligatoria
- Vista /espacio-personal/materias: formulario 'Nueva materia' consume POST /api/estructura_acad_mica_materias_y_subdivisiones/materias
- Vista /espacio-personal/materias: tabla #materias-list consume GET /api/estructura_acad_mica_materias_y_subdivisiones/materias
### API
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias -> 201 con id, nombre, criterio_subdivision, orden, creada_en
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias -> 422 si nombre vacío o solo espacios
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias -> 401 sin sesión válida
- GET /api/estructura_acad_mica_materias_y_subdivisiones/materias -> 200 lista de materias del estudiante autenticado
- GET /api/estructura_acad_mica_materias_y_subdivisiones/materias -> 401 sin sesión válida
### Datos
- Tabla materias: id PK, student_id FK students.id NOT NULL, nombre NOT NULL, criterio_subdivision NULL, orden NOT NULL default 0, creada_en NOT NULL
- nombre se normaliza con trim; no puede quedar vacío
- student_id se toma de la sesión, nunca del cuerpo de la petición
### Seguridad
- Requiere sesión válida vía get_current_auth; 401 antes de validar cuerpo
- Toda consulta filtra por student_id de la sesión
- Ignorar cualquier student_id enviado por el cliente
### Estados
- inexistente -> POST /materias -> materia_creada
### Tests obligatorios
- test_req_01_ac1_create_materia_positive
- test_req_01_ac2_nombre_vacio_negative
- test_req_01_ac3_sin_sesion_negative
- test_req_01_ac4_materia_aparece_en_listado
- test_req_01_ac5_aislamiento_por_estudiante
- test_ui_req_01_crear_materia_flow
### Casos de error
- nombre vacío o solo espacios: 422 con detail 'El nombre de la materia es obligatorio'
- sin sesión válida: 401 con detail 'Debe autenticarse para continuar'
- consulta de materia de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'

## REQ-02: Permitir que el estudiante defina y actualice el criterio de subdivisión de cada materia.
### Criterios de aceptación (obligatorios)
- AC-1: Criterio con valor admitido (capítulos, unidades, meses, subtemas) se guarda y refleja en consultas.
- AC-2: Criterio propio distinto de los predefinidos se acepta como texto libre y se almacena.
- AC-3: Definir criterio en materia ajena se rechaza con mensaje de permiso denegado.
- AC-4: Sin sesión válida se rechaza la definición e informa que debe autenticarse.
- AC-5: Cada materia mantiene un único criterio vigente, actualizable en cualquier momento.
### Cobertura UI obligatoria
- Vista /espacio-personal/materias: selector/input 'Criterio de subdivisión' consume PATCH /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/criterio
- Vista /espacio-personal/materias: badge de criterio en #materias-list refleja valor guardado
### API
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/criterio -> 200 con criterio_subdivision actualizado
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/criterio -> 403 si la materia pertenece a otro estudiante
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/criterio -> 404 si la materia no existe
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/criterio -> 401 sin sesión válida
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/criterio -> 422 si criterio vacío o solo espacios
### Datos
- Columna materias.criterio_subdivision TEXT NULL; un único valor vigente por materia
- Valores predefinidos: capitulos, unidades, meses, subtemas; cualquier otro texto se acepta como criterio propio
- criterio_subdivision se normaliza con trim
### Seguridad
- Requiere sesión válida; 401 antes de buscar la materia
- Verificar propiedad de la materia antes de actualizar; 403 si no pertenece al estudiante
- No confiar en student_id del cliente
### Estados
- materia_sin_criterio -> PATCH /criterio -> materia_con_criterio
- materia_con_criterio -> PATCH /criterio -> materia_con_criterio_actualizado
### Tests obligatorios
- test_req_02_ac1_criterio_predefinido_positive
- test_req_02_ac2_criterio_libre_positive
- test_req_02_ac3_materia_ajena_negative
- test_req_02_ac4_sin_sesion_negative
- test_req_02_ac5_criterio_unico_actualizable
- test_ui_req_02_definir_criterio_flow
### Casos de error
- criterio vacío o solo espacios: 422 con detail 'El criterio de subdivisión es obligatorio'
- materia de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- materia inexistente: 404 con detail 'La materia no existe'
- sin sesión válida: 401 con detail 'Debe autenticarse para continuar'

## REQ-03: Permitir que el estudiante cree subdivisiones dentro de una materia para construir su jerarquía personalizada.
### Criterios de aceptación (obligatorios)
- AC-1: Crear subdivisión con nombre válido la asocia a la materia y al estudiante con id único.
- AC-2: Nombre vacío o solo espacios se rechaza con mensaje de nombre obligatorio.
- AC-3: Crear subdivisión en materia ajena se rechaza con mensaje de permiso denegado.
- AC-4: Sin sesión válida se rechaza la creación e informa que debe autenticarse.
- AC-5: La subdivisión creada aparece en consultas posteriores de la estructura de la materia.
- AC-6: Una materia admite múltiples subdivisiones y cada subdivisión pertenece a una única materia.
### Cobertura UI obligatoria
- Vista /espacio-personal/materias/{id}: formulario 'Nueva subdivisión' consume POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones
- Vista /espacio-personal/materias/{id}: árbol #subdivisiones-list consume GET /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones
### API
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 201 con id, nombre, materia_id, padre_id, orden
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 422 si nombre vacío o solo espacios
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 403 si la materia pertenece a otro estudiante
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 404 si la materia no existe
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 401 sin sesión válida
- GET /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 200 árbol de subdivisiones de la materia
### Datos
- Tabla subdivisiones: id PK, materia_id FK materias.id NOT NULL, student_id FK students.id NOT NULL, padre_id FK subdivisiones.id NULL, nombre NOT NULL, orden NOT NULL default 0
- nombre se normaliza con trim; no puede quedar vacío
- Cada subdivisión pertenece a una única materia; múltiples subdivisiones por materia permitidas
### Seguridad
- Requiere sesión válida; 401 antes de buscar la materia
- Verificar propiedad de la materia antes de crear; 403 si no pertenece al estudiante
- student_id se toma de la sesión
### Estados
- materia_sin_subdivisiones -> POST /subdivisiones -> subdivisión_creada
### Tests obligatorios
- test_req_03_ac1_create_subdivision_positive
- test_req_03_ac2_nombre_vacio_negative
- test_req_03_ac3_materia_ajena_negative
- test_req_03_ac4_sin_sesion_negative
- test_req_03_ac5_subdivision_aparece_en_estructura
- test_req_03_ac6_multiples_subdivisiones_una_materia
- test_ui_req_03_crear_subdivision_flow
### Casos de error
- nombre vacío o solo espacios: 422 con detail 'El nombre de la subdivisión es obligatorio'
- materia de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- materia inexistente: 404 con detail 'La materia no existe'
- sin sesión válida: 401 con detail 'Debe autenticarse para continuar'

## REQ-04: Permitir que el estudiante cree subdivisiones dentro de otras subdivisiones para representar niveles de detalle.
### Criterios de aceptación (obligatorios)
- AC-1: Crear subdivisión con padre de la misma materia la ubica como hija y mantiene la relación jerárquica.
- AC-2: Padre perteneciente a materia distinta se rechaza informando que no pertenece a la materia indicada.
- AC-3: Padre inexistente se rechaza informando que la subdivisión padre no existe.
- AC-4: Padre perteneciente a otro estudiante se rechaza informando que no tiene permiso.
- AC-5: Se permiten múltiples niveles de profundidad sin límite fijo.
### Cobertura UI obligatoria
- Vista /espacio-personal/materias/{id}: selector 'Subdivisión padre' consume POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones con padre_id
- Vista /espacio-personal/materias/{id}: árbol #subdivisiones-list muestra jerarquía anidada
### API
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones con padre_id -> 201 con subdivisión hija
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 422 si padre pertenece a otra materia
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 404 si padre no existe
- POST /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 403 si padre pertenece a otro estudiante
- GET /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones -> 200 árbol anidado multinivel
### Datos
- subdivisiones.padre_id FK subdivisiones.id NULL; debe pertenecer a la misma materia_id
- Sin límite fijo de profundidad; relación jerárquica recursiva
- padre_id se valida contra materia_id y student_id de la sesión
### Seguridad
- Requiere sesión válida; 401 antes de validar padre
- Verificar propiedad de materia y padre antes de crear; 403 si no pertenecen al estudiante
- No confiar en student_id del cliente
### Estados
- subdivision_existente -> POST /subdivisiones con padre_id -> subdivisión_hija_creada
### Tests obligatorios
- test_req_04_ac1_create_hija_positive
- test_req_04_ac2_padre_otra_materia_negative
- test_req_04_ac3_padre_inexistente_negative
- test_req_04_ac4_padre_otro_estudiante_negative
- test_req_04_ac5_multinivel_sin_limite
- test_ui_req_04_crear_jerarquia_flow
### Casos de error
- padre de materia distinta: 422 con detail 'La subdivisión padre no pertenece a la materia indicada'
- padre inexistente: 404 con detail 'La subdivisión padre no existe'
- padre de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- sin sesión válida: 401 con detail 'Debe autenticarse para continuar'

## REQ-05: Permitir que el estudiante renombre sus materias y subdivisiones sin alterar la jerarquía ni el orden.
### Criterios de aceptación (obligatorios)
- AC-1: El estudiante autenticado renombra una materia propia y el nuevo nombre persiste.
- AC-2: El estudiante autenticado renombra una subdivisión propia y el nuevo nombre persiste.
- AC-3: Nombre vacío o solo espacios se rechaza con mensaje de nombre obligatorio.
- AC-4: Renombrar materia o subdivisión ajena se rechaza con mensaje de permiso denegado.
- AC-5: Renombrar sin sesión se rechaza con mensaje de autenticación requerida.
- AC-6: Al renombrar se conserva la posición y la relación jerárquica de las subdivisiones hijas.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: formulario de renombrado de materia consume PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}
- Vista /espacio-personal/estructura: formulario de renombrado de subdivisión consume PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id}
- Botón 'Renombrar' con data-testid='rename-subject-button' y 'rename-subdivision-button'
### API
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 200 con materia actualizada; 401 sin sesión; 403 si no es propietario; 404 si no existe; 422 si nombre vacío
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id} -> 200 con subdivisión actualizada; 401 sin sesión; 403 si no es propietario; 404 si no existe; 422 si nombre vacío
### Datos
- subjects.name NOT NULL, no vacío tras trim
- subdivisions.name NOT NULL, no vacío tras trim
- subjects.position y subdivisions.position no cambian al renombrar
- subdivisions.parent_id y subject_id permanecen intactos
### Seguridad
- Requiere sesión válida vía get_current_auth; 401 antes de buscar existencia
- Verificar student_id propietario antes de exponer 404; 403 si ajeno
### Estados
- subject_existente -> PATCH nombre válido -> subject_renombrada
- subdivision_existente -> PATCH nombre válido -> subdivision_renombrada
### Tests obligatorios
- test_req_05_ac1_rename_subject_positive
- test_req_05_ac2_rename_subdivision_positive
- test_req_05_ac3_empty_name_negative
- test_req_05_ac4_foreign_owner_forbidden
- test_req_05_ac5_unauthenticated_unauthorized
- test_req_05_ac6_hierarchy_and_position_preserved
- test_ui_req_05_rename_flow
### Casos de error
- nombre vacío o solo espacios: 422 con detail 'El nombre es obligatorio'
- materia o subdivisión de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- sin sesión: 401 con detail 'Debes iniciar sesión'
- materia o subdivisión inexistente: 404 con detail 'El elemento no existe'

## REQ-06: Permitir que el estudiante edite datos editables de materias y subdivisiones sin recrear la estructura.
### Criterios de aceptación (obligatorios)
- AC-1: El estudiante autenticado edita nombre y criterio de subdivisión de una materia propia y persiste.
- AC-2: El estudiante autenticado edita el nombre de una subdivisión propia y persiste.
- AC-3: Editar materia o subdivisión ajena se rechaza con mensaje de permiso denegado.
- AC-4: Editar materia o subdivisión inexistente se rechaza con mensaje de elemento inexistente.
- AC-5: Editar sin sesión se rechaza con mensaje de autenticación requerida.
- AC-6: La edición no altera la jerarquía existente de subdivisiones.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: formulario de edición de materia consume PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}
- Vista /espacio-personal/estructura: formulario de edición de subdivisión consume PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id}
- Botón 'Editar' con data-testid='edit-subject-button' y 'edit-subdivision-button'
### API
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 200 con materia actualizada; 401 sin sesión; 403 si ajena; 404 si no existe; 422 si datos inválidos
- PATCH /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id} -> 200 con subdivisión actualizada; 401 sin sesión; 403 si ajena; 404 si no existe; 422 si datos inválidos
### Datos
- subjects.subdivision_criterion nullable, texto libre
- subjects.name y subdivisions.name NOT NULL, no vacíos tras trim
- subdivisions.parent_id y subject_id no modificables en edición
### Seguridad
- Requiere sesión válida vía get_current_auth; 401 antes de buscar existencia
- Verificar student_id propietario antes de exponer 404; 403 si ajeno
### Estados
- subject_existente -> PATCH datos válidos -> subject_editada
- subdivision_existente -> PATCH nombre válido -> subdivision_editada
### Tests obligatorios
- test_req_06_ac1_edit_subject_positive
- test_req_06_ac2_edit_subdivision_positive
- test_req_06_ac3_foreign_owner_forbidden
- test_req_06_ac4_not_found_negative
- test_req_06_ac5_unauthenticated_unauthorized
- test_req_06_ac6_hierarchy_preserved
- test_ui_req_06_edit_flow
### Casos de error
- materia o subdivisión de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- materia o subdivisión inexistente: 404 con detail 'El elemento no existe'
- sin sesión: 401 con detail 'Debes iniciar sesión'
- nombre vacío: 422 con detail 'El nombre es obligatorio'

## REQ-07: Permitir que el estudiante reordene materias y subdivisiones para reflejar su orden de estudio.
### Criterios de aceptación (obligatorios)
- AC-1: El estudiante autenticado establece nuevo orden de materias propias y persiste.
- AC-2: El estudiante autenticado establece nuevo orden de subdivisiones dentro de una materia o subdivisión propia y persiste.
- AC-3: Reordenar materias o subdivisiones ajenas se rechaza con mensaje de permiso denegado.
- AC-4: Reordenar sin sesión se rechaza con mensaje de autenticación requerida.
- AC-5: El orden de subdivisiones se mantiene dentro de su padre sin mezclar padres distintos.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: control de reordenamiento de materias consume PUT /api/estructura_acad_mica_materias_y_subdivisiones/subjects/reorder
- Vista /espacio-personal/estructura: control de reordenamiento de subdivisiones consume PUT /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/reorder
- Botones 'Subir'/'Bajar' con data-testid='move-subject-up', 'move-subject-down', 'move-subdivision-up', 'move-subdivision-down'
### API
- PUT /api/estructura_acad_mica_materias_y_subdivisiones/subjects/reorder -> 200 con orden actualizado; 401 sin sesión; 403 si ajena; 422 si lista inválida
- PUT /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/reorder -> 200 con orden actualizado; 401 sin sesión; 403 si ajena; 422 si lista inválida
### Datos
- subjects.position entero, único por student_id
- subdivisions.position entero, único por (subject_id, parent_id)
- Reordenamiento no modifica parent_id ni subject_id
### Seguridad
- Requiere sesión válida vía get_current_auth; 401 antes de buscar existencia
- Verificar student_id propietario de todos los elementos antes de actualizar; 403 si alguno ajeno
### Estados
- materias_orden_actual -> PUT reorder válido -> materias_orden_nuevo
- subdivisiones_orden_actual -> PUT reorder válido -> subdivisiones_orden_nuevo
### Tests obligatorios
- test_req_07_ac1_reorder_subjects_positive
- test_req_07_ac2_reorder_subdivisions_positive
- test_req_07_ac3_foreign_owner_forbidden
- test_req_07_ac4_unauthenticated_unauthorized
- test_req_07_ac5_parent_isolation_preserved
- test_ui_req_07_reorder_flow
### Casos de error
- materia o subdivisión de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- sin sesión: 401 con detail 'Debes iniciar sesión'
- lista de orden inválida o incompleta: 422 con detail 'El orden proporcionado no es válido'

## REQ-08: Permitir que el estudiante elimine subdivisiones que ya no necesita, incluyendo sus hijas.
### Criterios de aceptación (obligatorios)
- AC-1: El estudiante autenticado elimina una subdivisión propia y deja de mostrarse.
- AC-2: Al eliminar una subdivisión con hijas, se eliminan también todas sus hijas.
- AC-3: Eliminar una subdivisión ajena se rechaza con mensaje de permiso denegado.
- AC-4: Eliminar una subdivisión inexistente se rechaza con mensaje de subdivisión inexistente.
- AC-5: Eliminar sin sesión se rechaza con mensaje de autenticación requerida.
- AC-6: Las demás subdivisiones de la materia permanecen intactas tras la eliminación.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: botón 'Eliminar' consume DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id}
- Botón con data-testid='delete-subdivision-button' y confirmación con data-testid='confirm-delete-subdivision'
### API
- DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id} -> 204 sin contenido; 401 sin sesión; 403 si ajena; 404 si no existe
### Datos
- subdivisions.parent_id FK con ON DELETE CASCADE
- Eliminación en cascada de subdivisiones hijas
- subdivisions.subject_id permanece para las demás subdivisiones
### Seguridad
- Requiere sesión válida vía get_current_auth; 401 antes de buscar existencia
- Verificar student_id propietario antes de exponer 404; 403 si ajena
### Estados
- subdivision_existente -> DELETE -> subdivision_eliminada_y_hijas_eliminadas
### Tests obligatorios
- test_req_08_ac1_delete_subdivision_positive
- test_req_08_ac2_cascade_delete_children
- test_req_08_ac3_foreign_owner_forbidden
- test_req_08_ac4_not_found_negative
- test_req_08_ac5_unauthenticated_unauthorized
- test_req_08_ac6_siblings_preserved
- test_ui_req_08_delete_flow
### Casos de error
- subdivisión de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- subdivisión inexistente: 404 con detail 'La subdivisión no existe'
- sin sesión: 401 con detail 'Debes iniciar sesión'

## REQ-09: Permitir que el estudiante elimine materias propias y sus subdivisiones en cascada.
### Criterios de aceptación (obligatorios)
- AC-1: Al eliminar una materia propia, deja de aparecer en consultas posteriores.
- AC-2: Al eliminar una materia con subdivisiones, se eliminan también todas sus subdivisiones hijas.
- AC-3: Si la materia pertenece a otro estudiante, se rechaza con 403 y mensaje de permiso.
- AC-4: Si la materia no existe, se rechaza con 404 y mensaje de materia inexistente.
- AC-5: Si no hay sesión válida, se rechaza con 401 y mensaje de autenticación.
- AC-6: Las demás materias del estudiante permanecen intactas tras la eliminación.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: botón 'Eliminar materia' con data-testid='delete-subject-button' consume DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}.
- Vista /espacio-personal/estructura: diálogo de confirmación con data-testid='delete-subject-confirm' y mensaje de éxito data-testid='subject-deleted-message'.
### API
- DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 204 sin cuerpo; elimina materia y subdivisiones en cascada.
- DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 401 sin sesión válida.
- DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 403 si la materia pertenece a otro estudiante.
- DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 404 si la materia no existe.
### Datos
- subjects.id PK; subjects.student_id FK students.id NOT NULL.
- subdivisions.subject_id FK subjects.id ON DELETE CASCADE NOT NULL.
- subdivisions.parent_id FK subdivisions.id ON DELETE CASCADE nullable.
- Eliminación de materia elimina subdivisiones descendientes por cascada.
### Seguridad
- Requiere sesión válida vía get_current_auth; 401 antes de cualquier búsqueda.
- Verificar propiedad student_id antes de eliminar; 403 antes de 404.
- No confiar en cabeceras X-Actor-Id ni en estado del frontend.
### Estados
- subject_active -> DELETE propio -> subject_deleted
- subject_active -> DELETE ajeno -> 403 sin mutación
- subject_active -> DELETE inexistente -> 404 sin mutación
### Tests obligatorios
- test_req_09_ac1_delete_own_subject_removes_from_queries
- test_req_09_ac2_delete_subject_cascades_subdivisions
- test_req_09_ac3_delete_foreign_subject_returns_403_no_mutation
- test_req_09_ac4_delete_missing_subject_returns_404
- test_req_09_ac5_delete_without_session_returns_401
- test_req_09_ac6_delete_preserves_other_subjects
- test_ui_req_09_delete_subject_flow
### Casos de error
- Sin sesión válida: 401 con detail 'Debes autenticarte para realizar esta operación'
- Materia de otro estudiante: 403 con detail 'No tienes permiso para acceder a esos datos'
- Materia inexistente: 404 con detail 'La materia no existe'

## REQ-10: Permitir que el estudiante consulte su estructura académica completa y por materia en orden definido.
### Criterios de aceptación (obligatorios)
- AC-1: La consulta de estructura devuelve todas las materias propias con criterio y subdivisiones jerárquicas.
- AC-2: La consulta de una materia propia devuelve criterio y totalidad de subdivisiones jerárquicas.
- AC-3: Consultar materia de otro estudiante se rechaza con 403 y mensaje de permiso.
- AC-4: Consultar materia inexistente se rechaza con 404 y mensaje de materia inexistente.
- AC-5: Consultar sin sesión válida se rechaza con 401 y mensaje de autenticación.
- AC-6: Materias y subdivisiones se presentan en el orden definido por el estudiante.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: lista jerárquica data-testid='academic-structure-list' consume GET /api/estructura_acad_mica_materias_y_subdivisiones/structure.
- Vista /espacio-personal/estructura: detalle de materia data-testid='subject-detail' consume GET /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}.
- Vista /espacio-personal/estructura: estado vacío data-testid='structure-empty-state' cuando no hay materias.
### API
- GET /api/estructura_acad_mica_materias_y_subdivisiones/structure -> 200 con materias ordenadas y árbol de subdivisiones.
- GET /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 200 con materia, criterio y subdivisiones jerárquicas.
- GET /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 401 sin sesión; 403 materia ajena; 404 inexistente.
### Datos
- subjects.position INTEGER NOT NULL DEFAULT 0 para orden de materias.
- subdivisions.position INTEGER NOT NULL DEFAULT 0 para orden entre hermanas.
- Orden de respuesta: position ASC, id ASC como desempate.
### Seguridad
- Requiere sesión válida vía get_current_auth; 401 antes de búsqueda.
- Filtrar siempre por student_id de la sesión; 403 antes de 404 en materia ajena.
### Estados
- structure_requested -> sesión válida -> 200 estructura propia
- subject_requested -> materia ajena -> 403 sin datos
- subject_requested -> materia inexistente -> 404
### Tests obligatorios
- test_req_10_ac1_get_structure_returns_subjects_with_hierarchy
- test_req_10_ac2_get_own_subject_returns_full_subdivisions
- test_req_10_ac3_get_foreign_subject_returns_403
- test_req_10_ac4_get_missing_subject_returns_404
- test_req_10_ac5_get_structure_without_session_returns_401
- test_req_10_ac6_structure_respects_student_defined_order
- test_ui_req_10_structure_list_and_detail_flow
### Casos de error
- Sin sesión válida: 401 con detail 'Debes autenticarte para realizar esta operación'
- Materia de otro estudiante: 403 con detail 'No tienes permiso para acceder a esos datos'
- Materia inexistente: 404 con detail 'La materia no existe'

## REQ-11: Garantizar aislamiento y privacidad de materias y subdivisiones por estudiante.
### Criterios de aceptación (obligatorios)
- AC-1: La consulta de estructura devuelve solo materias y subdivisiones del estudiante autenticado.
- AC-2: Consultar materia o subdivisión ajena se rechaza con 403 y mensaje de permiso.
- AC-3: Crear materia o subdivisión sobre datos ajenos se rechaza con 403 y mensaje de permiso.
- AC-4: Editar materia o subdivisión ajena se rechaza con 403 y mensaje de permiso.
- AC-5: Reordenar materia o subdivisión ajena se rechaza con 403 y mensaje de permiso.
- AC-6: Eliminar materia o subdivisión ajena se rechaza con 403 y mensaje de permiso.
- AC-7: Solicitud sin sesión válida se rechaza con 401 y mensaje de autenticación.
- AC-8: Toda materia y subdivisión queda asociada al student_id propietario.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: acciones de crear, editar, reordenar y eliminar consumen endpoints del prefijo y muestran error data-testid='permission-error' ante 403.
- Vista /espacio-personal/estructura: guardia de sesión redirige a /login ante 401.
### API
- Todos los endpoints del prefijo /api/estructura_acad_mica_materias_y_subdivisiones -> 401 sin sesión válida.
- Operaciones sobre recurso de otro estudiante -> 403 con detail 'No tienes permiso para acceder a esos datos'.
- GET /structure -> 200 solo con recursos del student_id autenticado.
### Datos
- subjects.student_id NOT NULL FK students.id.
- subdivisions.student_id NOT NULL FK students.id coherente con subject.student_id.
- Toda consulta filtra por student_id de la sesión.
### Seguridad
- Autorización exclusiva en backend mediante get_current_auth.
- Rechazar 403 antes de 404 cuando el recurso pertenece a otro estudiante.
- Ignorar cabeceras X-Actor-Id y roles enviados por cliente.
### Estados
- request -> sesión inválida -> 401
- request -> recurso ajeno -> 403 sin mutación
- request -> recurso propio -> operación permitida
### Tests obligatorios
- test_req_11_ac1_structure_only_returns_own_resources
- test_req_11_ac2_get_foreign_subject_or_subdivision_returns_403
- test_req_11_ac3_create_on_foreign_subject_returns_403
- test_req_11_ac4_edit_foreign_subject_or_subdivision_returns_403
- test_req_11_ac5_reorder_foreign_resources_returns_403
- test_req_11_ac6_delete_foreign_resources_returns_403
- test_req_11_ac7_request_without_session_returns_401
- test_req_11_ac8_all_resources_bound_to_owner_student_id
- test_ui_req_11_permission_error_display_flow
### Casos de error
- Sin sesión válida: 401 con detail 'Debes autenticarte para realizar esta operación'
- Recurso de otro estudiante: 403 con detail 'No tienes permiso para acceder a esos datos'
- Cabecera X-Actor-Id falsificada: 403 o 401 sin acceso a datos ajenos

## REQ-12: Integrar la identidad y sesión del estudiante en todas las operaciones de estructura académica.
### Criterios de aceptación (obligatorios)
- AC-1: Al crear materia o subdivisión, la identidad se obtiene de la sesión activa y se asocia al elemento.
- AC-2: Si la sesión no es válida, la operación se rechaza con 401 e informa autenticación requerida.
- AC-3: Mientras la sesión esté activa, todas las operaciones mantienen la misma identidad de estudiante.
- AC-4: La identidad y sesión se consumen mediante endpoints locales seguros del área de acceso, sin servicios externos.
### Cobertura UI obligatoria
- Vista /espacio-personal/estructura: formulario data-testid='create-subject-form' consume POST /api/estructura_acad_mica_materias_y_subdivisiones/subjects usando sesión activa.
- Vista /espacio-personal/estructura: formulario data-testid='create-subdivision-form' consume POST /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}/subdivisions.
- Vista /espacio-personal/estructura: manejo de 401 redirige a /login con mensaje data-testid='auth-required-message'.
### API
- POST /api/estructura_acad_mica_materias_y_subdivisiones/subjects -> 201 con materia asociada al student_id de la sesión.
- POST /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}/subdivisions -> 201 con subdivisión asociada al student_id de la sesión.
- Cualquier endpoint del prefijo -> 401 con detail 'Debes autenticarte para realizar esta operación' sin sesión válida.
### Datos
- subjects.student_id se asigna desde la sesión, nunca desde el cuerpo de la solicitud.
- subdivisions.student_id se asigna desde la sesión y coincide con subject.student_id.
- created_at y updated_at con valores por defecto del servidor.
### Seguridad
- Usar get_current_auth del área acceso_y_espacio_personal_del_estudiante.
- No aceptar student_id en payload de creación.
- Validar sesión en cada solicitud; 401 antes de cualquier operación.
### Estados
- session_active -> create subject -> subject_created con owner de sesión
- session_invalid -> create subject -> 401 sin persistencia
- session_active -> múltiples operaciones -> mismo student_id
### Tests obligatorios
- test_req_12_ac1_create_subject_assigns_session_student_id
- test_req_12_ac2_create_with_invalid_session_returns_401
- test_req_12_ac3_multiple_operations_keep_same_student_identity
- test_req_12_ac4_identity_consumed_from_local_auth_endpoints
- test_ui_req_12_create_subject_and_subdivision_flow
### Casos de error
- Sesión inválida o expirada: 401 con detail 'Debes autenticarte para realizar esta operación'
- Payload incluye student_id ajeno: student_id ignorado; recurso asociado a sesión

## Contrato de calidad
- Perfil: high
- UI: sí
- API: sí
- Base de datos: sí
- Autenticación/autorización: sí
- Auditoría: sí
- TypeScript estricto: sí
- Tests de componentes: sí
- Tests de integración backend: sí
- Seguridad backend: sí (autoridad: backend)
- E2E: sí (registro-y-creacion-de-materia, subdivisiones-jerarquia-y-renombrado, reordenamiento-y-eliminacion-en-cascada, aislamiento-entre-estudiantes)

## Interfaz y flujos E2E
- Rutas UI: /, /registro, /login, /espacio-personal, /espacio-personal/perfil, /espacio-personal/preferencias, /espacio-personal/estructura-academica, /espacio-personal/estructura-academica/materias/:materiaId, *
- Flujo `registro-y-creacion-de-materia` (REQ-01):
  - goto (path=/registro)
  - fill (label=Correo electrónico, value=ana.estudiante@example.com)
  - fill (label=Nombre de usuario, value=ana_estudiante)
  - fill (label=Contraseña, value=ClaveSegura2024)
  - fill (label=Unidad académica, value=Universidad Nacional)
  - click (role=button, name=Crear cuenta)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=space-shell)
  - goto (path=/espacio-personal/estructura-academica)
  - expect_visible (testId=academic-structure-page)
  - fill (label=Nombre de la materia, value=Matemáticas)
  - click (role=button, name=Crear materia)
  - expect_text (text=Matemáticas)
  - expect_visible (testId=materia-item)
- Flujo `subdivisiones-jerarquia-y-renombrado` (REQ-04):
  - goto (path=/espacio-personal/estructura-academica)
  - expect_visible (testId=materia-item)
  - click (role=button, name=Abrir materia Matemáticas)
  - expect_visible (testId=materia-detalle)
  - select (label=Criterio de subdivisión, value=capitulos)
  - click (role=button, name=Guardar criterio)
  - expect_text (text=Capítulos)
  - fill (label=Nombre de la subdivisión, value=Capítulo 1: Álgebra)
  - click (role=button, name=Crear subdivisión)
  - expect_text (text=Capítulo 1: Álgebra)
  - click (role=button, name=Agregar subdivisión en Capítulo 1: Álgebra)
  - fill (label=Nombre de la subdivisión, value=Unidad 1.1: Ecuaciones)
  - click (role=button, name=Crear subdivisión)
  - expect_text (text=Unidad 1.1: Ecuaciones)
  - click (role=button, name=Renombrar Capítulo 1: Álgebra)
  - fill (label=Nuevo nombre, value=Capítulo 1: Álgebra Básica)
  - click (role=button, name=Guardar nombre)
  - expect_text (text=Capítulo 1: Álgebra Básica)
  - expect_text (text=Unidad 1.1: Ecuaciones)
- Flujo `reordenamiento-y-eliminacion-en-cascada` (REQ-07):
  - goto (path=/espacio-personal/estructura-academica)
  - expect_visible (testId=materia-item)
  - fill (label=Nombre de la materia, value=Historia)
  - click (role=button, name=Crear materia)
  - expect_text (text=Historia)
  - click (role=button, name=Mover Historia arriba)
  - expect_visible (testId=materia-item)
  - click (role=button, name=Abrir materia Matemáticas)
  - expect_visible (testId=materia-detalle)
  - click (role=button, name=Eliminar Capítulo 1: Álgebra Básica)
  - click (role=button, name=Confirmar eliminación)
  - expect_text (text=No hay subdivisiones)
  - goto (path=/espacio-personal/estructura-academica)
  - click (role=button, name=Eliminar materia Historia)
  - click (role=button, name=Confirmar eliminación)
  - expect_text (text=Matemáticas)
- Flujo `aislamiento-entre-estudiantes` (REQ-11):
  - api (path=/api/acceso_y_espacio_personal_del_estudiante/auth/logout, method=POST)
  - goto (path=/registro)
  - fill (label=Correo electrónico, value=luis.estudiante@example.com)
  - fill (label=Nombre de usuario, value=luis_estudiante)
  - fill (label=Contraseña, value=ClaveSegura2024)
  - fill (label=Unidad académica, value=Instituto Técnico)
  - click (role=button, name=Crear cuenta)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=space-shell)
  - goto (path=/espacio-personal/estructura-academica)
  - expect_visible (testId=academic-structure-page)
  - expect_text (text=No tienes materias registradas)
  - api (path=/api/estructura_acad_mica_materias_y_subdivisiones/materias, method=GET)

## Reglas transversales
- Toda materia y subdivisión se asocia al estudiante autenticado y se aísla por usuario.
- La autorización se valida en backend; el cliente nunca decide permisos.
- Las operaciones sin sesión válida responden 401 con mensaje en español.
- Las operaciones sobre datos ajenos responden 403 con mensaje en español.
- Los nombres vacíos o solo con espacios se rechazan con 422 en español.
- La jerarquía se conserva al renombrar y se elimina en cascada al borrar.
- El orden de materias y subdivisiones se persiste y se respeta en consultas.
- PostgreSQL en producción con migraciones Alembic versionadas.
- Los errores HTTP usan detail en español y códigos consistentes.
- Las pruebas de integración cubren aislamiento, jerarquía y cascadas.
