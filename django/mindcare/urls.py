"""
Rutas principales de MindCare.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # La API JSON vive bajo /api/ y las páginas web en la raíz.
    path("api/", include("bienestar.api_urls")),
    path("", include("bienestar.urls")),
]
