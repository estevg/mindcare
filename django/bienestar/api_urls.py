"""
MindCare - Rutas de la API JSON (se montan bajo /api/).

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django.urls import path

from . import api_views as vistas

urlpatterns = [
    path("registro", vistas.registro, name="api_registro"),
    path("login", vistas.login, name="api_login"),
    path("logout", vistas.logout, name="api_logout"),
    path("actividades", vistas.actividades, name="api_actividades"),
    path(
        "actividades/<int:pk>/realizada",
        vistas.actividad_realizada,
        name="api_actividad_realizada",
    ),
    path("evaluaciones", vistas.evaluaciones, name="api_evaluaciones"),
    path(
        "evaluaciones/<int:pk>",
        vistas.evaluacion_detalle,
        name="api_evaluacion_detalle",
    ),
    path("diario", vistas.diario, name="api_diario"),
    path("diario/<int:pk>", vistas.diario_detalle, name="api_diario_detalle"),
    path(
        "recomendaciones",
        vistas.recomendaciones,
        name="api_recomendaciones",
    ),
]
