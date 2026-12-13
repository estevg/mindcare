# MindCare, versión Django

**MindCare, Tu entrenador emocional diario.** Proyecto SENA, Análisis y Desarrollo de Software.
Autor: Esteban David Vega Iriarte. Ficha 3235908.

Aplicación web y API JSON de bienestar emocional hecha con Python, Django y SQLite. Usa el
modelo de 6 tablas del proyecto (`../sql/mindcare.sql`): usuario, evaluacion, actividad,
actividad_realizada, entrada_diario y recomendacion.

## Requisitos

- Python 3.12 o superior (se probó con 3.12).
- `uv` o `pip`.
- Node.js solo si quieres correr la colección de Postman con `newman`.

## Instalación

Con `uv`:

```bash
cd django
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
source .venv/bin/activate
```

Con `pip`:

```bash
cd django
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Luego crea las tablas y carga los datos:

```bash
python manage.py migrate
python manage.py cargar_datos
python manage.py runserver 127.0.0.1:8000
```

La base de datos `db.sqlite3` ya viene creada, con migraciones aplicadas y datos de carga;
estos pasos sirven para rehacerla. `cargar_datos` se puede ejecutar varias veces sin duplicar.

## Usuarios de prueba

Son valores de prueba del proyecto, no datos reales.

| Para | Usuario | Contraseña |
|---|---|---|
| Sitio y API | `demo@mindcare.com` | `MindCare2026` |
| Panel `/admin/` | `admin` | `Admin2026` |

El usuario demo trae 5 evaluaciones, 4 entradas de diario, 2 actividades realizadas y las
recomendaciones que resultan de esas evaluaciones.

## Páginas

| Página | URL | Qué hace |
|---|---|---|
| Inicio | `http://127.0.0.1:8000/` | Presentación del proyecto |
| Registro | `/registro/` | Crea una cuenta (valida cédula, correo, fecha y contraseña) |
| Inicio de sesión | `/login/` | Entra con correo y contraseña |
| Panel | `/panel/` | Resumen: evaluación de hoy, promedios y recomendaciones |
| Evaluación diaria | `/evaluacion/` | Formulario de ánimo, ansiedad y estrés; una por día |
| Diario emocional | `/diario/` | Lista y crea entradas |
| Editar entrada | `/diario/<id>/editar/` | Modifica una entrada |
| Eliminar entrada | `/diario/<id>/eliminar/` | Pide confirmación y elimina |
| Actividades | `/actividades/` | Filtro por categoría y botón "Marcar como realizada" |
| Recomendaciones | `/recomendaciones/` | Sugerencias según las evaluaciones |
| Administración | `/admin/` | Las 6 tablas más la de tokens |
| Cerrar sesión | `/logout/` | Termina la sesión |

## API JSON

Las rutas están bajo `/api/` y se documentan en [`API.md`](API.md): registro, login (responde
"Autenticación satisfactoria"), logout, actividades, evaluaciones, diario y recomendaciones.
Se autentican con `Authorization: Token <token>`.

## Pruebas

```bash
python manage.py test -v 2
```

Son 160 pruebas de modelos, formularios, vistas y API. La salida guardada está en
`evidencias/pruebas.txt`.

## Postman

1. Con el servidor corriendo, importa `postman/MindCare_API.postman_collection.json` en Postman.
2. Ejecuta la colección completa (Runner) en orden. La variable `{{base_url}}` vale
   `http://127.0.0.1:8000`; `{{token}}` la llena la petición "Login exitoso".
3. O por consola:

```bash
npx newman run postman/MindCare_API.postman_collection.json
```

La colección crea su propio usuario en cada ejecución. El resultado guardado está en
`evidencias/newman.txt` y `evidencias/newman.json` (32 peticiones, 64 aserciones, 0 fallos).

## Estructura

```
django/
├── manage.py
├── requirements.txt
├── db.sqlite3                 Base de datos SQLite con datos de carga
├── API.md                     Documentación de la API
├── mindcare/                  Proyecto: settings, urls, wsgi, asgi
├── bienestar/                 App principal
│   ├── models.py              6 tablas del modelo + Token de la API
│   ├── validators.py          Cédula, fechas
│   ├── forms.py               Formularios (web y API comparten validaciones)
│   ├── views.py               Páginas web
│   ├── urls.py                Rutas de las páginas
│   ├── api_views.py           Vistas JSON
│   ├── api_urls.py            Rutas bajo /api/
│   ├── api_utils.py           Respuestas, token y serialización
│   ├── servicios.py           Regla de recomendaciones
│   ├── autenticacion.py       Sesión web y decoradores
│   ├── middleware.py          CORS para el módulo React
│   ├── admin.py               Panel de administración
│   ├── management/commands/cargar_datos.py
│   └── tests/                 Pruebas
├── templates/                 base.html y plantillas de bienestar/
├── static/                    CSS, logo
├── postman/                   Colección de Postman
└── evidencias/                Salidas de pruebas y de newman
```

## Notas de diseño

- **Usuario propio:** el modelo `Usuario` no extiende `AbstractUser`, para que la tabla tenga
  exactamente los campos del modelo relacional. La contraseña se guarda con `make_password` y
  se verifica con `check_password`. La sesión web guarda el id del usuario.
- **Token de la API:** modelo `Token` (clave de 40 caracteres) guardado en la base de datos.
- **Recomendaciones:** ansiedad o estrés mayor o igual a 7 recomienda respiración; ánimo menor
  o igual a 3 recomienda journaling.
- **Estilo:** código con PEP 8, revisado con `ruff check`.
