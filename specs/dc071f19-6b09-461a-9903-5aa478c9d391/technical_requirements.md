# Contrato técnico: acceso_y_espacio_personal_del_estudiante

## REQ-01: Permitir que un estudiante cree una cuenta personal con correo, nombre de usuario único, contraseña y unidad académica para disponer de un espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: Con correo válido, nombre de usuario único, contraseña y unidad académica admitida, se crea la cuenta con identificador único.
- AC-2: Si el correo ya está registrado en otra cuenta, se rechaza el registro e informa que el correo ya está en uso.
- AC-3: Si el correo no tiene formato válido, se rechaza el registro e informa que el correo no es válido.
- AC-4: Si el nombre de usuario ya está registrado en otra cuenta, se rechaza el registro e informa que el nombre de usuario ya está en uso.
- AC-5: Si el nombre de usuario está vacío, se rechaza el registro e informa que el nombre de usuario no es válido.
- AC-6: Si el nombre de usuario no cumple el formato admitido, se rechaza el registro e informa que el nombre de usuario no es válido.
- AC-7: Si la contraseña está vacía, se rechaza el registro e informa que la contraseña es obligatoria.
- AC-8: Si la unidad académica está vacía, se rechaza el registro e informa que la unidad académica no es válida.
- AC-9: Si la unidad académica no corresponde a un valor admitido, se rechaza el registro e informa que la unidad académica no es válida.
- AC-10: Al completarse el registro, la contraseña se almacena protegida y no se expone en ninguna respuesta.
- AC-11: Toda cuenta creada se asocia al tipo de usuario Estudiante, único tipo admitido.
### Cobertura UI obligatoria
- Vista /registro (RegisterPage): formulario con correo, nombre de usuario, contraseña y unidad académica; consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/register.
- Botón [data-testid=register-submit] y mensajes de error [data-testid=register-error] en español.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 201 con id, correo, nombre de usuario y unidad académica; sin contraseña.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 409 si correo o nombre de usuario duplicado.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 422 si correo inválido, nombre de usuario inválido, contraseña vacía/corta o unidad académica inválida.
### Datos
- students.email: NOT NULL, UNIQUE, formato EmailStr.
- students.username: NOT NULL, UNIQUE, formato admitido (min 3, max 30, alfanumérico/guion bajo).
- students.password_hash: NOT NULL, nunca expuesto en respuestas.
- students.academic_unit: NOT NULL, valor dentro del catálogo admitido.
- students.user_type: NOT NULL, default 'Estudiante'.
- students.id: PK autoincremental único.
### Seguridad
- Contraseña almacenada con hash seguro (bcrypt/argon2), nunca en texto plano.
- Validación de formato y unicidad en backend; no confiar en validación de cliente.
- Respuesta de registro nunca incluye password_hash ni contraseña.
### Estados
- sin_cuenta -> registro válido -> cuenta_estudiante_creada
- sin_cuenta -> registro inválido/duplicado -> sin_cuenta
### Tests obligatorios
- test_req_01_ac1_positive_register_creates_student
- test_req_01_ac2_negative_duplicate_email_409
- test_req_01_ac3_negative_invalid_email_422
- test_req_01_ac4_negative_duplicate_username_409
- test_req_01_ac5_negative_empty_username_422
- test_req_01_ac6_negative_invalid_username_format_422
- test_req_01_ac7_negative_empty_password_422
- test_req_01_ac8_negative_empty_academic_unit_422
- test_req_01_ac9_negative_invalid_academic_unit_422
- test_req_01_ac10_password_hashed_and_not_exposed
- test_req_01_ac11_user_type_is_student
- test_ui_req_01_register_flow_success
- test_ui_req_01_register_flow_duplicate_email_error
### Casos de error
- correo duplicado: 409 con detail 'El correo ya está en uso'
- correo con formato inválido: 422 con detail 'El correo no es válido'
- nombre de usuario duplicado: 409 con detail 'El nombre de usuario ya está en uso'
- nombre de usuario vacío: 422 con detail 'El nombre de usuario no es válido'
- nombre de usuario con formato no admitido: 422 con detail 'El nombre de usuario no es válido'
- contraseña vacía: 422 con detail 'La contraseña es obligatoria'
- unidad académica vacía: 422 con detail 'La unidad académica no es válida'
- unidad académica no admitida: 422 con detail 'La unidad académica no es válida'

## REQ-02: Permitir que el estudiante inicie sesión con correo o nombre de usuario y contraseña para acceder a su espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: Con correo y contraseña válidos de una cuenta registrada, se inicia sesión autenticada y se accede al espacio privado.
- AC-2: Con nombre de usuario y contraseña válidos de una cuenta registrada, se inicia sesión autenticada y se accede al espacio privado.
- AC-3: Si el correo no corresponde a ninguna cuenta registrada, se rechaza el acceso e informa que las credenciales no son válidas.
- AC-4: Si el nombre de usuario no corresponde a ninguna cuenta registrada, se rechaza el acceso e informa que las credenciales no son válidas.
- AC-5: Si la contraseña no coincide con la de la cuenta indicada, se rechaza el acceso e informa que las credenciales no son válidas.
- AC-6: Si el identificador de acceso está vacío, se rechaza el acceso e informa que ambos campos son obligatorios.
- AC-7: Si la contraseña está vacía, se rechaza el acceso e informa que ambos campos son obligatorios.
- AC-8: Mientras la sesión esté activa, el sistema identifica al Estudiante autenticado en cada solicitud a su espacio privado.
- AC-9: El mensaje de error es idéntico cuando el identificador no existe y cuando la contraseña es incorrecta.
### Cobertura UI obligatoria
- Vista /login (LoginPage): formulario con identificador (correo o nombre de usuario) y contraseña; consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/login.
- Botón [data-testid=login-submit], error [data-testid=login-error] y redirección a /espacio-personal tras sesión.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 200 con token/sesión y datos básicos del estudiante.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 401 con detail 'Las credenciales no son válidas'.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 422 con detail 'El identificador y la contraseña son obligatorios'.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 datos del estudiante autenticado; 401 sin sesión.
### Datos
- sessions.token_hash: NOT NULL, UNIQUE, almacenado con hash.
- sessions.student_id: FK a students.id, NOT NULL.
- sessions.expires_at: NOT NULL, futuro al crear.
- sessions.revoked_at: NULL mientras activa.
- Búsqueda de login por email o username, ambos UNIQUE.
### Seguridad
- Verificación de contraseña contra hash almacenado.
- Mensaje de error idéntico para identificador inexistente y contraseña incorrecta.
- Token de sesión firmado o almacenado con hash; nunca en texto plano en BD.
- Autorización validada en backend por solicitud; no confiar en localStorage ni cabeceras de rol.
### Estados
- sin_sesion -> login válido -> sesion_activa
- sin_sesion -> login inválido -> sin_sesion
### Tests obligatorios
- test_req_02_ac1_positive_login_with_email
- test_req_02_ac2_positive_login_with_username
- test_req_02_ac3_negative_unknown_email_401
- test_req_02_ac4_negative_unknown_username_401
- test_req_02_ac5_negative_wrong_password_401
- test_req_02_ac6_negative_empty_identifier_422
- test_req_02_ac7_negative_empty_password_422
- test_req_02_ac8_positive_session_identifies_student_on_me
- test_req_02_ac9_identical_error_message_unknown_vs_wrong_password
- test_ui_req_02_login_flow_success
- test_ui_req_02_login_flow_invalid_credentials_error
### Casos de error
- correo inexistente: 401 con detail 'Las credenciales no son válidas'
- nombre de usuario inexistente: 401 con detail 'Las credenciales no son válidas'
- contraseña incorrecta: 401 con detail 'Las credenciales no son válidas'
- identificador vacío: 422 con detail 'El identificador y la contraseña son obligatorios'
- contraseña vacía: 422 con detail 'El identificador y la contraseña son obligatorios'

## REQ-03: Permitir que el estudiante cierre sesión de forma segura desde cualquier dispositivo sin afectar otras sesiones.
### Criterios de aceptación (obligatorios)
- AC-1: Al solicitar cerrar sesión, se invalida la sesión activa y se deniega el acceso posterior con esa sesión.
- AC-2: Si el estudiante intenta acceder a su espacio privado tras cerrar sesión, se rechaza e informa que debe iniciar sesión nuevamente.
- AC-3: El cierre de sesión invalida únicamente la sesión del dispositivo actual, sin afectar otras sesiones activas del mismo estudiante.
- AC-4: El cierre de sesión funciona desde cualquier dispositivo donde el estudiante haya iniciado sesión.
### Cobertura UI obligatoria
- Botón [data-testid=logout-button] en AppLayout que consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout y redirige a /login.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 invalida solo la sesión actual; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 401 tras logout con la sesión invalidada.
### Datos
- sessions.revoked_at: se establece al cerrar sesión; NULL mientras activa.
- Otras sesiones del mismo student_id permanecen con revoked_at NULL.
### Seguridad
- Logout requiere sesión válida; 401 si no autenticado.
- Solo se revoca la sesión del token presentado; no se revocan otras sesiones.
### Estados
- sesion_activa -> logout -> sesion_revocada
- sesion_revocada -> acceso a espacio privado -> 401
### Tests obligatorios
- test_req_03_ac1_positive_logout_revokes_current_session
- test_req_03_ac2_negative_access_after_logout_401
- test_req_03_ac3_positive_logout_preserves_other_sessions
- test_req_03_ac4_positive_logout_from_any_device
- test_ui_req_03_logout_flow_redirects_to_login
### Casos de error
- logout sin sesión: 401 con detail 'Debe iniciar sesión'
- acceso a /auth/me tras logout: 401 con detail 'Debe iniciar sesión'

## REQ-04: Permitir que el estudiante autenticado consulte sus datos personales básicos, correo, nombre de usuario y unidad académica.
### Criterios de aceptación (obligatorios)
- AC-1: Al consultar su perfil, el estudiante autenticado recibe sus datos personales básicos, correo, nombre de usuario y unidad académica.
- AC-2: Si el estudiante no ha iniciado sesión, se rechaza la consulta e informa que debe autenticarse.
- AC-3: El sistema muestra únicamente los datos de perfil del estudiante autenticado y nunca los de otro usuario.
### Cobertura UI obligatoria
- Vista /espacio-personal/perfil (ProfilePage): muestra datos personales, correo, nombre de usuario y unidad académica; consume GET /api/acceso_y_espacio_personal_del_estudiante/profile.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 datos del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/profile/{student_id} -> 403 si student_id no coincide con sesión; 404 solo si autorizado y no existe.
### Datos
- Respuesta de perfil incluye id, email, username, academic_unit, full_name; nunca password_hash.
- Consulta de perfil filtra por student_id de la sesión activa.
### Seguridad
- Requiere sesión válida; 401 antes de cualquier búsqueda.
- Acceso a perfil de otro student_id devuelve 403 antes de verificar existencia.
- Nunca exponer password_hash ni token en respuestas.
### Estados
- sesion_activa -> consulta perfil -> datos_propios_devueltos
- sin_sesion -> consulta perfil -> 401
### Tests obligatorios
- test_req_04_ac1_positive_get_own_profile_returns_fields
- test_req_04_ac2_negative_get_profile_without_session_401
- test_req_04_ac3_negative_get_other_student_profile_403
- test_req_04_ac3_negative_get_nonexistent_profile_authorized_404
- test_ui_req_04_profile_view_displays_own_data
### Casos de error
- consulta sin sesión: 401 con detail 'Debe iniciar sesión'
- consulta de perfil de otro estudiante: 403 con detail 'No autorizado'
- consulta de perfil inexistente autorizado: 404 con detail 'Perfil no encontrado'

## REQ-05: Permitir que el estudiante autenticado mantenga actualizados sus datos personales básicos, correo, nombre de usuario y unidad académica.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado modifica datos básicos válidos y se guardan.
- AC-1b: Los cambios se reflejan en consultas posteriores del perfil.
- AC-2: Correo ya registrado en otra cuenta se rechaza con correo en uso.
- AC-3: Correo con formato no válido se rechaza con correo no válido.
- AC-4: Nombre de usuario ya registrado en otra cuenta se rechaza con nombre en uso.
- AC-5: Nombre de usuario vacío o con formato no admitido se rechaza.
- AC-6: Unidad académica vacía o no admitida se rechaza.
- AC-7: Estudiante sin sesión recibe rechazo indicando que debe autenticarse.
- AC-8: Cada estudiante actualiza únicamente su propio perfil, nunca el de otro.
### Cobertura UI obligatoria
- Vista ProfilePage (/espacio-personal/perfil): formulario de perfil con campos correo, nombre de usuario, unidad académica y nombre completo.
- Botón 'Guardar cambios' consume PATCH /api/acceso_y_espacio_personal_del_estudiante/perfil.
- Carga inicial del formulario consume GET /api/acceso_y_espacio_personal_del_estudiante/perfil.
- Mensajes de error en español para 409 y 422 mostrados en el formulario.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/perfil -> 200 perfil del estudiante autenticado; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/perfil -> 200 perfil actualizado; 401 sin sesión; 409 correo o nombre de usuario duplicado; 422 formato inválido o unidad académica no admitida.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/profile -> alias equivalente del mismo comportamiento.
### Datos
- students.email: obligatorio, único, formato EmailStr.
- students.username: obligatorio, único, formato admitido, no vacío.
- students.academic_unit: obligatorio, valor de catálogo admitido.
- students.full_name: opcional, texto no vacío si se envía.
- students.updated_at: se actualiza en cada cambio persistido.
### Seguridad
- Sesión válida obligatoria; 401 antes de cualquier búsqueda.
- El student_id se deriva de la sesión, nunca del cuerpo de la petición.
- Nunca exponer password_hash en respuestas.
- Unicidad de correo y nombre de usuario validada en backend.
### Estados
- perfil_actual -> PATCH válido -> perfil_actualizado
- perfil_actual -> PATCH duplicado -> perfil_actual (sin mutación)
- perfil_actual -> PATCH inválido -> perfil_actual (sin mutación)
### Tests obligatorios
- test_req_05_ac1_update_profile_positive
- test_req_05_ac1b_changes_persist_on_get
- test_req_05_ac2_duplicate_email_conflict
- test_req_05_ac3_invalid_email_format
- test_req_05_ac4_duplicate_username_conflict
- test_req_05_ac5_invalid_username
- test_req_05_ac6_invalid_academic_unit
- test_req_05_ac7_unauthenticated_update_rejected
- test_req_05_ac8_cannot_update_other_profile
- test_ui_req_05_profile_form_flow
### Casos de error
- PATCH sin sesión válida: 401 con detalle en español indicando que debe autenticarse
- PATCH con correo de otra cuenta: 409 con detalle 'El correo ya está en uso' y sin mutación
- PATCH con correo de formato inválido: 422 con detalle 'El correo no es válido' y sin mutación
- PATCH con nombre de usuario de otra cuenta: 409 con detalle 'El nombre de usuario ya está en uso' y sin mutación
- PATCH con nombre de usuario vacío o formato no admitido: 422 con detalle 'El nombre de usuario no es válido' y sin mutación
- PATCH con unidad académica vacía o no admitida: 422 con detalle 'La unidad académica no es válida' y sin mutación
- PATCH intentando modificar perfil de otro estudiante: 403 con detalle de permiso denegado y sin mutación

## REQ-06: Permitir que el estudiante consulte y ajuste sus preferencias básicas, incluida la selección y persistencia del tema visual claro u oscuro.
### Criterios de aceptación (obligatorios)
- AC-1: Consulta de preferencias devuelve valores vigentes incluido el tema visual.
- AC-2: Actualización con valores admitidos se guarda y aplica en consultas posteriores.
- AC-3: Selección de tema claro u oscuro se guarda y persiste para futuras sesiones.
- AC-4: Valor no admitido, incluido tema distinto de claro u oscuro, se rechaza como no válido.
- AC-5: Estudiante sin sesión recibe rechazo indicando que debe autenticarse.
- AC-6: Preferencias aisladas por estudiante; cambios de uno no afectan a otro.
### Cobertura UI obligatoria
- Vista PreferencesPage (/espacio-personal/preferencias): selector de tema claro/oscuro y demás preferencias básicas.
- Botón 'Guardar preferencias' consume PATCH /api/acceso_y_espacio_personal_del_estudiante/preferencias.
- Carga inicial consume GET /api/acceso_y_espacio_personal_del_estudiante/preferencias.
- El tema seleccionado se aplica visualmente en AppLayout tras guardar.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/preferencias -> 200 preferencias del estudiante autenticado; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/preferencias -> 200 preferencias actualizadas; 401 sin sesión; 422 valor no admitido.
### Datos
- student_preferences.student_id: clave primaria, FK a students.id.
- student_preferences.theme: obligatorio, valores admitidos 'claro' u 'oscuro', por defecto 'claro'.
- student_preferences.language: obligatorio, valor de catálogo admitido.
- student_preferences.note_format: obligatorio, valor de catálogo admitido.
- Preferencias creadas por defecto al registrar la cuenta.
### Seguridad
- Sesión válida obligatoria; 401 antes de cualquier lectura o escritura.
- Preferencias siempre filtradas por student_id de la sesión.
- Validación de valores admitidos en backend, no solo en UI.
### Estados
- preferencias_vigentes -> PATCH válido -> preferencias_actualizadas
- preferencias_vigentes -> PATCH inválido -> preferencias_vigentes (sin mutación)
### Tests obligatorios
- test_req_06_ac1_get_preferences_positive
- test_req_06_ac2_update_preferences_persists
- test_req_06_ac3_theme_persists_across_sessions
- test_req_06_ac4_invalid_theme_rejected
- test_req_06_ac4_invalid_language_or_format_rejected
- test_req_06_ac5_unauthenticated_preferences_rejected
- test_req_06_ac6_preferences_isolated_between_students
- test_ui_req_06_preferences_theme_flow
### Casos de error
- GET preferencias sin sesión: 401 con detalle en español indicando que debe autenticarse
- PATCH preferencias sin sesión: 401 con detalle en español y sin mutación
- PATCH con tema distinto de claro u oscuro: 422 con detalle 'El valor no es válido' y sin mutación
- PATCH con idioma o formato de apunte no admitido: 422 con detalle 'El valor no es válido' y sin mutación
- PATCH de preferencias de otro estudiante: 403 con detalle de permiso denegado y sin mutación

## REQ-07: Garantizar que el espacio personal de cada estudiante esté aislado y solo acceda a sus propios datos.
### Criterios de aceptación (obligatorios)
- AC-1: Consulta del espacio personal devuelve únicamente datos de la identidad autenticada.
- AC-2: Intento de consultar o modificar datos de otro estudiante se rechaza con permiso denegado.
- AC-3: Solicitud sin sesión válida se rechaza indicando que debe autenticarse.
- AC-4: Toda materia, subdivisión y apunte se asocia al estudiante propietario.
### Cobertura UI obligatoria
- Vista SpacePage (/espacio-personal): muestra datos del espacio personal del estudiante autenticado.
- Consume GET /api/acceso_y_espacio_personal_del_estudiante/espacio.
- Estado vacío con data-testid cuando no hay contenido asociado.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/espacio -> 200 datos del espacio del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/espacio/{student_id} -> 403 si student_id no coincide con la sesión; 404 solo si autorizado y no existe.
- GET /api/acceso_y_espacio_personal_del_estudiante/profile/{student_id} -> 403 si student_id no coincide con la sesión; 404 solo si autorizado y no existe.
### Datos
- Toda entidad académica incluye student_id obligatorio con FK a students.id.
- Consultas de espacio filtradas por student_id de la sesión.
- Índices por student_id para consultas aisladas.
### Seguridad
- Autorización en backend; 403 antes de comprobar existencia de otro estudiante.
- Nunca confiar en cabeceras tipo X-Actor-Id ni en localStorage para autorización.
- Sesión validada en cada solicitud al espacio personal.
### Estados
- sesión_activa -> solicitud_propia -> acceso_permitido
- sesión_activa -> solicitud_ajena -> acceso_denegado (403)
- sin_sesión -> solicitud_espacio -> rechazo (401)
### Tests obligatorios
- test_req_07_ac1_space_returns_own_data
- test_req_07_ac2_foreign_student_id_forbidden
- test_req_07_ac2_foreign_id_returns_403_before_404
- test_req_07_ac3_unauthenticated_space_rejected
- test_req_07_ac4_academic_entities_scoped_to_owner
- test_req_07_spoofed_actor_header_rejected
- test_ui_req_07_space_view_flow
### Casos de error
- GET espacio sin sesión: 401 con detalle en español indicando que debe autenticarse
- GET espacio/{student_id} con id de otro estudiante: 403 con detalle de permiso denegado, sin revelar existencia
- GET espacio/{student_id} con id propio inexistente: 404 con detalle de recurso no encontrado
- Cabecera X-Actor-Id falsificada: 403 o 401; nunca acceso a datos ajenos

## REQ-08: Exponer de forma consistente la identidad y la sesión del estudiante para los módulos dependientes mediante endpoints locales seguros.
### Criterios de aceptación (obligatorios)
- AC-1: Módulo dependiente obtiene el identificador único de la cuenta de la sesión activa.
- AC-2: Operación sin sesión válida se rechaza indicando que se requiere autenticación.
- AC-3: La misma identidad de estudiante se mantiene en todas las solicitudes de la sesión.
- AC-4: Identidad y sesión se exponen mediante endpoints locales seguros, sin servicios externos obligatorios.
### Cobertura UI obligatoria
- AuthContext expone la identidad del estudiante autenticado a las vistas del módulo.
- AppLayout consume GET /api/acceso_y_espacio_personal_del_estudiante/auth/me para resolver la sesión.
- Redirección a /login cuando la sesión no es válida.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 identidad del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/sesion -> 200 identidad de la sesión activa; 401 sin sesión.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 invalida solo la sesión actual; 401 sin sesión.
### Datos
- sessions.student_id: FK obligatoria a students.id.
- sessions.token_hash: único, almacenado como hash.
- sessions.expires_at: obligatorio; sesión inválida tras expiración o revocación.
- sessions.revoked_at: nulo mientras la sesión esté activa.
### Seguridad
- Dependencia get_current_auth/get_current_session valida sesión en cada solicitud.
- 401 antes de cualquier búsqueda de recurso.
- Tokens firmados o sesión de servidor; nunca autorización desde cliente.
- Logout revoca únicamente la sesión actual.
### Estados
- sesión_activa -> logout -> sesión_revocada
- sesión_activa -> expiración -> sesión_inválida
- sin_sesión -> solicitud_identidad -> rechazo (401)
### Tests obligatorios
- test_req_08_ac1_identity_endpoint_returns_student_id
- test_req_08_ac2_dependent_module_without_session_rejected
- test_req_08_ac3_identity_stable_across_requests
- test_req_08_ac4_local_endpoints_no_external_dependency
- test_req_08_logout_revokes_only_current_session
- test_ui_req_08_auth_context_identity_flow
### Casos de error
- GET auth/me sin sesión: 401 con detalle en español indicando que debe autenticarse
- GET sesion con token revocado: 401 con detalle en español
- POST logout sin sesión: 401 con detalle en español y sin mutación
- GET auth/me tras logout: 401 con detalle en español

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
- E2E: sí (registro-y-acceso-al-espacio, login-con-nombre-de-usuario-y-cierre-de-sesion, actualizacion-de-perfil-y-preferencias-de-tema, errores-de-credenciales-y-acceso-no-autorizado)

## Interfaz y flujos E2E
- Rutas UI: /, /registro, /login, /espacio-personal, /espacio-personal/perfil, /espacio-personal/preferencias
- Flujo `registro-y-acceso-al-espacio` (REQ-01):
  - api (path=/setup, method=POST, body={"email": "admin@example.com", "password": "AdminPass123"})
  - goto (path=/registro)
  - fill (testId=register-email, value=estudiante1@example.com)
  - fill (testId=register-username, value=estudiante_uno)
  - fill (testId=register-password, value=Estudiante123)
  - select (testId=register-academic-unit, value=secundaria)
  - click (role=button, name=Registrarse)
  - expect_url (path=/login)
  - fill (testId=login-identifier, value=estudiante1@example.com)
  - fill (testId=login-password, value=Estudiante123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=space-header)
- Flujo `login-con-nombre-de-usuario-y-cierre-de-sesion` (REQ-02):
  - api (path=/setup, method=POST, body={"email": "admin@example.com", "password": "AdminPass123"})
  - api (path=/auth/logout, method=POST)
  - goto (path=/login)
  - fill (testId=login-identifier, value=estudiante_uno)
  - fill (testId=login-password, value=Estudiante123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=space-header)
  - click (role=button, name=Cerrar sesión)
  - expect_url (path=/login)
  - goto (path=/espacio-personal)
  - expect_url (path=/login)
- Flujo `actualizacion-de-perfil-y-preferencias-de-tema` (REQ-05):
  - api (path=/setup, method=POST, body={"email": "admin@example.com", "password": "AdminPass123"})
  - api (path=/auth/logout, method=POST)
  - goto (path=/login)
  - fill (testId=login-identifier, value=estudiante1@example.com)
  - fill (testId=login-password, value=Estudiante123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - goto (path=/espacio-personal/perfil)
  - fill (testId=profile-full-name, value=Estudiante Uno Actualizado)
  - select (testId=profile-academic-unit, value=universidad)
  - click (role=button, name=Guardar cambios)
  - expect_text (text=Perfil actualizado)
  - goto (path=/espacio-personal/preferencias)
  - select (testId=preferences-theme, value=oscuro)
  - click (role=button, name=Guardar preferencias)
  - expect_text (text=Preferencias guardadas)
  - goto (path=/espacio-personal/preferencias)
  - expect_visible (testId=preferences-theme)
- Flujo `errores-de-credenciales-y-acceso-no-autorizado` (REQ-02):
  - api (path=/setup, method=POST, body={"email": "admin@example.com", "password": "AdminPass123"})
  - api (path=/auth/logout, method=POST)
  - goto (path=/login)
  - fill (testId=login-identifier, value=noexiste@example.com)
  - fill (testId=login-password, value=PasswordIncorrecta1)
  - click (role=button, name=Iniciar sesión)
  - expect_text (text=Credenciales no válidas)
  - goto (path=/espacio-personal)
  - expect_url (path=/login)

## Reglas transversales
- Sesión firmada emitida y validada solo en backend
- Aislamiento estricto por student_id en toda consulta
- Contraseñas con hash Argon2/bcrypt nunca expuestas
- Migraciones Alembic; PostgreSQL en producción
- Auditoría de registro, login, logout y cambios
- Errores de credenciales idénticos sin filtrar causa
- Validación de email, username y unidad académica
- Tema visual restringido a claro u oscuro
