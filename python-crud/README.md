# MindCare: CRUD de consola en Python con MySQL

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01.
Autor: Esteban David Vega Iriarte. Ficha: 3235908.

## Qué es

Aplicación de consola en Python que administra la tabla `evaluacion` de la
base de datos `mindcare` (autoevaluación diaria de ánimo, ansiedad y estrés
en escala de 0 a 10). Permite registrar, listar, buscar, actualizar y
eliminar evaluaciones, y ver el promedio por usuario. El código está
separado por responsabilidad y todas las consultas son parametrizadas.

## Requisitos

- Python 3.10 o superior.
- MySQL 8 (por ejemplo el de XAMPP) encendido en `127.0.0.1:3306`.
- Librería `mysql-connector-python` (ver `requirements.txt`).

## Crear la base de datos

Con MySQL encendido, carga el script de la carpeta `sql` del proyecto
(desde `mindcare-codigo`):

```bash
mysql -u root < sql/mindcare.sql
```

En XAMPP también sirve abrir phpMyAdmin, pestaña Importar, y elegir
`mindcare.sql`. El script borra y vuelve a crear la base `mindcare` con
sus 6 tablas y los datos de ejemplo (usuarios 1 a 3).

## Instalar y ejecutar

```bash
cd python-crud
python -m venv .venv          # o: uv venv --python 3.12
source .venv/bin/activate     # en Windows: .venv\Scripts\activate
pip install -r requirements.txt   # o: uv pip install -r requirements.txt
python main.py
```

### Conexión

Por defecto usa los valores de XAMPP: servidor `127.0.0.1`, puerto `3306`,
usuario `root`, sin contraseña, base `mindcare`. Se pueden cambiar con
variables de entorno: `MINDCARE_DB_HOST`, `MINDCARE_DB_PORT`,
`MINDCARE_DB_USER`, `MINDCARE_DB_PASSWORD` y `MINDCARE_DB_NAME`.

## Menú

```
1. Registrar evaluación
2. Listar evaluaciones
3. Buscar por usuario o fecha
4. Actualizar evaluación
5. Eliminar evaluación
6. Ver promedios por usuario
0. Salir
```

Validaciones: ánimo, ansiedad y estrés entre 0 y 10; fecha en formato
AAAA-MM-DD y no futura; usuario existente; nota de máximo 500 caracteres.
Los errores de la base (servidor apagado, usuario inexistente, evaluación
repetida el mismo día) se muestran con mensajes claros en español.

## Pruebas

Las pruebas de integración usan la base real y borran lo que crean.

```bash
python -m unittest discover -v
```

## Estructura

| Archivo | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada: conecta, lanza el menú y cierra. |
| `menu.py` | Menú, lectura de datos y presentación de resultados. |
| `evaluacion_dao.py` | Consultas SQL parametrizadas (CRUD y promedios). |
| `validaciones.py` | Reglas de validación de los datos. |
| `conexion.py` | Apertura de la conexión y error de conexión. |
| `config.py` | Parámetros de conexión (variables de entorno). |
| `tests/` | Pruebas unitarias y de integración con `unittest`. |
| `evidencias/sesion-ejemplo.txt` | Salida de una sesión de ejemplo. |
| `requirements.txt` | Dependencias. |
