# Contrato técnico: apuntes_creaci_n_edici_n_y_consulta

## REQ-01: Permitir que el estudiante cree apuntes con texto enriquecido asociados a una materia y subdivisión propias.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado con título, contenido, materia y subdivisión válidos crea apunte con id único.
- AC-2: Título vacío o solo espacios se rechaza con 'El título del apunte es obligatorio'.
- AC-3: Contenido vacío o solo espacios se rechaza con 'El contenido del apunte es obligatorio'.
- AC-4: Materia ausente se rechaza con 'La materia es obligatoria'.
- AC-5: Subdivisión ausente se rechaza con 'La subdivisión es obligatoria'.
- AC-6: Materia inexistente o de otro estudiante se rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-7: Subdivisión inexistente se rechaza con 'La subdivisión no existe'.
- AC-8: Subdivisión que no pertenece a la materia indicada se rechaza con 'La subdivisión no pertenece a la materia indicada'.
- AC-9: Sin sesión se rechaza con 'Debe autenticarse'.
- AC-10: El formato de texto enriquecido se conserva y se muestra en consultas posteriores.
- AC-11: Todo apunte queda asociado al estudiante propietario y es inaccesible para otros.
### Cobertura UI obligatoria
- Vista /espacio-personal/apuntes/nuevo: formulario con título, editor de texto enriquecido, selector de materia y subdivisión; botón 'Guardar apunte' consume POST /api/apuntes_creaci_n_edici_n_y_consulta/apuntes.
- Vista /espacio-personal/apuntes: listado con data-testid='apuntes-list' y botón 'Nuevo apunte'.
- Selector de subdivisiones consume GET /api/estructura_acad_mica_materias_y_subdivisiones/materias/{id}/subdivisiones.
### API
- POST /api/apuntes_creaci_n_edici_n_y_consulta/apuntes -> 201 con id, titulo, contenido, materia_id, subdivisión_id, creado_en.
- POST /api/apuntes_creaci_n_edici_n_y_consulta/apuntes -> 401 sin sesión, detail 'Debe autenticarse'.
- POST /api/apuntes_creaci_n_edici_n_y_consulta/apuntes -> 403 materia ajena o inexistente, detail 'No tiene permiso para acceder a esos datos'.
- POST /api/apuntes_creaci_n_edici_n_y_consulta/apuntes -> 404 subdivisión inexistente, detail 'La subdivisión no existe'.
- POST /api/apuntes_creaci_n_edici_n_y_consulta/apuntes -> 422 título/contenido/materia/subdivisión inválidos o subdivisión de otra materia.
### Datos
- Tabla apuntes: id PK, student_id FK students NOT NULL, subject_id FK subjects NOT NULL, subdivision_id FK subdivisions NOT NULL.
- Columnas titulo TEXT NOT NULL y contenido TEXT NOT NULL, sin valores vacíos ni solo espacios.
- creado_en y actualizado_en con default now; actualizado_en se actualiza en cada edición.
- Índice en (student_id, subject_id, subdivision_id) para navegación y búsqueda.
### Seguridad
- Sesión válida obligatoria; identidad derivada del token, nunca del cuerpo.
- Verificar propiedad de materia y subdivisión antes de crear.
- Verificar que la subdivisión pertenece a la materia indicada.
- Nunca confiar en cabeceras X-Actor-* ni en localStorage para autorización.
### Estados
- inexistente -> POST válido -> apunte creado (201)
- inexistente -> POST inválido -> sin persistencia (4xx)
### Tests obligatorios
- test_req_01_ac1_create_note_positive
- test_req_01_ac2_empty_title_negative
- test_req_01_ac3_empty_content_negative
- test_req_01_ac4_missing_subject_negative
- test_req_01_ac5_missing_subdivision_negative
- test_req_01_ac6_foreign_subject_forbidden
- test_req_01_ac7_missing_subdivision_not_found
- test_req_01_ac8_subdivision_subject_mismatch
- test_req_01_ac9_unauthenticated_401
- test_req_01_ac10_rich_text_preserved
- test_req_01_ac11_owner_isolation
- test_ui_req_01_create_note_flow
### Casos de error
- Sin sesión: 401 'Debe autenticarse'
- Título vacío o solo espacios: 422 'El título del apunte es obligatorio'
- Contenido vacío o solo espacios: 422 'El contenido del apunte es obligatorio'
- Materia ausente: 422 'La materia es obligatoria'
- Subdivisión ausente: 422 'La subdivisión es obligatoria'
- Materia de otro estudiante o inexistente: 403 'No tiene permiso para acceder a esos datos'
- Subdivisión inexistente: 404 'La subdivisión no existe'
- Subdivisión de otra materia: 422 'La subdivisión no pertenece a la materia indicada'

## REQ-02: Permitir que el estudiante edite título y contenido de sus apuntes conservando su ubicación.
### Criterios de aceptación (obligatorios)
- AC-1: Edición válida de título o contenido guarda cambios y se refleja en consultas posteriores.
- AC-2: Título vacío o solo espacios se rechaza con 'El título del apunte es obligatorio'.
- AC-3: Contenido vacío o solo espacios se rechaza con 'El contenido del apunte es obligatorio'.
- AC-4: Apunte de otro estudiante se rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-5: Apunte inexistente se rechaza con 'El apunte no existe'.
- AC-6: Sin sesión se rechaza con 'Debe autenticarse'.
- AC-7: La materia y la subdivisión del apunte se conservan al editar título o contenido.
### Cobertura UI obligatoria
- Vista /espacio-personal/apuntes/:apunteId/editar: formulario con título y editor enriquecido; botón 'Guardar cambios' consume PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id}.
- Vista /espacio-personal/apuntes/:apunteId: botón 'Editar' navega al formulario de edición.
### API
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id} -> 200 con apunte actualizado.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id} -> 401 sin sesión, detail 'Debe autenticarse'.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id} -> 403 apunte ajeno, detail 'No tiene permiso para acceder a esos datos'.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id} -> 404 apunte inexistente, detail 'El apunte no existe'.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id} -> 422 título o contenido vacíos.
### Datos
- PATCH solo modifica titulo, contenido y actualizado_en.
- subject_id y subdivision_id permanecen inmutables en PATCH.
- Validación de no vacío tras trim en titulo y contenido.
### Seguridad
- Sesión válida obligatoria.
- Verificar student_id del apunte antes de actualizar; 403 antes de 404 para ajenos.
- No permitir cambio de materia o subdivisión vía PATCH.
### Estados
- apunte existente -> PATCH válido -> apunte actualizado (200)
- apunte existente -> PATCH inválido -> sin cambios (4xx)
### Tests obligatorios
- test_req_02_ac1_update_note_positive
- test_req_02_ac2_empty_title_negative
- test_req_02_ac3_empty_content_negative
- test_req_02_ac4_foreign_note_forbidden
- test_req_02_ac5_missing_note_not_found
- test_req_02_ac6_unauthenticated_401
- test_req_02_ac7_location_preserved
- test_ui_req_02_edit_note_flow
### Casos de error
- Sin sesión: 401 'Debe autenticarse'
- Título vacío o solo espacios: 422 'El título del apunte es obligatorio'
- Contenido vacío o solo espacios: 422 'El contenido del apunte es obligatorio'
- Apunte de otro estudiante: 403 'No tiene permiso para acceder a esos datos'
- Apunte inexistente: 404 'El apunte no existe'

## REQ-03: Permitir que el estudiante navegue su estructura académica para localizar y abrir apuntes por materia y subdivisión.
### Criterios de aceptación (obligatorios)
- AC-1: La estructura se presenta con materias y subdivisiones jerárquicas en el orden definido.
- AC-2: Al seleccionar una materia se muestran sus subdivisiones y apuntes asociados directamente.
- AC-3: Al seleccionar una subdivisión se muestran sus subdivisiones hijas y apuntes asociados directamente.
- AC-4: Al abrir un apunte se muestra junto con su materia y subdivisión.
- AC-5: Navegar por materia o subdivisión ajena se rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-6: Sin sesión se rechaza con 'Debe autenticarse'.
- AC-7: Solo se muestran apuntes de la materia o subdivisión seleccionada y del estudiante autenticado.
### Cobertura UI obligatoria
- Vista /espacio-personal/apuntes: árbol jerárquico con data-testid='apuntes-tree' consume GET /api/apuntes_creaci_n_edici_n_y_consulta/navegacion.
- Vista /espacio-personal/apuntes/materia/:materiaId: lista subdivisiones y apuntes directos consume GET /api/apuntes_creaci_n_edici_n_y_consulta/materias/{id}/apuntes.
- Vista /espacio-personal/apuntes/subdivision/:subdivisionId: lista hijas y apuntes directos consume GET /api/apuntes_creaci_n_edici_n_y_consulta/subdivisiones/{id}/apuntes.
- Vista /espacio-personal/apuntes/:apunteId: detalle con materia y subdivisión consume GET /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id}.
### API
- GET /api/apuntes_creaci_n_edici_n_y_consulta/navegacion -> 200 árbol de materias y subdivisiones del estudiante.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/materias/{id}/apuntes -> 200 subdivisiones y apuntes directos; 403 ajena; 404 inexistente.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/subdivisiones/{id}/apuntes -> 200 hijas y apuntes directos; 403 ajena; 404 inexistente.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{id} -> 200 apunte con materia y subdivisión; 403 ajeno; 404 inexistente.
- Todos -> 401 sin sesión, detail 'Debe autenticarse'.
### Datos
- Orden de materias y subdivisiones por columna position ascendente.
- Apuntes directos filtrados por subject_id o subdivision_id exactos.
- Subdivisiones hijas filtradas por parent_id.
### Seguridad
- Sesión válida obligatoria en todos los endpoints.
- Verificar propiedad de materia, subdivisión y apunte; 403 antes de 404.
- Filtrar siempre por student_id autenticado.
### Estados
- navegación -> selección materia -> listado subdivisiones y apuntes
- navegación -> selección subdivisión -> listado hijas y apuntes
- listado -> abrir apunte -> detalle con ubicación
### Tests obligatorios
- test_req_03_ac1_tree_ordered_positive
- test_req_03_ac2_subject_notes_positive
- test_req_03_ac3_subdivision_children_positive
- test_req_03_ac4_note_detail_with_location
- test_req_03_ac5_foreign_navigation_forbidden
- test_req_03_ac6_unauthenticated_401
- test_req_03_ac7_only_owner_notes
- test_ui_req_03_hierarchical_navigation_flow
### Casos de error
- Sin sesión: 401 'Debe autenticarse'
- Materia de otro estudiante: 403 'No tiene permiso para acceder a esos datos'
- Subdivisión de otro estudiante: 403 'No tiene permiso para acceder a esos datos'
- Apunte de otro estudiante: 403 'No tiene permiso para acceder a esos datos'
- Materia o subdivisión inexistente: 404

## REQ-04: Permitir que el estudiante busque sus apuntes por texto en título y contenido.
### Criterios de aceptación (obligatorios)
- AC-1: La búsqueda devuelve apuntes del estudiante cuyo título o contenido contienen el término.
- AC-2: Cada resultado incluye materia y subdivisión de ubicación.
- AC-3: Término vacío o solo espacios se rechaza con 'El término de búsqueda es obligatorio'.
- AC-4: Sin coincidencias se informa 'No se encontraron apuntes'.
- AC-5: Sin sesión se rechaza con 'Debe autenticarse'.
- AC-6: Los resultados se limitan al estudiante autenticado y nunca incluyen apuntes ajenos.
### Cobertura UI obligatoria
- Vista /espacio-personal/apuntes/buscar: campo de búsqueda y botón 'Buscar' consumen GET /api/apuntes_creaci_n_edici_n_y_consulta/buscar?q=.
- Listado de resultados con data-testid='busqueda-resultados' mostrando materia y subdivisión.
- Estado vacío con data-testid='busqueda-vacia' y texto 'No se encontraron apuntes'.
### API
- GET /api/apuntes_creaci_n_edici_n_y_consulta/buscar?q=termino -> 200 lista de apuntes con materia y subdivisión.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/buscar?q= -> 422 'El término de búsqueda es obligatorio'.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/buscar -> 401 sin sesión, detail 'Debe autenticarse'.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/buscar?q=sincoincidencias -> 200 lista vacía.
### Datos
- Búsqueda case-insensitive sobre titulo y contenido.
- Filtro obligatorio por student_id autenticado.
- Resultados incluyen subject_id, subject_name, subdivision_id, subdivision_name.
### Seguridad
- Sesión válida obligatoria.
- Nunca devolver apuntes de otro estudiante.
- Validar término no vacío tras trim.
### Estados
- búsqueda -> término válido -> resultados o lista vacía
- búsqueda -> término inválido -> 422 sin consulta
### Tests obligatorios
- test_req_04_ac1_search_by_title_and_content_positive
- test_req_04_ac2_results_include_location
- test_req_04_ac3_empty_term_negative
- test_req_04_ac4_no_results_empty_list
- test_req_04_ac5_unauthenticated_401
- test_req_04_ac6_owner_isolation
- test_ui_req_04_search_flow
### Casos de error
- Sin sesión: 401 'Debe autenticarse'
- Término vacío o solo espacios: 422 'El término de búsqueda es obligatorio'
- Sin coincidencias: 200 lista vacía y mensaje 'No se encontraron apuntes'
- Apuntes de otro estudiante con el término: No aparecen en resultados

## REQ-05: Permitir al estudiante localizar sus apuntes por materia o subdivisión, combinando texto y ubicación.
### Criterios de aceptación (obligatorios)
- AC-1: Buscar por materia propia devuelve apuntes de la materia y todas sus subdivisiones.
- AC-2: Buscar por subdivisión propia devuelve apuntes de la subdivisión y todas sus hijas.
- AC-3: Combinar término con materia o subdivisión devuelve solo apuntes que cumplen ambas condiciones.
- AC-4: Materia o subdivisión inexistente rechaza búsqueda con 'El elemento no existe'.
- AC-5: Materia o subdivisión de otro estudiante rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-6: Sin sesión rechaza búsqueda con 'Debe autenticarse'.
- AC-7: Resultados incluyen materia y subdivisión de ubicación.
### Cobertura UI obligatoria
- Vista /espacio-personal/apuntes: formulario de búsqueda con término, selector de materia y subdivisión; consume GET /api/apuntes_creaci_n_edici_n_y_consulta/apuntes.
- Tabla #apuntes-list muestra título, materia y subdivisión; estado vacío #apuntes-empty.
### API
- GET /api/apuntes_creaci_n_edici_n_y_consulta/apuntes?q=&materia_id=&subdivision_id= -> 200 lista con materia y subdivisión; 401 sin sesión; 403 ubicación ajena; 404 ubicación inexistente.
### Datos
- apuntes.materia_id y apuntes.subdivision_id no nulos; subdivisión pertenece a materia.
- Búsqueda por materia incluye descendientes recursivos de subdivisiones.
- Búsqueda por subdivisión incluye subdivisión y descendientes.
### Seguridad
- Sesión válida obligatoria; 401 antes de validar existencia.
- Verificar propiedad de materia/subdivisión antes de consultar apuntes; 403 si ajena.
### Estados
- sin_filtro -> buscar_por_ubicacion -> resultados_filtrados
### Tests obligatorios
- test_req_05_ac1_search_by_subject_includes_descendants
- test_req_05_ac2_search_by_subdivision_includes_children
- test_req_05_ac3_combined_text_and_location_filter
- test_req_05_ac4_nonexistent_location_returns_404
- test_req_05_ac5_foreign_location_returns_403
- test_req_05_ac6_unauthenticated_returns_401
- test_req_05_ac7_results_include_location_fields
- test_ui_req_05_search_form_flow
### Casos de error
- Sin sesión: 401 con detail 'Debe autenticarse'
- Materia o subdivisión inexistente: 404 con detail 'El elemento no existe'
- Materia o subdivisión de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Término vacío con ubicación válida: 200 devuelve apuntes de la ubicación

## REQ-06: Permitir consultar un apunte en modo lectura con su ubicación sin riesgo de edición.
### Criterios de aceptación (obligatorios)
- AC-1: Visualizar apunte propio muestra título, contenido enriquecido, materia y subdivisión.
- AC-2: Modo lectura no permite modificaciones sobre el apunte.
- AC-3: Apunte de otro estudiante rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-4: Apunte inexistente rechaza con 'El apunte no existe'.
- AC-5: Sin sesión rechaza con 'Debe autenticarse'.
- AC-6: Toda visualización muestra la ubicación dentro de la materia.
### Cobertura UI obligatoria
- Vista /espacio-personal/apuntes/:apunteId en modo lectura; consume GET /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{apunte_id}.
- Contenedor #apunte-readonly sin controles de edición; muestra #apunte-ubicacion con materia y subdivisión.
### API
- GET /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{apunte_id} -> 200 con título, contenido, materia y subdivisión; 401 sin sesión; 403 apunte ajeno; 404 inexistente.
### Datos
- Respuesta incluye materia_nombre y subdivision_nombre.
- Contenido enriquecido almacenado como texto; no se modifica en lectura.
### Seguridad
- Sesión válida obligatoria; 401 antes de buscar existencia.
- Verificar propiedad del apunte; 403 si ajeno antes de 404.
### Estados
- lista_apuntes -> abrir_apunte -> modo_lectura
### Tests obligatorios
- test_req_06_ac1_get_own_note_returns_content_and_location
- test_req_06_ac2_readonly_view_has_no_edit_controls
- test_req_06_ac3_foreign_note_returns_403
- test_req_06_ac4_nonexistent_note_returns_404
- test_req_06_ac5_unauthenticated_returns_401
- test_req_06_ac6_location_present_in_all_views
- test_ui_req_06_readonly_view_flow
### Casos de error
- Sin sesión: 401 con detail 'Debe autenticarse'
- Apunte de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Apunte inexistente: 404 con detail 'El apunte no existe'

## REQ-07: Permitir eliminar apuntes propios manteniendo intactos los demás apuntes.
### Criterios de aceptación (obligatorios)
- AC-1: Eliminar apunte propio lo borra y deja de aparecer en consultas, búsquedas y navegación.
- AC-2: Apunte de otro estudiante rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-3: Apunte inexistente rechaza con 'El apunte no existe'.
- AC-4: Sin sesión rechaza con 'Debe autenticarse'.
- AC-5: Otros apuntes de la materia y subdivisión permanecen intactos.
### Cobertura UI obligatoria
- Botón #apunte-delete en vista de apunte y tabla; consume DELETE /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{apunte_id}.
- Confirmación #apunte-delete-confirm y redirección a #apuntes-list.
### API
- DELETE /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{apunte_id} -> 204 sin contenido; 401 sin sesión; 403 apunte ajeno; 404 inexistente.
### Datos
- Eliminación física del registro apunte; sin papelera.
- No afecta materias, subdivisiones ni otros apuntes.
### Seguridad
- Sesión válida obligatoria; 401 antes de existencia.
- Verificar propiedad del apunte; 403 si ajeno.
### Estados
- apunte_existente -> confirmar_eliminacion -> apunte_eliminado
### Tests obligatorios
- test_req_07_ac1_delete_own_note_removes_from_queries
- test_req_07_ac2_delete_foreign_note_returns_403
- test_req_07_ac3_delete_nonexistent_note_returns_404
- test_req_07_ac4_delete_unauthenticated_returns_401
- test_req_07_ac5_delete_preserves_sibling_notes
- test_ui_req_07_delete_flow
### Casos de error
- Sin sesión: 401 con detail 'Debe autenticarse'
- Apunte de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Apunte inexistente: 404 con detail 'El apunte no existe'

## REQ-08: Permitir mover apuntes entre subdivisiones y materias propias conservando título y contenido.
### Criterios de aceptación (obligatorios)
- AC-1: Indicar nueva subdivisión propia reasocia el apunte y refleja nueva ubicación.
- AC-2: Indicar nueva materia propia reasocia el apunte a la materia y a una subdivisión de ella.
- AC-3: Subdivisión de destino inexistente rechaza con 'La subdivisión no existe'.
- AC-4: Subdivisión que no pertenece a la materia indicada rechaza con 'La subdivisión no pertenece a la materia indicada'.
- AC-5: Materia o subdivisión de destino ajena rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-6: Apunte de otro estudiante rechaza con 'No tiene permiso para acceder a esos datos'.
- AC-7: Sin sesión rechaza con 'Debe autenticarse'.
- AC-8: Reorganizar conserva título y contenido del apunte.
### Cobertura UI obligatoria
- Formulario #apunte-move en vista de apunte con selectores de materia y subdivisión; consume PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{apunte_id}/ubicacion.
- Actualiza #apunte-ubicacion tras guardar.
### API
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/apuntes/{apunte_id}/ubicacion -> 200 con nueva materia y subdivisión; 401 sin sesión; 403 apunte o destino ajeno; 404 apunte o subdivisión inexistente; 422 subdivisión no pertenece a materia.
### Datos
- apuntes.materia_id y apuntes.subdivision_id actualizados atómicamente.
- subdivision_id debe pertenecer a materia_id.
- Título y contenido no cambian.
### Seguridad
- Sesión válida obligatoria; 401 antes de validar existencia.
- Verificar propiedad del apunte y del destino; 403 si ajenos.
### Estados
- apunte_en_ubicacion_actual -> mover_a_nueva_ubicacion -> apunte_reubicado
### Tests obligatorios
- test_req_08_ac1_move_to_own_subdivision_updates_location
- test_req_08_ac2_move_to_own_subject_with_subdivision
- test_req_08_ac3_move_nonexistent_subdivision_returns_404
- test_req_08_ac4_subdivision_not_in_subject_returns_422
- test_req_08_ac5_move_to_foreign_destination_returns_403
- test_req_08_ac6_move_foreign_note_returns_403
- test_req_08_ac7_move_unauthenticated_returns_401
- test_req_08_ac8_move_preserves_title_and_content
- test_ui_req_08_move_flow
### Casos de error
- Sin sesión: 401 con detail 'Debe autenticarse'
- Apunte de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Materia o subdivisión de destino ajena: 403 con detail 'No tiene permiso para acceder a esos datos'
- Subdivisión inexistente: 404 con detail 'La subdivisión no existe'
- Subdivisión no pertenece a materia indicada: 422 con detail 'La subdivisión no pertenece a la materia indicada'

## REQ-09: Al eliminar una materia o subdivisión, eliminar también sus apuntes para no dejar apuntes sin ubicación.
### Criterios de aceptación (obligatorios)
- AC-1: Eliminar una subdivisión con apuntes elimina los apuntes de esa subdivisión.
- AC-2: Eliminar una subdivisión con apuntes elimina los apuntes de todas sus subdivisiones hijas.
- AC-3: Eliminar una materia con apuntes elimina los apuntes de esa materia.
- AC-4: Eliminar una materia con apuntes elimina los apuntes de todas sus subdivisiones.
- AC-5: Los apuntes eliminados por cascada dejan de aparecer en consultas, búsquedas y navegaciones posteriores.
- AC-6: Los apuntes de otras materias y subdivisiones del estudiante permanecen intactos.
### Cobertura UI obligatoria
- View (/espacio-personal/estructura-academica): botón 'Eliminar materia' consume DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}.
- View (/espacio-personal/estructura-academica/materias/:materiaId): botón 'Eliminar subdivisión' consume DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id}.
- View (/espacio-personal/apuntes): lista de apuntes consume GET /api/apuntes_creaci_n_edici_n_y_consulta/notes y refleja la eliminación en cascada.
### API
- DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subdivisions/{subdivision_id} -> 204; elimina subdivisión, hijas y apuntes asociados.
- DELETE /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id} -> 204; elimina materia, subdivisiones y apuntes asociados.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/notes -> 200; excluye apuntes eliminados por cascada.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id} -> 404 si el apunte fue eliminado por cascada.
### Datos
- notes.subdivision_id NOT NULL, FK subdivisions.id ON DELETE CASCADE.
- notes.subject_id NOT NULL, FK subjects.id ON DELETE CASCADE.
- subdivisions.parent_id FK subdivisions.id ON DELETE CASCADE.
- subdivisions.subject_id FK subjects.id ON DELETE CASCADE.
- Eliminación en cascada debe ejecutarse en una sola transacción.
### Seguridad
- Solo el estudiante propietario puede eliminar su materia o subdivisión.
- DELETE sin sesión válida devuelve 401.
- DELETE sobre materia o subdivisión de otro estudiante devuelve 403.
### Estados
- subdivision_active -> DELETE subdivision -> subdivision_deleted_and_notes_deleted
- subject_active -> DELETE subject -> subject_deleted_and_notes_deleted
### Tests obligatorios
- test_req_09_ac1_delete_subdivision_cascades_notes
- test_req_09_ac2_delete_subdivision_cascades_child_notes
- test_req_09_ac3_delete_subject_cascades_notes
- test_req_09_ac4_delete_subject_cascades_subdivision_notes
- test_req_09_ac5_deleted_notes_absent_from_queries_and_search
- test_req_09_ac6_other_subject_notes_remain_intact
- test_req_09_delete_subdivision_unauthorized_401
- test_req_09_delete_subdivision_foreign_403
- test_req_09_delete_subdivision_not_found_404
- test_req_09_delete_subject_foreign_403
- test_ui_req_09_delete_subdivision_removes_notes_from_list
### Casos de error
- DELETE subdivisión sin sesión válida: 401 con detail 'Debes autenticarte para realizar esta operación'
- DELETE subdivisión de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- DELETE subdivisión inexistente: 404 con detail 'La subdivisión no existe'
- DELETE materia de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- DELETE materia inexistente: 404 con detail 'La materia no existe'

## REQ-10: Aislar los apuntes por estudiante para que solo el propietario pueda consultarlos o modificarlos.
### Criterios de aceptación (obligatorios)
- AC-1: Consultas, búsquedas, navegación y visualización devuelven solo apuntes del estudiante autenticado.
- AC-2: Consultar un apunte de otro estudiante devuelve 403 con mensaje de permiso.
- AC-3: Editar un apunte de otro estudiante devuelve 403 con mensaje de permiso.
- AC-4: Reorganizar un apunte de otro estudiante devuelve 403 con mensaje de permiso.
- AC-5: Eliminar un apunte de otro estudiante devuelve 403 con mensaje de permiso.
- AC-6: Solicitud sin sesión válida devuelve 401 con mensaje de autenticación.
- AC-7: Todo apunte queda asociado a la identidad del estudiante propietario.
### Cobertura UI obligatoria
- View (/espacio-personal/apuntes): lista y búsqueda consumen GET /api/apuntes_creaci_n_edici_n_y_consulta/notes y GET /api/apuntes_creaci_n_edici_n_y_consulta/notes/search.
- View (/espacio-personal/apuntes/:apunteId): detalle en modo lectura consume GET /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id}.
- View (/espacio-personal/apuntes/:apunteId/editar): formulario consume PATCH /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id}.
- Botón 'Eliminar apunte' consume DELETE /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id}.
- Botón 'Reorganizar' consume PATCH /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id}/location.
### API
- GET /api/apuntes_creaci_n_edici_n_y_consulta/notes -> 200; solo apuntes del estudiante autenticado.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/notes/search -> 200; solo apuntes del estudiante autenticado.
- GET /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id} -> 200 si propietario; 403 si ajeno; 404 si inexistente.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id} -> 200 si propietario; 403 si ajeno.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id}/location -> 200 si propietario; 403 si ajeno.
- DELETE /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id} -> 204 si propietario; 403 si ajeno.
### Datos
- notes.student_id NOT NULL, FK students.id ON DELETE CASCADE.
- Toda consulta filtra por notes.student_id = sesión actual.
- Índice compuesto en notes(student_id, subject_id, subdivision_id).
### Seguridad
- Autorización en backend; nunca confiar en cabeceras o localStorage.
- Verificar propiedad antes de buscar existencia: 403 antes de 404.
- Sin sesión válida devolver 401 en todos los endpoints de apuntes.
### Estados
- note_owned -> foreign_access_attempt -> 403_no_mutation
- note_owned -> unauthenticated_attempt -> 401_no_mutation
### Tests obligatorios
- test_req_10_ac1_list_and_search_only_own_notes
- test_req_10_ac2_get_foreign_note_403_before_404
- test_req_10_ac3_patch_foreign_note_403_no_mutation
- test_req_10_ac4_patch_foreign_note_location_403_no_mutation
- test_req_10_ac5_delete_foreign_note_403_no_mutation
- test_req_10_ac6_unauthenticated_requests_401
- test_req_10_ac7_note_persists_owner_student_id
- test_req_10_header_spoofing_does_not_escalate_privileges
- test_ui_req_10_foreign_note_detail_shows_permission_error
### Casos de error
- GET apunte de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- PATCH apunte de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- PATCH location de apunte de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- DELETE apunte de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- Cualquier operación sin sesión válida: 401 con detail 'Debes autenticarte para realizar esta operación'
- GET apunte inexistente del propio estudiante: 404 con detail 'El apunte no existe'

## REQ-11: Atribuir apuntes de forma consistente a la identidad y estructura académica del estudiante mediante endpoints locales seguros.
### Criterios de aceptación (obligatorios)
- AC-1: Crear, editar, reorganizar o eliminar un apunte obtiene la identidad desde la sesión activa.
- AC-2: Sesión inválida en cualquier operación sobre apuntes devuelve 401 con mensaje de autenticación.
- AC-3: Mientras la sesión esté activa, todas las operaciones mantienen la misma identidad de estudiante.
- AC-4: La identidad y sesión se consumen mediante endpoints locales de Acceso y Espacio Personal.
- AC-5: La estructura de materias y subdivisiones se consume mediante endpoints locales de Estructura Académica.
- AC-6: El módulo funciona sin dependencias de servicios externos obligatorios.
### Cobertura UI obligatoria
- View (/espacio-personal/apuntes/nuevo): formulario consume POST /api/apuntes_creaci_n_edici_n_y_consulta/notes y GET /api/estructura_acad_mica_materias_y_subdivisiones/materias.
- View (/espacio-personal/apuntes/:apunteId/editar): formulario consume PATCH /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id}.
- View (/espacio-personal/apuntes): navegación jerárquica consume GET /api/estructura_acad_mica_materias_y_subdivisiones/subjects/{subject_id}/subdivisions.
- AuthContext consume GET /api/acceso_y_espacio_personal_del_estudiante/auth/me para identidad de sesión.
### API
- POST /api/apuntes_creaci_n_edici_n_y_consulta/notes -> 201; student_id tomado de la sesión.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id} -> 200; student_id inmutable.
- PATCH /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id}/location -> 200; valida materia y subdivisión del estudiante.
- DELETE /api/apuntes_creaci_n_edici_n_y_consulta/notes/{note_id} -> 204.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 identidad; 401 sin sesión.
- GET /api/estructura_acad_mica_materias_y_subdivisiones/materias -> 200 materias del estudiante.
### Datos
- notes.student_id se asigna desde la sesión y no es editable por el cliente.
- notes.subject_id y notes.subdivision_id deben pertenecer al estudiante autenticado.
- notes.created_at y notes.updated_at con valores por defecto del servidor.
### Seguridad
- Identidad derivada exclusivamente de la sesión firmada o sesión de servidor.
- Rechazar student_id en el cuerpo de la solicitud si difiere de la sesión.
- Validar pertenencia de materia y subdivisión antes de crear o reorganizar.
### Estados
- session_active -> create_note -> note_owned_by_session_student
- session_revoked -> any_note_operation -> 401_no_mutation
### Tests obligatorios
- test_req_11_ac1_create_note_uses_session_identity
- test_req_11_ac2_invalid_session_returns_401_no_mutation
- test_req_11_ac3_same_identity_across_operations_in_session
- test_req_11_ac4_identity_consumed_from_local_auth_endpoint
- test_req_11_ac5_structure_consumed_from_local_structure_endpoint
- test_req_11_ac6_no_external_service_dependency
- test_req_11_create_note_foreign_subject_403
- test_req_11_create_note_foreign_subdivision_403
- test_req_11_create_note_spoofed_student_id_403
- test_req_11_patch_location_missing_subdivision_404
- test_req_11_operation_after_logout_401
- test_ui_req_11_create_note_flow_uses_authenticated_identity
### Casos de error
- POST apunte sin sesión válida: 401 con detail 'Debes autenticarte para realizar esta operación'
- POST apunte con materia de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- POST apunte con subdivisión de otro estudiante: 403 con detail 'No tienes permiso para acceder a estos datos'
- POST apunte con student_id distinto al de la sesión: 403 con detail 'No tienes permiso para acceder a estos datos'
- PATCH location con subdivisión inexistente: 404 con detail 'La subdivisión no existe'
- Operación tras logout con sesión revocada: 401 con detail 'Debes autenticarte para realizar esta operación'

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
- E2E: sí (setup-y-registro, registro-y-creacion-de-apunte, edicion-busqueda-y-lectura, eliminacion-de-apunte-y-aislamiento)

## Interfaz y flujos E2E
- Rutas UI: /, /registro, /login, /espacio-personal, /espacio-personal/estructura-academica, /espacio-personal/estructura-academica/materias/:materiaId, /espacio-personal/apuntes, /espacio-personal/apuntes/nuevo, /espacio-personal/apuntes/:apunteId, /espacio-personal/apuntes/:apunteId/editar, /espacio-personal/apuntes/buscar
- Flujo `setup-y-registro` (REQ-01):
  - api (path=/setup, method=POST, body={"email": "estudiante@example.com", "username": "estudiante", "password": "Password123", "academic_unit": "Universidad Nacional"})
  - goto (path=/registro)
  - fill (label=Correo electrónico, value=estudiante2@example.com)
  - fill (label=Nombre de usuario, value=estudiante2)
  - fill (label=Contraseña, value=Password123)
  - fill (label=Unidad académica, value=Universidad Nacional)
  - click (role=button, name=Registrarse)
  - expect_url (path=/login)
  - expect_visible (testId=login-form)
- Flujo `registro-y-creacion-de-apunte` (REQ-01):
  - api (path=/setup, method=POST, body={"email": "estudiante@example.com", "username": "estudiante", "password": "Password123", "academic_unit": "Universidad Nacional"})
  - goto (path=/login)
  - fill (label=Correo o nombre de usuario, value=estudiante@example.com)
  - fill (label=Contraseña, value=Password123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=app-shell)
  - api (path=/api/estructura_acad_mica_materias_y_subdivisiones/materias, method=POST, body={"nombre": "Matemáticas", "criterio_subdivision": "Unidades"})
  - api (path=/api/estructura_acad_mica_materias_y_subdivisiones/materias/${materiaId}/subdivisiones, method=POST, body={"nombre": "Unidad 1", "padre_id": null})
  - goto (path=/espacio-personal/apuntes/nuevo)
  - fill (label=Título, value=Derivadas básicas)
  - fill (label=Contenido, value=Reglas de derivación para funciones polinómicas.)
  - select (label=Materia, value=${materiaId})
  - select (label=Subdivisión, value=${subdivisionId})
  - click (role=button, name=Guardar apunte)
  - expect_url (path=/espacio-personal/apuntes)
  - expect_text (text=Derivadas básicas)
- Flujo `edicion-busqueda-y-lectura` (REQ-02):
  - goto (path=/espacio-personal/apuntes)
  - expect_visible (testId=apuntes-list)
  - click (role=button, name=Editar)
  - fill (label=Título, value=Derivadas básicas actualizadas)
  - fill (label=Contenido, value=Reglas de derivación actualizadas para funciones polinómicas.)
  - click (role=button, name=Guardar cambios)
  - expect_text (text=Derivadas básicas actualizadas)
  - goto (path=/espacio-personal/apuntes/buscar)
  - fill (label=Término de búsqueda, value=derivación)
  - click (role=button, name=Buscar)
  - expect_text (text=Derivadas básicas actualizadas)
  - click (role=button, name=Ver apunte)
  - expect_visible (testId=apunte-read-mode)
  - expect_text (text=Matemáticas)
  - expect_text (text=Unidad 1)
- Flujo `eliminacion-de-apunte-y-aislamiento` (REQ-07):
  - api (path=/setup, method=POST, body={"email": "estudiante@example.com", "username": "estudiante", "password": "Password123", "academic_unit": "Universidad Nacional"})
  - goto (path=/login)
  - fill (label=Correo o nombre de usuario, value=estudiante@example.com)
  - fill (label=Contraseña, value=Password123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=app-shell)
  - goto (path=/espacio-personal/apuntes)
  - expect_text (text=Derivadas básicas actualizadas)
  - click (role=button, name=Eliminar)
  - click (role=button, name=Confirmar eliminación)
  - expect_text (text=No se encontraron apuntes)
  - api (path=/auth/logout, method=POST)
  - goto (path=/login)
  - fill (label=Correo o nombre de usuario, value=estudiante2@example.com)
  - fill (label=Contraseña, value=Password123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - goto (path=/espacio-personal/apuntes)
  - expect_text (text=No se encontraron apuntes)

## Reglas transversales
- Toda operación exige sesión válida y propiedad del estudiante.
- Persistencia PostgreSQL con migraciones Alembic; sin create_all.
- Aislamiento estricto por student_id en consultas y mutaciones.
- Auditoría de creación, edición, reorganización y eliminación.
- Validación backend de títulos, contenido y ubicación académica.
- Errores HTTP en español con detail descriptivo.
