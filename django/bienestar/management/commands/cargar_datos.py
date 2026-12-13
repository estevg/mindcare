"""
MindCare - Comando "cargar_datos".

Uso:  python manage.py cargar_datos

Carga las 6 actividades de la maqueta, un usuario de prueba y algunas
evaluaciones, entradas de diario y actividades realizadas de ejemplo. Se
puede ejecutar varias veces sin duplicar datos.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from bienestar.models import (
    Actividad,
    ActividadRealizada,
    EntradaDiario,
    Evaluacion,
    Usuario,
)
from bienestar.servicios import generar_recomendaciones

# Valores de prueba del proyecto (no son datos reales).
CORREO_DEMO = "demo@mindcare.com"
CONTRASENA_DEMO = "MindCare2026"
ADMIN_USUARIO = "admin"
ADMIN_CONTRASENA = "Admin2026"

# Las 6 actividades del script sql/mindcare.sql.
ACTIVIDADES = [
    (
        "Respiración 4-7-8",
        "Respiración",
        5,
        "Inhala 4 segundos, sostén 7 y exhala 8. Repite cuatro ciclos.",
    ),
    (
        "Escaneo corporal",
        "Mindfulness",
        10,
        "Recorre el cuerpo de los pies a la cabeza notando cada sensación.",
    ),
    (
        "Tres cosas buenas",
        "Journaling",
        5,
        "Escribe tres cosas buenas del día y por qué pasaron.",
    ),
    (
        "Respiración en caja",
        "Respiración",
        10,
        "Inhala, sostén, exhala y sostén, cada paso en 4 segundos.",
    ),
    (
        "Atención al presente",
        "Mindfulness",
        15,
        "Observa sonidos, olores y sensaciones del momento sin juzgarlos.",
    ),
    (
        "Carta a mí mismo",
        "Journaling",
        15,
        "Escribe una carta amable a ti mismo sobre lo que estás viviendo.",
    ),
]

# (días atrás, ánimo, ansiedad, estrés, nota)
EVALUACIONES = [
    (5, 7, 3, 4, "Buen día, dormí bien."),
    (4, 6, 5, 5, ""),
    (3, 5, 7, 6, "Semana de entregas."),
    (2, 3, 8, 7, "Me sentí con mucha presión."),
    (1, 6, 4, 4, "Salí a caminar y me ayudó."),
]

# (días atrás, emoción, texto)
ENTRADAS = [
    (5, "Tranquila", "Salí a caminar en la tarde y me sentí en calma."),
    (3, "Ansiosa", "Tengo varias entregas y no sé por dónde empezar."),
    (2, "Triste", "No me fue bien en el examen."),
    (1, "Feliz", "Hablé con mi familia y terminé el día con buen ánimo."),
]


class Command(BaseCommand):
    """Carga los datos iniciales de MindCare."""

    help = "Carga las actividades, un usuario demo y datos de ejemplo."

    def handle(self, *args, **opciones):
        hoy = timezone.localdate()

        for titulo, categoria, duracion, descripcion in ACTIVIDADES:
            Actividad.objects.update_or_create(
                titulo=titulo,
                defaults={
                    "categoria": categoria,
                    "duracion": duracion,
                    "descripcion": descripcion,
                },
            )

        usuario, creado = Usuario.objects.get_or_create(
            correo=CORREO_DEMO,
            defaults={
                "nombres": "Camila",
                "apellidos": "Rojas Herrera",
                "cedula": "1143987654",
                "fecha_nacimiento": datetime.date(2004, 12, 20),
            },
        )
        # La contraseña siempre se guarda como hash.
        usuario.set_contrasena(CONTRASENA_DEMO)
        usuario.save()

        for dias, animo, ansiedad, estres, nota in EVALUACIONES:
            evaluacion, _ = Evaluacion.objects.update_or_create(
                usuario=usuario,
                fecha=hoy - datetime.timedelta(days=dias),
                defaults={
                    "animo": animo,
                    "ansiedad": ansiedad,
                    "estres": estres,
                    "nota": nota or None,
                },
            )
            generar_recomendaciones(evaluacion)

        for dias, emocion, texto in ENTRADAS:
            EntradaDiario.objects.get_or_create(
                usuario=usuario,
                fecha=hoy - datetime.timedelta(days=dias),
                emocion=emocion,
                defaults={"texto": texto},
            )

        realizadas = (("Respiración 4-7-8", 3), ("Tres cosas buenas", 1))
        for titulo, dias in realizadas:
            ActividadRealizada.objects.get_or_create(
                usuario=usuario,
                actividad=Actividad.objects.get(titulo=titulo),
                fecha=hoy - datetime.timedelta(days=dias),
            )

        # Superusuario para entrar a /admin/ (valor de prueba).
        Admin = get_user_model()
        if not Admin.objects.filter(username=ADMIN_USUARIO).exists():
            Admin.objects.create_superuser(
                ADMIN_USUARIO, "admin@mindcare.com", ADMIN_CONTRASENA
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Datos cargados: {Actividad.objects.count()} actividades, "
                f"usuario demo {CORREO_DEMO}."
            )
        )
