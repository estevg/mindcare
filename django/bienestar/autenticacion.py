"""
MindCare - Autenticación de la web (sesión) y de la API (token).

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

from .models import Usuario


def iniciar_sesion(request, usuario):
    """Guarda al usuario en la sesión (la clave de sesión se renueva)."""
    request.session.cycle_key()
    request.session["usuario_id"] = usuario.pk


def cerrar_sesion(request):
    """Borra la sesión completa."""
    request.session.flush()


def login_requerido(vista):
    """
    Decorador de las vistas web: si no hay sesión, manda al login y
    recuerda la página pedida para volver después.
    """

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        usuario = Usuario.objects.filter(
            pk=request.session.get("usuario_id")
        ).first()
        if usuario is None:
            messages.error(request, "Inicia sesión para continuar.")
            return redirect(
                f"{reverse('bienestar:login')}?siguiente={request.path}"
            )
        request.usuario = usuario
        return vista(request, *args, **kwargs)

    return envoltura
