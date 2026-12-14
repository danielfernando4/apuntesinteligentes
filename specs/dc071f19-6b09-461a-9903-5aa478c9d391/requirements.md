# Requisitos: Acceso y Espacio Personal del Estudiante

## Requisitos

### Requisito 1: Registro de estudiante
Como Estudiante, quiero crear una cuenta personal con mi correo electrónico, nombre de usuario único, contraseña y unidad académica, para disponer de un espacio privado de trabajo donde guardar mis apuntes académicos.

#### Funcionalidades
1. Cuando el Estudiante proporciona un correo electrónico válido, un nombre de usuario único, una contraseña y una unidad académica, el sistema debe crear una cuenta personal y asignarle un identificador único.
2. Si el correo electrónico ya está registrado en otra cuenta, el sistema debe rechazar el registro e informar que el correo ya está en uso.
3. Si el correo electrónico no tiene un formato válido, el sistema debe rechazar el registro e informar que el correo no es válido.
4. Si el nombre de usuario ya está registrado en otra cuenta, el sistema debe rechazar el registro e informar que el nombre de usuario ya está en uso.
5. Si el nombre de usuario está vacío o no cumple el formato admitido, el sistema debe rechazar el registro e informar que el nombre de usuario no es válido.
6. Si la contraseña está vacía, el sistema debe rechazar el registro e informar que la contraseña es obligatoria.
7. La unidad académica debe ser un campo de texto libre que el Estudiante escribe durante el registro, sin selección de valores predefinidos.
8. Si el Estudiante deja la unidad académica en blanco, el sistema debe permitir completar el registro y almacenar la unidad académica como valor vacío.
9. Cuando el registro se completa correctamente, el sistema debe almacenar la contraseña de forma protegida y no exponerla en ninguna respuesta.
10. Como regla general, el sistema debe asociar toda cuenta creada al tipo de usuario Estudiante, único tipo de cuenta admitido.

### Requisito 2: Inicio de sesión
Como Estudiante, quiero iniciar sesión con mi correo electrónico o mi nombre de usuario y contraseña, para acceder a mi espacio privado de apuntes.

#### Funcionalidades
1. Cuando el Estudiante proporciona un correo electrónico o un nombre de usuario y una contraseña que coinciden con una cuenta registrada, el sistema debe iniciar una sesión autenticada y permitir el acceso a su espacio privado.
2. Si el correo electrónico o el nombre de usuario no corresponde a ninguna cuenta registrada, el sistema debe rechazar el acceso e informar que las credenciales no son válidas.
3. Si la contraseña no coincide con la de la cuenta indicada, el sistema debe rechazar el acceso e informar que las credenciales no son válidas.
4. Si el identificador de acceso o la contraseña están vacíos, el sistema debe rechazar el acceso e informar que ambos campos son obligatorios.
5. Mientras la sesión esté activa, el sistema debe identificar al Estudiante autenticado en cada solicitud a su espacio privado.
6. Como regla general, el sistema debe emitir un mensaje de error idéntico tanto cuando el identificador no existe como cuando la contraseña es incorrecta, sin revelar cuál de los dos datos falló.

### Requisito 3: Cierre de sesión
Como Estudiante, quiero cerrar sesión de forma segura desde cualquier dispositivo, para proteger mi información cuando termino de trabajar.

#### Funcionalidades
1. Cuando el Estudiante solicita cerrar sesión, el sistema debe invalidar la sesión activa y denegar el acceso posterior a su espacio privado con esa sesión.
2. Si el Estudiante intenta acceder a su espacio privado después de cerrar sesión, el sistema debe rechazar el acceso e informar que debe iniciar sesión nuevamente.
3. Mientras el cierre de sesión se ejecuta desde un dispositivo, el sistema debe invalidar únicamente la sesión correspondiente a ese dispositivo, sin afectar a otras sesiones activas del mismo Estudiante.
4. Como regla general, el sistema debe permitir el cierre de sesión desde cualquier dispositivo donde el Estudiante haya iniciado sesión.

### Requisito 4: Consulta del perfil del estudiante
Como Estudiante, quiero consultar mis datos personales básicos, para verificar que mi información de perfil está actualizada.

#### Funcionalidades
1. Cuando el Estudiante autenticado solicita consultar su perfil, el sistema debe devolver sus datos personales básicos, su correo electrónico, su nombre de usuario y su unidad académica.
2. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la consulta e informar que debe autenticarse.
3. Como regla general, el sistema debe mostrar únicamente los datos de perfil del Estudiante autenticado y nunca los de otro usuario.

### Requisito 5: Actualización del perfil del estudiante
Como Estudiante, quiero actualizar mis datos personales básicos, para mantener mi perfil al día.

#### Funcionalidades
1. Cuando el Estudiante autenticado modifica sus datos personales básicos con valores válidos, el sistema debe guardar los cambios y reflejarlos en consultas posteriores.
2. Si el Estudiante intenta actualizar su correo electrónico a uno que ya está registrado en otra cuenta, el sistema debe rechazar el cambio e informar que el correo ya está en uso.
3. Si el Estudiante intenta actualizar su correo electrónico a un formato no válido, el sistema debe rechazar el cambio e informar que el correo no es válido.
4. Si el Estudiante intenta actualizar su nombre de usuario a uno que ya está registrado en otra cuenta, el sistema debe rechazar el cambio e informar que el nombre de usuario ya está en uso.
5. Si el Estudiante intenta actualizar su nombre de usuario a un valor vacío o con formato no admitido, el sistema debe rechazar el cambio e informar que el nombre de usuario no es válido.
6. La unidad académica debe ser un campo de texto libre que el Estudiante escribe, sin selección de valores predefinidos.
7. Si el Estudiante deja la unidad académica en blanco al actualizar su perfil, el sistema debe aceptar el cambio y almacenar la unidad académica como valor vacío.
8. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la actualización e informar que debe autenticarse.
9. Como regla general, el sistema debe permitir que cada Estudiante actualice únicamente su propio perfil y nunca el de otro usuario.

### Requisito 6: Gestión de preferencias básicas
Como Estudiante, quiero consultar y actualizar mis preferencias básicas de uso, incluida la selección del tema visual claro u oscuro, para adaptar mi espacio personal a mi forma de trabajar.

#### Funcionalidades
1. Cuando el Estudiante autenticado consulta sus preferencias básicas, el sistema debe devolver los valores vigentes de sus preferencias, incluido el tema visual seleccionado.
2. Cuando el Estudiante autenticado actualiza sus preferencias básicas con valores admitidos, el sistema debe guardar los cambios y aplicarlos en consultas posteriores.
3. Cuando el Estudiante autenticado selecciona el tema visual claro u oscuro, el sistema debe guardar la selección y persistirla para futuras sesiones.
4. Si el Estudiante intenta establecer una preferencia con un valor no admitido, incluido un tema visual distinto de claro u oscuro, el sistema debe rechazar el cambio e informar que el valor no es válido.
5. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la consulta o actualización de preferencias e informar que debe autenticarse.
6. Como regla general, el sistema debe mantener las preferencias básicas aisladas por Estudiante, de modo que los cambios de un usuario no afecten a otro.

### Requisito 7: Aislamiento y privacidad del espacio personal
Como Estudiante, quiero que mi espacio personal esté aislado del de otros usuarios, para garantizar que solo yo acceda a mis materias y apuntes.

#### Funcionalidades
1. Cuando el Estudiante autenticado solicita información de su espacio personal, el sistema debe devolver únicamente los datos asociados a su identidad.
2. Si el Estudiante autenticado intenta consultar o modificar información asociada a otro Estudiante, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
3. Si una solicitud a un recurso del espacio personal no incluye una sesión válida, el sistema debe rechazar la operación e informar que debe autenticarse.
4. Como regla general, el sistema debe asociar toda materia, subdivisión y apunte a la identidad del Estudiante propietario, de modo que ningún otro usuario pueda consultarlos ni modificarlos.

### Requisito 8: Base de identidad y sesión para los módulos dependientes
Como Estudiante, quiero que mi identidad y mi sesión estén disponibles de forma consistente para las demás capacidades del sistema, para que mis materias, apuntes y configuraciones de IA queden correctamente atribuidos a mi cuenta.

#### Funcionalidades
1. Cuando un módulo dependiente solicita la identidad del Estudiante autenticado, el sistema debe proporcionar el identificador único de la cuenta asociada a la sesión activa.
2. Si un módulo dependiente intenta operar sin una sesión válida, el sistema debe rechazar la operación e informar que se requiere autenticación.
3. Mientras la sesión esté activa, el sistema debe mantener la misma identidad de Estudiante en todas las solicitudes realizadas con esa sesión.
4. Como regla general, el sistema debe exponer la identidad y la sesión mediante endpoints locales seguros, sin dependencias de servicios externos obligatorios, compatibles con ejecución local y despliegue autónomo en la nube.
