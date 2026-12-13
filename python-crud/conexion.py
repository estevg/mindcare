"""Apertura de la conexión con la base de datos MindCare.

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.
"""

import mysql.connector
from mysql.connector import Error

import config


class ErrorConexion(Exception):
    """Se lanza cuando no se puede conectar con el servidor MySQL."""


def conectar():
    """Abre y devuelve una conexión a MySQL con los datos de config.py.

    Lanza ErrorConexion con un mensaje claro si el servidor no responde.
    """
    try:
        return mysql.connector.connect(**config.obtener_config())
    except Error as error:
        raise ErrorConexion(
            "No se pudo conectar a la base de datos "
            f"'{config.DB_NAME}' en {config.DB_HOST}:{config.DB_PORT}. "
            "Verifica que MySQL esté encendido y que el script "
            "mindcare.sql esté cargado. "
            f"Detalle: {error.msg}"
        ) from error
