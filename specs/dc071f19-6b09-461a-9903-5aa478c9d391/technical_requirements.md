# Contrato técnico: acceso_y_espacio_personal_del_estudiante

## REQ-01: Permitir que un estudiante cree una cuenta personal con correo, nombre de usuario único, contraseña y unidad académica para disponer de un espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: Con correo válido, nombre de usuario único, contraseña y unidad académica, el sistema crea la cuenta con identificador único.
- AC-2: Si el correo ya está registrado, el sistema rechaza el registro e informa que el correo ya está en uso.
- AC-3: Si el correo no tiene formato válido, el sistema rechaza el registro e informa que el correo no es válido.
- AC-4: Si el nombre de usuario ya está registrado, el sistema rechaza el registro e informa que el nombre de usuario ya está en uso.
- AC-5: Si el nombre de usuario está vacío, el sistema rechaza el registro e informa que el nombre de usuario no es válido.
- AC-6: Si el nombre de usuario no cumple el formato admitido, el sistema rechaza el registro e informa que el nombre de usuario no es válido.
- AC-7: Si la contraseña está vacía, el sistema rechaza el registro e informa que la contraseña es obligatoria.
- AC-8: La unidad académica es un campo de texto libre escrito por el estudiante, sin valores predefinidos.
- AC-9: Si la unidad académica queda en blanco, el registro se completa y se almacena como valor vacío.
- AC-10: La contraseña se almacena de forma protegida y nunca se expone en ninguna respuesta.
- AC-11: Toda cuenta creada se asocia al tipo de usuario Estudiante, único tipo admitido.
### Cobertura UI obligatoria
- Vista /registro (RegisterPage): formulario con correo, nombre de usuario, contraseña y unidad académica; botón 'Crear cuenta' consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/register.
- Vista /registro: mensajes de error en español para 409 y 422; redirección a /login tras 201.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 201 con id, correo, nombre de usuario, unidad académica y tipo de usuario; sin contraseña.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 409 con detail 'El correo ya está en uso' o 'El nombre de usuario ya está en uso'.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> 422 con detail 'El correo no es válido', 'El nombre de usuario no es válido' o 'La contraseña es obligatoria'.
### Datos
- students.email: obligatorio, único, formato EmailStr.
- students.username: obligatorio, único, formato permitido.
- students.password_hash: obligatorio, nunca expuesto en respuestas.
- students.academic_unit: texto libre, admite cadena vacía.
- students.user_type: valor fijo 'estudiante'.
### Seguridad
- Contraseña almacenada con hash seguro; nunca devuelta en respuestas ni logs.
- Validación de formato de correo y nombre de usuario en backend.
- Unicidad de correo y nombre de usuario verificada en backend.
### Estados
- sin_cuenta -> registro válido -> cuenta_estudiante_creada
### Tests obligatorios
- test_req_01_ac1_register_positive
- test_req_01_ac2_duplicate_email_409
- test_req_01_ac3_invalid_email_422
- test_req_01_ac4_duplicate_username_409
- test_req_01_ac5_empty_username_422
- test_req_01_ac6_invalid_username_format_422
- test_req_01_ac7_empty_password_422
- test_req_01_ac9_blank_academic_unit_allowed
- test_req_01_ac10_password_not_exposed
- test_req_01_ac11_user_type_student
- test_ui_req_01_register_flow
### Casos de error
- correo duplicado: 409 con detail 'El correo ya está en uso'
- nombre de usuario duplicado: 409 con detail 'El nombre de usuario ya está en uso'
- correo con formato inválido: 422 con detail 'El correo no es válido'
- nombre de usuario vacío o formato inválido: 422 con detail 'El nombre de usuario no es válido'
- contraseña vacía: 422 con detail 'La contraseña es obligatoria'

## REQ-02: Permitir que el estudiante inicie sesión con correo o nombre de usuario y contraseña para acceder a su espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: Con correo o nombre de usuario y contraseña válidos, el sistema inicia sesión autenticada y permite acceso al espacio privado.
- AC-2: Si el correo o nombre de usuario no corresponde a ninguna cuenta, el sistema rechaza el acceso e informa que las credenciales no son válidas.
- AC-3: Si la contraseña no coincide con la cuenta indicada, el sistema rechaza el acceso e informa que las credenciales no son válidas.
- AC-4: Si el identificador de acceso o la contraseña están vacíos, el sistema rechaza el acceso e informa que ambos campos son obligatorios.
- AC-5: Mientras la sesión esté activa, el sistema identifica al estudiante autenticado en cada solicitud a su espacio privado.
- AC-6: El mensaje de error es idéntico cuando el identificador no existe y cuando la contraseña es incorrecta.
### Cobertura UI obligatoria
- Vista /login (LoginPage): formulario con identificador (correo o nombre de usuario) y contraseña; botón 'Iniciar sesión' consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/login.
- Vista /login: tras 200 persiste sesión y redirige a /espacio-personal; muestra error en español para 401 y 422.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 200 con token/sesión y datos básicos del estudiante.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 401 con detail 'Las credenciales no son válidas'.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 422 con detail 'El identificador y la contraseña son obligatorios'.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 con datos del estudiante autenticado; 401 sin sesión.
### Datos
- sessions.token_hash: obligatorio, único.
- sessions.expires_at: obligatorio, futuro al crear.
- sessions.revoked_at: nullable.
### Seguridad
- Sesión emitida por backend con token firmado o sesión de servidor.
- Validación de sesión y rol en cada solicitud; 401 antes de 404.
- Mensaje de error idéntico para identificador inexistente y contraseña incorrecta.
### Estados
- sin_sesión -> login válido -> sesión_activa
- sin_sesión -> login inválido -> sin_sesión
### Tests obligatorios
- test_req_02_ac1_login_positive
- test_req_02_ac2_unknown_identifier_401
- test_req_02_ac3_wrong_password_401
- test_req_02_ac4_empty_fields_422
- test_req_02_ac5_session_identifies_student
- test_req_02_ac6_identical_error_message
- test_ui_req_02_login_flow
### Casos de error
- identificador inexistente: 401 con detail 'Las credenciales no son válidas'
- contraseña incorrecta: 401 con detail 'Las credenciales no son válidas'
- identificador o contraseña vacíos: 422 con detail 'El identificador y la contraseña son obligatorios'
- acceso a /auth/me sin sesión: 401

## REQ-03: Permitir que el estudiante cierre sesión de forma segura desde cualquier dispositivo sin afectar otras sesiones.
### Criterios de aceptación (obligatorios)
- AC-1: Al solicitar cerrar sesión, el sistema invalida la sesión activa y deniega el acceso posterior con esa sesión.
- AC-2: Si el estudiante intenta acceder tras cerrar sesión, el sistema rechaza el acceso e informa que debe iniciar sesión nuevamente.
- AC-3: El cierre de sesión invalida únicamente la sesión del dispositivo actual, sin afectar otras sesiones activas del mismo estudiante.
- AC-4: El cierre de sesión se permite desde cualquier dispositivo donde el estudiante haya iniciado sesión.
### Cobertura UI obligatoria
- Vista /espacio-personal (AppLayout): botón 'Cerrar sesión' consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout y redirige a /login.
- Vista /login: tras logout, acceso a /espacio-personal redirige a /login con mensaje de sesión requerida.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 invalida solo la sesión actual; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 401 tras logout con la sesión invalidada.
### Datos
- sessions.revoked_at: se establece al cerrar sesión.
- Otras sesiones del mismo student_id permanecen con revoked_at nulo.
### Seguridad
- Logout requiere sesión válida; 401 sin sesión.
- Invalidación limitada a la sesión actual.
### Estados
- sesión_activa -> logout -> sesión_revocada
- sesión_revocada -> acceso -> 401
### Tests obligatorios
- test_req_03_ac1_logout_invalidates_session
- test_req_03_ac2_access_after_logout_401
- test_req_03_ac3_logout_preserves_other_sessions
- test_req_03_ac4_logout_from_any_device
- test_ui_req_03_logout_flow
### Casos de error
- logout sin sesión: 401
- acceso a /auth/me tras logout: 401

## REQ-04: Permitir que el estudiante autenticado consulte sus datos personales básicos, correo, nombre de usuario y unidad académica.
### Criterios de aceptación (obligatorios)
- AC-1: El estudiante autenticado obtiene sus datos personales básicos, correo, nombre de usuario y unidad académica.
- AC-2: Si el estudiante no ha iniciado sesión, el sistema rechaza la consulta e informa que debe autenticarse.
- AC-3: El sistema muestra únicamente los datos de perfil del estudiante autenticado y nunca los de otro usuario.
### Cobertura UI obligatoria
- Vista /espacio-personal/perfil (ProfilePage): muestra correo, nombre de usuario y unidad académica consumiendo GET /api/acceso_y_espacio_personal_del_estudiante/profile.
- Vista /espacio-personal/perfil: sin sesión redirige a /login con mensaje de autenticación requerida.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 con datos del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/profile/{student_id} -> 403 si el student_id no es el autenticado.
### Datos
- students.email, username, academic_unit: devueltos en perfil.
- students.password_hash: nunca devuelto.
### Seguridad
- Consulta requiere sesión válida; 401 sin sesión.
- Aislamiento por usuario: 403 antes de 404 para perfiles ajenos.
### Estados
- sesión_activa -> consulta perfil -> datos_propios
### Tests obligatorios
- test_req_04_ac1_profile_positive
- test_req_04_ac2_profile_without_session_401
- test_req_04_ac3_profile_isolation_403
- test_ui_req_04_profile_flow
### Casos de error
- consulta sin sesión: 401 con detail 'Debe autenticarse'
- consulta de perfil ajeno: 403

## REQ-05: Permitir que el estudiante autenticado mantenga actualizados sus datos personales básicos.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado modifica datos válidos; sistema guarda y refleja en consultas posteriores.
- AC-2: Correo ya registrado en otra cuenta se rechaza con aviso de correo en uso.
- AC-3: Correo con formato no válido se rechaza con aviso de correo no válido.
- AC-4: Nombre de usuario ya registrado en otra cuenta se rechaza con aviso de nombre en uso.
- AC-5: Nombre de usuario vacío o con formato no admitido se rechaza con aviso de nombre no válido.
- AC-6: Unidad académica es texto libre escrito por el estudiante, sin valores predefinidos.
- AC-7: Unidad académica en blanco se acepta y se almacena como valor vacío.
- AC-8: Sin sesión iniciada se rechaza la actualización con aviso de autenticación requerida.
- AC-9: Cada estudiante actualiza únicamente su propio perfil, nunca el de otro usuario.
### Cobertura UI obligatoria
- Vista /espacio-personal/perfil (ProfilePage): formulario de perfil consume GET /profile y PATCH /profile.
- Campo unidad académica como input de texto libre, sin selector predefinido.
- Mensajes de error en español para 401, 409 y 422 mostrados en el formulario.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 datos del estudiante autenticado; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 perfil actualizado; 401 sin sesión; 409 correo o nombre de usuario en uso; 422 correo inválido, nombre inválido o unidad académica inválida.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/profile -> 403 intento de modificar perfil ajeno.
### Datos
- students.email: obligatorio, formato EmailStr, único global.
- students.username: obligatorio, formato permitido, único global.
- students.academic_unit: texto libre, admite cadena vacía, no nulo.
- students.full_name: opcional, texto libre.
- students.updated_at: se actualiza en cada cambio persistido.
### Seguridad
- Sesión válida obligatoria; 401 antes de cualquier búsqueda.
- Identidad tomada solo de la sesión del backend, nunca de cabeceras o localStorage.
- Un estudiante solo puede modificar su propio registro; 403 ante objetivo ajeno.
- Contraseña nunca devuelta en respuestas de perfil.
### Estados
- perfil_actual -> PATCH válido -> perfil_actualizado
- perfil_actual -> PATCH correo duplicado -> perfil_actual (sin mutación)
- perfil_actual -> PATCH sin sesión -> perfil_actual (401)
### Tests obligatorios
- test_req_05_ac1_update_profile_positive
- test_req_05_ac2_duplicate_email_conflict
- test_req_05_ac3_invalid_email_format
- test_req_05_ac4_duplicate_username_conflict
- test_req_05_ac5_invalid_username_format
- test_req_05_ac6_academic_unit_free_text
- test_req_05_ac7_empty_academic_unit_accepted
- test_req_05_ac8_update_without_session_unauthorized
- test_req_05_ac9_update_foreign_profile_forbidden
- test_ui_req_05_profile_update_flow
### Casos de error
- PATCH sin sesión válida: 401 con detail 'Debe autenticarse'
- PATCH con correo de otra cuenta: 409 con detail 'El correo ya está en uso'
- PATCH con correo de formato inválido: 422 con detail 'El correo no es válido'
- PATCH con nombre de usuario de otra cuenta: 409 con detail 'El nombre de usuario ya está en uso'
- PATCH con nombre de usuario vacío o formato no admitido: 422 con detail 'El nombre de usuario no es válido'
- PATCH con unidad académica vacía: 200 con academic_unit vacío persistido
- PATCH sobre perfil de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'

## REQ-06: Permitir que el estudiante consulte y ajuste sus preferencias básicas, incluido el tema visual claro u oscuro.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado consulta preferencias y recibe valores vigentes, incluido el tema visual.
- AC-2: Estudiante autenticado actualiza preferencias con valores admitidos; se guardan y aplican en consultas posteriores.
- AC-3: Selección de tema claro u oscuro se guarda y persiste para futuras sesiones.
- AC-4: Valor no admitido, incluido tema distinto de claro u oscuro, se rechaza con aviso de valor no válido.
- AC-5: Sin sesión iniciada se rechaza consulta o actualización con aviso de autenticación requerida.
- AC-6: Preferencias básicas permanecen aisladas por estudiante; cambios de un usuario no afectan a otro.
### Cobertura UI obligatoria
- Vista /espacio-personal/preferencias (PreferencesPage): formulario consume GET /preferences y PATCH /preferences.
- Selector de tema visual con opciones claro y oscuro.
- Mensajes de error en español para 401 y 422.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/preferences -> 200 preferencias vigentes del estudiante autenticado; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/preferences -> 200 preferencias actualizadas; 401 sin sesión; 422 valor no admitido.
- GET /api/acceso_y_espacio_personal_del_estudiante/preferences/{student_id} -> 403 si el identificador no corresponde al estudiante autenticado.
### Datos
- student_preferences.student_id: clave primaria y referencia única a students.id.
- student_preferences.theme: valores admitidos 'claro' u 'oscuro'; valor por defecto 'claro'.
- student_preferences.language: valor admitido por defecto 'es'.
- student_preferences.note_format: valor admitido por defecto definido por el proyecto.
- Preferencias creadas automáticamente al registrar la cuenta.
### Seguridad
- Sesión válida obligatoria; 401 antes de cualquier búsqueda.
- Preferencias siempre resueltas desde la identidad de la sesión.
- Acceso a preferencias ajenas devuelve 403, nunca 404.
### Estados
- preferencias_vigentes -> PATCH válido -> preferencias_actualizadas
- preferencias_vigentes -> PATCH tema inválido -> preferencias_vigentes (sin mutación)
- preferencias_vigentes -> GET sin sesión -> preferencias_vigentes (401)
### Tests obligatorios
- test_req_06_ac1_get_preferences_positive
- test_req_06_ac2_update_preferences_positive
- test_req_06_ac3_theme_persists_across_sessions
- test_req_06_ac4_invalid_theme_rejected
- test_req_06_ac5_preferences_without_session_unauthorized
- test_req_06_ac6_preferences_isolated_between_students
- test_ui_req_06_preferences_theme_flow
### Casos de error
- GET preferencias sin sesión: 401 con detail 'Debe autenticarse'
- PATCH preferencias sin sesión: 401 con detail 'Debe autenticarse'
- PATCH con tema distinto de claro u oscuro: 422 con detail 'El valor no es válido'
- PATCH con preferencia de valor no admitido: 422 con detail 'El valor no es válido'
- GET preferencias de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'

## REQ-07: Garantizar que el espacio personal de cada estudiante esté aislado y privado frente a otros usuarios.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado solicita información de su espacio y recibe solo datos de su identidad.
- AC-2: Intento de consultar o modificar información de otro estudiante se rechaza con aviso de permiso denegado.
- AC-3: Solicitud a recurso del espacio personal sin sesión válida se rechaza con aviso de autenticación requerida.
- AC-4: Toda materia, subdivisión y apunte queda asociada a la identidad del estudiante propietario.
### Cobertura UI obligatoria
- Vista /espacio-personal (SpacePage): panel consume GET /space y muestra solo datos del estudiante autenticado.
- Vistas de estructura académica y apuntes consumen endpoints con sesión; errores 401 y 403 mostrados en español.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/space -> 200 datos del espacio del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/space/{student_id} -> 403 si el identificador no corresponde al estudiante autenticado.
- GET /api/acceso_y_espacio_personal_del_estudiante/profile/{student_id} -> 403 si el identificador no corresponde al estudiante autenticado.
### Datos
- subjects.student_id: obligatorio, referencia a students.id.
- subdivisions.student_id: obligatorio, referencia a students.id.
- notes.student_id: obligatorio, referencia a students.id.
- Toda consulta filtra por student_id de la sesión activa.
### Seguridad
- Autorización en backend por sesión; nunca por cabeceras o localStorage.
- 403 antes de comprobar existencia cuando el recurso es ajeno.
- 401 antes de cualquier búsqueda cuando falta sesión válida.
- Recursos de otro estudiante nunca devuelven datos ni 404.
### Estados
- espacio_propio -> GET con sesión -> datos_propios
- espacio_ajeno -> GET con sesión -> 403 sin datos
- espacio_propio -> GET sin sesión -> 401
### Tests obligatorios
- test_req_07_ac1_space_returns_own_data
- test_req_07_ac2_foreign_space_access_forbidden
- test_req_07_ac3_space_without_session_unauthorized
- test_req_07_ac4_resources_owned_by_student
- test_ui_req_07_space_isolation_flow
### Casos de error
- GET espacio sin sesión: 401 con detail 'Debe autenticarse'
- GET espacio de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- GET perfil de otro estudiante: 403 con detail 'No tiene permiso para acceder a esos datos'
- GET espacio con identificador inexistente ajeno: 403 antes de búsqueda de existencia

## REQ-08: Exponer identidad y sesión de forma consistente para los módulos dependientes mediante endpoints locales seguros.
### Criterios de aceptación (obligatorios)
- AC-1: Módulo dependiente solicita identidad y recibe el identificador único de la cuenta de la sesión activa.
- AC-2: Módulo dependiente sin sesión válida se rechaza con aviso de autenticación requerida.
- AC-3: Mientras la sesión esté activa, la misma identidad de estudiante se mantiene en todas las solicitudes.
- AC-4: Identidad y sesión se exponen mediante endpoints locales seguros, sin servicios externos obligatorios.
### Cobertura UI obligatoria
- AuthContext consume GET /auth/me para resolver identidad y sesión en el shell autenticado.
- AppLayout muestra estado de sesión y redirige a /login ante 401.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 identidad del estudiante autenticado; 401 sin sesión.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 invalida solo la sesión actual; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 401 tras logout con la sesión invalidada.
### Datos
- sessions.token_hash: único, almacena hash del token de sesión.
- sessions.student_id: obligatorio, referencia a students.id.
- sessions.expires_at: obligatorio; sesión inválida tras expiración o revocación.
- sessions.revoked_at: nulo mientras la sesión está activa.
### Seguridad
- Identidad resuelta exclusivamente desde la sesión validada en backend.
- Token de sesión nunca expuesto en logs ni en respuestas de perfil.
- Dependencia compartida get_current_auth rechaza con 401 sin sesión válida.
- Sin dependencias de servicios externos obligatorios para autenticación.
### Estados
- sesión_activa -> GET /auth/me -> identidad_estable
- sesión_activa -> POST /auth/logout -> sesión_revocada
- sesión_revocada -> GET /auth/me -> 401
### Tests obligatorios
- test_req_08_ac1_identity_from_active_session
- test_req_08_ac2_dependent_module_without_session_unauthorized
- test_req_08_ac3_identity_stable_across_requests
- test_req_08_ac4_local_auth_endpoints_no_external_dependency
- test_ui_req_08_session_identity_flow
### Casos de error
- GET /auth/me sin sesión: 401 con detail 'Debe autenticarse'
- Módulo dependiente sin sesión válida: 401 con detail 'Debe autenticarse'
- GET /auth/me tras logout: 401 con detail 'Debe autenticarse'
- Sesión expirada: 401 con detail 'Debe autenticarse'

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
- E2E: sí (setup-inicial-y-registro, registro-y-acceso-al-espacio, perfil-y-preferencias, cierre-de-sesion-y-acceso-denegado)

## Interfaz y flujos E2E
- Rutas UI: /, /registro, /login, /espacio-personal, /espacio-personal/perfil, /espacio-personal/preferencias
- Flujo `setup-inicial-y-registro` (REQ-01):
  - api (path=/setup, method=POST, body={"email": "admin@example.com", "password": "AdminPass123"})
  - goto (path=/registro)
  - fill (testId=register-email, value=estudiante1@example.com)
  - fill (testId=register-username, value=estudiante_uno)
  - fill (testId=register-password, value=ClaveSegura123)
  - fill (testId=register-academic-unit, value=Universidad Nacional)
  - click (role=button, name=Registrarse)
  - expect_url (path=/login)
  - expect_visible (testId=login-form)
- Flujo `registro-y-acceso-al-espacio` (REQ-02):
  - api (path=/setup, method=POST, body={"email": "admin@example.com", "password": "AdminPass123"})
  - goto (path=/login)
  - fill (testId=login-identifier, value=estudiante1@example.com)
  - fill (testId=login-password, value=ClaveSegura123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=space-dashboard)
- Flujo `perfil-y-preferencias` (REQ-05):
  - goto (path=/espacio-personal/perfil)
  - fill (testId=profile-full-name, value=Estudiante Uno Actualizado)
  - fill (testId=profile-academic-unit, value=Instituto Tecnológico)
  - click (role=button, name=Guardar cambios)
  - expect_text (text=Perfil actualizado)
  - goto (path=/espacio-personal/preferencias)
  - select (testId=preferences-theme, value=oscuro)
  - click (role=button, name=Guardar preferencias)
  - expect_text (text=Preferencias guardadas)
- Flujo `cierre-de-sesion-y-acceso-denegado` (REQ-03):
  - api (path=/setup, method=POST, body={"email": "admin@example.com", "password": "AdminPass123"})
  - goto (path=/login)
  - fill (testId=login-identifier, value=estudiante1@example.com)
  - fill (testId=login-password, value=ClaveSegura123)
  - click (role=button, name=Iniciar sesión)
  - expect_url (path=/espacio-personal)
  - click (role=button, name=Cerrar sesión)
  - expect_url (path=/login)
  - goto (path=/espacio-personal)
  - expect_url (path=/login)
  - expect_visible (testId=login-form)

## Reglas transversales
- Sesión firmada emitida y validada solo en backend
- Aislamiento estricto por student_id en toda consulta
- Contraseñas con hash seguro y nunca expuestas
- Migraciones Alembic en PostgreSQL; SQLite solo en pruebas
- Auditoría de registro, login, logout y cambios de perfil
- Errores HTTP con detail en español
