# Overview: Acceso y Espacio Personal del Estudiante

## 1. Problema
Los estudiantes de secundaria, bachillerato y universidad gestionan sus apuntes académicos en múltiples lugares dispersos (cuadernos, documentos sueltos, aplicaciones genéricas) sin un espacio propio que garantice la privacidad de su contenido y la separación de sus datos respecto a otros usuarios. Sin una identidad personal establecida, no es posible asociar materias, subdivisiones y apuntes a un estudiante concreto ni asegurar que cada persona acceda únicamente a su propia información académica. Este módulo resuelve la ausencia de un punto de entrada seguro y de un espacio privado de trabajo que sirva de base para el resto de capacidades de ApuntesInteligentes.

## 2. Objetivo
Establecer la identidad del estudiante mediante registro con correo electrónico, nombre de usuario único, contraseña y unidad académica, e inicio de sesión con correo o nombre de usuario, y habilitar su espacio privado de trabajo donde gestiona su perfil y preferencias básicas, incluida la selección y persistencia del tema visual claro u oscuro. El valor de negocio es garantizar que cada estudiante disponga de un área personal aislada y privada, condición indispensable para que las materias, apuntes y funcionalidades de IA posteriores operen sobre datos correctamente atribuidos y protegidos por usuario.

## 3. Usuarios Involucrados
- **Estudiante**: Único tipo de cuenta del sistema. Interactúa con este módulo para crear su cuenta, autenticarse, acceder a su espacio privado de apuntes, mantener actualizados sus datos de perfil y preferencias básicas, y cerrar sesión de forma segura desde cualquier dispositivo.

## 4. Alcance
### Incluye
- Registro de estudiante con correo electrónico, nombre de usuario único, contraseña y unidad académica, creando una cuenta personal.
- Validaciones del registro: el correo electrónico debe cumplir un formato válido y ser único en el sistema; la contraseña debe satisfacer la política mínima de seguridad definida por el proyecto; el nombre de usuario debe ser único y ajustarse al formato permitido; la unidad académica es obligatoria.
- Inicio de sesión con correo o nombre de usuario y contraseña para acceder al espacio privado.
- Cierre de sesión seguro desde cualquier dispositivo.
- Gestión del perfil del estudiante: consulta y actualización de sus datos personales básicos.
- Gestión de preferencias básicas de uso del estudiante, incluida la selección y persistencia del tema visual claro u oscuro.
- Aislamiento y privacidad del espacio personal: cada estudiante accede únicamente a su propia información.
- Base de identidad y sesión sobre la que se asocian y aíslan las materias, subdivisiones y apuntes de cada usuario.

### Excluye
- Creación, edición, renombrado, reordenación o eliminación de materias y subdivisiones (pertenece a *Estructura Académica: Materias y Subdivisiones*).
- Creación, edición, consulta, búsqueda o eliminación de apuntes (pertenece a *Apuntes: Creación, Edición y Consulta*).
- Configuración de la API key de DeepSeek y selección del modelo de IA (pertenece a *Configuración de IA: API Key de DeepSeek y Selección de Modelo*).
- Generación de resúmenes, mejora de apuntes y preguntas de autoevaluación con IA (pertenece a *Resúmenes y Mejora de Apuntes con IA* y *Autoevaluación con IA*).
- Roles administrativos, cuentas institucionales, perfiles de docente o tutor, y compartición de contenido entre usuarios.
- Recuperación de contraseña, verificación por correo electrónico, autenticación multifactor o inicio de sesión con proveedores externos (fuera del alcance de este módulo).
- Analítica de uso, notificaciones y personalización avanzada de la interfaz.

## 5. Dependencias y Restricciones
- **Upstream**: Ninguna. Este es un módulo fundacional.
- **Restricciones**:
  - Es el área de partida del roadmap; los módulos *Estructura Académica: Materias y Subdivisiones*, *Apuntes: Creación, Edición y Consulta* y *Configuración de IA: API Key de DeepSeek y Selección de Modelo* dependen de la identidad y el espacio privado que aquí se establecen.
  - La autenticación debe implementarse de forma local con endpoints seguros, conforme a las convenciones tecnológicas del proyecto, sin dependencias de servicios externos obligatorios.
  - El acceso a los datos debe respetar el aislamiento por usuario: ningún estudiante puede consultar ni modificar información de otro.
  - El módulo debe ser compatible con ejecución local y despliegue autónomo en la nube.