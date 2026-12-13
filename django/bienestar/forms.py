"""
MindCare - Formularios.

Los mismos formularios validan las páginas web y la API JSON, así las
reglas (rangos, fechas, longitudes, cédula y correo) viven en un solo
lugar.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

from django import forms
from django.utils import timezone

from .models import Actividad, EntradaDiario, Evaluacion, Usuario
from .validators import (
    validar_cedula,
    validar_fecha_nacimiento,
    validar_fecha_no_futura,
)

FORMATO_FECHA = "%Y-%m-%d"


class EstiloMindCareMixin:
    """
    Aplica las clases CSS de MindCare a cada campo y marca los campos con
    error. Además fuerza el formato de fecha AAAA-MM-DD.
    """

    def _aplicar_estilo(self):
        # Primero se fija el formato de fecha en todos los campos y solo
        # después se consultan los errores (eso dispara la validación).
        for campo in self.fields.values():
            if isinstance(campo, forms.DateField):
                campo.input_formats = [FORMATO_FECHA]
        for nombre, campo in self.fields.items():
            clases = "mc-input"
            if self.is_bound and nombre in self.errors:
                clases += " is-invalid"
            campo.widget.attrs["class"] = clases


class RegistroForm(EstiloMindCareMixin, forms.Form):
    """Registro de un usuario nuevo (se usa en la web y en la API)."""

    nombres = forms.CharField(
        max_length=60,
        label="Nombres",
        error_messages={"required": "Escribe tus nombres."},
    )
    apellidos = forms.CharField(
        max_length=60,
        label="Apellidos",
        error_messages={"required": "Escribe tus apellidos."},
    )
    cedula = forms.CharField(
        max_length=15,
        label="Cédula",
        validators=[validar_cedula],
        error_messages={"required": "Escribe tu cédula."},
    )
    fecha_nacimiento = forms.DateField(
        label="Fecha de nacimiento",
        validators=[validar_fecha_nacimiento],
        widget=forms.DateInput(attrs={"type": "date"}, format=FORMATO_FECHA),
        error_messages={
            "required": "Escribe tu fecha de nacimiento.",
            "invalid": "Escribe la fecha con el formato AAAA-MM-DD.",
        },
    )
    correo = forms.EmailField(
        max_length=120,
        label="Correo electrónico",
        error_messages={
            "required": "Escribe tu correo.",
            "invalid": "Escribe un correo válido, por ejemplo "
            "nombre@correo.com.",
        },
    )
    contrasena = forms.CharField(
        min_length=8,
        max_length=128,
        label="Contraseña",
        widget=forms.PasswordInput,
        error_messages={"required": "Escribe una contraseña."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_estilo()

    def clean_correo(self):
        """El correo se guarda en minúsculas y no puede repetirse."""
        correo = self.cleaned_data["correo"].lower()
        if Usuario.objects.filter(correo=correo).exists():
            raise forms.ValidationError("Ya existe una cuenta con ese correo.")
        return correo

    def clean_cedula(self):
        """La cédula no puede repetirse."""
        cedula = self.cleaned_data["cedula"]
        if Usuario.objects.filter(cedula=cedula).exists():
            raise forms.ValidationError("Ya existe una cuenta con esa cédula.")
        return cedula

    def guardar(self):
        """Crea el usuario con la contraseña ya convertida en hash."""
        datos = self.cleaned_data
        usuario = Usuario(
            nombres=datos["nombres"],
            apellidos=datos["apellidos"],
            cedula=datos["cedula"],
            fecha_nacimiento=datos["fecha_nacimiento"],
            correo=datos["correo"],
        )
        usuario.set_contrasena(datos["contrasena"])
        usuario.save()
        return usuario


class RegistroWebForm(RegistroForm):
    """Registro web: pide escribir dos veces la contraseña."""

    confirmar = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput,
        error_messages={"required": "Repite la contraseña."},
    )

    def clean(self):
        datos = super().clean()
        clave = datos.get("contrasena")
        confirmar = datos.get("confirmar")
        if clave and confirmar and clave != confirmar:
            self.add_error("confirmar", "Las contraseñas no coinciden.")
        return datos


class LoginForm(EstiloMindCareMixin, forms.Form):
    """Inicio de sesión con correo y contraseña."""

    correo = forms.EmailField(
        label="Correo electrónico",
        error_messages={
            "required": "Escribe tu correo.",
            "invalid": "Escribe un correo válido.",
        },
    )
    contrasena = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput,
        error_messages={"required": "Escribe tu contraseña."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_estilo()


class EvaluacionForm(EstiloMindCareMixin, forms.ModelForm):
    """
    Evaluación diaria. Recibe el usuario para comprobar que no tenga ya
    otra evaluación en la misma fecha (una por día).
    """

    class Meta:
        model = Evaluacion
        fields = ["fecha", "animo", "ansiedad", "estres", "nota"]
        labels = {
            "fecha": "Fecha",
            "animo": "Ánimo (0 a 10)",
            "ansiedad": "Ansiedad (0 a 10)",
            "estres": "Estrés (0 a 10)",
            "nota": "Nota (opcional)",
        }
        widgets = {
            "fecha": forms.DateInput(
                attrs={"type": "date"}, format=FORMATO_FECHA
            ),
            "animo": forms.NumberInput(attrs={"min": 0, "max": 10}),
            "ansiedad": forms.NumberInput(attrs={"min": 0, "max": 10}),
            "estres": forms.NumberInput(attrs={"min": 0, "max": 10}),
            "nota": forms.Textarea(attrs={"rows": 3, "maxlength": 1000}),
        }
        error_messages = {
            "fecha": {
                "required": "Elige la fecha.",
                "invalid": "Escribe la fecha con el formato AAAA-MM-DD.",
            },
            "animo": {"invalid": "El ánimo debe ser un número entero."},
            "ansiedad": {"invalid": "La ansiedad debe ser un número entero."},
            "estres": {"invalid": "El estrés debe ser un número entero."},
        }

    def __init__(self, *args, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario
        for nombre in ("animo", "ansiedad", "estres"):
            self.fields[nombre].error_messages["required"] = (
                "Este valor es obligatorio (de 0 a 10)."
            )
        self._aplicar_estilo()

    def clean_nota(self):
        """Una nota vacía se guarda como NULL, como en el script SQL."""
        return self.cleaned_data.get("nota") or None

    def clean_fecha(self):
        """Comprueba la regla de una evaluación por usuario y día."""
        fecha = self.cleaned_data["fecha"]
        if self.usuario is not None:
            repetidas = Evaluacion.objects.filter(
                usuario=self.usuario, fecha=fecha
            ).exclude(pk=self.instance.pk)
            if repetidas.exists():
                raise forms.ValidationError(
                    "Ya registraste una evaluación para esa fecha."
                )
        return fecha


class EntradaDiarioForm(EstiloMindCareMixin, forms.ModelForm):
    """Crear o editar una entrada del diario emocional."""

    class Meta:
        model = EntradaDiario
        fields = ["fecha", "emocion", "texto"]
        labels = {
            "fecha": "Fecha",
            "emocion": "¿Cómo te sientes?",
            "texto": "Escribe lo que quieras recordar",
        }
        widgets = {
            "fecha": forms.DateInput(
                attrs={"type": "date"}, format=FORMATO_FECHA
            ),
            "emocion": forms.Select(),
            "texto": forms.Textarea(attrs={"rows": 5, "maxlength": 2000}),
        }
        error_messages = {
            "fecha": {
                "required": "Elige la fecha.",
                "invalid": "Escribe la fecha con el formato AAAA-MM-DD.",
            },
            "emocion": {
                "required": "Elige cómo te sientes.",
                "invalid_choice": "Elige una emoción de la lista: Feliz, "
                "Tranquila, Neutral, Ansiosa o Triste.",
            },
            "texto": {"required": "Escribe tu entrada."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_estilo()


class ActividadRealizadaForm(EstiloMindCareMixin, forms.Form):
    """Fecha opcional al marcar una actividad como realizada (API)."""

    fecha = forms.DateField(
        required=False,
        validators=[validar_fecha_no_futura],
        error_messages={"invalid": "Escribe la fecha como AAAA-MM-DD."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._aplicar_estilo()

    def clean_fecha(self):
        return self.cleaned_data.get("fecha") or timezone.localdate()


class FiltroCategoriaForm(forms.Form):
    """Valida el filtro ?categoria= de la lista de actividades."""

    categoria = forms.ChoiceField(
        choices=Actividad._meta.get_field("categoria").choices,
        required=False,
        error_messages={
            "invalid_choice": "La categoría debe ser Respiración, "
            "Mindfulness o Journaling."
        },
    )
