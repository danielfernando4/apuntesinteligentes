# Overview: Apuntes: Creación, Edición y Consulta

## 1. Problema
Los estudiantes de secundaria, bachillerato y universidad registran sus apuntes académicos en lugares dispersos —cuadernos, documentos sueltos, notas rápidas en el móvil— sin una relación clara con la materia ni con el momento del temario al que pertenecen. Esta dispersión provoca que, al llegar el repaso o el examen, el estudiante no encuentre lo que necesita, no sepa a qué unidad corresponde cada apunte y pierda tiempo reconstruyendo el contexto. Además, la falta de un formato de texto enriquecido y de mecanismos de búsqueda por contenido y por ubicación dificulta localizar información concreta dentro del volumen acumulado de apuntes.

## 2. Objetivo
Proporcionar al estudiante un lugar único y privado donde registrar, editar, visualizar y encontrar sus apuntes académicos, siempre asociados a una materia y a una subdivisión concreta de su estructura académica. El valor de negocio es doble: por un lado, garantiza que cada apunte quede correctamente ubicado en la jerarquía que el propio estudiante ha definido, de modo que la navegación reproduzca su forma real de estudiar; por otro, convierte el conjunto de apuntes en un material localizable mediante búsqueda por texto y por ubicación, con modo lectura que permite consultar el contenido y su contexto sin riesgo de edición accidental. Este módulo constituye la base de contenido sobre la que se apoyarán posteriormente las capacidades de inteligencia artificial del sistema.

## 3. Usuarios Involucrados
- **Estudiante**: Es el único actor que interactúa con este módulo. Crea, edita, consulta, busca, reorganiza y elimina sus propios apuntes dentro de su espacio personal, y obtiene como beneficio un repositorio académico ordenado, localizable y alineado con su estructura de materias y subdivisiones.

## 4. Alcance
### Incluye
- Creación de apuntes con texto enriquecido, obligatoriamente asociados a una materia y a una subdivisión existente de la estructura académica del estudiante.
- Edición del contenido de apuntes existentes y guardado de los cambios.
- Navegación jerárquica por la estructura de materias y subdivisiones para localizar y abrir apuntes.
- Búsqueda de apuntes por texto y por ubicación dentro de la estructura académica del estudiante.
- Visualización de un apunte en modo lectura, mostrando su ubicación dentro de la materia.
- Eliminación de apuntes que el estudiante ya no necesita.
- Reorganización de apuntes entre subdivisiones de la estructura académica.
- Aislamiento y privacidad: todo apunte pertenece al estudiante autenticado y solo él puede consultarlo o modificarlo.

### Excluye
- La creación, edición, reordenamiento y eliminación de materias y subdivisiones, que pertenecen al área Estructura Académica: Materias y Subdivisiones.
- El registro, inicio de sesión, perfil, preferencias y tema visual, que pertenecen al área Acceso y Espacio Personal del Estudiante.
- La configuración de la API key de DeepSeek y la selección de modelo de IA.
- La generación de resúmenes, la mejora de redacción con IA y la generación de preguntas de autoevaluación, que pertenecen a las áreas de IA del roadmap.
- El versionado histórico de apuntes, la comparación de versiones y la papelera o recuperación de apuntes eliminados.
- La exportación o importación de apuntes en formatos externos.
- La colaboración, el intercambio de apuntes entre estudiantes y cualquier forma de compartición pública.

## 5. Dependencias y Restricciones
- **Upstream**:
  - **Acceso y Espacio Personal del Estudiante**: este módulo requiere la identidad del estudiante autenticado y su espacio privado para asociar cada apunte a su propietario y aislar los apuntes entre usuarios. Sin sesión válida no se permite ninguna operación sobre apuntes.
  - **Estructura Académica: Materias y Subdivisiones**: todo apunte debe quedar asociado a una materia y a una subdivisión existente de la estructura definida por el estudiante; la navegación jerárquica y la búsqueda por ubicación se apoyan en esa estructura.
- **Restricciones**:
  - El módulo no puede crear ni modificar materias o subdivisiones; únicamente las referencia.
  - La eliminación de una materia o subdivisión en el área de Estructura Académica afecta a los apuntes ubicados en ella; el comportamiento concreto de esa interacción debe definirse en las fases de requisitos y diseño de este módulo.
  - El módulo debe ser compatible con ejecución local y despliegue autónomo en la nube, sin dependencias de servicios externos obligatorios.