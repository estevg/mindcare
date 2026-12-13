"""Validaciones de los datos de una evaluación.

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.

Cada función devuelve el valor ya convertido o lanza ValueError con un
mensaje en español pensado para mostrarse al usuario.
"""

from datetime import date, datetime

MAX_NOTA = 500
ESCALA_MIN = 0
ESCALA_MAX = 10


def validar_entero(texto, campo, minimo=None, maximo=None):
    """Convierte texto a entero y comprueba el rango opcional."""
    try:
        valor = int(str(texto).strip())
    except ValueError:
        raise ValueError(f"{campo} debe ser un número entero.") from None
    if minimo is not None and valor < minimo:
        raise ValueError(f"{campo} debe ser como mínimo {minimo}.")
    if maximo is not None and valor > maximo:
        raise ValueError(f"{campo} debe ser como máximo {maximo}.")
    return valor


def validar_escala(texto, campo):
    """Valida un valor de la escala 0 a 10 (ánimo, ansiedad o estrés)."""
    try:
        return validar_entero(texto, campo, ESCALA_MIN, ESCALA_MAX)
    except ValueError:
        raise ValueError(
            f"{campo} debe ser un número entero entre "
            f"{ESCALA_MIN} y {ESCALA_MAX}."
        ) from None


def validar_fecha(texto, hoy=None):
    """Valida una fecha AAAA-MM-DD que no sea posterior a hoy."""
    hoy = hoy or date.today()
    try:
        fecha = datetime.strptime(str(texto).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(
            "La fecha debe tener el formato AAAA-MM-DD y ser válida "
            "(por ejemplo 2026-12-13)."
        ) from None
    if fecha > hoy:
        raise ValueError("La fecha no puede ser futura.")
    return fecha


def validar_nota(texto):
    """Valida la nota opcional (máximo 500 caracteres). Vacía devuelve None."""
    nota = str(texto).strip()
    if not nota:
        return None
    if len(nota) > MAX_NOTA:
        raise ValueError(
            f"La nota no puede superar {MAX_NOTA} caracteres "
            f"(tiene {len(nota)})."
        )
    return nota


def validar_id(texto, campo="El identificador"):
    """Valida un identificador numérico positivo."""
    return validar_entero(texto, campo, minimo=1)
