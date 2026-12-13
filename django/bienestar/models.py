"""
MindCare - Modelos de la base de datos.

Reproducen las 6 tablas del modelo relacional (script sql/mindcare.sql):
usuario, evaluacion, actividad, actividad_realizada, entrada_diario y
recomendacion. Se agrega una tabla de apoyo, token, para la API.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import secrets

from django.contrib.auth.hashers import check_password, make_password
from django.core.validators import (
    MaxLengthValidator,
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.db.models import Q
from django.db.models.functions import Length
from django.db.models.lookups import GreaterThanOrEqual, LessThanOrEqual
from django.utils import timezone

from .validators import (
    validar_cedula,
    validar_fecha_nacimiento,
    validar_fecha_no_futura,
)

CATEGORIAS = [
    ("Respiración", "Respiración"),
    ("Mindfulness", "Mindfulness"),
    ("Journaling", "Journaling"),
]

EMOCIONES = [
    ("Feliz", "Feliz"),
    ("Tranquila", "Tranquila"),
    ("Neutral", "Neutral"),
    ("Ansiosa", "Ansiosa"),
    ("Triste", "Triste"),
]


class Usuario(models.Model):
    """
    Persona que usa MindCare (tabla usuario).

    Se usa un modelo propio y no AbstractUser porque la tabla del proyecto
    tiene solo los campos del modelo relacional. La contraseña nunca se
    guarda en texto plano: se guarda el hash que genera make_password y se
    compara con check_password. Así se parece al script SQL y es fácil de
    explicar.
    """

    nombres = models.CharField(max_length=60)
    apellidos = models.CharField(max_length=60)
    cedula = models.CharField(
        max_length=15, unique=True, validators=[validar_cedula]
    )
    fecha_nacimiento = models.DateField(validators=[validar_fecha_nacimiento])
    correo = models.EmailField(max_length=120, unique=True)
    contrasena = models.CharField(max_length=255)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "usuario"
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        constraints = [
            models.CheckConstraint(
                condition=Q(GreaterThanOrEqual(Length("cedula"), 6))
                & Q(LessThanOrEqual(Length("cedula"), 15)),
                name="chk_usuario_cedula_longitud",
            ),
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellidos} ({self.correo})"

    def set_contrasena(self, contrasena_plana):
        """Guarda el hash de la contraseña (nunca el texto plano)."""
        self.contrasena = make_password(contrasena_plana)

    def verificar_contrasena(self, contrasena_plana):
        """Devuelve True si la contraseña coincide con el hash guardado."""
        return check_password(contrasena_plana, self.contrasena)


class Evaluacion(models.Model):
    """Autoevaluación diaria de ánimo, ansiedad y estrés (escala 0 a 10)."""

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column="id_usuario",
        related_name="evaluaciones",
    )
    fecha = models.DateField(validators=[validar_fecha_no_futura])
    animo = models.SmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    ansiedad = models.SmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    estres = models.SmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    nota = models.TextField(
        null=True, blank=True, validators=[MaxLengthValidator(1000)]
    )

    class Meta:
        db_table = "evaluacion"
        verbose_name = "evaluación"
        verbose_name_plural = "evaluaciones"
        ordering = ["-fecha", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(animo__gte=0, animo__lte=10),
                name="chk_eval_animo",
            ),
            models.CheckConstraint(
                condition=Q(ansiedad__gte=0, ansiedad__lte=10),
                name="chk_eval_ansiedad",
            ),
            models.CheckConstraint(
                condition=Q(estres__gte=0, estres__lte=10),
                name="chk_eval_estres",
            ),
            # Una sola evaluación por usuario y por día.
            models.UniqueConstraint(
                fields=["usuario", "fecha"], name="uq_eval_usuario_fecha"
            ),
        ]

    def __str__(self):
        return f"Evaluación {self.fecha} de {self.usuario_id}"


class Actividad(models.Model):
    """Ejercicio de bienestar del catálogo (respiración, mindfulness...)."""

    titulo = models.CharField(max_length=80, unique=True)
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    duracion = models.SmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(60)],
        help_text="Duración en minutos (de 1 a 60).",
    )
    descripcion = models.TextField()

    class Meta:
        db_table = "actividad"
        verbose_name = "actividad"
        verbose_name_plural = "actividades"
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    categoria__in=["Respiración", "Mindfulness", "Journaling"]
                ),
                name="chk_act_categoria",
            ),
            models.CheckConstraint(
                condition=Q(duracion__gte=1, duracion__lte=60),
                name="chk_act_duracion",
            ),
        ]

    def __str__(self):
        return self.titulo


class ActividadRealizada(models.Model):
    """
    Actividad que un usuario marcó como hecha (tabla actividad_realizada).

    Resuelve la relación muchos a muchos entre usuario y actividad. Si se
    intenta borrar una actividad que ya fue realizada, PROTECT lo impide
    (en el SQL era ON DELETE RESTRICT).
    """

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column="id_usuario",
        related_name="actividades_realizadas",
    )
    actividad = models.ForeignKey(
        Actividad,
        on_delete=models.PROTECT,
        db_column="id_actividad",
        related_name="realizadas",
    )
    fecha = models.DateField(validators=[validar_fecha_no_futura])

    class Meta:
        db_table = "actividad_realizada"
        verbose_name = "actividad realizada"
        verbose_name_plural = "actividades realizadas"
        ordering = ["-fecha", "-id"]
        indexes = [
            models.Index(
                fields=["usuario", "fecha"], name="idx_real_usuario_fecha"
            ),
        ]

    def __str__(self):
        return f"{self.actividad} el {self.fecha}"


class EntradaDiario(models.Model):
    """Entrada del diario emocional: la emoción del día y un texto libre."""

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column="id_usuario",
        related_name="entradas",
    )
    fecha = models.DateField(validators=[validar_fecha_no_futura])
    emocion = models.CharField(max_length=10, choices=EMOCIONES)
    texto = models.TextField(validators=[MaxLengthValidator(2000)])

    class Meta:
        db_table = "entrada_diario"
        verbose_name = "entrada del diario"
        verbose_name_plural = "entradas del diario"
        ordering = ["-fecha", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    emocion__in=[
                        "Feliz",
                        "Tranquila",
                        "Neutral",
                        "Ansiosa",
                        "Triste",
                    ]
                ),
                name="chk_diario_emocion",
            ),
        ]
        indexes = [
            models.Index(
                fields=["usuario", "fecha"], name="idx_diario_usuario_fecha"
            ),
        ]

    def __str__(self):
        return f"{self.fecha} - {self.emocion}"


class Recomendacion(models.Model):
    """Actividad sugerida a un usuario, con el motivo de la sugerencia."""

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        db_column="id_usuario",
        related_name="recomendaciones",
    )
    actividad = models.ForeignKey(
        Actividad,
        on_delete=models.PROTECT,
        db_column="id_actividad",
        related_name="recomendaciones",
    )
    fecha = models.DateField()
    motivo = models.CharField(max_length=200)

    class Meta:
        db_table = "recomendacion"
        verbose_name = "recomendación"
        verbose_name_plural = "recomendaciones"
        ordering = ["-fecha", "-id"]

    def __str__(self):
        return f"{self.actividad} para {self.usuario_id}"


class Token(models.Model):
    """
    Token de acceso de la API (tabla de apoyo, no está en el modelo SQL).

    Al iniciar sesión por la API se crea un token aleatorio que el cliente
    envía en la cabecera "Authorization: Token <clave>". Cerrar sesión
    borra el token.
    """

    clave = models.CharField(max_length=40, primary_key=True)
    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name="tokens"
    )
    creado = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "token"
        verbose_name = "token"
        verbose_name_plural = "tokens"

    def __str__(self):
        return f"Token de {self.usuario_id}"

    @classmethod
    def crear_para(cls, usuario):
        """Genera un token nuevo (40 caracteres hexadecimales)."""
        return cls.objects.create(clave=secrets.token_hex(20), usuario=usuario)
