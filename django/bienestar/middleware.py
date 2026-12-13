"""
MindCare - Middleware pequeño de CORS para la API.

Permite que el módulo React (http://localhost:5173) llame a /api/ desde el
navegador. Responde las peticiones previas (OPTIONS) y agrega las
cabeceras a las respuestas de la API.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django.conf import settings
from django.http import HttpResponse


class CorsMiddleware:
    """Agrega las cabeceras CORS solo a las rutas que empiezan por /api/."""

    METODOS = "GET, POST, PUT, DELETE, OPTIONS"
    CABECERAS = "Authorization, Content-Type"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        es_api = request.path.startswith("/api/")
        origen = request.headers.get("Origin")
        permitido = origen in settings.CORS_ORIGENES_PERMITIDOS

        # Petición previa del navegador: se responde sin llegar a la vista.
        if es_api and request.method == "OPTIONS" and permitido:
            respuesta = HttpResponse(status=204)
            respuesta["Access-Control-Max-Age"] = "86400"
        else:
            respuesta = self.get_response(request)

        if es_api and permitido:
            respuesta["Access-Control-Allow-Origin"] = origen
            respuesta["Access-Control-Allow-Methods"] = self.METODOS
            respuesta["Access-Control-Allow-Headers"] = self.CABECERAS
            respuesta["Vary"] = "Origin"
        return respuesta
