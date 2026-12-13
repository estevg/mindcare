# MindCare - Matriz de trazabilidad

Proyecto: MindCare. Autor: Esteban David Vega Iriarte. Ficha 3235908.

| Requisito | Descripción | Caso | Nombre del caso | Ronda 1 | Ronda 2 |
|---|---|---|---|---|---|
| RF01 | Registro | CP01 | Registro exitoso | APROBADO | APROBADO |
| RF01 | Registro | CP02 | Registro con datos invalidos muestra mensajes | APROBADO | APROBADO |
| RF01 | Registro | CP13 | Registro con correo repetido es rechazado por el servidor | APROBADO | APROBADO |
| RF02 | Inicio de sesión | CP03 | Inicio de sesion correcto lleva al panel | APROBADO | APROBADO |
| RF02 | Inicio de sesión | CP04 | Inicio de sesion con contrasena incorrecta muestra error | APROBADO | APROBADO |
| RF02 | Inicio de sesión | CP05 | Acceso al panel sin sesion redirige al login | APROBADO | APROBADO |
| RF02 | Inicio de sesión | CP12 | Cerrar sesion | FALLIDO | APROBADO |
| RF03 | Evaluación diaria | CP06 | Evaluacion diaria con ansiedad alta genera recomendacion | APROBADO | APROBADO |
| RF03 | Evaluación diaria | CP07 | Evaluacion duplicada el mismo dia es rechazada | APROBADO | APROBADO |
| RF04 | Actividades | CP11 | Filtro de actividades por categoria | APROBADO | APROBADO |
| RF04 | Actividades | CP14 | Marcar una actividad como realizada | APROBADO | APROBADO |
| RF05 | Diario | CP08 | Diario: crear entrada | APROBADO | APROBADO |
| RF05 | Diario | CP09 | Diario: editar entrada | APROBADO | APROBADO |
| RF05 | Diario | CP10 | Diario: eliminar entrada con confirmacion | APROBADO | APROBADO |
| RF06 | Recomendaciones | CP06 | Evaluacion diaria con ansiedad alta genera recomendacion | APROBADO | APROBADO |
| RF07 | Perfil y progreso | CP15 | Perfil: actualizar datos y ver el progreso en el panel | APROBADO | APROBADO |

Cobertura: los siete requisitos (RF01 a RF07) tienen al menos un caso.
RF06 se cubre con CP06 (la recomendación aparece al guardar una evaluación con ansiedad alta).
RF07 se cubre con CP15 (edición de datos del perfil y contadores del panel).

Defectos: F01 (CP12), ver `defectos.md`.
