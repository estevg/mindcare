"""
MindCare - Procesador de contexto: pone al usuario actual en las plantillas.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from .models import Usuario


def usuario_actual(request):
    """Devuelve {'usuario_actual': Usuario o None} según la sesión."""
    usuario_id = request.session.get("usuario_id")
    usuario = Usuario.objects.filter(pk=usuario_id).first()
    return {"usuario_actual": usuario}
