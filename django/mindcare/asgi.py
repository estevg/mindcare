"""
MindCare - Configuración ASGI del proyecto.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mindcare.settings")

application = get_asgi_application()
