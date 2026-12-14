# Roadmap: ApuntesInteligentes

## 1. Visión General de la Solución

ApuntesInteligentes es una aplicación web para estudiantes de secundaria, bachillerato y universidad que convierte sus apuntes académicos dispersos en material de estudio activo. El sistema resuelve la desorganización y la baja retención mediante dos pilares: una organización académica flexible —materias con subdivisiones definidas por el propio estudiante (capítulos, unidades, meses, subtemas)— y funcionalidades de inteligencia artificial integradas en cada apunte (resúmenes, mejora de redacción y preguntas de autoevaluación). La IA se integra con DeepSeek usando la API key que cada estudiante aporta, con un modelo por defecto (deepseek-v4-flash) y posibilidad de cambiarlo.

La estrategia de descomposición se organiza en seis áreas funcionales que respetan el ciclo de vida real del estudiante: primero se establece el acceso personal y el espacio de trabajo del estudiante; después se habilita la estructura académica (materias y subdivisiones); sobre esa estructura se construye la creación y consulta de apuntes; a continuación se incorpora la configuración de la IA con la API key y el modelo de DeepSeek; y, finalmente, se añaden las capacidades de inteligencia artificial que enriquecen cada apunte existente. Cada área entrega un tramo operativo completo y verificable por el usuario, de modo que el estudiante obtiene valor incremental en cada hito sin esperar a la totalidad del sistema.

---

## 2. Áreas Funcionales del Sistema (Specs)

### 1. Acceso y Espacio Personal del Estudiante

- **Propósito:** Establecer la identidad del estudiante y su espacio privado de trabajo, garantizando que cada persona acceda únicamente a sus propias materias y apuntes y que los datos académicos se traten con privacidad.
- **Usuarios Clave:** Estudiante (usuario principal y único tipo de cuenta).
- **Flujos de Trabajo Principales:**
  - El estudiante se registra con su correo electrónico y una contraseña, creando su cuenta personal.
  - El estudiante inicia sesión con su correo y contraseña y accede a su espacio privado de apuntes.
  - El estudiante actualiza sus datos de perfil y preferencias básicas de uso.
  - El estudiante cierra sesión de forma segura desde cualquier dispositivo.
- **Dependencias:** Ninguna (Área Fundacional de partida).

### 2. Estructura Académica: Materias y Subdivisiones

- **Propósito:** Permitir que cada estudiante construya su propia estructura académica, creando materias como contenedores principales y subdivisiones jerárquicas personalizables dentro de cada una según el criterio que elija (capítulos, unidades, meses, subtemas u otros).
- **Usuarios Clave:** Estudiante.
- **Flujos de Trabajo Principales:**
  - El estudiante crea una materia (por ejemplo, Matemáticas o Historia) como contenedor principal de sus apuntes.
  - El estudiante define el criterio de subdivisión de una materia (capítulos, unidades, meses, subtemas u otro criterio propio).
  - El estudiante crea, renombra, reordena y elimina subdivisiones dentro de una materia, construyendo una jerarquía personalizada.
  - El estudiante consulta la estructura completa de una materia para planificar su repaso.
  - El estudiante edita o elimina materias existentes y gestiona el orden de presentación de su estructura académica.
- **Dependencias:**
  - **Acceso y Espacio Personal del Estudiante**: Las materias y subdivisiones pertenecen al espacio privado de un estudiante autenticado; se requiere la identidad y el espacio personal para asociar y aislar la estructura académica de cada usuario.

### 3. Apuntes: Creación, Edición y Consulta

- **Propósito:** Ofrecer al estudiante un lugar único para registrar, editar, visualizar y encontrar sus apuntes, siempre asociados a una materia y a una subdivisión de su estructura académica, con texto enriquecido y navegación por la jerarquía definida.
- **Usuarios Clave:** Estudiante.
- **Flujos de Trabajo Principales:**
  - El estudiante crea un apunte con texto enriquecido y lo ubica en una materia y en una subdivisión concreta.
  - El estudiante edita el contenido de un apunte existente y guarda los cambios.
  - El estudiante navega por la estructura de materias y subdivisiones para localizar y abrir sus apuntes.
  - El estudiante busca apuntes por texto y por ubicación dentro de su estructura académica.
  - El estudiante visualiza un apunte en modo lectura y consulta su ubicación dentro de la materia.
  - El estudiante elimina apuntes que ya no necesita y reorganiza su ubicación entre subdivisiones.
- **Dependencias:**
  - **Acceso y Espacio Personal del Estudiante**: Los apuntes pertenecen al espacio privado del estudiante autenticado.
  - **Estructura Académica: Materias y Subdivisiones**: Todo apunte debe quedar asociado a una materia y a una subdivisión existente de la estructura definida por el estudiante.

### 4. Configuración de IA: API Key de DeepSeek y Selección de Modelo

- **Propósito:** Permitir que cada estudiante configure su propia API key de DeepSeek y seleccione el modelo de IA que desea usar, con deepseek-v4-flash como valor por defecto, garantizando el almacenamiento seguro de la clave y el control del estudiante sobre su uso y coste.
- **Usuarios Clave:** Estudiante.
- **Flujos de Trabajo Principales:**
  - El estudiante introduce su API key de DeepSeek en la configuración de IA.
  - El sistema valida el formato de la API key y la almacena de forma cifrada, sin mostrarla en texto claro tras la configuración.
  - El estudiante consulta el estado de su configuración de IA y el modelo activo.
  - El estudiante selecciona un modelo de DeepSeek distinto del valor por defecto (deepseek-v4-flash) cuando lo desea.
  - El estudiante reemplaza o revoca su API key en cualquier momento.
  - El sistema informa al estudiante de que los límites de coste, latencia y cuotas dependen de su cuenta de DeepSeek.
- **Dependencias:**
  - **Acceso y Espacio Personal del Estudiante**: La API key y la selección de modelo pertenecen al espacio privado del estudiante autenticado y deben aislarse por usuario.

### 5. Resúmenes y Mejora de Apuntes con IA

- **Propósito:** Potenciar el contenido de cada apunte mediante inteligencia artificial, generando resúmenes para repaso rápido y versiones mejoradas del texto (claridad, estructura y ortografía) sin alterar el significado original, siempre a partir de un apunte existente.
- **Usuarios Clave:** Estudiante.
- **Flujos de Trabajo Principales:**
  - El estudiante solicita un resumen con IA de un apunte y lo consulta para repasar rápidamente antes de un examen.
  - El estudiante solicita la mejora con IA de un apunte incompleto o desordenado y revisa la versión mejorada propuesta.
  - El estudiante decide si conserva la versión mejorada, mantiene la original o guarda ambas para comparar.
  - El estudiante regenera un resumen o una mejora cuando el resultado no satisface su necesidad.
  - El estudiante consulta el resumen asociado a un apunte desde su ubicación en la estructura académica.
- **Dependencias:**
  - **Acceso y Espacio Personal del Estudiante**: Las funcionalidades de IA operan sobre el contenido privado del estudiante autenticado.
  - **Apuntes: Creación, Edición y Consulta**: Los resúmenes y mejoras se generan exclusivamente a partir de un apunte existente; sin apuntes no hay material de origen.
  - **Configuración de IA: API Key de DeepSeek y Selección de Modelo**: Las llamadas a DeepSeek requieren la API key configurada por el estudiante y el modelo activo seleccionado.

### 6. Autoevaluación con IA

- **Propósito:** Convertir cada apunte en una herramienta de estudio activo mediante la generación de preguntas de autoevaluación a partir de su contenido, permitiendo al estudiante verificar su comprensión y practicar antes de los exámenes.
- **Usuarios Clave:** Estudiante.
- **Flujos de Trabajo Principales:**
  - El estudiante solicita la generación de preguntas de autoevaluación a partir de un apunte concreto.
  - El estudiante responde las preguntas generadas y verifica su nivel de comprensión del contenido.
  - El estudiante consulta las preguntas asociadas a un apunte para practicar en sesiones de repaso.
  - El estudiante regenera el conjunto de preguntas cuando desea una nueva práctica sobre el mismo contenido.
  - El estudiante revisa el historial de preguntas generadas para un apunte y las utiliza como material de estudio previo a exámenes.
- **Dependencias:**
  - **Acceso y Espacio Personal del Estudiante**: Las preguntas se generan y consultan dentro del espacio privado del estudiante autenticado.
  - **Apuntes: Creación, Edición y Consulta**: Las preguntas de autoevaluación se derivan exclusivamente del contenido de un apunte existente.
  - **Configuración de IA: API Key de DeepSeek y Selección de Modelo**: Las llamadas a DeepSeek requieren la API key configurada por el estudiante y el modelo activo seleccionado.

---

## 3. Secuencia de Hitos de Implementación

| Área Funcional | Áreas Previas Requeridas | Justificación de Negocio |
| --- | --- | --- |
| Acceso y Espacio Personal del Estudiante | Ninguna | Área fundacional y base de partida: establece la identidad del estudiante y su espacio privado de trabajo. |
| Estructura Académica: Materias y Subdivisiones | Acceso y Espacio Personal del Estudiante | Requiere la identidad y el espacio personal del estudiante para asociar y aislar sus materias y subdivisiones. |
| Apuntes: Creación, Edición y Consulta | Acceso y Espacio Personal del Estudiante; Estructura Académica: Materias y Subdivisiones | Requiere el espacio privado del estudiante y la estructura académica existente para ubicar cada apunte en una materia y una subdivisión. |
| Configuración de IA: API Key de DeepSeek y Selección de Modelo | Acceso y Espacio Personal del Estudiante | Requiere la identidad y el espacio privado del estudiante para almacenar de forma segura su API key y su modelo seleccionado, aislados por usuario. |
| Resúmenes y Mejora de Apuntes con IA | Acceso y Espacio Personal del Estudiante; Apuntes: Creación, Edición y Consulta; Configuración de IA: API Key de DeepSeek y Selección de Modelo | Requiere apuntes existentes del estudiante autenticado como material de origen y la API key y el modelo configurados para invocar a DeepSeek. |
| Autoevaluación con IA | Acceso y Espacio Personal del Estudiante; Apuntes: Creación, Edición y Consulta; Configuración de IA: API Key de DeepSeek y Selección de Modelo | Requiere apuntes existentes del estudiante autenticado como material de origen y la API key y el modelo configurados para invocar a DeepSeek. |