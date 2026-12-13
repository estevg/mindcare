"""
MindCare - Validadores reutilizables (modelos, formularios y API).

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import datetime

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone

# La cédula solo admite dígitos, entre 6 y 15 (igual que el script SQL).
validar_cedula = RegexValidator(
    regex=r"^[0-9]{6,15}$",
    message="La cédula debe tener entre 6 y 15 dígitos, sin puntos ni letras.",
    code="cedula_invalida",
)


def validar_fecha_no_futura(valor):
    """Rechaza fechas posteriores a hoy (zona horaria de Colombia)."""
    if valor > timezone.localdate():
        raise ValidationError(
            "La fecha no puede ser futura.", code="fecha_futura"
        )


def validar_fecha_nacimiento(valor):
    """La fecha de nacimiento no puede ser futura ni anterior a 1900."""
    validar_fecha_no_futura(valor)
    if valor < datetime.date(1900, 1, 1):
        raise ValidationError(
            "Escribe una fecha de nacimiento válida (desde 1900).",
            code="nacimiento_invalido",
        )
