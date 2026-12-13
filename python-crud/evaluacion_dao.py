"""Acceso a datos de la tabla evaluacion (operaciones CRUD).

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.

Todas las consultas son parametrizadas: los valores nunca se concatenan
al texto SQL. Cada función recibe la conexión abierta.
"""

from mysql.connector import Error, errorcode

COLUMNAS = (
    "e.id_evaluacion, e.id_usuario, "
    "CONCAT(u.nombres, ' ', u.apellidos) AS usuario, "
    "e.fecha, e.animo, e.ansiedad, e.estres, e.nota"
)
BASE_SELECT = (
    f"SELECT {COLUMNAS} FROM evaluacion e "
    "JOIN usuario u ON u.id_usuario = e.id_usuario"
)


class ErrorDatos(Exception):
    """Error de negocio o de base de datos con mensaje para el usuario."""


def _traducir(error):
    """Convierte un error de MySQL en un ErrorDatos con texto en español."""
    if error.errno == errorcode.ER_NO_REFERENCED_ROW_2:
        return ErrorDatos("El usuario indicado no existe.")
    if error.errno == errorcode.ER_DUP_ENTRY:
        return ErrorDatos(
            "Ya existe una evaluación de ese usuario para esa fecha."
        )
    if error.errno == errorcode.ER_CHECK_CONSTRAINT_VIOLATED:
        return ErrorDatos("Hay valores fuera del rango permitido (0 a 10).")
    return ErrorDatos(f"Error de base de datos: {error.msg}")


def _ejecutar(conexion, sql, parametros=(), consulta=False):
    """Ejecuta una sentencia y devuelve filas (consulta) o filas afectadas."""
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(sql, parametros)
        if consulta:
            return cursor.fetchall()
        conexion.commit()
        return cursor.lastrowid, cursor.rowcount
    except Error as error:
        conexion.rollback()
        raise _traducir(error) from error
    finally:
        cursor.close()


def usuario_existe(conexion, id_usuario):
    """Indica si existe un usuario con ese identificador."""
    filas = _ejecutar(
        conexion,
        "SELECT 1 AS ok FROM usuario WHERE id_usuario = %s",
        (id_usuario,),
        consulta=True,
    )
    return bool(filas)


def listar_usuarios(conexion):
    """Devuelve los usuarios (id y nombre) para ayudar a elegir uno."""
    return _ejecutar(
        conexion,
        "SELECT id_usuario, CONCAT(nombres, ' ', apellidos) AS nombre "
        "FROM usuario ORDER BY id_usuario",
        consulta=True,
    )


def insertar(conexion, id_usuario, fecha, animo, ansiedad, estres, nota):
    """Registra una evaluación y devuelve el id asignado."""
    nuevo_id, _ = _ejecutar(
        conexion,
        "INSERT INTO evaluacion "
        "(id_usuario, fecha, animo, ansiedad, estres, nota) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (id_usuario, fecha, animo, ansiedad, estres, nota),
    )
    return nuevo_id


def listar(conexion):
    """Devuelve todas las evaluaciones con el nombre del usuario."""
    return _ejecutar(
        conexion,
        BASE_SELECT + " ORDER BY e.fecha DESC, e.id_evaluacion DESC",
        consulta=True,
    )


def obtener(conexion, id_evaluacion):
    """Devuelve una evaluación por id, o None si no existe."""
    filas = _ejecutar(
        conexion,
        BASE_SELECT + " WHERE e.id_evaluacion = %s",
        (id_evaluacion,),
        consulta=True,
    )
    return filas[0] if filas else None


def buscar_por_usuario(conexion, id_usuario):
    """Devuelve las evaluaciones de un usuario."""
    return _ejecutar(
        conexion,
        BASE_SELECT + " WHERE e.id_usuario = %s ORDER BY e.fecha DESC",
        (id_usuario,),
        consulta=True,
    )


def buscar_por_fecha(conexion, fecha):
    """Devuelve las evaluaciones de una fecha."""
    return _ejecutar(
        conexion,
        BASE_SELECT + " WHERE e.fecha = %s ORDER BY e.id_usuario",
        (fecha,),
        consulta=True,
    )


def actualizar(conexion, id_evaluacion, animo, ansiedad, estres, nota):
    """Actualiza los valores de una evaluación. Devuelve True si existía."""
    _, filas = _ejecutar(
        conexion,
        "UPDATE evaluacion SET animo = %s, ansiedad = %s, estres = %s, "
        "nota = %s WHERE id_evaluacion = %s",
        (animo, ansiedad, estres, nota, id_evaluacion),
    )
    return filas > 0 or obtener(conexion, id_evaluacion) is not None


def eliminar(conexion, id_evaluacion):
    """Elimina una evaluación. Devuelve True si se borró alguna fila."""
    _, filas = _ejecutar(
        conexion,
        "DELETE FROM evaluacion WHERE id_evaluacion = %s",
        (id_evaluacion,),
    )
    return filas > 0


def promedios_por_usuario(conexion):
    """Devuelve el promedio de ánimo, ansiedad y estrés por usuario."""
    return _ejecutar(
        conexion,
        "SELECT CONCAT(u.nombres, ' ', u.apellidos) AS usuario, "
        "COUNT(*) AS total, "
        "ROUND(AVG(e.animo), 1) AS animo, "
        "ROUND(AVG(e.ansiedad), 1) AS ansiedad, "
        "ROUND(AVG(e.estres), 1) AS estres "
        "FROM evaluacion e JOIN usuario u ON u.id_usuario = e.id_usuario "
        "GROUP BY u.id_usuario, u.nombres, u.apellidos "
        "ORDER BY u.id_usuario",
        consulta=True,
    )
