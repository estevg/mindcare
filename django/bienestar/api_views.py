"""
MindCare - Vistas de la API JSON (bajo /api/).

Las vistas están exentas de CSRF porque se autentican con token en la
cabecera Authorization, no con cookies de sesión.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from .api_utils import (
    actividad_a_dict,
    entrada_a_dict,
    error,
    errores_validacion,
    evaluacion_a_dict,
    leer_json,
    metodos,
    realizada_a_dict,
    recomendacion_a_dict,
    responder,
    token_requerido,
    usuario_a_dict,
)
from .forms import (
    ActividadRealizadaForm,
    EntradaDiarioForm,
    EvaluacionForm,
    FiltroCategoriaForm,
    RegistroForm,
)
from .models import (
    Actividad,
    ActividadRealizada,
    EntradaDiario,
    Evaluacion,
    Recomendacion,
    Token,
    Usuario,
)
from .servicios import generar_recomendaciones

MENSAJE_LOGIN_FALLIDO = "Correo o contraseña incorrectos"


@csrf_exempt
@metodos("POST")
def registro(request):
    """POST /api/registro: crea un usuario nuevo."""
    datos, fallo = leer_json(request)
    if fallo:
        return fallo
    form = RegistroForm(datos)
    if not form.is_valid():
        return errores_validacion(form)
    usuario = form.guardar()
    return responder(
        {
            "mensaje": "Registro exitoso",
            "usuario": usuario_a_dict(usuario),
        },
        201,
    )


@csrf_exempt
@metodos("POST")
def login(request):
    """POST /api/login: valida las credenciales y entrega un token."""
    datos, fallo = leer_json(request)
    if fallo:
        return error(MENSAJE_LOGIN_FALLIDO, 401)
    correo = datos.get("correo", "").strip().lower()
    contrasena = datos.get("contrasena", "")
    usuario = Usuario.objects.filter(correo=correo).first()
    if usuario is None or not usuario.verificar_contrasena(contrasena):
        return error(MENSAJE_LOGIN_FALLIDO, 401)
    token = Token.crear_para(usuario)
    return responder(
        {
            "mensaje": "Autenticación satisfactoria",
            "token": token.clave,
            "usuario": usuario_a_dict(usuario),
        }
    )


@csrf_exempt
@metodos("POST")
@token_requerido
def logout(request):
    """POST /api/logout: invalida el token usado en la petición."""
    request.token.delete()
    return responder({"mensaje": "Sesión cerrada"})


@csrf_exempt
@metodos("GET")
@token_requerido
def actividades(request):
    """GET /api/actividades[?categoria=]: catálogo de actividades."""
    filtro = FiltroCategoriaForm(request.GET)
    if not filtro.is_valid():
        return errores_validacion(filtro)
    lista = Actividad.objects.all()
    categoria = filtro.cleaned_data["categoria"]
    if categoria:
        lista = lista.filter(categoria=categoria)
    return responder({"actividades": [actividad_a_dict(a) for a in lista]})


@csrf_exempt
@metodos("POST")
@token_requerido
def actividad_realizada(request, pk):
    """POST /api/actividades/<id>/realizada: marca la actividad como hecha."""
    actividad = Actividad.objects.filter(pk=pk).first()
    if actividad is None:
        return error("Actividad no encontrada.", 404)
    datos, fallo = leer_json(request)
    if fallo:
        return fallo
    form = ActividadRealizadaForm(datos)
    if not form.is_valid():
        return errores_validacion(form)
    realizada = ActividadRealizada.objects.create(
        usuario=request.usuario,
        actividad=actividad,
        fecha=form.cleaned_data["fecha"],
    )
    return responder(
        {
            "mensaje": "Actividad marcada como realizada",
            "realizada": realizada_a_dict(realizada),
        },
        201,
    )


def _con_fecha_por_defecto(datos, fecha):
    """Si el cuerpo no trae fecha se usa la indicada (hoy al crear)."""
    if not datos.get("fecha"):
        datos["fecha"] = fecha.isoformat()
    return datos


@csrf_exempt
@metodos("GET", "POST")
@token_requerido
def evaluaciones(request):
    """GET /api/evaluaciones (lista) y POST /api/evaluaciones (crea)."""
    if request.method == "GET":
        lista = Evaluacion.objects.filter(usuario=request.usuario)
        return responder(
            {"evaluaciones": [evaluacion_a_dict(e) for e in lista]}
        )
    datos, fallo = leer_json(request)
    if fallo:
        return fallo
    datos = _con_fecha_por_defecto(datos, timezone.localdate())
    form = EvaluacionForm(datos, usuario=request.usuario)
    if not form.is_valid():
        return errores_validacion(form)
    nueva = form.save(commit=False)
    nueva.usuario = request.usuario
    nueva.save()
    generar_recomendaciones(nueva)
    return responder(
        {
            "mensaje": "Evaluación registrada",
            "evaluacion": evaluacion_a_dict(nueva),
        },
        201,
    )


@csrf_exempt
@metodos("GET", "PUT", "DELETE")
@token_requerido
def evaluacion_detalle(request, pk):
    """GET, PUT y DELETE de una evaluación (solo las del usuario)."""
    evaluacion = Evaluacion.objects.filter(
        pk=pk, usuario=request.usuario
    ).first()
    if evaluacion is None:
        return error("Evaluación no encontrada.", 404)
    if request.method == "GET":
        return responder({"evaluacion": evaluacion_a_dict(evaluacion)})
    if request.method == "DELETE":
        evaluacion.delete()
        return responder({"mensaje": "Evaluación eliminada"})
    datos, fallo = leer_json(request)
    if fallo:
        return fallo
    datos = _con_fecha_por_defecto(datos, evaluacion.fecha)
    form = EvaluacionForm(datos, instance=evaluacion, usuario=request.usuario)
    if not form.is_valid():
        return errores_validacion(form)
    actualizada = form.save()
    generar_recomendaciones(actualizada)
    return responder(
        {
            "mensaje": "Evaluación actualizada",
            "evaluacion": evaluacion_a_dict(actualizada),
        }
    )


@csrf_exempt
@metodos("GET", "POST")
@token_requerido
def diario(request):
    """GET /api/diario (lista) y POST /api/diario (crea una entrada)."""
    if request.method == "GET":
        lista = EntradaDiario.objects.filter(usuario=request.usuario)
        return responder({"entradas": [entrada_a_dict(e) for e in lista]})
    datos, fallo = leer_json(request)
    if fallo:
        return fallo
    datos = _con_fecha_por_defecto(datos, timezone.localdate())
    form = EntradaDiarioForm(datos)
    if not form.is_valid():
        return errores_validacion(form)
    entrada = form.save(commit=False)
    entrada.usuario = request.usuario
    entrada.save()
    return responder(
        {"mensaje": "Entrada creada", "entrada": entrada_a_dict(entrada)}, 201
    )


@csrf_exempt
@metodos("GET", "PUT", "DELETE")
@token_requerido
def diario_detalle(request, pk):
    """GET, PUT y DELETE de una entrada del diario (solo las del usuario)."""
    entrada = EntradaDiario.objects.filter(
        pk=pk, usuario=request.usuario
    ).first()
    if entrada is None:
        return error("Entrada no encontrada.", 404)
    if request.method == "GET":
        return responder({"entrada": entrada_a_dict(entrada)})
    if request.method == "DELETE":
        entrada.delete()
        return responder({"mensaje": "Entrada eliminada"})
    datos, fallo = leer_json(request)
    if fallo:
        return fallo
    datos = _con_fecha_por_defecto(datos, entrada.fecha)
    form = EntradaDiarioForm(datos, instance=entrada)
    if not form.is_valid():
        return errores_validacion(form)
    actualizada = form.save()
    return responder(
        {
            "mensaje": "Entrada actualizada",
            "entrada": entrada_a_dict(actualizada),
        }
    )


@csrf_exempt
@metodos("GET")
@token_requerido
def recomendaciones(request):
    """GET /api/recomendaciones: sugerencias guardadas del usuario."""
    lista = Recomendacion.objects.filter(
        usuario=request.usuario
    ).select_related("actividad")
    return responder(
        {"recomendaciones": [recomendacion_a_dict(r) for r in lista]}
    )
