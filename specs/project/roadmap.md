<h1>Roadmap: ApuntesInteligentes</h1>
<h2>1. Visión General de la Solución</h2>
<p>ApuntesInteligentes es una aplicación web para estudiantes de secundaria, bachillerato y universidad que convierte sus apuntes académicos dispersos en material de estudio activo. El sistema resuelve la desorganización y la baja retención mediante dos pilares: una organización académica flexible —materias con subdivisiones definidas por el propio estudiante (capítulos, unidades, meses, subtemas)— y funcionalidades de inteligencia artificial integradas en cada apunte (resúmenes, mejora de redacción y preguntas de autoevaluación). La IA se integra con DeepSeek usando la API key que cada estudiante aporta, con un modelo por defecto (deepseek-v4-flash) y posibilidad de cambiarlo.</p>
<p>La estrategia de descomposición se organiza en seis áreas funcionales que respetan el ciclo de vida real del estudiante: primero se establece el acceso personal y el espacio de trabajo del estudiante; después se habilita la estructura académica (materias y subdivisiones); sobre esa estructura se construye la creación y consulta de apuntes; a continuación se incorpora la configuración de la IA con la API key y el modelo de DeepSeek; y, finalmente, se añaden las capacidades de inteligencia artificial que enriquecen cada apunte existente. Cada área entrega un tramo operativo completo y verificable por el usuario, de modo que el estudiante obtiene valor incremental en cada hito sin esperar a la totalidad del sistema.</p>
<hr>
<h2>2. Áreas Funcionales del Sistema (Specs)</h2>
<h3>1. Acceso y Espacio Personal del Estudiante</h3>
<ul>
<li><strong>Propósito:</strong> Establecer la identidad del estudiante y su espacio privado de trabajo, garantizando que cada persona acceda únicamente a sus propias materias y apuntes, que los datos académicos se traten con privacidad y que sus preferencias personales de uso, incluido el tema visual de la aplicación, se conserven entre sesiones.</li>
<li><strong>Usuarios Clave:</strong> Estudiante (usuario principal y único tipo de cuenta).</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante se registra con su correo electrónico, un nombre de usuario único, una contraseña y el nombre de su unidad académica, creando su cuenta personal.</li>
<li>El sistema valida que el nombre de usuario no esté en uso por otra cuenta y que el correo electrónico no esté registrado previamente.</li>
<li>El estudiante inicia sesión con su correo electrónico o con su nombre de usuario, junto con su contraseña, y accede a su espacio privado de apuntes.</li>
<li>El estudiante actualiza sus datos de perfil, incluido el nombre de su unidad académica, y sus preferencias básicas de uso.</li>
<li>El estudiante elige el tema visual de la aplicación entre modo claro y modo oscuro desde su perfil o preferencias, y el sistema guarda la elección asociada a su cuenta y la aplica en todas las vistas de la aplicación.</li>
<li>El estudiante cierra sesión de forma segura desde cualquier dispositivo.</li>
</ul>
</li>
<li><strong>Dependencias:</strong> Ninguna (Área Fundacional de partida).</li>
</ul>
<h3>2. Estructura Académica: Materias y Subdivisiones</h3>
<ul>
<li><strong>Propósito:</strong> Permitir que cada estudiante construya su propia estructura académica, creando materias como contenedores principales y subdivisiones jerárquicas personalizables dentro de cada una según el criterio que elija (capítulos, unidades, meses, subtemas u otros).</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante crea una materia (por ejemplo, Matemáticas o Historia) como contenedor principal de sus apuntes.</li>
<li>El estudiante define el criterio de subdivisión de una materia (capítulos, unidades, meses, subtemas u otro criterio propio).</li>
<li>El estudiante crea, renombra, reordena y elimina subdivisiones dentro de una materia, construyendo una jerarquía personalizada.</li>
<li>El estudiante consulta la estructura completa de una materia para planificar su repaso.</li>
<li>El estudiante edita o elimina materias existentes y gestiona el orden de presentación de su estructura académica.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Acceso y Espacio Personal del Estudiante</strong>: Las materias y subdivisiones pertenecen al espacio privado de un estudiante autenticado; se requiere la identidad y el espacio personal para asociar y aislar la estructura académica de cada usuario.</li>
</ul>
</li>
</ul>
<h3>3. Apuntes: Creación, Edición y Consulta</h3>
<ul>
<li><strong>Propósito:</strong> Ofrecer al estudiante un lugar único para registrar, editar, visualizar y encontrar sus apuntes, siempre asociados a una materia y a una subdivisión de su estructura académica, con texto enriquecido y navegación por la jerarquía definida.</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante crea un apunte con texto enriquecido y lo ubica en una materia y en una subdivisión concreta.</li>
<li>El estudiante edita el contenido de un apunte existente y guarda los cambios.</li>
<li>El estudiante navega por la estructura de materias y subdivisiones para localizar y abrir sus apuntes.</li>
<li>El estudiante busca apuntes por texto y por ubicación dentro de su estructura académica.</li>
<li>El estudiante visualiza un apunte en modo lectura y consulta su ubicación dentro de la materia.</li>
<li>El estudiante elimina apuntes que ya no necesita y reorganiza su ubicación entre subdivisiones.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Acceso y Espacio Personal del Estudiante</strong>: Los apuntes pertenecen al espacio privado del estudiante autenticado.</li>
<li><strong>Estructura Académica: Materias y Subdivisiones</strong>: Todo apunte debe quedar asociado a una materia y a una subdivisión existente de la estructura definida por el estudiante.</li>
</ul>
</li>
</ul>
<h3>4. Configuración de IA: API Key de DeepSeek y Selección de Modelo</h3>
<ul>
<li><strong>Propósito:</strong> Permitir que cada estudiante configure su propia API key de DeepSeek y seleccione el modelo de IA que desea usar, con deepseek-v4-flash como valor por defecto, garantizando el almacenamiento seguro de la clave y el control del estudiante sobre su uso y coste.</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante introduce su API key de DeepSeek en la configuración de IA.</li>
<li>El sistema valida el formato de la API key y la almacena de forma cifrada, sin mostrarla en texto claro tras la configuración.</li>
<li>El estudiante consulta el estado de su configuración de IA y el modelo activo.</li>
<li>El estudiante selecciona un modelo de DeepSeek distinto del valor por defecto (deepseek-v4-flash) cuando lo desea.</li>
<li>El estudiante reemplaza o revoca su API key en cualquier momento.</li>
<li>El sistema informa al estudiante de que los límites de coste, latencia y cuotas dependen de su cuenta de DeepSeek.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Acceso y Espacio Personal del Estudiante</strong>: La API key y la selección de modelo pertenecen al espacio privado del estudiante autenticado y deben aislarse por usuario.</li>
</ul>
</li>
</ul>
<h3>5. Resúmenes y Mejora de Apuntes con IA</h3>
<ul>
<li><strong>Propósito:</strong> Potenciar el contenido de cada apunte mediante inteligencia artificial, generando resúmenes para repaso rápido y versiones mejoradas del texto (claridad, estructura y ortografía) sin alterar el significado original, siempre a partir de un apunte existente.</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante solicita un resumen con IA de un apunte y lo consulta para repasar rápidamente antes de un examen.</li>
<li>El estudiante solicita la mejora con IA de un apunte incompleto o desordenado y revisa la versión mejorada propuesta.</li>
<li>El estudiante decide si conserva la versión mejorada, mantiene la original o guarda ambas para comparar.</li>
<li>El estudiante regenera un resumen o una mejora cuando el resultado no satisface su necesidad.</li>
<li>El estudiante consulta el resumen asociado a un apunte desde su ubicación en la estructura académica.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Acceso y Espacio Personal del Estudiante</strong>: Las funcionalidades de IA operan sobre el contenido privado del estudiante autenticado.</li>
<li><strong>Apuntes: Creación, Edición y Consulta</strong>: Los resúmenes y mejoras se generan exclusivamente a partir de un apunte existente; sin apuntes no hay material de origen.</li>
<li><strong>Configuración de IA: API Key de DeepSeek y Selección de Modelo</strong>: Las llamadas a DeepSeek requieren la API key configurada por el estudiante y el modelo activo seleccionado.</li>
</ul>
</li>
</ul>
<h3>6. Autoevaluación con IA</h3>
<ul>
<li><strong>Propósito:</strong> Convertir cada apunte en una herramienta de estudio activo mediante la generación de preguntas de autoevaluación a partir de su contenido, permitiendo al estudiante verificar su comprensión y practicar antes de los exámenes.</li>
<li><strong>Usuarios Clave:</strong> Estudiante.</li>
<li><strong>Flujos de Trabajo Principales:</strong><ul>
<li>El estudiante solicita la generación de preguntas de autoevaluación a partir de un apunte concreto.</li>
<li>El estudiante responde las preguntas generadas y verifica su nivel de comprensión del contenido.</li>
<li>El estudiante consulta las preguntas asociadas a un apunte para practicar en sesiones de repaso.</li>
<li>El estudiante regenera el conjunto de preguntas cuando desea una nueva práctica sobre el mismo contenido.</li>
<li>El estudiante revisa el historial de preguntas generadas para un apunte y las utiliza como material de estudio previo a exámenes.</li>
</ul>
</li>
<li><strong>Dependencias:</strong><ul>
<li><strong>Acceso y Espacio Personal del Estudiante</strong>: Las preguntas se generan y consultan dentro del espacio privado del estudiante autenticado.</li>
<li><strong>Apuntes: Creación, Edición y Consulta</strong>: Las preguntas de autoevaluación se derivan exclusivamente del contenido de un apunte existente.</li>
<li><strong>Configuración de IA: API Key de DeepSeek y Selección de Modelo</strong>: Las llamadas a DeepSeek requieren la API key configurada por el estudiante y el modelo activo seleccionado.</li>
</ul>
</li>
</ul>
<hr>
<h2>3. Secuencia de Hitos de Implementación</h2>
<table>
<thead>
<tr>
<th>Área Funcional</th>
<th>Áreas Previas Requeridas</th>
<th>Justificación de Negocio</th>
</tr>
</thead>
<tbody><tr>
<td>Acceso y Espacio Personal del Estudiante</td>
<td>Ninguna</td>
<td>Área fundacional y base de partida: establece la identidad del estudiante (correo, nombre de usuario único y unidad académica), su espacio privado de trabajo y sus preferencias personales, incluido el tema visual claro u oscuro.</td>
</tr>
<tr>
<td>Estructura Académica: Materias y Subdivisiones</td>
<td>Acceso y Espacio Personal del Estudiante</td>
<td>Requiere la identidad y el espacio personal del estudiante para asociar y aislar sus materias y subdivisiones.</td>
</tr>
<tr>
<td>Apuntes: Creación, Edición y Consulta</td>
<td>Acceso y Espacio Personal del Estudiante; Estructura Académica: Materias y Subdivisiones</td>
<td>Requiere el espacio privado del estudiante y la estructura académica existente para ubicar cada apunte en una materia y una subdivisión.</td>
</tr>
<tr>
<td>Configuración de IA: API Key de DeepSeek y Selección de Modelo</td>
<td>Acceso y Espacio Personal del Estudiante</td>
<td>Requiere la identidad y el espacio privado del estudiante para almacenar de forma segura su API key y su modelo seleccionado, aislados por usuario.</td>
</tr>
<tr>
<td>Resúmenes y Mejora de Apuntes con IA</td>
<td>Acceso y Espacio Personal del Estudiante; Apuntes: Creación, Edición y Consulta; Configuración de IA: API Key de DeepSeek y Selección de Modelo</td>
<td>Requiere apuntes existentes del estudiante autenticado como material de origen y la API key y el modelo configurados para invocar a DeepSeek.</td>
</tr>
<tr>
<td>Autoevaluación con IA</td>
<td>Acceso y Espacio Personal del Estudiante; Apuntes: Creación, Edición y Consulta; Configuración de IA: API Key de DeepSeek y Selección de Modelo</td>
<td>Requiere apuntes existentes del estudiante autenticado como material de origen y la API key y el modelo configurados para invocar a DeepSeek.</td>
</tr>
</tbody></table>