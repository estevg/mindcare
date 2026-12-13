# MindCare - Pruebas funcionales con Selenium WebDriver (Python)

Proyecto: MindCare. Autor: Esteban David Vega Iriarte. Ficha 3235908.
Evidencias: GA9-220501096-AA1-EV01 (taller de pruebas) y AA3-EV02 (reporte de pruebas ejecutadas).

## Qué se prueba

La versión web (PHP + MySQL) de MindCare, desde el navegador y como lo haría una persona:
registro, inicio y cierre de sesión, evaluación diaria, recomendaciones, diario,
actividades y perfil. Es la versión programada de lo que Selenium IDE graba:
cada caso abre páginas, escribe en los campos, pulsa botones y verifica texto visible o
URL (equivalente a `assertText`), con una captura de pantalla en el momento clave.

| Caso | Requisito | Qué verifica |
|------|-----------|--------------|
| CP01 | RF01 | Registro exitoso |
| CP02 | RF01 | Registro con datos inválidos (vacíos, correo mal escrito, cédula con letras, contraseñas distintas, contraseña corta) |
| CP03 | RF02 | Inicio de sesión correcto lleva al panel |
| CP04 | RF02 | Contraseña incorrecta muestra el error |
| CP05 | RF02 | Panel sin sesión redirige al login |
| CP06 | RF03, RF06 | Evaluación con ansiedad alta genera recomendación |
| CP07 | RF03 | Evaluación duplicada el mismo día es rechazada |
| CP08 | RF05 | Diario: crear entrada |
| CP09 | RF05 | Diario: editar entrada |
| CP10 | RF05 | Diario: eliminar con confirmación (cancelar y confirmar) |
| CP11 | RF04 | Filtro de actividades por categoría |
| CP12 | RF02 | Cerrar sesión |
| CP13 | RF01 | Registro con correo repetido |
| CP14 | RF04 | Marcar una actividad como realizada |
| CP15 | RF07 | Actualizar el perfil y ver el progreso en el panel |

## Requisitos

- Python 3.12 y [uv](https://docs.astral.sh/uv/).
- Google Chrome instalado (Selenium Manager descarga el chromedriver correcto).
- Docker, con la web y la base de datos de MindCare levantadas.

## Cómo ejecutar

```bash
# 1. Levantar MindCare (desde la carpeta mindcare-codigo/)
docker compose up -d        # web en http://127.0.0.1:8080/mindcare/
                            # MySQL en el contenedor mindcare-mysql (root sin clave)

# 2. Preparar el entorno (desde pruebas-selenium/)
uv venv --python 3.12
uv pip install -r requirements.txt

# 3. Ejecutar la ronda 1
.venv/bin/python -m pytest -v --junitxml=resultados/ronda-1-junit.xml \
  | tee resultados/ronda-1-consola.txt

# 4. Otra ronda (por ejemplo después de corregir algo)
MINDCARE_RONDA=2 .venv/bin/python -m pytest -v --junitxml=resultados/ronda-2-junit.xml \
  | tee resultados/ronda-2-consola.txt

# Estilo del código
.venv/bin/ruff check .
```

Se abre una ventana de Chrome visible de 1280x800 (no usa modo headless).
Variable opcional: `MINDCARE_URL` para apuntar a otra dirección de la web.

Las pruebas registran su propio usuario (`selenium.NNNNNN@prueba.mindcare.test`) y al
terminar lo borran de la base; el borrado en cascada elimina sus evaluaciones, entradas,
actividades y recomendaciones. Los datos de ejemplo del script SQL no se tocan.

## Cómo leer los resultados

Carpeta `resultados/`:

- `ronda-N.txt`: resumen legible con totales, tabla por caso (resultado y duración) y detalle.
- `ronda-N.json`: los mismos datos en formato estructurado.
- `ronda-N-consola.txt`: salida de pytest con `-v`.
- `ronda-N-junit.xml`: reporte JUnit.
- `trazabilidad.md`: requisito, caso y resultado de cada ronda.
- `defectos.md`: defectos reales encontrados (F01, F02...), con pasos, captura y corrección.

Capturas: `capturas/` (ronda 1) y `capturas/ronda-2/`. Si un caso falla, se guarda
`CPxx-FALLO.png` automáticamente.

## Estructura

```
pruebas-selenium/
  conftest.py            navegador, usuario de prueba, limpieza y generación de resultados
  pruebas/ayudas.py      funciones de apoyo (esperas, formularios, base de datos, capturas)
  pruebas/test_mindcare.py   casos CP01 a CP15
  capturas/  resultados/
```
