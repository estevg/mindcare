"""
MindCare - Utilidades de la API JSON: respuestas, lectura del cuerpo,
autenticación por token y serialización de los modelos.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import json
from functools import wraps

from django.http import JsonResponse

from .models import Token


def responder(datos, estado=200):
    """JsonResponse que conserva tildes y eñes en el texto."""
    return JsonResponse(
        datos, status=estado, json_dumps_params={"ensure_ascii": False}
    )


def error(mensaje, estado):
    """Respuesta de error simple: {"error": mensaje}."""
    return responder({"error": mensaje}, estado)


def errores_validacion(form):
    """
    Respuesta 400 con {"errores": {campo: mensaje}}.
    Se deja el primer mensaje de cada campo.
    """
    errores = {}
    for campo, lista in form.errors.items():
        clave = "general" if campo == "__all__" else campo
        errores[clave] = lista[0]
    return responder({"errores": errores}, 400)


def leer_json(request):
    """
    Lee el cuerpo JSON. Devuelve (datos, None) o (None, respuesta_400).

    Todos los valores se convierten a texto para que los formularios de
    Django los validen igual que si vinieran de un formulario HTML.
    Si algún valor es una lista u objeto, se rechaza.
    """
    try:
        crudo = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return None, responder(
            {"errores": {"cuerpo": "El cuerpo debe ser un JSON válido."}},
            400,
        )
    if not isinstance(crudo, dict):
        return None, responder(
            {"errores": {"cuerpo": "El cuerpo debe ser un objeto JSON."}},
            400,
        )
    datos = {}
    for clave, valor in crudo.items():
        if isinstance(valor, (dict, list)):
            return None, responder(
                {"errores": {clave: "Este campo debe ser un valor simple."}},
                400,
            )
        datos[clave] = "" if valor is None else str(valor)
    return datos, None


def metodos(*permitidos):
    """Solo deja pasar los métodos HTTP indicados; si no, responde 405."""

    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if request.method not in permitidos:
                respuesta = error("Método no permitido.", 405)
                respuesta["Allow"] = ", ".join(permitidos)
                return respuesta
            return vista(request, *args, **kwargs)

        return envoltura

    return decorador


def token_requerido(vista):
    """
    Exige la cabecera "Authorization: Token <clave>". Si falta o no es
    válida responde 401. Deja el usuario en request.usuario y el token en
    request.token.
    """

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        cabecera = request.headers.get("Authorization", "")
        partes = cabecera.split()
        if len(partes) != 2 or partes[0] != "Token":
            respuesta = error(
                "Autenticación requerida: envía la cabecera "
                "Authorization: Token <token>.",
                401,
            )
            respuesta["WWW-Authenticate"] = "Token"
            return respuesta
        token = (
            Token.objects.select_related("usuario")
            .filter(clave=partes[1])
            .first()
        )
        if token is None:
            respuesta = error("Token inválido o sesión cerrada.", 401)
            respuesta["WWW-Authenticate"] = "Token"
            return respuesta
        request.token = token
        request.usuario = token.usuario
        return vista(request, *args, **kwargs)

    return envoltura


def usuario_a_dict(usuario):
    return {
        "id": usuario.pk,
        "nombres": usuario.nombres,
        "apellidos": usuario.apellidos,
        "correo": usuario.correo,
    }


def actividad_a_dict(actividad):
    return {
        "id": actividad.pk,
        "titulo": actividad.titulo,
        "categoria": actividad.categoria,
        "duracion": actividad.duracion,
        "descripcion": actividad.descripcion,
    }


def evaluacion_a_dict(evaluacion):
    return {
        "id": evaluacion.pk,
        "fecha": evaluacion.fecha.isoformat(),
        "animo": evaluacion.animo,
        "ansiedad": evaluacion.ansiedad,
        "estres": evaluacion.estres,
        "nota": evaluacion.nota,
    }


def entrada_a_dict(entrada):
    return {
        "id": entrada.pk,
        "fecha": entrada.fecha.isoformat(),
        "emocion": entrada.emocion,
        "texto": entrada.texto,
    }


def realizada_a_dict(realizada):
    return {
        "id": realizada.pk,
        "actividad_id": realizada.actividad_id,
        "fecha": realizada.fecha.isoformat(),
    }


def recomendacion_a_dict(recomendacion):
    actividad = recomendacion.actividad
    return {
        "id": recomendacion.pk,
        "fecha": recomendacion.fecha.isoformat(),
        "motivo": recomendacion.motivo,
        "actividad": {
            "id": actividad.pk,
            "titulo": actividad.titulo,
            "categoria": actividad.categoria,
            "duracion": actividad.duracion,
        },
    }
