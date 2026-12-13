# MindCare · Tu entrenador emocional diario

Proyecto formativo del programa **Análisis y Desarrollo de Software** del SENA.
Aprendiz: **Esteban David Vega Iriarte** · Ficha **3235908**.

MindCare es una aplicación de bienestar emocional: la persona registra cada día su ánimo, ansiedad y estrés, escribe en un diario emocional, practica ejercicios cortos de respiración, mindfulness o escritura y recibe recomendaciones según lo que registró.

## Estructura del repositorio

| Carpeta | Qué contiene | Evidencias |
|---|---|---|
| `sql/` | Script de la base de datos MySQL (`mindcare.sql`), modelo de MySQL Workbench (`mindcare.mwb`), taller Libreta y capturas | GA6 AA2-EV01, EV02, EV03 |
| `web/` | Versión web en PHP + MySQL (XAMPP): registro, evaluación diaria, diario con CRUD, actividades, recomendaciones, perfil y tutorial | GA6 AA3-EV03, AA4-EV01, AA4-EV03 |
| `python-crud/` | CRUD de consola en Python sobre la tabla de evaluaciones, con pruebas | GA7 AA2-EV01 |
| `django/` | MindCare en Django + SQLite: páginas, administrador, API JSON con token, 160 pruebas y colección de Postman | GA7 AA2-EV02, AA3-EV01, AA3-EV02, AA5-EV01 a EV04; GA8 AA1-EV01 y EV02 |
| `frontend-react/` | Módulo front-end en React (Vite) que consume la API de Django | GA7 AA4-EV03 |
| `pruebas-selenium/` | Pruebas funcionales automatizadas con Selenium WebDriver y pytest sobre la versión web | GA9 AA1-EV01, AA3-EV02 |

Cada carpeta tiene su propio `README.md` con los requisitos y los pasos para ejecutarla.

## Paleta de MindCare

| Fondo | Texto | Principal | Alerta | Secundario |
|---|---|---|---|---|
| `#EEF2F4` | `#1E3A4E` | `#2F6D94` | `#C74B42` | `#7FB0C9` |

Los usuarios y contraseñas que aparecen en los README son datos de prueba del proyecto.
