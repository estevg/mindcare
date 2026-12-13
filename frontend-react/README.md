# MindCare · Módulo front-end en React

Proyecto MindCare. Autor: Esteban David Vega Iriarte. Ficha 3235908. SENA, Análisis y Desarrollo de Software.
Evidencia GA7-220501096-AA4-EV03.

## Qué es

Aplicación web hecha con React y Vite (JavaScript) que consume la API Django de MindCare
(`../django`). Permite iniciar sesión y registrarse, hacer la evaluación diaria de ánimo, ansiedad y
estrés, llevar un diario emocional (crear, editar y eliminar), filtrar y marcar actividades, y ver las
recomendaciones que genera la API. Se adapta al celular (390 px) y al escritorio. No usa librerías de
estado externas ni react-router: la sesión va en un contexto de React y la navegación en un estado.

## Requisitos

- Node 18 o superior.
- La API Django corriendo en `http://127.0.0.1:8000` (ver `../django/API.md`).
- La API acepta peticiones desde `http://localhost:5173` y `http://127.0.0.1:5173` (CORS).

## Cómo usarlo

```bash
npm install        # instala las dependencias
npm run dev        # servidor de desarrollo en http://127.0.0.1:5173
npm run build      # genera la versión de producción en dist/
npm run lint       # revisa el código con el linter de la plantilla de Vite
```

Usuario de prueba: `demo@mindcare.com` / `MindCare2026`.

## Variable de entorno

| Variable | Por defecto | Para qué sirve |
|---|---|---|
| `VITE_API_URL` | `http://127.0.0.1:8000/api` | Dirección base de la API |

Para cambiarla, crea un archivo `.env.local` (hay un ejemplo en `.env.example`) y reinicia `npm run dev`.

## Componentes

Cada archivo de `src/components/` empieza con un comentario que explica qué hace, qué props recibe y por qué existe.

| Componente | Para qué sirve |
|---|---|
| `Encabezado` | Logo, nombre de la app, nombre del usuario y botón de cerrar sesión |
| `MenuNavegacion` | Pestañas Panel, Evaluación, Diario, Actividades y Recomendaciones |
| `FormularioLogin` | Ingreso con correo y contraseña; muestra los errores de la API |
| `FormularioRegistro` | Registro de usuario con errores por campo |
| `TarjetaResumen` | Promedios de ánimo, ansiedad y estrés de los últimos registros |
| `FormularioEvaluacion` | Tres deslizadores de 0 a 10 con su valor, fecha y nota |
| `HistorialEvaluaciones` | Tabla con las evaluaciones guardadas |
| `FormularioEntradaDiario` | Botones de emoción y texto; sirve para crear y para editar |
| `ListaDiario` | Entradas con editar y eliminar (confirmación en modal propio) |
| `ModalConfirmacion` | Ventana de confirmación, sin `window.confirm` ni `alert` |
| `TarjetaActividad` | Actividad con el botón "Marcar como realizada" |
| `FiltroCategorias` | Botones para filtrar actividades por categoría |
| `ListaRecomendaciones` | Recomendaciones con su motivo y actividad sugerida |
| `Alerta` | Mensajes de éxito y de error |
| `Cargando` | Indicador mientras llegan datos de la API |
| `Campo` | Etiqueta + control + mensaje de error de un campo de formulario |

Otras piezas: `vistas/` (una pantalla por pestaña, más `Acceso`), `context/AuthProvider.jsx` y
`hooks/useAuth.js` (sesión), `services/api.js` (cliente `fetch`) y `utils/validaciones.js` (validación en el cliente).

## Validación en el cliente

Campos obligatorios, rangos de 0 a 10, fecha no futura, cédula de 6 a 15 dígitos, contraseña de 8 o más y
límites de longitud. Los errores que devuelve la API (`{"errores": {"campo": "mensaje"}}`) se muestran junto a cada campo.

## Estructura de carpetas

```
frontend-react/
├── index.html
├── package.json
├── .env.example
├── public/
│   └── logo-mindcare.png
├── evidencias/
│   ├── recorrido_selenium.py    # recorrido de prueba contra la API real
│   └── capturas/                # capturas numeradas (escritorio 1366 px y celular 390 px)
└── src/
    ├── main.jsx                 # punto de entrada
    ├── App.jsx                  # sesión y pestañas
    ├── index.css                # estilos (paleta MindCare, fuente Manrope)
    ├── components/              # componentes reutilizables
    ├── vistas/                  # pantallas: Acceso, Panel, Evaluación, Diario, Actividades, Recomendaciones
    ├── context/                 # contexto y proveedor de autenticación
    ├── hooks/                   # useAuth
    ├── services/                # api.js
    └── utils/                   # validaciones.js
```

## Prueba del recorrido

Con la API y `npm run dev` en marcha:

```bash
uv run --with selenium python evidencias/recorrido_selenium.py
```

Recorre login fallido, login, evaluación, diario (crear, editar, eliminar), actividades, recomendaciones,
cierre de sesión y vista de celular, y guarda las capturas en `evidencias/capturas/`.
