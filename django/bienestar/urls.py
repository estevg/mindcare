"""
MindCare - Rutas de las páginas web.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django.urls import path

from . import views

app_name = "bienestar"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("registro/", views.registro, name="registro"),
    path("login/", views.login_vista, name="login"),
    path("logout/", views.logout_vista, name="logout"),
    path("panel/", views.panel, name="panel"),
    path("evaluacion/", views.evaluacion, name="evaluacion"),
    path("diario/", views.diario, name="diario"),
    path("diario/<int:pk>/editar/", views.diario_editar, name="diario_editar"),
    path(
        "diario/<int:pk>/eliminar/",
        views.diario_eliminar,
        name="diario_eliminar",
    ),
    path("actividades/", views.actividades, name="actividades"),
    path(
        "actividades/<int:pk>/realizar/",
        views.actividad_realizar,
        name="actividad_realizar",
    ),
    path("recomendaciones/", views.recomendaciones, name="recomendaciones"),
]
