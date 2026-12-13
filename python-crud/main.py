"""Punto de entrada del CRUD de evaluaciones de MindCare.

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.

Uso: python main.py
"""

import sys

import conexion
import menu


def main():
    """Abre la conexión, ejecuta el menú y la cierra al terminar."""
    try:
        cnx = conexion.conectar()
    except conexion.ErrorConexion as error:
        print(f"Error: {error}")
        return 1
    try:
        menu.ejecutar(cnx)
    except KeyboardInterrupt:
        print("\nPrograma interrumpido.")
    finally:
        cnx.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
