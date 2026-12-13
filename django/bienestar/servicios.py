"""
MindCare - Reglas de negocio compartidas por la web y la API.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from .models import Actividad, Recomendacion

# Umbrales de la regla simple de recomendaciones.
UMBRAL_ALTO = 7
UMBRAL_BAJO = 3


def generar_recomendaciones(evaluacion):
    """
    Crea las recomendaciones que corresponden a una evaluación.

    Reglas:
    - Ansiedad o estrés >= 7: se recomienda una actividad de respiración.
    - Ánimo <= 3: se recomienda una actividad de journaling.

    Si la recomendación ya existe para ese día no se duplica. Devuelve la
    lista de recomendaciones creadas en esta llamada.
    """
    reglas = []
    if max(evaluacion.ansiedad, evaluacion.estres) >= UMBRAL_ALTO:
        reglas.append(
            (
                "Respiración",
                "Tu ansiedad o tu estrés estuvieron altos "
                f"({max(evaluacion.ansiedad, evaluacion.estres)}/10); "
                "prueba una respiración guiada.",
            )
        )
    if evaluacion.animo <= UMBRAL_BAJO:
        reglas.append(
            (
                "Journaling",
                f"Tu ánimo estuvo bajo ({evaluacion.animo}/10); escribir "
                "un rato puede ayudarte a ordenar lo que sientes.",
            )
        )

    creadas = []
    for categoria, motivo in reglas:
        actividad = (
            Actividad.objects.filter(categoria=categoria)
            .order_by("id")
            .first()
        )
        if actividad is None:
            continue
        recomendacion, nueva = Recomendacion.objects.get_or_create(
            usuario=evaluacion.usuario,
            actividad=actividad,
            fecha=evaluacion.fecha,
            defaults={"motivo": motivo},
        )
        if nueva:
            creadas.append(recomendacion)
    return creadas
