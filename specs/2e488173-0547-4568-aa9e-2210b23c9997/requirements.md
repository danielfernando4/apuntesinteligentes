# Requisitos: Apuntes: Creación, Edición y Consulta

## Requisitos

### Requisito 1: Creación de apuntes
Como Estudiante, quiero crear apuntes con texto enriquecido asociados a una materia y a una subdivisión de mi estructura académica, para registrar mis contenidos académicos en un lugar único y ordenado.

#### Funcionalidades
1. Cuando el Estudiante autenticado proporciona un título, un contenido en texto enriquecido, una materia y una subdivisión de su estructura académica, el sistema debe crear el apunte asociado a su identidad y asignarle un identificador único.
2. Si el título del apunte está vacío o contiene solo espacios en blanco, el sistema debe rechazar la creación e informar que el título del apunte es obligatorio.
3. Si el contenido del apunte está vacío o contiene solo espacios en blanco, el sistema debe rechazar la creación e informar que el contenido del apunte es obligatorio.
4. Si el Estudiante no indica una materia, el sistema debe rechazar la creación e informar que la materia es obligatoria.
5. Si el Estudiante no indica una subdivisión, el sistema debe rechazar la creación e informar que la subdivisión es obligatoria.
6. Si la materia indicada no existe o no pertenece al Estudiante autenticado, el sistema debe rechazar la creación e informar que no tiene permiso para acceder a esos datos.
7. Si la subdivisión indicada no existe, el sistema debe rechazar la creación e informar que la subdivisión no existe.
8. Si la subdivisión indicada no pertenece a la materia indicada, el sistema debe rechazar la creación e informar que la subdivisión no pertenece a la materia indicada.
9. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la creación e informar que debe autenticarse.
10. Cuando el apunte se crea correctamente, el sistema debe conservar el formato de texto enriquecido del contenido y mostrarlo en las consultas posteriores del apunte.
11. Como regla general, el sistema debe asociar todo apunte creado a la identidad del Estudiante propietario, de modo que ningún otro usuario pueda consultarlo ni modificarlo.

### Requisito 2: Edición del contenido de apuntes
Como Estudiante, quiero editar el título y el contenido de mis apuntes existentes, para corregir o ampliar mis notas cuando lo necesite.

#### Funcionalidades
1. Cuando el Estudiante autenticado modifica el título o el contenido en texto enriquecido de un apunte que le pertenece con valores válidos, el sistema debe guardar los cambios y reflejarlos en las consultas posteriores del apunte.
2. Si el nuevo título está vacío o contiene solo espacios en blanco, el sistema debe rechazar la edición e informar que el título del apunte es obligatorio.
3. Si el nuevo contenido está vacío o contiene solo espacios en blanco, el sistema debe rechazar la edición e informar que el contenido del apunte es obligatorio.
4. Si el Estudiante intenta editar un apunte que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
5. Si el Estudiante intenta editar un apunte que no existe, el sistema debe rechazar la operación e informar que el apunte no existe.
6. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la edición e informar que debe autenticarse.
7. Como regla general, el sistema debe conservar la materia y la subdivisión a las que está asociado el apunte al editar su título o su contenido.

### Requisito 3: Navegación jerárquica por la estructura académica
Como Estudiante, quiero navegar por mis materias y subdivisiones para localizar y abrir los apuntes ubicados en cada una de ellas, para reproducir mi forma real de estudiar.

#### Funcionalidades
1. Cuando el Estudiante autenticado consulta su estructura académica para navegar por sus apuntes, el sistema debe presentar sus materias con sus subdivisiones organizadas jerárquicamente y en el orden definido por el Estudiante.
2. Cuando el Estudiante autenticado selecciona una materia, el sistema debe mostrar las subdivisiones de esa materia y los apuntes asociados directamente a la materia.
3. Cuando el Estudiante autenticado selecciona una subdivisión, el sistema debe mostrar las subdivisiones hijas de esa subdivisión y los apuntes asociados directamente a ella.
4. Cuando el Estudiante autenticado abre un apunte desde la navegación jerárquica, el sistema debe mostrar el apunte junto con la materia y la subdivisión a las que está asociado.
5. Si el Estudiante intenta navegar por una materia o subdivisión que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
6. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la navegación e informar que debe autenticarse.
7. Como regla general, el sistema debe mostrar únicamente los apuntes asociados a la materia o subdivisión seleccionada y a la identidad del Estudiante autenticado.

### Requisito 4: Búsqueda de apuntes por texto
Como Estudiante, quiero buscar mis apuntes por texto en su título y en su contenido, para localizar información concreta dentro del volumen acumulado de mis apuntes.

#### Funcionalidades
1. Cuando el Estudiante autenticado introduce un término de búsqueda, el sistema debe devolver los apuntes que le pertenecen cuyo título o contenido contengan el término indicado.
2. Cuando el Estudiante autenticado introduce un término de búsqueda, el sistema debe presentar cada apunte encontrado junto con su materia y su subdivisión de ubicación.
3. Si el término de búsqueda está vacío o contiene solo espacios en blanco, el sistema debe rechazar la búsqueda e informar que el término de búsqueda es obligatorio.
4. Si la búsqueda no encuentra apuntes que coincidan con el término indicado, el sistema debe informar que no se encontraron apuntes.
5. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la búsqueda e informar que debe autenticarse.
6. Como regla general, el sistema debe limitar los resultados de la búsqueda a los apuntes asociados a la identidad del Estudiante autenticado y nunca devolver apuntes de otro usuario.

### Requisito 5: Búsqueda de apuntes por ubicación
Como Estudiante, quiero buscar mis apuntes por su ubicación dentro de mi estructura académica, para reunir todos los apuntes de una materia o de una subdivisión concreta.

#### Funcionalidades
1. Cuando el Estudiante autenticado busca apuntes indicando una materia que le pertenece, el sistema debe devolver los apuntes asociados a esa materia y a todas sus subdivisiones.
2. Cuando el Estudiante autenticado busca apuntes indicando una subdivisión que le pertenece, el sistema debe devolver los apuntes asociados a esa subdivisión y a todas sus subdivisiones hijas.
3. Cuando el Estudiante autenticado combina un término de búsqueda con una materia o una subdivisión, el sistema debe devolver únicamente los apuntes que cumplan ambas condiciones.
4. Si la materia o la subdivisión indicada no existe, el sistema debe rechazar la búsqueda e informar que el elemento no existe.
5. Si la materia o la subdivisión indicada no pertenece al Estudiante autenticado, el sistema debe rechazar la búsqueda e informar que no tiene permiso para acceder a esos datos.
6. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la búsqueda e informar que debe autenticarse.
7. Como regla general, el sistema debe presentar los apuntes encontrados junto con su materia y su subdivisión de ubicación.

### Requisito 6: Visualización de un apunte en modo lectura
Como Estudiante, quiero visualizar un apunte en modo lectura mostrando su ubicación dentro de la materia, para consultar su contenido y su contexto sin riesgo de edición accidental.

#### Funcionalidades
1. Cuando el Estudiante autenticado solicita visualizar un apunte que le pertenece, el sistema debe mostrar su título, su contenido en texto enriquecido y su ubicación indicando la materia y la subdivisión a las que está asociado.
2. Mientras el apunte se muestra en modo lectura, el sistema debe presentar el contenido sin permitir modificaciones sobre el apunte.
3. Si el Estudiante intenta visualizar un apunte que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
4. Si el Estudiante intenta visualizar un apunte que no existe, el sistema debe rechazar la operación e informar que el apunte no existe.
5. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la visualización e informar que debe autenticarse.
6. Como regla general, el sistema debe mostrar la ubicación del apunte dentro de la materia en todas las visualizaciones del apunte.

### Requisito 7: Eliminación de apuntes
Como Estudiante, quiero eliminar los apuntes que ya no necesito, para mantener mi repositorio académico ordenado.

#### Funcionalidades
1. Cuando el Estudiante autenticado elimina un apunte que le pertenece, el sistema debe eliminarlo y dejar de mostrarlo en las consultas, búsquedas y navegaciones posteriores.
2. Si el Estudiante intenta eliminar un apunte que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
3. Si el Estudiante intenta eliminar un apunte que no existe, el sistema debe rechazar la operación e informar que el apunte no existe.
4. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la eliminación e informar que debe autenticarse.
5. Como regla general, el sistema debe conservar intactos los demás apuntes de la materia y de la subdivisión al eliminar un apunte.

### Requisito 8: Reorganización de apuntes entre subdivisiones
Como Estudiante, quiero mover mis apuntes entre subdivisiones de mi estructura académica, para reubicarlos cuando mi organización de estudio cambie.

#### Funcionalidades
1. Cuando el Estudiante autenticado indica una nueva subdivisión de destino para un apunte que le pertenece, el sistema debe asociar el apunte a la nueva subdivisión y reflejar la nueva ubicación en las consultas posteriores.
2. Cuando el Estudiante autenticado indica una nueva materia de destino para un apunte que le pertenece, el sistema debe asociar el apunte a la nueva materia y a una subdivisión de esa materia.
3. Si la subdivisión de destino no existe, el sistema debe rechazar la reorganización e informar que la subdivisión no existe.
4. Si la subdivisión de destino no pertenece a la materia de destino indicada, el sistema debe rechazar la reorganización e informar que la subdivisión no pertenece a la materia indicada.
5. Si la materia o la subdivisión de destino no pertenece al Estudiante autenticado, el sistema debe rechazar la reorganización e informar que no tiene permiso para acceder a esos datos.
6. Si el Estudiante intenta reorganizar un apunte que no le pertenece, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
7. Si el Estudiante no ha iniciado sesión, el sistema debe rechazar la reorganización e informar que debe autenticarse.
8. Como regla general, el sistema debe conservar el título y el contenido del apunte al reorganizarlo entre subdivisiones.

### Requisito 9: Efecto de la eliminación de materias y subdivisiones sobre los apuntes
Como Estudiante, quiero que al eliminar una materia o una subdivisión se eliminen también los apuntes ubicados en ella, para que no queden apuntes sin ubicación en mi estructura académica.

#### Funcionalidades
1. Cuando el Estudiante autenticado elimina una subdivisión que contiene apuntes, el sistema debe eliminar también los apuntes asociados a esa subdivisión y a todas sus subdivisiones hijas.
2. Cuando el Estudiante autenticado elimina una materia que contiene apuntes, el sistema debe eliminar también los apuntes asociados a esa materia y a todas sus subdivisiones.
3. Cuando se eliminan apuntes como consecuencia de la eliminación de una materia o subdivisión, el sistema debe dejar de mostrarlos en las consultas, búsquedas y navegaciones posteriores.
4. Como regla general, el sistema debe conservar intactos los apuntes asociados a las demás materias y subdivisiones del Estudiante al eliminar una materia o subdivisión.

### Requisito 10: Aislamiento y privacidad de los apuntes
Como Estudiante, quiero que mis apuntes estén aislados del resto de usuarios, para garantizar que solo yo acceda a ellos.

#### Funcionalidades
1. Cuando el Estudiante autenticado consulta, busca, navega o visualiza sus apuntes, el sistema debe devolver únicamente los apuntes asociados a su identidad.
2. Si el Estudiante autenticado intenta consultar, editar, reorganizar o eliminar un apunte asociado a otro Estudiante, el sistema debe rechazar la operación e informar que no tiene permiso para acceder a esos datos.
3. Si una solicitud sobre apuntes no incluye una sesión válida, el sistema debe rechazar la operación e informar que debe autenticarse.
4. Como regla general, el sistema debe asociar todo apunte a la identidad del Estudiante propietario, de modo que ningún otro usuario pueda consultarlo ni modificarlo.

### Requisito 11: Integración con la identidad, la sesión y la estructura académica del Estudiante
Como Estudiante, quiero que mis apuntes queden atribuidos de forma consistente a mi cuenta y a mi estructura académica, para que permanezcan disponibles y correctamente ubicados en todas mis sesiones.

#### Funcionalidades
1. Cuando el Estudiante autenticado crea, edita, reorganiza o elimina un apunte, el sistema debe obtener la identidad del Estudiante desde la sesión activa y asociarla al apunte.
2. Si la sesión del Estudiante no es válida al realizar una operación sobre apuntes, el sistema debe rechazar la operación e informar que se requiere autenticación.
3. Mientras la sesión esté activa, el sistema debe mantener la misma identidad de Estudiante en todas las operaciones sobre apuntes realizadas con esa sesión.
4. Como regla general, el sistema debe consumir la identidad y la sesión mediante los endpoints locales seguros expuestos por el área Acceso y Espacio Personal del Estudiante, y la estructura de materias y subdivisiones mediante los endpoints locales seguros expuestos por el área Estructura Académica: Materias y Subdivisiones, sin dependencias de servicios externos obligatorios, compatibles con ejecución local y despliegue autónomo en la nube.