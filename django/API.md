# API de MindCare

Proyecto MindCare, Tu entrenador emocional diario.
Autor: Esteban David Vega Iriarte. Ficha 3235908. SENA, Análisis y Desarrollo de Software.

API JSON del proyecto Django. Todas las rutas cuelgan de `/api/`. Con el servidor local
la dirección base es `http://127.0.0.1:8000`.

## Reglas generales

- **Formato:** las peticiones con cuerpo envían JSON y la cabecera `Content-Type: application/json`.
  Las respuestas son siempre JSON.
- **Fechas:** formato `AAAA-MM-DD` (por ejemplo `2026-12-13`). Ninguna fecha puede ser futura.
- **Autenticación:** todas las rutas, salvo `registro` y `login`, piden la cabecera
  `Authorization: Token <token>`. El token se obtiene en `POST /api/login` y se invalida con
  `POST /api/logout`.
- **Respuestas de error comunes:**

| Código | Cuándo | Cuerpo |
|---|---|---|
| 400 | Falla la validación de los datos | `{"errores": {"campo": "mensaje"}}` |
| 401 | Falta el token, es inválido o la sesión se cerró | `{"error": "mensaje"}` |
| 404 | El recurso no existe o es de otro usuario | `{"error": "mensaje"}` |
| 405 | Método HTTP no permitido en esa ruta | `{"error": "Método no permitido."}` |

- **Aislamiento:** cada usuario solo ve y modifica sus propias evaluaciones y entradas del
  diario. Si pide una ajena recibe 404, igual que si no existiera.
- **CORS:** se aceptan peticiones desde `http://localhost:5173` y `http://127.0.0.1:5173`
  (módulo React). Las rutas de la API no usan CSRF porque se autentican con token.
- **Forma de las listas:** las listas se devuelven dentro de un objeto con el nombre del
  recurso (`actividades`, `evaluaciones`, `entradas`, `recomendaciones`).

## Resumen de rutas

| Método | Ruta | Autenticación | Descripción |
|---|---|---|---|
| POST | `/api/registro` | No | Crea un usuario |
| POST | `/api/login` | No | Inicia sesión y devuelve el token |
| POST | `/api/logout` | Sí | Invalida el token |
| GET | `/api/actividades` | Sí | Lista actividades (filtro `?categoria=`) |
| POST | `/api/actividades/<id>/realizada` | Sí | Marca una actividad como realizada |
| GET | `/api/evaluaciones` | Sí | Lista las evaluaciones del usuario |
| POST | `/api/evaluaciones` | Sí | Crea una evaluación |
| GET | `/api/evaluaciones/<id>` | Sí | Detalle de una evaluación |
| PUT | `/api/evaluaciones/<id>` | Sí | Actualiza una evaluación |
| DELETE | `/api/evaluaciones/<id>` | Sí | Elimina una evaluación |
| GET | `/api/diario` | Sí | Lista las entradas del diario |
| POST | `/api/diario` | Sí | Crea una entrada |
| GET | `/api/diario/<id>` | Sí | Detalle de una entrada |
| PUT | `/api/diario/<id>` | Sí | Actualiza una entrada |
| DELETE | `/api/diario/<id>` | Sí | Elimina una entrada |
| GET | `/api/recomendaciones` | Sí | Lista las recomendaciones del usuario |

---

## Registro

`POST /api/registro`. No requiere autenticación.

**Cuerpo**

| Campo | Tipo | Regla |
|---|---|---|
| `nombres` | texto | Obligatorio, máximo 60 caracteres |
| `apellidos` | texto | Obligatorio, máximo 60 caracteres |
| `cedula` | texto | Obligatorio, solo dígitos, entre 6 y 15, sin repetir |
| `fecha_nacimiento` | fecha | Obligatoria, `AAAA-MM-DD`, no futura, desde 1900 |
| `correo` | texto | Obligatorio, correo válido, sin repetir (se guarda en minúsculas) |
| `contrasena` | texto | Obligatoria, mínimo 8 caracteres |

**Respuesta 201**

```json
{
  "mensaje": "Registro exitoso",
  "usuario": {"id": 2, "nombres": "Laura", "apellidos": "Gómez Díaz", "correo": "laura@correo.com"}
}
```

**Respuesta 400** (ejemplo)

```json
{"errores": {"cedula": "La cédula debe tener entre 6 y 15 dígitos, sin puntos ni letras.",
             "correo": "Ya existe una cuenta con ese correo."}}
```

**Ejemplo**

```bash
curl -X POST http://127.0.0.1:8000/api/registro \
  -H "Content-Type: application/json" \
  -d '{"nombres":"Laura","apellidos":"Gómez Díaz","cedula":"1045678123",
       "fecha_nacimiento":"2001-03-14","correo":"laura@correo.com",
       "contrasena":"ClaveSegura2026"}'
```

---

## Inicio de sesión

`POST /api/login`. No requiere autenticación. Es el servicio de autenticación del proyecto:
si el correo y la contraseña son correctos responde "Autenticación satisfactoria", si no,
responde error.

**Cuerpo:** `{"correo": "...", "contrasena": "..."}`

**Respuesta 200**

```json
{
  "mensaje": "Autenticación satisfactoria",
  "token": "9f2b7c0d51e8a4b63d7f1c2a8e905b4d6a3c7e12",
  "usuario": {"id": 1, "nombres": "Camila", "apellidos": "Rojas Herrera", "correo": "demo@mindcare.com"}
}
```

**Respuesta 401** (correo inexistente o contraseña incorrecta)

```json
{"error": "Correo o contraseña incorrectos"}
```

**Ejemplo**

```bash
curl -X POST http://127.0.0.1:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"correo":"demo@mindcare.com","contrasena":"MindCare2026"}'
```

En los ejemplos siguientes se usa la variable `TOKEN` con el valor recibido:
`TOKEN=9f2b7c0d51e8a4b63d7f1c2a8e905b4d6a3c7e12`.

---

## Cierre de sesión

`POST /api/logout`. Requiere token. Borra el token usado, que deja de servir.

**Respuesta 200:** `{"mensaje": "Sesión cerrada"}`

**Respuesta 401:** sin token o con token inválido, `{"error": "..."}`.

```bash
curl -X POST http://127.0.0.1:8000/api/logout -H "Authorization: Token $TOKEN"
```

---

## Actividades

### Listar

`GET /api/actividades`. Requiere token. Parámetro opcional `categoria`, con uno de estos
valores: `Respiración`, `Mindfulness`, `Journaling`.

**Respuesta 200**

```json
{
  "actividades": [
    {"id": 1, "titulo": "Respiración 4-7-8", "categoria": "Respiración", "duracion": 5,
     "descripcion": "Inhala 4 segundos, sostén 7 y exhala 8. Repite cuatro ciclos."}
  ]
}
```

**Respuesta 400** (categoría desconocida):
`{"errores": {"categoria": "La categoría debe ser Respiración, Mindfulness o Journaling."}}`

```bash
curl "http://127.0.0.1:8000/api/actividades?categoria=Mindfulness" \
  -H "Authorization: Token $TOKEN"
```

### Marcar como realizada

`POST /api/actividades/<id>/realizada`. Requiere token. Cuerpo opcional: `{"fecha": "AAAA-MM-DD"}`
(si no se envía, se usa hoy).

**Respuesta 201**

```json
{"mensaje": "Actividad marcada como realizada",
 "realizada": {"id": 7, "actividad_id": 1, "fecha": "2026-12-13"}}
```

**Respuesta 404:** `{"error": "Actividad no encontrada."}`. **Respuesta 400:** fecha futura o con
formato incorrecto.

```bash
curl -X POST http://127.0.0.1:8000/api/actividades/1/realizada \
  -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" -d '{}'
```

---

## Evaluaciones

Evaluación diaria de ánimo, ansiedad y estrés (de 0 a 10). Solo se permite **una por usuario y
por día**.

Campos de una evaluación: `id`, `fecha`, `animo`, `ansiedad`, `estres`, `nota` (texto o `null`).

**Cuerpo para crear o actualizar**

| Campo | Tipo | Regla |
|---|---|---|
| `fecha` | fecha | Opcional. Al crear, por defecto hoy. Al actualizar, conserva la actual. No futura |
| `animo` | entero | Obligatorio, de 0 a 10 |
| `ansiedad` | entero | Obligatorio, de 0 a 10 |
| `estres` | entero | Obligatorio, de 0 a 10 |
| `nota` | texto | Opcional, máximo 1000 caracteres |

Al guardar una evaluación se crean las recomendaciones que correspondan (ver
[Recomendaciones](#recomendaciones)).

### Listar

`GET /api/evaluaciones`. Requiere token. Orden: la más reciente primero.

```json
{"evaluaciones": [{"id": 3, "fecha": "2026-12-13", "animo": 6, "ansiedad": 4, "estres": 5, "nota": null}]}
```

```bash
curl http://127.0.0.1:8000/api/evaluaciones -H "Authorization: Token $TOKEN"
```

### Crear

`POST /api/evaluaciones`. Requiere token.

**Respuesta 201**

```json
{"mensaje": "Evaluación registrada",
 "evaluacion": {"id": 3, "fecha": "2026-12-13", "animo": 6, "ansiedad": 4, "estres": 5, "nota": "Un día normal"}}
```

**Respuesta 400** (ejemplos): `{"errores": {"fecha": "Ya registraste una evaluación para esa fecha."}}`
o `{"errores": {"animo": "Asegúrese de que este valor es menor o igual a 10."}}`.

```bash
curl -X POST http://127.0.0.1:8000/api/evaluaciones \
  -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" \
  -d '{"animo":6,"ansiedad":4,"estres":5,"nota":"Un día normal"}'
```

### Ver una

`GET /api/evaluaciones/<id>`. Requiere token. Respuesta 200: `{"evaluacion": {...}}`.
Respuesta 404 si no existe o es de otro usuario: `{"error": "Evaluación no encontrada."}`.

```bash
curl http://127.0.0.1:8000/api/evaluaciones/3 -H "Authorization: Token $TOKEN"
```

### Actualizar

`PUT /api/evaluaciones/<id>`. Requiere token. Reemplaza los datos de la evaluación (mismo cuerpo
que al crear). Respuesta 200: `{"mensaje": "Evaluación actualizada", "evaluacion": {...}}`.
Respuestas 400 y 404 como en las anteriores.

```bash
curl -X PUT http://127.0.0.1:8000/api/evaluaciones/3 \
  -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" \
  -d '{"animo":8,"ansiedad":2,"estres":3,"nota":"Mejoró la tarde"}'
```

### Eliminar

`DELETE /api/evaluaciones/<id>`. Requiere token. Respuesta 200: `{"mensaje": "Evaluación eliminada"}`.
Respuesta 404 si no existe o es de otro usuario.

```bash
curl -X DELETE http://127.0.0.1:8000/api/evaluaciones/3 -H "Authorization: Token $TOKEN"
```

---

## Diario emocional

Campos de una entrada: `id`, `fecha`, `emocion`, `texto`.

**Cuerpo para crear o actualizar**

| Campo | Tipo | Regla |
|---|---|---|
| `fecha` | fecha | Opcional. Al crear, por defecto hoy. Al actualizar, conserva la actual. No futura |
| `emocion` | texto | Obligatorio: `Feliz`, `Tranquila`, `Neutral`, `Ansiosa` o `Triste` |
| `texto` | texto | Obligatorio, máximo 2000 caracteres. Admite caracteres especiales |

Los textos se devuelven tal como se guardaron; es el cliente quien debe escaparlos al mostrarlos.

### Listar

`GET /api/diario`. Requiere token. Respuesta 200:

```json
{"entradas": [{"id": 4, "fecha": "2026-12-12", "emocion": "Triste", "texto": "No me fue bien en el examen."}]}
```

```bash
curl http://127.0.0.1:8000/api/diario -H "Authorization: Token $TOKEN"
```

### Crear

`POST /api/diario`. Requiere token.

**Respuesta 201:** `{"mensaje": "Entrada creada", "entrada": {...}}`.
**Respuesta 400:** `{"errores": {"emocion": "...", "texto": "Escribe tu entrada."}}`.

```bash
curl -X POST http://127.0.0.1:8000/api/diario \
  -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" \
  -d '{"emocion":"Tranquila","texto":"Salí a caminar y me sentí en calma."}'
```

### Ver una

`GET /api/diario/<id>`. Requiere token. Respuesta 200: `{"entrada": {...}}`.
Respuesta 404: `{"error": "Entrada no encontrada."}`.

```bash
curl http://127.0.0.1:8000/api/diario/4 -H "Authorization: Token $TOKEN"
```

### Actualizar

`PUT /api/diario/<id>`. Requiere token. Respuesta 200: `{"mensaje": "Entrada actualizada", "entrada": {...}}`.

```bash
curl -X PUT http://127.0.0.1:8000/api/diario/4 \
  -H "Authorization: Token $TOKEN" -H "Content-Type: application/json" \
  -d '{"emocion":"Feliz","texto":"Terminé el día contenta."}'
```

### Eliminar

`DELETE /api/diario/<id>`. Requiere token. Respuesta 200: `{"mensaje": "Entrada eliminada"}`.

```bash
curl -X DELETE http://127.0.0.1:8000/api/diario/4 -H "Authorization: Token $TOKEN"
```

---

## Recomendaciones

`GET /api/recomendaciones`. Requiere token. Devuelve las recomendaciones del usuario, la más
reciente primero.

**Regla:** al guardar una evaluación,
- ansiedad **o** estrés mayor o igual a 7, se recomienda la primera actividad de **Respiración**;
- ánimo menor o igual a 3, se recomienda la primera actividad de **Journaling**.

No se duplica una recomendación para la misma actividad y la misma fecha.

**Respuesta 200**

```json
{
  "recomendaciones": [
    {"id": 3, "fecha": "2026-12-11",
     "motivo": "Tu ánimo estuvo bajo (3/10); escribir un rato puede ayudarte a ordenar lo que sientes.",
     "actividad": {"id": 3, "titulo": "Tres cosas buenas", "categoria": "Journaling", "duracion": 5}}
  ]
}
```

```bash
curl http://127.0.0.1:8000/api/recomendaciones -H "Authorization: Token $TOKEN"
```

---

## Pruebas con Postman

La colección `postman/MindCare_API.postman_collection.json` tiene una petición por cada ruta,
incluidos los casos de error, con las variables `{{base_url}}` y `{{token}}`. La petición
"Login exitoso" guarda el token con un script de pruebas. Pasos en el `README.md`.
