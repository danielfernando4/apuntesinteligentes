# Contrato técnico: acceso_y_espacio_personal_del_estudiante

## REQ-01: Permitir que un estudiante cree una cuenta personal con correo y contraseña para disponer de un espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: Correo válido y contraseña crean cuenta personal con identificador único.
- AC-2: Correo ya registrado rechaza el registro e informa que el correo ya está en uso.
- AC-3: Correo con formato inválido rechaza el registro e informa que el correo no es válido.
- AC-4: Contraseña vacía rechaza el registro e informa que la contraseña es obligatoria.
- AC-5: Registro exitoso almacena la contraseña protegida y no la expone en respuestas.
- AC-6: Toda cuenta creada se asocia al tipo de usuario Estudiante, único tipo admitido.
### Cobertura UI obligatoria
- Vista /registro: formulario con campos correo y contraseña, botón 'Crear cuenta' que consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/register.
- Vista /registro: mensajes de error en español para correo duplicado, correo inválido y contraseña obligatoria.
- Vista /registro: tras registro exitoso redirige a /login o inicia sesión y navega a /espacio.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/register -> crea cuenta Estudiante; 201 con id y correo; 409 correo duplicado; 422 correo inválido o contraseña vacía/corta.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> inicia sesión; 200 con token/sesión; 401 credenciales inválidas; 422 campos vacíos.
### Datos
- Tabla students: id UUID PK, email VARCHAR único NOT NULL, password_hash NOT NULL, user_type default 'estudiante' NOT NULL, created_at NOT NULL.
- email normalizado a minúsculas y único; password_hash nunca se serializa en respuestas.
- user_type restringido a 'estudiante'.
### Seguridad
- Contraseña almacenada con hash seguro (bcrypt/argon2), nunca en texto plano.
- Validación de formato de correo en backend con EmailStr.
- Contraseña mínima de 8 caracteres validada en backend y frontend.
- Respuestas de registro nunca incluyen password_hash ni contraseña.
### Estados
- sin_cuenta -> registro_exitoso -> cuenta_estudiante_activa
- sin_cuenta -> registro_rechazado -> sin_cuenta
### Tests obligatorios
- test_req_01_ac1_register_positive
- test_req_01_ac2_duplicate_email_negative
- test_req_01_ac3_invalid_email_negative
- test_req_01_ac4_empty_password_negative
- test_req_01_ac5_password_not_exposed
- test_req_01_ac6_user_type_estudiante
- test_ui_req_01_register_flow
### Casos de error
- correo ya registrado: 409 con detail 'El correo ya está en uso'
- correo con formato inválido: 422 con detail 'El correo no es válido'
- contraseña vacía: 422 con detail 'La contraseña es obligatoria'
- contraseña menor a 8 caracteres: 422 con detail de longitud mínima

## REQ-02: Permitir que el estudiante inicie sesión con correo y contraseña para acceder a su espacio privado.
### Criterios de aceptación (obligatorios)
- AC-1: Correo y contraseña coincidentes inician sesión autenticada y permiten acceso al espacio privado.
- AC-2: Correo no registrado rechaza el acceso e informa credenciales no válidas.
- AC-3: Contraseña incorrecta rechaza el acceso e informa credenciales no válidas.
- AC-4: Correo o contraseña vacíos rechazan el acceso e informan que ambos campos son obligatorios.
- AC-5: Mientras la sesión esté activa, el sistema identifica al estudiante autenticado en cada solicitud.
- AC-6: Mensaje de error idéntico para correo inexistente y contraseña incorrecta, sin revelar cuál falló.
### Cobertura UI obligatoria
- Vista /login: formulario con correo y contraseña, botón 'Iniciar sesión' que consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/login.
- Vista /login: mensaje de error único 'Credenciales no válidas' para correo inexistente o contraseña incorrecta.
- Vista /login: tras login exitoso persiste sesión y navega a /espacio.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 200 con token/sesión y datos básicos; 401 credenciales inválidas; 422 campos vacíos.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 200 datos del estudiante autenticado; 401 sin sesión.
### Datos
- Sesión/token asociado a student_id con expiración y estado activo.
- Cada solicitud autenticada resuelve student_id desde la sesión, nunca desde el cliente.
### Seguridad
- Autorización en backend; nunca confiar en headers o localStorage para identidad.
- Mensaje 401 idéntico para correo inexistente y contraseña incorrecta.
- Token firmado o sesión de servidor con validación por solicitud.
### Estados
- sin_sesion -> login_exitoso -> sesion_activa
- sin_sesion -> login_fallido -> sin_sesion
### Tests obligatorios
- test_req_02_ac1_login_positive
- test_req_02_ac2_unknown_email_negative
- test_req_02_ac3_wrong_password_negative
- test_req_02_ac4_empty_fields_negative
- test_req_02_ac5_session_identifies_student
- test_req_02_ac6_identical_error_message
- test_ui_req_02_login_flow
### Casos de error
- correo no registrado: 401 con detail 'Credenciales no válidas'
- contraseña incorrecta: 401 con detail 'Credenciales no válidas'
- correo o contraseña vacíos: 422 con detail 'Correo y contraseña son obligatorios'

## REQ-03: Permitir que el estudiante cierre sesión de forma segura desde cualquier dispositivo sin afectar otras sesiones.
### Criterios de aceptación (obligatorios)
- AC-1: Cierre de sesión invalida la sesión activa y deniega acceso posterior con esa sesión.
- AC-2: Acceso al espacio privado tras cerrar sesión se rechaza e informa que debe iniciar sesión nuevamente.
- AC-3: Cierre de sesión invalida únicamente la sesión del dispositivo actual, sin afectar otras sesiones activas.
- AC-4: El cierre de sesión se permite desde cualquier dispositivo donde el estudiante haya iniciado sesión.
### Cobertura UI obligatoria
- Vista /espacio: botón 'Cerrar sesión' que consume POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout.
- Vista /espacio: tras logout limpia sesión y navega a /login.
- Vista /login: acceso a /espacio sin sesión redirige a /login con mensaje de autenticación requerida.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 invalida solo la sesión actual; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/me -> 401 tras logout con la sesión invalidada.
### Datos
- Tabla sessions: id, student_id FK, token_hash, revoked_at nullable, created_at.
- Logout marca revoked_at solo para la sesión actual.
### Seguridad
- Sesión invalidada no puede reutilizarse; validación por solicitud en backend.
- Logout requiere sesión válida; sin sesión responde 401.
### Estados
- sesion_activa -> logout -> sesion_revocada
- sesion_revocada -> acceso_espacio -> 401
### Tests obligatorios
- test_req_03_ac1_logout_invalidates_session
- test_req_03_ac2_access_after_logout_denied
- test_req_03_ac3_logout_only_current_session
- test_req_03_ac4_logout_from_any_device
- test_ui_req_03_logout_flow
### Casos de error
- acceso tras logout: 401 con detail 'Debe iniciar sesión nuevamente'
- logout sin sesión: 401 con detail 'Debe iniciar sesión'

## REQ-04: Permitir que el estudiante autenticado consulte sus datos personales básicos y correo.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado consulta su perfil y recibe datos personales básicos y correo.
- AC-2: Estudiante sin sesión recibe rechazo e informe de autenticación requerida.
- AC-3: El sistema muestra únicamente datos del estudiante autenticado, nunca de otro usuario.
### Cobertura UI obligatoria
- Vista /espacio: panel de perfil que consume GET /api/acceso_y_espacio_personal_del_estudiante/profile y muestra correo y datos básicos.
- Vista /espacio: sin sesión redirige a /login con mensaje de autenticación requerida.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/profile -> 200 datos del estudiante autenticado; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/profile/{student_id} -> 403 si student_id no coincide con sesión; 404 solo si autorizado y no existe.
### Datos
- Perfil devuelve id, email, nombre opcional y preferencias básicas; nunca password_hash.
- Consulta de perfil filtra por student_id de la sesión.
### Seguridad
- Autorización en backend antes de búsqueda de existencia; 403 para acceso a otro usuario.
- Nunca confiar en student_id enviado por cliente para identidad.
### Estados
- sesion_activa -> consulta_perfil -> datos_propios
- sin_sesion -> consulta_perfil -> 401
### Tests obligatorios
- test_req_04_ac1_profile_positive
- test_req_04_ac2_profile_unauthenticated_negative
- test_req_04_ac3_profile_other_user_forbidden
- test_ui_req_04_profile_view_flow
### Casos de error
- consulta sin sesión: 401 con detail 'Debe autenticarse'
- consulta de perfil de otro estudiante: 403 con detail 'Acceso denegado'

## REQ-05: Permitir que el estudiante autenticado mantenga actualizados sus datos personales básicos.
### Criterios de aceptación (obligatorios)
- AC-1: Estudiante autenticado actualiza datos válidos y se persisten.
- AC-2: Correo ya registrado en otra cuenta se rechaza con aviso.
- AC-3: Correo con formato inválido se rechaza con aviso.
- AC-4: Solicitud sin sesión se rechaza exigiendo autenticación.
- AC-5: Estudiante solo puede actualizar su propio perfil.
### Cobertura UI obligatoria
- Vista /perfil: formulario de datos personales consume GET /api/acceso_y_espacio_personal_del_estudiante/perfil y PATCH /api/acceso_y_espacio_personal_del_estudiante/perfil.
- Botón Guardar cambios con data-testid=perfil-guardar; mensajes de éxito/error con data-testid=perfil-mensaje.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/perfil -> 200 datos del estudiante autenticado; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/perfil -> 200 perfil actualizado; 401 sin sesión; 409 correo duplicado; 422 formato inválido.
### Datos
- Tabla students: id PK, email UNIQUE NOT NULL, full_name NOT NULL, password_hash NOT NULL.
- email normalizado a minúsculas antes de comparar unicidad.
- updated_at se actualiza en cada PATCH.
### Seguridad
- Sesión validada en backend; identidad tomada del token/sesión, nunca del cuerpo.
- Prohibido aceptar student_id en el cuerpo para modificar otro perfil.
- Contraseña nunca se devuelve en respuestas.
### Estados
- perfil_actual -> PATCH válido -> perfil_actualizado
- perfil_actual -> PATCH correo duplicado -> perfil_actual (sin mutación)
### Tests obligatorios
- test_req_05_ac1_update_profile_positive
- test_req_05_ac2_duplicate_email_conflict
- test_req_05_ac3_invalid_email_format
- test_req_05_ac4_unauthenticated_update_rejected
- test_req_05_ac5_cannot_update_other_profile
- test_ui_req_05_profile_update_flow
### Casos de error
- Sin sesión en PATCH /perfil: 401 con detail en español exigiendo autenticación
- Correo ya usado por otra cuenta: 409 con detail indicando correo en uso
- Correo con formato inválido: 422 con detail indicando correo no válido
- Intento de modificar perfil de otro usuario: 403 sin mutación

## REQ-06: Permitir que el estudiante consulte y ajuste sus preferencias básicas de uso.
### Criterios de aceptación (obligatorios)
- AC-1: Consulta autenticada devuelve preferencias vigentes.
- AC-2: Actualización con valores admitidos se persiste y refleja.
- AC-3: Valor no admitido se rechaza indicando valor inválido.
- AC-4: Consulta o actualización sin sesión se rechaza exigiendo autenticación.
- AC-5: Preferencias aisladas por estudiante; cambios no afectan a otros.
### Cobertura UI obligatoria
- Vista /preferencias: formulario consume GET y PATCH /api/acceso_y_espacio_personal_del_estudiante/preferencias.
- Selectores con data-testid=pref-tema, pref-idioma, pref-formato; botón data-testid=pref-guardar.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/preferencias -> 200 preferencias del estudiante; 401 sin sesión.
- PATCH /api/acceso_y_espacio_personal_del_estudiante/preferencias -> 200 preferencias actualizadas; 401 sin sesión; 422 valor no admitido.
### Datos
- Tabla student_preferences: student_id PK/FK UNIQUE NOT NULL, theme ENUM(claro,oscuro) DEFAULT claro, language ENUM(es,en) DEFAULT es, note_format ENUM(texto,markdown) DEFAULT markdown.
- Una fila por estudiante; creación implícita con valores por defecto al registrarse.
### Seguridad
- Preferencias resueltas por identidad de sesión; ignorar student_id del cliente.
- Validación de valores admitidos en backend.
### Estados
- preferencias_default -> PATCH válido -> preferencias_actualizadas
- preferencias_actuales -> PATCH valor inválido -> preferencias_actuales (sin mutación)
### Tests obligatorios
- test_req_06_ac1_get_preferences_positive
- test_req_06_ac2_update_preferences_persisted
- test_req_06_ac3_invalid_preference_value_rejected
- test_req_06_ac4_unauthenticated_preferences_rejected
- test_req_06_ac5_preferences_isolated_between_students
- test_ui_req_06_preferences_flow
### Casos de error
- Sin sesión en GET /preferencias: 401 con detail en español
- Valor de tema no admitido: 422 con detail indicando valor no válido
- Intento de leer preferencias de otro estudiante: 403 sin datos ajenos

## REQ-07: Garantizar que cada estudiante acceda solo a su propio espacio personal.
### Criterios de aceptación (obligatorios)
- AC-1: Solicitud autenticada devuelve solo datos de su identidad.
- AC-2: Acceso o modificación de datos de otro estudiante se rechaza con aviso de permiso.
- AC-3: Solicitud sin sesión válida se rechaza exigiendo autenticación.
- AC-4: Materias, subdivisiones y apuntes quedan asociados al estudiante propietario.
### Cobertura UI obligatoria
- Vista /espacio: panel consume GET /api/acceso_y_espacio_personal_del_estudiante/espacio y muestra solo datos propios.
- Estado vacío con data-testid=espacio-vacio; contenedor data-testid=espacio-panel.
### API
- GET /api/acceso_y_espacio_personal_del_estudiante/espacio -> 200 resumen del espacio propio; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/espacio/{student_id} -> 403 si student_id no coincide con sesión; 401 sin sesión.
### Datos
- Toda entidad académica futura incluye student_id NOT NULL FK a students.id.
- Consultas filtradas obligatoriamente por student_id de sesión.
### Seguridad
- Autorización en backend antes de búsqueda de existencia (403 antes de 404).
- Nunca confiar en cabeceras X-Actor-Id ni localStorage para identidad.
### Estados
- sesión_activa -> solicitud espacio propio -> datos_propios
- sesión_activa -> solicitud espacio ajeno -> 403 sin datos
### Tests obligatorios
- test_req_07_ac1_own_space_only
- test_req_07_ac2_foreign_space_forbidden
- test_req_07_ac3_unauthenticated_space_rejected
- test_req_07_ac4_entities_scoped_to_owner
- test_ui_req_07_space_isolation_flow
### Casos de error
- Solicitud sin sesión a /espacio: 401 con detail en español
- Solicitud de espacio de otro student_id: 403 con detail de permiso denegado
- Cabecera X-Actor-Id falsificada: 403 o datos propios, nunca ajenos

## REQ-08: Exponer identidad y sesión consistentes para los módulos dependientes.
### Criterios de aceptación (obligatorios)
- AC-1: Módulo dependiente obtiene id único de cuenta de la sesión activa.
- AC-2: Operación sin sesión válida se rechaza exigiendo autenticación.
- AC-3: Sesión activa mantiene la misma identidad en todas las solicitudes.
- AC-4: Identidad y sesión expuestas por endpoints locales seguros sin servicios externos.
### Cobertura UI obligatoria
- Vista /login y /registro consumen POST /api/acceso_y_espacio_personal_del_estudiante/auth/registro y /auth/login.
- Shell autenticado consume GET /api/acceso_y_espacio_personal_del_estudiante/auth/sesion y POST /auth/logout.
### API
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/registro -> 201 cuenta creada; 409 correo duplicado; 422 datos inválidos.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/login -> 200 sesión iniciada; 401 credenciales inválidas.
- POST /api/acceso_y_espacio_personal_del_estudiante/auth/logout -> 204 sesión cerrada; 401 sin sesión.
- GET /api/acceso_y_espacio_personal_del_estudiante/auth/sesion -> 200 identidad de sesión; 401 sin sesión.
### Datos
- Tabla sessions: id PK, student_id FK NOT NULL, token_hash UNIQUE NOT NULL, expires_at NOT NULL, revoked_at NULL.
- Contraseña almacenada con hash seguro; nunca en texto plano.
### Seguridad
- Token de sesión firmado o sesión de servidor con cookie HttpOnly.
- Validación de sesión por solicitud; 401 antes de cualquier operación.
- Contraseña mínima de 8 caracteres validada en backend y frontend.
### Estados
- sin_sesión -> login válido -> sesión_activa
- sesión_activa -> logout -> sesión_revocada
- sesión_activa -> expiración -> sesión_expirada
### Tests obligatorios
- test_req_08_ac1_session_returns_student_id
- test_req_08_ac2_unauthenticated_dependent_rejected
- test_req_08_ac3_session_identity_consistent
- test_req_08_ac4_local_secure_endpoints_no_external_dependency
- test_ui_req_08_login_logout_flow
### Casos de error
- Login con contraseña incorrecta: 401 con detail en español
- Registro con correo duplicado: 409 con detail de correo en uso
- Contraseña menor a 8 caracteres: 422 con detail de contraseña débil
- Solicitud a /auth/sesion sin token: 401 con detail exigiendo autenticación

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
- E2E: sí (registro-y-acceso-al-espacio-privado, actualizacion-de-perfil-y-preferencias, cierre-de-sesion-y-acceso-denegado, aislamiento-entre-estudiantes)

## Interfaz y flujos E2E
- Rutas UI: /registro, /login, /espacio-personal, /espacio-personal/perfil, /espacio-personal/preferencias
- Flujo `registro-y-acceso-al-espacio-privado` (REQ-01):
  - goto (path=/registro)
  - fill (label=Correo electrónico, value=estudiante1@example.com)
  - fill (label=Contraseña, value=ClaveSegura123)
  - click (role=button, name=Crear cuenta)
  - expect_url (path=/espacio-personal)
  - expect_visible (testId=espacio-personal-titulo)
- Flujo `actualizacion-de-perfil-y-preferencias` (REQ-05):
  - goto (path=/espacio-personal/perfil)
  - fill (label=Nombre, value=Ana)
  - fill (label=Apellidos, value=García López)
  - click (role=button, name=Guardar cambios)
  - expect_text (text=Perfil actualizado correctamente)
  - goto (path=/espacio-personal/preferencias)
  - select (label=Tema de la interfaz, value=oscuro)
  - select (label=Idioma, value=es)
  - click (role=button, name=Guardar preferencias)
  - expect_text (text=Preferencias guardadas correctamente)
- Flujo `cierre-de-sesion-y-acceso-denegado` (REQ-03):
  - goto (path=/espacio-personal)
  - click (role=button, name=Cerrar sesión)
  - expect_url (path=/login)
  - goto (path=/espacio-personal)
  - expect_url (path=/login)
  - expect_text (text=Debes iniciar sesión nuevamente)
- Flujo `aislamiento-entre-estudiantes` (REQ-07):
  - api (path=/api/acceso_y_espacio_personal_del_estudiante/auth/registro, method=POST, body={"email": "estudiante2@example.com", "password": "OtraClave456"})
  - api (path=/api/acceso_y_espacio_personal_del_estudiante/auth/login, method=POST, body={"email": "estudiante2@example.com", "password": "OtraClave456"})
  - goto (path=/espacio-personal/perfil)
  - expect_text (text=estudiante2@example.com)
  - api (path=/api/acceso_y_espacio_personal_del_estudiante/perfil, method=GET)
  - api (path=/api/acceso_y_espacio_personal_del_estudiante/espacio/otro-usuario, method=GET)

## Reglas transversales
- Aislamiento estricto por usuario en toda consulta y mutación
- Contraseñas almacenadas con hash seguro y nunca expuestas
- Sesiones firmadas o de servidor con invalidación por dispositivo
- Errores de autenticación genéricos sin revelar existencia de correo
- Validación de correo y contraseña en backend como autoridad
- Auditoría de registro, inicio, cierre y cambios de perfil
- Migraciones Alembic sobre PostgreSQL en producción
- Tipado estricto TypeScript y pruebas de integración backend
