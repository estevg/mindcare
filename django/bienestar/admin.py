"""
MindCare - Panel de administración de Django.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django.contrib import admin
from django.contrib.auth.hashers import identify_hasher

from .models import (
    Actividad,
    ActividadRealizada,
    EntradaDiario,
    Evaluacion,
    Recomendacion,
    Token,
    Usuario,
)

admin.site.site_header = "MindCare - Administración"
admin.site.site_title = "MindCare"
admin.site.index_title = "Tablas del proyecto"


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    """Usuarios de MindCare."""

    list_display = (
        "id",
        "nombres",
        "apellidos",
        "correo",
        "cedula",
        "fecha_registro",
    )
    search_fields = ("nombres", "apellidos", "correo", "cedula")
    list_filter = ("fecha_registro",)
    readonly_fields = ("fecha_registro",)

    def save_model(self, request, obj, form, change):
        """Si en el admin se escribe una contraseña plana, se convierte en
        hash antes de guardar (nunca se guarda en texto plano)."""
        try:
            identify_hasher(obj.contrasena)
        except ValueError:
            obj.set_contrasena(obj.contrasena)
        super().save_model(request, obj, form, change)


@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    """Evaluaciones diarias."""

    list_display = ("id", "usuario", "fecha", "animo", "ansiedad", "estres")
    list_filter = ("fecha", "usuario")
    search_fields = ("usuario__correo", "nota")
    date_hierarchy = "fecha"


@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    """Catálogo de actividades."""

    list_display = ("id", "titulo", "categoria", "duracion")
    list_filter = ("categoria",)
    search_fields = ("titulo", "descripcion")


@admin.register(ActividadRealizada)
class ActividadRealizadaAdmin(admin.ModelAdmin):
    """Actividades marcadas como realizadas."""

    list_display = ("id", "usuario", "actividad", "fecha")
    list_filter = ("fecha", "actividad__categoria")
    search_fields = ("usuario__correo", "actividad__titulo")


@admin.register(EntradaDiario)
class EntradaDiarioAdmin(admin.ModelAdmin):
    """Entradas del diario emocional."""

    list_display = ("id", "usuario", "fecha", "emocion")
    list_filter = ("emocion", "fecha")
    search_fields = ("usuario__correo", "texto")


@admin.register(Recomendacion)
class RecomendacionAdmin(admin.ModelAdmin):
    """Recomendaciones generadas."""

    list_display = ("id", "usuario", "actividad", "fecha", "motivo")
    list_filter = ("fecha", "actividad__categoria")
    search_fields = ("usuario__correo", "motivo")


@admin.register(Token)
class TokenAdmin(admin.ModelAdmin):
    """Tokens de la API (apoyo para revisar las sesiones abiertas)."""

    list_display = ("clave", "usuario", "creado")
    search_fields = ("usuario__correo",)
