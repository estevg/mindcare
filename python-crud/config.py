"""Configuración de la conexión a MySQL.

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.

Los valores se leen de variables de entorno y, si no existen, se usan los
valores por defecto de XAMPP (usuario root, sin contraseña, 127.0.0.1:3306).
"""

import os

DB_HOST = os.environ.get("MINDCARE_DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("MINDCARE_DB_PORT", "3306"))
DB_USER = os.environ.get("MINDCARE_DB_USER", "root")
DB_PASSWORD = os.environ.get("MINDCARE_DB_PASSWORD", "")
DB_NAME = os.environ.get("MINDCARE_DB_NAME", "mindcare")


def obtener_config():
    """Devuelve el diccionario de parámetros para abrir la conexión."""
    return {
        "host": DB_HOST,
        "port": DB_PORT,
        "user": DB_USER,
        "password": DB_PASSWORD,
        "database": DB_NAME,
        "charset": "utf8mb4",
    }
