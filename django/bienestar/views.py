"""
MindCare - Vistas de las páginas web.

Cada vista recibe la petición (GET para mostrar, POST para guardar),
trabaja con los modelos y devuelve una plantilla o una redirección.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .autenticacion import cerrar_sesion, iniciar_sesion, login_requerido
from .forms import (
    EntradaDiarioForm,
    EvaluacionForm,
    LoginForm,
    RegistroWebForm,
)
from .models import (
    CATEGORIAS,
    Actividad,
    ActividadRealizada,
    EntradaDiario,
    Evaluacion,
    Recomendacion,
    Usuario,
)
from .servicios import generar_recomendaciones


def inicio(request):
    """Página de inicio (pública)."""
    return render(request, "bienestar/inicio.html")


def registro(request):
    """Registro de usuario: GET muestra el formulario, POST lo guarda."""
    if request.session.get("usuario_id"):
        return redirect("bienestar:panel")
    if request.method == "POST":
        form = RegistroWebForm(request.POST)
        if form.is_valid():
            form.guardar()
            messages.success(
                request, "Cuenta creada. Ya puedes iniciar sesión."
            )
            return redirect("bienestar:login")
        messages.error(request, "Revisa los campos marcados en rojo.")
    else:
        form = RegistroWebForm()
    return render(request, "bienestar/registro.html", {"form": form})


def login_vista(request):
    """Inicio de sesión con correo y contraseña."""
    if request.session.get("usuario_id"):
        return redirect("bienestar:panel")
    siguiente = request.GET.get("siguiente", "")
    if request.method == "POST":
        form = LoginForm(request.POST)
        siguiente = request.POST.get("siguiente", "")
        if form.is_valid():
            usuario = Usuario.objects.filter(
                correo=form.cleaned_data["correo"].lower()
            ).first()
            if usuario and usuario.verificar_contrasena(
                form.cleaned_data["contrasena"]
            ):
                iniciar_sesion(request, usuario)
                messages.success(request, f"Hola, {usuario.nombres}.")
                destino_seguro = url_has_allowed_host_and_scheme(
                    siguiente, allowed_hosts={request.get_host()}
                )
                if destino_seguro:
                    return redirect(siguiente)
                return redirect("bienestar:panel")
            messages.error(request, "Correo o contraseña incorrectos.")
        else:
            messages.error(request, "Revisa los campos marcados en rojo.")
    else:
        form = LoginForm()
    return render(
        request,
        "bienestar/login.html",
        {"form": form, "siguiente": siguiente},
    )


def logout_vista(request):
    """Cierra la sesión y vuelve al inicio."""
    cerrar_sesion(request)
    messages.success(request, "Cerraste tu sesión.")
    return redirect("bienestar:inicio")


@login_requerido
def panel(request):
    """Resumen del usuario: evaluaciones, diario y recomendaciones."""
    usuario = request.usuario
    evaluaciones = Evaluacion.objects.filter(usuario=usuario)
    contexto = {
        "evaluacion_hoy": evaluaciones.filter(
            fecha=timezone.localdate()
        ).first(),
        "ultimas_evaluaciones": evaluaciones[:5],
        "promedios": evaluaciones.aggregate(
            animo=Avg("animo"), ansiedad=Avg("ansiedad"), estres=Avg("estres")
        ),
        "total_entradas": EntradaDiario.objects.filter(
            usuario=usuario
        ).count(),
        "total_realizadas": ActividadRealizada.objects.filter(
            usuario=usuario
        ).count(),
        "recomendaciones": Recomendacion.objects.filter(
            usuario=usuario
        ).select_related("actividad")[:3],
    }
    return render(request, "bienestar/panel.html", contexto)


@login_requerido
def evaluacion(request):
    """Evaluación diaria: crea una por día y lista el historial."""
    usuario = request.usuario
    if request.method == "POST":
        form = EvaluacionForm(request.POST, usuario=usuario)
        if form.is_valid():
            nueva = form.save(commit=False)
            nueva.usuario = usuario
            nueva.save()
            generar_recomendaciones(nueva)
            messages.success(
                request, "Evaluación guardada. Gracias por contarlo."
            )
            return redirect("bienestar:evaluacion")
        messages.error(request, "Revisa los campos marcados en rojo.")
    else:
        form = EvaluacionForm(
            initial={"fecha": timezone.localdate()}, usuario=usuario
        )
    return render(
        request,
        "bienestar/evaluacion.html",
        {
            "form": form,
            "historial": Evaluacion.objects.filter(usuario=usuario)[:10],
        },
    )


@login_requerido
def diario(request):
    """Diario emocional: lista las entradas y crea una nueva (CRUD)."""
    usuario = request.usuario
    if request.method == "POST":
        form = EntradaDiarioForm(request.POST)
        if form.is_valid():
            entrada = form.save(commit=False)
            entrada.usuario = usuario
            entrada.save()
            messages.success(request, "Entrada guardada en tu diario.")
            return redirect("bienestar:diario")
        messages.error(request, "Revisa los campos marcados en rojo.")
    else:
        form = EntradaDiarioForm(initial={"fecha": timezone.localdate()})
    return render(
        request,
        "bienestar/diario.html",
        {
            "form": form,
            "entradas": EntradaDiario.objects.filter(usuario=usuario),
        },
    )


@login_requerido
def diario_editar(request, pk):
    """Edita una entrada del diario (solo si es del usuario)."""
    entrada = get_object_or_404(EntradaDiario, pk=pk, usuario=request.usuario)
    if request.method == "POST":
        form = EntradaDiarioForm(request.POST, instance=entrada)
        if form.is_valid():
            form.save()
            messages.success(request, "Entrada actualizada.")
            return redirect("bienestar:diario")
        messages.error(request, "Revisa los campos marcados en rojo.")
    else:
        form = EntradaDiarioForm(instance=entrada)
    return render(
        request,
        "bienestar/diario_editar.html",
        {"form": form, "entrada": entrada},
    )


@login_requerido
def diario_eliminar(request, pk):
    """Pide confirmación (GET) y elimina la entrada (POST)."""
    entrada = get_object_or_404(EntradaDiario, pk=pk, usuario=request.usuario)
    if request.method == "POST":
        entrada.delete()
        messages.success(request, "Entrada eliminada.")
        return redirect("bienestar:diario")
    return render(
        request,
        "bienestar/diario_confirmar_eliminar.html",
        {"entrada": entrada},
    )


@login_requerido
def actividades(request):
    """Catálogo de actividades con filtro por categoría."""
    categoria = request.GET.get("categoria", "")
    lista = Actividad.objects.annotate(
        veces=Count(
            "realizadas", filter=Q(realizadas__usuario=request.usuario)
        )
    )
    if categoria in dict(CATEGORIAS):
        lista = lista.filter(categoria=categoria)
    else:
        categoria = ""
    return render(
        request,
        "bienestar/actividades.html",
        {
            "actividades": lista,
            "categorias": [nombre for nombre, _ in CATEGORIAS],
            "categoria": categoria,
        },
    )


@login_requerido
@require_POST
def actividad_realizar(request, pk):
    """Marca una actividad como realizada hoy."""
    actividad = get_object_or_404(Actividad, pk=pk)
    ActividadRealizada.objects.create(
        usuario=request.usuario,
        actividad=actividad,
        fecha=timezone.localdate(),
    )
    messages.success(request, f"Marcaste «{actividad.titulo}» como realizada.")
    destino = redirect("bienestar:actividades")
    categoria = request.POST.get("categoria", "")
    if categoria in dict(CATEGORIAS):
        destino["Location"] += f"?categoria={categoria}"
    return destino


@login_requerido
def recomendaciones(request):
    """Lista las recomendaciones guardadas para el usuario."""
    lista = Recomendacion.objects.filter(
        usuario=request.usuario
    ).select_related("actividad")
    return render(
        request, "bienestar/recomendaciones.html", {"recomendaciones": lista}
    )
