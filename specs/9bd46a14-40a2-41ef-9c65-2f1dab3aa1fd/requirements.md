# Requisitos: Estructura Académica: Materias y Subdivisiones

## Requisitos

### Requisito 1: Creación de materias
Como Estudiante, quiero crear materias como contenedores principales de mi estructura académica, para disponer de un lugar propio donde organizar mis apuntes según mis estudios.

#### Funcionalidades
1. Cuando el Estudiante autenticado proporciona un nombre de materia, el sistema debe crear la materia asociada a su identidad y asignarle un identificador único.
2. Si el nombre de la materia está vacío o contiene solo espacios en blanco, el sistema debe rechazar la creación e informar que el nombre de la materia es obligatorio.
3. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la creación e informar que debe autenticarse.
4. Cuando el Estudiante crea una materia, el sistema debe incorporarla a su estructura académica y mostrarla en las consultas posteriores de su estructura.
5. Como regla general, el sistema debe asociar toda materia creada a la identidad del Estudiante propietario, de modo que ningún otro usuario pueda consultarla ni modificarla.

### Requisito 2: Definición del criterio de subdivisión de una materia
Como Estudiante, quiero definir el criterio con el que se subdivide cada materia (capítulos, unidades, meses, subtemas u otro criterio propio), para que la estructura refleje exactamente mi forma de estudiar.

#### Funcionalidades
1. Cuando el Estudiante autenticado define el criterio de subdivisión de una materia con un valor admitido (capítulos, unidades, meses, subtemas u otro criterio propio), el sistema debe guardar el criterio y reflejarlo en las consultas posteriores de la materia.
2. Cuando el Estudiante autenticado define un criterio propio distinto de los valores predefinidos, el sistema debe aceptarlo como texto libre y almacenarlo asociado a la materia.
3. Si el Estudiante intenta definir el criterio de subdivisión de una materia que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la definición del criterio e informar que debe autenticarse.
5. Como regla general, el sistema debe permitir que cada materia tenga un único criterio de subdivisión vigente, que el Estudiante puede actualizar en cualquier momento.

### Requisito 3: Creación de subdivisiones dentro de una materia
Como Estudiante, quiero crear subdivisiones dentro de una materia, para construir la jerarquía personalizada que organiza mis apuntes.

#### Funcionalidades
1. Cuando el Estudiante autenticado crea una subdivisión dentro de una materia indicando un nombre, el sistema debe crear la subdivisión asociada a esa materia y a la identidad del Estudiante, y asignarle un identificador único.
2. Si el nombre de la subdivisión está vacío o contiene solo espacios en blanco, el sistema debe rechazar la creación e informar que el nombre de la subdivisión es obligatorio.
3. Si el Estudiante intenta crear una subdivisión en una materia que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la creación e informar que debe autenticarse.
5. Cuando el Estudiante crea una subdivisión, el sistema debe incorporarla a la jerarquía de la materia y mostrarla en las consultas posteriores de la estructura.
6. Como regla general, el sistema debe permitir que una materia contenga múltiples subdivisiones y que cada subdivisión pertenezca a una única materia.

### Requisito 4: Construcción de jerarquía de subdivisiones
Como Estudiante, quiero crear subdivisiones dentro de otras subdivisiones, para representar niveles de detalle como capítulos que contienen unidades o unidades que contienen subtemas.

#### Funcionalidades
1. Cuando el Estudiante autenticado crea una subdivisión indicando como padre otra subdivisión de la misma materia, el sistema debe ubicarla como hija de esa subdivisión y mantener la relación jerárquica.
2. Si el Estudiante intenta crear una subdivisión cuyo padre pertenece a una materia distinta, el sistema debe rechazar la operación e informar que la subdivisión padre no pertenece a la materia indicada.
3. Si el Estudiante intenta crear una subdivisión cuyo padre no existe, el sistema debe rechazar la operación e informar que la subdivisión padre no existe.
4. Si el Estudiante intenta crear una subdivisión cuyo padre pertenece a otro Estudiante, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
5. Como regla general, el sistema debe permitir múltiples niveles de profundidad dentro de una materia, sin imponer un límite fijo de niveles.

### Requisito 5: Renombrado de materias y subdivisiones
Como Estudiante, quiero renombrar mis materias y subdivisiones, para corregir o actualizar sus nombres cuando mi organización cambie.

#### Funcionalidades
1. Cuando el Estudiante autenticado proporciona un nuevo nombre para una materia o subdivisión que le pertenece, el sistema debe guardar el nuevo nombre y reflejarlo en las consultas posteriores.
2. Si el nuevo nombre está vacío o contiene solo espacios en blanco, el sistema debe rechazar el renombrado e informar que el nombre es obligatorio.
3. Si el Estudiante intenta renombrar una materia o subdivisión que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar el renombrado e informar que debe autenticarse.
5. Como regla general, el sistema debe conservar la posición de la materia o subdivisión en la estructura y la relación jerárquica de sus subdivisiones hijas al renombrarla.

### Requisito 6: Edición de materias y subdivisiones
Como Estudiante, quiero editar los datos de mis materias y subdivisiones, para mantener mi estructura académica al día sin tener que recrearla.

#### Funcionalidades
1. Cuando el Estudiante autenticado modifica los datos editables de una materia o subdivisión que le pertenece con valores válidos, el sistema debe guardar los cambios y reflejarlos en las consultas posteriores.
2. Si el Estudiante intenta editar una materia o subdivisión que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
3. Si el Estudiante intenta editar una materia o subdivisión que no existe, el sistema debe rechazar la operación e informar que el elemento no existe.
4. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la edición e informar que debe autenticarse.
5. Como regla general, el sistema debe permitir editar el nombre y el criterio de subdivisión de una materia, y el nombre de una subdivisión, sin alterar la jerarquía existente.

### Requisito 7: Reordenamiento de materias y subdivisiones
Como Estudiante, quiero reordenar mis materias y las subdivisiones dentro de cada materia, para que la presentación de mi estructura coincida con el orden en que estudio.

#### Funcionalidades
1. Cuando el Estudiante autenticado establece un nuevo orden para sus materias, el sistema debe guardar el orden y presentar las materias en ese orden en las consultas posteriores.
2. Cuando el Estudiante autenticado establece un nuevo orden para las subdivisiones dentro de una materia o dentro de una subdivisión, el sistema debe guardar el orden y presentar las subdivisiones en ese orden en las consultas posteriores.
3. Si el Estudiante intenta reordenar materias o subdivisiones que no le pertenecen, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar el reordenamiento e informar que debe autenticarse.
5. Como regla general, el sistema debe mantener el orden de las subdivisiones dentro de su subdivisión padre, sin mezclar subdivisiones de padres distintos.

### Requisito 8: Eliminación de subdivisiones
Como Estudiante, quiero eliminar subdivisiones que ya no necesito, para depurar mi estructura académica.

#### Funcionalidades
1. Cuando el Estudiante autenticado elimina una subdivisión que le pertenece, el sistema debe eliminarla de la estructura y dejar de mostrarla en las consultas posteriores.
2. Cuando el Estudiante elimina una subdivisión que contiene subdivisiones hijas, el sistema debe eliminar también todas sus subdivisiones hijas.
3. Si el Estudiante intenta eliminar una subdivisión que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante intenta eliminar una subdivisión que no existe, el sistema debe rechazar la operación e informar que la subdivisión no existe.
5. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la eliminación e informar que debe autenticarse.
6. Como regla general, el sistema debe conservar intactas las demás subdivisiones de la materia al eliminar una subdivisión.

### Requisito 9: Eliminación de materias
Como Estudiante, quiero eliminar materias que ya no necesito, para mantener mi estructura académica ordenada.

#### Funcionalidades
1. Cuando el Estudiante autenticado elimina una materia que le pertenece, el sistema debe eliminarla de su estructura académica y dejar de mostrarla en las consultas posteriores.
2. Cuando el Estudiante elimina una materia que contiene subdivisiones, el sistema debe eliminar también todas sus subdivisiones y las subdivisiones hijas de estas.
3. Si el Estudiante intenta eliminar una materia que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante intenta eliminar una materia que no existe, el sistema debe rechazar la operación e informar que la materia no existe.
5. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la eliminación e informar que debe autenticarse.
6. Como regla general, el sistema debe conservar intactas las demás materias del Estudiante al eliminar una materia.

### Requisito 10: Consulta de la estructura académica
Como Estudiante, quiero consultar la estructura completa de mis materias y subdivisiones, para planificar el repaso y ubicar mis apuntes.

#### Funcionalidades
1. Cuando el Estudiante autenticado consulta su estructura académica, el sistema debe devolver todas sus materias con su criterio de subdivisión y sus subdivisiones organizadas jerárquicamente.
2. Cuando el Estudiante autenticado consulta una materia que le pertenece, el sistema debe devolver la materia con su criterio de subdivisión y la totalidad de sus subdivisiones organizadas jerárquicamente.
3. Si el Estudiante intenta consultar una materia que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante intenta consultar una materia que no existe, el sistema debe rechazar la operación e informar que la materia no existe.
5. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la consulta e informar que debe autenticarse.
6. Como regla general, el sistema debe presentar las materias y las subdivisiones en el orden definido por el Estudiante.

### Requisito 11: Aislamiento y privacidad de la estructura académica
Como Estudiante, quiero que mi estructura académica esté aislada del resto de usuarios, para garantizar que solo yo acceda a mis materias y subdivisiones.

#### Funcionalidades
1. Cuando el Estudiante autenticado consulta su estructura académica, el sistema debe devolver únicamente las materias y subdivisiones asociadas a su identidad.
2. Si el Estudiante autenticado intenta consultar, crear, editar, reordenar o eliminar una materia o subdivisión asociada a otro Estudiante, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
3. Si una solicitud sobre materias o subdivisiones no incluye una sesión válida, el sistema debe rechazar la operación e informar que debe autenticarse.
4. Como regla general, el sistema debe asociar toda materia y toda subdivisión a la identidad del Estudiante propietario, de modo que ningún otro usuario pueda consultarlas ni modificarlas.

### Requisito 12: Integración con la identidad y la sesión del Estudiante
Como Estudiante, quiero que mis materias y subdivisiones queden atribuidas de forma consistente a mi cuenta, para que mi estructura académica permanezca disponible en todas mis sesiones.

#### Funcionalidades
1. Cuando el Estudiante autenticado crea una materia o subdivisión, el sistema debe obtener la identidad del Estudiante desde la sesión activa y asociarla al elemento creado.
2. Si la sesión del Estudiante no es válida al realizar una operación sobre materias o subdivisiones, el sistema debe rechazar la operación e informar que se requiere autenticación.
3. Mientras la sesión esté activa, el sistema debe mantener la misma identidad de Estudiante en todas las operaciones sobre su estructura académica realizadas con esa sesión.
4. Como regla general, el sistema debe consumir la identidad y la sesión mediante los endpoints locales seguros expuestos por el área Acceso y Espacio Personal del Estudiante, sin dependencias de servicios externos obligatorios, compatibles con ejecución local y despliegue autónomo en la nube.