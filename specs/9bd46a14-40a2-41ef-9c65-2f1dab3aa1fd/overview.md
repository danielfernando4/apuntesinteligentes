# Overview: Estructura Académica: Materias y Subdivisiones

## 1. Problema
Los estudiantes de secundaria, bachillerato y universidad acumulan apuntes dispersos en cuadernos, documentos sueltos y aplicaciones genéricas que no reflejan la forma real en que organizan sus estudios. Cada estudiante estructura sus materias según criterios propios y cambiantes: algunos dividen por capítulos, otros por unidades didácticas, otros por meses del calendario o por subtemas temáticos. Las herramientas existentes imponen una jerarquía rígida y uniforme que no se adapta a esas diferencias, lo que obliga al estudiante a forzar su contenido dentro de estructuras ajenas o a abandonar la organización por completo. Sin una estructura académica propia y flexible, los apuntes quedan sin ubicación clara, se dificulta la planificación del repaso y se pierde la referencia de qué contenido pertenece a qué materia y en qué nivel de detalle.

## 2. Objetivo
Dotar a cada estudiante de un espacio donde construya su propia estructura académica, con materias como contenedores principales y subdivisiones jerárquicas personalizables según el criterio que elija (capítulos, unidades, meses, subtemas u otros). El valor de negocio es habilitar la organización flexible que constituye el primer pilar de ApuntesInteligentes: el estudiante define el orden y la profundidad de su estructura, la mantiene actualizada mediante creación, renombrado, reordenamiento, edición y eliminación, y obtiene una base clara sobre la cual ubicar y planificar el estudio de sus apuntes. Esta área entrega un tramo operativo completo y verificable por el estudiante, de modo que obtiene valor incremental antes de que existan las capacidades de apuntes e inteligencia artificial.

## 3. Usuarios Involucrados
- **Estudiante**: Es el único actor que interactúa con este módulo. Crea sus materias, define el criterio de subdivisión de cada una, gestiona la jerarquía de subdivisiones y organiza el orden de presentación de su estructura académica. Espera que la estructura refleje exactamente su forma de estudiar y que permanezca aislada en su espacio personal, accesible solo tras autenticarse.

## 4. Alcance
### Incluye
- Creación de materias como contenedores principales de la estructura académica del estudiante.
- Definición del criterio de subdivisión de una materia (capítulos, unidades, meses, subtemas u otro criterio propio definido por el estudiante).
- Creación, renombrado, reordenamiento, edición y eliminación de subdivisiones dentro de una materia, construyendo una jerarquía personalizada.
- Consulta de la estructura completa de una materia para planificar el repaso.
- Edición y eliminación de materias existentes.
- Gestión del orden de presentación de las materias y de las subdivisiones dentro de la estructura académica.
- Asociación de toda materia y subdivisión a la identidad del estudiante propietario, con aislamiento por usuario y rechazo de operaciones sobre datos de otro estudiante o sin sesión válida.

### Excluye
- La creación, edición, consulta, búsqueda y eliminación de apuntes, así como su asociación a materias y subdivisiones; corresponde al área "Apuntes: Creación, Edición y Consulta".
- El registro, inicio de sesión, cierre de sesión, perfil, preferencias y tema visual del estudiante; corresponde al área "Acceso y Espacio Personal del Estudiante".
- La configuración de la API key de DeepSeek y la selección de modelo de IA.
- La generación de resúmenes, mejora de redacción y preguntas de autoevaluación con IA.
- La definición de plantillas de estructura académica predefinidas o compartidas entre estudiantes.
- La colaboración, compartición o visibilidad de la estructura académica entre usuarios.
- Cualquier funcionalidad de análisis, estadísticas o reportes sobre la estructura académica.

## 5. Dependencias y Restricciones
- **Upstream**: Acceso y Espacio Personal del Estudiante. Este módulo requiere la identidad del estudiante autenticado y su espacio privado para asociar y aislar por usuario todas las materias y subdivisiones, y para rechazar operaciones sin sesión válida o sobre datos de otro estudiante. La identidad y la sesión se consumen mediante los endpoints locales seguros expuestos por el área fundacional, sin dependencias de servicios externos obligatorios.
- **Restricciones**: La estructura académica debe ser compatible con ejecución local y despliegue autónomo en la nube; toda comunicación de red del frontend se realiza mediante `apiRequest` en `src/api/client.ts` usando `VITE_API_URL`, sin URLs hardcodeadas. El esquema de datos debe gestionarse mediante migraciones versionadas de Alembic.