"""
MindCare - Utilidades comunes para las pruebas.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import datetime

from django.utils import timezone

from bienestar.models import Actividad, Usuario

CONTRASENA = "ClavePrueba2026"


def crear_usuario(correo="ana@correo.com", cedula="1012345678", **extra):
    """Crea un usuario de prueba con la contraseña CONTRASENA."""
    usuario = Usuario(
        nombres=extra.get("nombres", "Ana"),
        apellidos=extra.get("apellidos", "Pérez Gómez"),
        cedula=cedula,
        fecha_nacimiento=datetime.date(2000, 5, 17),
        correo=correo,
    )
    usuario.set_contrasena(CONTRASENA)
    usuario.save()
    return usuario


def crear_actividades():
    """Crea una actividad por categoría (suficiente para las pruebas)."""
    Actividad.objects.create(
        titulo="Respiración 4-7-8",
        categoria="Respiración",
        duracion=5,
        descripcion="Inhala 4, sostén 7 y exhala 8.",
    )
    Actividad.objects.create(
        titulo="Escaneo corporal",
        categoria="Mindfulness",
        duracion=10,
        descripcion="Recorre el cuerpo con atención.",
    )
    Actividad.objects.create(
        titulo="Tres cosas buenas",
        categoria="Journaling",
        duracion=5,
        descripcion="Escribe tres cosas buenas del día.",
    )


def hoy():
    return timezone.localdate()


def dias_atras(n):
    return hoy() - datetime.timedelta(days=n)
