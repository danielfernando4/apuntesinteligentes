# Contrato técnico: acceso_y_espacio_personal_del_estudiante

## REQ-01: Permitir que un estudiante cree una cuenta personal con correo, nombre de usuario único, contraseña y unidad académica de texto libre para disponer de un espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: registro con correo válido, usuario único, contraseña y unidad académica crea cuenta con id único.
- AC-2: correo ya registrado en otra cuenta se rechaza informando que el correo ya está en uso.
- AC-3: correo con formato inválido se rechaza informando que el correo no es válido.
- AC-4: nombre de usuario ya registrado en otra cuenta se rechaza informando que el nombre de usuario ya está en uso.
- AC-5: nombre de usuario vacío o con formato no admitido se rechaza informando que el nombre de usuario no es válido.
- AC-6: contraseña vacía se rechaza informando que la contraseña es obligatoria.
- AC-7: la unidad académica es campo de texto libre escrito por el Estudiante, sin valores predefinidos.
- AC-8: unidad académica en blanco permite completar el registro y se almacena como valor vacío.
- AC-9: la contraseña se almacena protegida y nunca se expone en ninguna respuesta.
- AC-10: toda cuenta creada se asocia al tipo de usuario Estudiante, único tipo admitido.
### Cobertura UI obligatoria
- Vista /registro (RegisterPage): formulario con campos correo, nombre de usuario, contraseña y unidad académica (input de texto libre, sin select) que consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/register.
- Botón [data-testid=register-submit] y contenedor de errores [data-testid=register-error] que muestran los detail en español devueltos por la API.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 201 con id, correo, nombre de usuario, unidad académica y tipo de usuario; sin contraseña.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 409 con detail 'El correo ya está en uso' o 'El nombre de usuario ya está en uso'.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 422 con detail 'El correo no es válido', 'El nombre de usuario no es válido' o 'La contraseña es obligatoria'.
### Datos
- students.email: obligatorio, único, formato EmailStr.
- students.username: obligatorio, único, formato admitido no vacío.
- students.academic_unit: texto libre, nullable, cadena vacía permitida.
- students.password_hash: obligatorio, nunca serializado en respuestas.
- students.user_type: valor fijo 'Estudiante' por defecto.
- students.id: identificador único generado por el sistema.
### Seguridad
- Contraseña almacenada con hash seguro (nunca en claro).
- Validación de formato y unicidad ejecutada en backend.
- Ninguna respuesta incluye password_hash ni contraseña.
- Unidad académica aceptada como texto libre sin lista blanca de valores.
### Estados
- sin_cuenta -> registro válido -> cuenta_estudiante_creada
- sin_cuenta -> registro con duplicado -> sin_cuenta (409)
### Tests obligatorios
- test_req_01_ac1_positive_register_creates_student
- test_req_01_ac2_negative_duplicate_email_409
- test_req_01_ac3_negative_invalid_email_422
- test_req_01_ac4_negative_duplicate_username_409
- test_req_01_ac5_negative_invalid_username_422
- test_req_01_ac6_negative_empty_password_422
- test_req_01_ac7_ac8_positive_blank_academic_unit_persisted
- test_req_01_ac9_password_hash_not_exposed
- test_req_01_ac10_user_type_is_student
- test_ui_req_01_register_form_free_text_academic_unit
### Casos de error
- correo duplicado en otra cuenta: 409 con detail 'El correo ya está en uso' y sin crear cuenta
- nombre de usuario duplicado en otra cuenta: 409 con detail 'El nombre de usuario ya está en uso' y sin crear cuenta
- correo con formato inválido: 422 con detail 'El correo no es válido' y sin crear cuenta
- nombre de usuario vacío o formato no admitido: 422 con detail 'El nombre de usuario no es válido' y sin crear cuenta
- contraseña vacía: 422 con detail 'La contraseña es obligatoria' y sin crear cuenta
- unidad académica en blanco: 201 con academic_unit vacío persistido

## REQ-02: Permitir que el estudiante inicie sesión con correo o nombre de usuario y contraseña para acceder a su espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: credenciales válidas con correo o nombre de usuario inician sesión y permiten acceso al espacio privado.
- AC-2: identificador que no corresponde a ninguna cuenta se rechaza informando que las credenciales no son válidas.
- AC-3: contraseña que no coincide con la cuenta indicada se rechaza informando que las credenciales no son válidas.
- AC-4: identificador o contraseña vacíos se rechazan informando que ambos campos son obligatorios.
- AC-5: mientras la sesión esté activa, el sistema identifica al Estudiante autenticado en cada solicitud.
- AC-6: el mensaje de error es idéntico cuando el identificador no existe y cuando la contraseña es incorrecta.
### Cobertura UI obligatoria
- Vista /login (LoginPage): formulario con identificador (correo o nombre de usuario) y contraseña que consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/login.
- Botón [data-testid=login-submit] y [data-testid=login-error] que muestran el detail en español; tras éxito redirige a /espacio-personal.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 200 con token/sesión y datos básicos del estudiante.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 401 con detail 'Las credenciales no son válidas'.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 422 con detail 'El identificador y la contraseña son obligatorios'.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 con datos del estudiante autenticado; 401 sin sesión.
### Datos
- sessions.token_hash: obligatorio, único, almacenado como hash.
- sessions.student_id: FK a students.id, obligatorio.
- sessions.expires_at: obligatorio; revoked_at nullable.
- Identificador de acceso resuelto por email o username.
### Seguridad
- Sesión emitida por backend con token firmado o sesión de servidor.
- Validación de sesión y rol en cada solicitud; 401 antes de cualquier búsqueda.
- Mensaje de error idéntico para identificador inexistente y contraseña incorrecta.
- No se confía en cabeceras ni localStorage para autorización.
### Estados
- sin_sesion -> login válido -> sesion_activa
- sin_sesion -> login inválido -> sin_sesion (401)
- sesion_activa -> solicitud con token válido -> estudiante_identificado
### Tests obligatorios
- test_req_02_ac1_positive_login_with_email_and_username
- test_req_02_ac2_negative_unknown_identifier_401
- test_req_02_ac3_negative_wrong_password_401
- test_req_02_ac4_negative_empty_credentials_422
- test_req_02_ac5_positive_me_identifies_student
- test_req_02_ac6_identical_error_message_both_failures
- test_ui_req_02_login_flow_redirects_to_space
### Casos de error
- identificador inexistente: 401 con detail 'Las credenciales no son válidas' y sin crear sesión
- contraseña incorrecta: 401 con detail 'Las credenciales no son válidas' y sin crear sesión
- identificador o contraseña vacíos: 422 con detail 'El identificador y la contraseña son obligatorios'
- acceso a /auth/me sin sesión: 401 con detail 'Debe iniciar sesión'

## REQ-03: Permitir que el estudiante cierre sesión de forma segura desde cualquier dispositivo sin afectar otras sesiones.
### Criterios de aceptación (obligatorios)
- AC-1: al solicitar cerrar sesión se invalida la sesión activa y se deniega el acceso posterior con esa sesión.
- AC-2: tras cerrar sesión, el acceso al espacio privado se rechaza informando que debe iniciar sesión nuevamente.
- AC-3: el cierre de sesión invalida únicamente la sesión del dispositivo actual, sin afectar otras sesiones activas.
- AC-4: el cierre de sesión se permite desde cualquier dispositivo donde el Estudiante haya iniciado sesión.
### Cobertura UI obligatoria
- Botón [data-testid=logout-button] en AppLayout que consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout y redirige a /login.
- Vista /login muestra el mensaje de sesión finalizada tras el cierre.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 invalida solo la sesión actual; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 401 tras logout con la sesión invalidada.
### Datos
- sessions.revoked_at: se establece al cerrar sesión solo en la sesión actual.
- Otras sesiones del mismo student_id permanecen con revoked_at nulo.
### Seguridad
- Logout requiere sesión válida; 401 sin sesión.
- Invalidación por token_hash de la sesión actual únicamente.
- Acceso posterior con token revocado devuelve 401.
### Estados
- sesion_activa -> logout -> sesion_revocada
- sesion_revocada -> solicitud a espacio privado -> 401
### Tests obligatorios
- test_req_03_ac1_positive_logout_revokes_session
- test_req_03_ac2_negative_me_after_logout_401
- test_req_03_ac3_positive_logout_keeps_other_sessions_active
- test_req_03_ac4_positive_logout_from_second_device
- test_ui_req_03_logout_flow_returns_to_login
### Casos de error
- logout sin sesión: 401 con detail 'Debe iniciar sesión'
- acceso a /auth/me con token revocado: 401 con detail 'Debe iniciar sesión'

## REQ-04: Permitir que el estudiante autenticado consulte sus datos personales básicos, correo, nombre de usuario y unidad académica.
### Criterios de aceptación (obligatorios)
- AC-1: el estudiante autenticado obtiene sus datos personales básicos, correo, nombre de usuario y unidad académica.
- AC-2: si el estudiante no ha iniciado sesión, la consulta se rechaza informando que debe autenticarse.
- AC-3: el sistema muestra únicamente los datos del Estudiante autenticado y nunca los de otro usuario.
### Cobertura UI obligatoria
- Vista /espacio-personal/perfil (ProfilePage): muestra correo, nombre de usuario y unidad académica consumiendo GET /api/acceso_y_espacio_personal_del_estudiante/profile.
- Contenedor [data-testid=profile-details] con los campos del perfil del estudiante autenticado.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 con datos del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/profile/{student_id} -> 403 si el student_id no es el autenticado.
### Datos
- students.email, username, academic_unit: devueltos en la respuesta de perfil.
- students.password_hash: nunca incluido en la respuesta.
### Seguridad
- Consulta requiere sesión válida; 401 sin sesión.
- Autorización por identidad de sesión; 403 antes de buscar otro student_id.
- Nunca se devuelven datos de otro usuario.
### Estados
- sesion_activa -> consulta de perfil -> datos_propios_devueltos
- sin_sesion -> consulta de perfil -> 401
### Tests obligatorios
- test_req_04_ac1_positive_get_own_profile
- test_req_04_ac2_negative_profile_without_session_401
- test_req_04_ac3_negative_profile_other_student_403
- test_ui_req_04_profile_page_shows_own_data
### Casos de error
- consulta de perfil sin sesión: 401 con detail 'Debe iniciar sesión'
- consulta de perfil de otro student_id: 403 con detail 'No tiene permiso para acceder a este perfil'

## REQ-05: Permitir que el estudiante autenticado mantenga actualizados sus datos personales básicos.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado modifica datos con valores válidos; sistema guarda y refleja en consultas posteriores.
- AC-2: Correo ya registrado en otra cuenta; sistema rechaza e informa correo en uso.
- AC-3: Correo con formato no válido; sistema rechaza e informa correo no válido.
- AC-4: Nombre de usuario ya registrado en otra cuenta; sistema rechaza e informa nombre en uso.
- AC-5: Nombre de usuario vacío o con formato no admitido; sistema rechaza e informa nombre no válido.
- AC-6: Unidad académica es campo de texto libre escrito por el Estudiante, sin valores predefinidos.
- AC-7: Unidad académica en blanco al actualizar; sistema acepta y almacena valor vacío.
- AC-8: Estudiante sin sesión; sistema rechaza actualización e informa que debe autenticarse.
- AC-9: Cada Estudiante actualiza únicamente su propio perfil y nunca el de otro usuario.
### Cobertura UI obligatoria
- Vista /espacio-personal/perfil (ProfilePage): formulario de perfil con campos correo, nombre de usuario y unidad académica (input de texto libre, sin select).
- Botón 'Guardar cambios' consume PATCH /api/acceso_y_espacio_personal_del_estudiante/profile.
- Carga inicial del formulario consume GET /api/acceso_y_espacio_personal_del_estudiante/profile.
- Mensajes de error en español para 409 (correo/nombre en uso) y 422 (formato no válido).
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 datos del estudiante autenticado; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 perfil actualizado; 401 sin sesión; 409 correo o nombre de usuario duplicado; 422 correo inválido, nombre de usuario inválido o contraseña corta.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 con academic_unit vacío permitido.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/profile -> 403 si el cuerpo intenta dirigirse a otro student_id.
### Datos
- students.email: NOT NULL, UNIQUE, formato correo válido.
- students.username: NOT NULL, UNIQUE, formato admitido no vacío.
- students.academic_unit: NULLABLE, texto libre, cadena vacía permitida.
- students.password_hash: nunca expuesto en respuestas.
- students.updated_at: se actualiza en cada PATCH exitoso.
### Seguridad
- Requiere sesión válida; 401 antes de cualquier búsqueda.
- El student_id se deriva exclusivamente de la sesión, nunca del cuerpo o query.
- Un estudiante no puede modificar el perfil de otro; 403 si se intenta.
- Contraseña almacenada con hash; nunca devuelta en respuestas.
### Estados
- profile_loaded -> PATCH válido -> profile_updated
- profile_loaded -> PATCH duplicado -> 409 sin mutación
- profile_loaded -> PATCH formato inválido -> 422 sin mutación
- profile_loaded -> PATCH academic_unit vacío -> profile_updated con valor vacío
### Tests obligatorios
- test_req_05_ac1_update_profile_positive
- test_req_05_ac2_duplicate_email_conflict
- test_req_05_ac3_invalid_email_format
- test_req_05_ac4_duplicate_username_conflict
- test_req_05_ac5_invalid_username_format
- test_req_05_ac6_academic_unit_free_text
- test_req_05_ac7_empty_academic_unit_accepted
- test_req_05_ac8_unauthenticated_update_rejected
- test_req_05_ac9_cannot_update_other_profile
- test_ui_req_05_profile_form_update_flow
### Casos de error
- Sin sesión en PATCH /profile: 401 con detail 'Debe autenticarse'
- Correo duplicado de otra cuenta: 409 con detail 'El correo ya está en uso'
- Nombre de usuario duplicado de otra cuenta: 409 con detail 'El nombre de usuario ya está en uso'
- Correo con formato inválido: 422 con detail 'El correo no es válido'
- Nombre de usuario vacío o formato no admitido: 422 con detail 'El nombre de usuario no es válido'
- Intento de modificar perfil de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Unidad académica en blanco: 200 con academic_unit vacío persistido

## REQ-06: Permitir que el estudiante consulte y ajuste sus preferencias básicas, incluido el tema visual claro u oscuro.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado consulta preferencias; sistema devuelve valores vigentes incluido tema visual.
- AC-2: Estudiante autenticado actualiza preferencias con valores admitidos; sistema guarda y aplica en consultas posteriores.
- AC-3: Estudiante selecciona tema claro u oscuro; sistema guarda y persiste para futuras sesiones.
- AC-4: Preferencia con valor no admitido, incluido tema distinto de claro u oscuro; sistema rechaza e informa valor no válido.
- AC-5: Estudiante sin sesión; sistema rechaza consulta o actualización e informa que debe autenticarse.
- AC-6: Preferencias aisladas por Estudiante; cambios de un usuario no afectan a otro.
### Cobertura UI obligatoria
- Vista /espacio-personal/preferencias (PreferencesPage): selector de tema claro/oscuro y controles de preferencias básicas.
- Carga inicial consume GET /api/acceso_y_espacio_personal_del_estudiante/preferences.
- Botón 'Guardar preferencias' consume PATCH /api/acceso_y_espacio_personal_del_estudiante/preferences.
- Mensaje de error en español para 422 (valor no válido).
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/preferences -> 200 preferencias del estudiante autenticado; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/preferences -> 200 preferencias actualizadas; 401 sin sesión; 422 valor no admitido.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/preferences -> 403 si el cuerpo intenta dirigirse a otro student_id.
### Datos
- student_preferences.student_id: PK/FK a students.id, NOT NULL.
- student_preferences.theme: NOT NULL, valores admitidos 'claro' u 'oscuro', default 'claro'.
- student_preferences.language: NOT NULL, default 'es'.
- student_preferences.note_format: NOT NULL, default 'markdown'.
- Preferencias creadas por defecto al registrar estudiante.
### Seguridad
- Requiere sesión válida; 401 antes de cualquier búsqueda.
- student_id derivado exclusivamente de la sesión.
- Un estudiante no puede leer ni modificar preferencias de otro; 403.
### Estados
- preferences_loaded -> PATCH válido -> preferences_updated
- preferences_loaded -> PATCH tema inválido -> 422 sin mutación
- preferences_loaded -> PATCH tema 'oscuro' -> persistido para futuras sesiones
### Tests obligatorios
- test_req_06_ac1_get_preferences_positive
- test_req_06_ac2_update_preferences_positive
- test_req_06_ac3_theme_persists_across_sessions
- test_req_06_ac4_invalid_theme_rejected
- test_req_06_ac5_unauthenticated_preferences_rejected
- test_req_06_ac6_preferences_isolated_per_student
- test_ui_req_06_preferences_theme_toggle_flow
### Casos de error
- Sin sesión en GET /preferences: 401 con detail 'Debe autenticarse'
- Sin sesión en PATCH /preferences: 401 con detail 'Debe autenticarse'
- Tema visual distinto de claro u oscuro: 422 con detail 'El valor no es válido'
- Intento de leer preferencias de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Intento de modificar preferencias de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'

## REQ-07: Garantizar que el espacio personal del estudiante esté aislado y solo él acceda a sus datos.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado solicita información de su espacio; sistema devuelve solo datos de su identidad.
- AC-2: Estudiante intenta consultar o modificar información de otro Estudiante; sistema rechaza e informa falta de permiso.
- AC-3: Solicitud a recurso del espacio sin sesión válida; sistema rechaza e informa que debe autenticarse.
- AC-4: Toda materia, subdivisión y apunte se asocia a la identidad del Estudiante propietario; ningún otro usuario puede consultarlos ni modificarlos.
### Cobertura UI obligatoria
- Vista /espacio-personal (SpacePage): panel del espacio personal que consume GET /api/acceso_y_espacio_personal_del_estudiante/space.
- Mensaje de error en español para 401 y 403.
- Redirección a /login cuando no hay sesión válida.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/space -> 200 datos del espacio del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/space/{student_id} -> 403 si student_id no coincide con la sesión; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/space/{student_id} -> 403 si student_id no coincide con la sesión; 401 sin sesión.
### Datos
- Todos los recursos del espacio referencian students.id como propietario.
- Consultas filtradas por student_id de la sesión activa.
- No se expone información de otros estudiantes en respuestas.
### Seguridad
- Requiere sesión válida; 401 antes de cualquier búsqueda.
- Autorización por propietario en backend; 403 antes de 404.
- Nunca confiar en student_id del cliente para autorización.
### Estados
- space_requested -> sesión válida y propietario -> space_returned
- space_requested -> sesión válida y otro propietario -> 403 sin mutación
- space_requested -> sin sesión -> 401 sin mutación
### Tests obligatorios
- test_req_07_ac1_space_returns_own_data
- test_req_07_ac2_cross_student_access_forbidden
- test_req_07_ac3_unauthenticated_space_rejected
- test_req_07_ac4_resources_owned_by_student
- test_ui_req_07_space_isolation_flow
### Casos de error
- Sin sesión en GET /space: 401 con detail 'Debe autenticarse'
- Consulta de espacio de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Modificación de espacio de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- Recurso inexistente con sesión válida: 404 sin exponer datos de otro usuario

## REQ-08: Exponer identidad y sesión de forma consistente para los módulos dependientes.
### Criterios de aceptación (obligatorios)
- AC-1: Módulo dependiente solicita identidad; sistema proporciona id único de la cuenta de la sesión activa.
- AC-2: Módulo dependiente opera sin sesión válida; sistema rechaza e informa que se requiere autenticación.
- AC-3: Mientras la sesión esté activa, sistema mantiene la misma identidad en todas las solicitudes.
- AC-4: Identidad y sesión expuestas mediante endpoints locales seguros, sin dependencias externas obligatorias.
### Cobertura UI obligatoria
- Vista /espacio-personal (SpacePage) y AppLayout consumen GET /api/acceso_y_espacio_personal_del_estudiante/auth/me para mostrar identidad de la sesión.
- AuthContext mantiene la identidad del estudiante durante la sesión activa.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 datos del estudiante autenticado; 401 sin sesión.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 invalida solo la sesión actual; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 401 tras logout con la sesión invalidada.
### Datos
- sessions.student_id: FK a students.id, NOT NULL.
- sessions.token_hash: NOT NULL, único.
- sessions.expires_at: NOT NULL; sesión inválida tras expiración o revocación.
- sessions.revoked_at: NULLABLE; se establece en logout.
### Seguridad
- Identidad derivada exclusivamente de la sesión activa.
- 401 antes de cualquier búsqueda cuando no hay sesión válida.
- Endpoints locales; sin dependencias externas obligatorias.
- Token de sesión nunca expuesto en logs ni respuestas de error.
### Estados
- session_active -> solicitud dependiente -> identity_returned
- session_active -> logout -> session_revoked
- session_revoked -> solicitud dependiente -> 401
### Tests obligatorios
- test_req_08_ac1_identity_from_active_session
- test_req_08_ac2_dependent_without_session_rejected
- test_req_08_ac3_identity_consistent_across_requests
- test_req_08_ac4_local_secure_endpoints
- test_ui_req_08_session_identity_flow
### Casos de error
- Módulo dependiente sin sesión válida: 401 con detail 'Debe autenticarse'
- Sesión expirada: 401 con detail 'Debe autenticarse'
- Sesión revocada tras logout: 401 con detail 'Debe autenticarse'
- Token manipulado: 401 con detail 'Debe autenticarse'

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
- E2E: sí (registro-y-acceso-al-espacio, actualizacion-de-perfil-y-preferencias, cierre-de-sesion-y-acceso-denegado)

## Interfaz y flujos E2E
- Rutas UI: /, /registro, /login, /espacio-personal, /espacio-personal/perfil, /espacio-personal/preferencias
- Flujo `registro-y-acceso-al-espacio` (REQ-01):
  - goto (path=/registro)
  - fill (label=Correo electrónico, value=lucia.martinez@example.com)
  - fill (label=Nombre de usuario, value=lucia_martinez)
  - fill (label=Contraseña, value=ClaveSegura2024)
  - fill (label=Unidad académica, value=Facultad de Ingeniería)
  - click (role=button, name=Registrarse)
  - expect_url (value=/login)
  - fill (label=Correo o nombre de usuario, value=lucia.martinez@example.com)
  - fill (label=Contraseña, value=ClaveSegura2024)
  - click (role=button, name=Iniciar sesión)
  - expect_url (value=/espacio-personal)
  - expect_visible (testId=espacio-personal-titulo)
- Flujo `actualizacion-de-perfil-y-preferencias` (REQ-05):
  - goto (path=/espacio-personal/perfil)
  - expect_visible (testId=perfil-formulario)
  - fill (label=Unidad académica, value=Facultad de Ciencias Exactas)
  - click (role=button, name=Guardar cambios)
  - expect_text (value=Perfil actualizado correctamente)
  - goto (path=/espacio-personal/preferencias)
  - expect_visible (testId=preferencias-formulario)
  - select (label=Tema visual, value=oscuro)
  - click (role=button, name=Guardar preferencias)
  - expect_text (value=Preferencias guardadas correctamente)
- Flujo `cierre-de-sesion-y-acceso-denegado` (REQ-03):
  - goto (path=/espacio-personal)
  - expect_visible (testId=espacio-personal-titulo)
  - click (role=button, name=Cerrar sesión)
  - expect_url (value=/login)
  - goto (path=/espacio-personal)
  - expect_url (value=/login)
  - expect_text (value=Debes iniciar sesión)

## Reglas transversales
- Sesión con token firmado emitido y validado solo en backend
- Aislamiento estricto por estudiante en perfil, preferencias y espacio
- Contraseñas con hash seguro y nunca expuestas en respuestas
- Persistencia PostgreSQL con migraciones Alembic, sin create_all
- Registro de auditoría de acciones sensibles de cuenta
- Errores de autenticación idénticos sin revelar el dato fallido
- Unidad académica como texto libre, admite valor vacío
- Tipado estricto TypeScript y validación de esquemas en backend
