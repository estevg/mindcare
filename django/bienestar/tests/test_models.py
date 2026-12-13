"""
MindCare - Pruebas de los modelos y sus restricciones.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import datetime

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from bienestar.models import (
    Actividad,
    ActividadRealizada,
    EntradaDiario,
    Evaluacion,
    Recomendacion,
    Token,
    Usuario,
)

from .base import CONTRASENA, crear_actividades, crear_usuario, dias_atras, hoy


class UsuarioModeloTests(TestCase):
    def test_contrasena_se_guarda_como_hash(self):
        usuario = crear_usuario()
        self.assertNotEqual(usuario.contrasena, CONTRASENA)
        self.assertTrue(usuario.contrasena.startswith("pbkdf2_"))

    def test_verificar_contrasena(self):
        usuario = crear_usuario()
        self.assertTrue(usuario.verificar_contrasena(CONTRASENA))
        self.assertFalse(usuario.verificar_contrasena("otra-clave"))

    def test_correo_unico(self):
        crear_usuario()
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear_usuario(cedula="1099999999")

    def test_cedula_unica(self):
        crear_usuario()
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear_usuario(correo="otra@correo.com")

    def test_cedula_solo_digitos(self):
        usuario = crear_usuario(cedula="12ab56")
        with self.assertRaises(ValidationError) as ctx:
            usuario.full_clean()
        self.assertIn("cedula", ctx.exception.message_dict)

    def test_cedula_demasiado_corta_la_rechaza_la_base_de_datos(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            crear_usuario(cedula="123")

    def test_fecha_nacimiento_futura_invalida(self):
        usuario = crear_usuario()
        usuario.fecha_nacimiento = hoy() + datetime.timedelta(days=1)
        with self.assertRaises(ValidationError):
            usuario.full_clean()

    def test_str(self):
        self.assertIn("ana@correo.com", str(crear_usuario()))


class EvaluacionModeloTests(TestCase):
    def setUp(self):
        self.usuario = crear_usuario()

    def crear(self, **datos):
        base = {
            "usuario": self.usuario,
            "fecha": hoy(),
            "animo": 5,
            "ansiedad": 5,
            "estres": 5,
        }
        base.update(datos)
        return Evaluacion.objects.create(**base)

    def test_rango_valido_en_los_limites(self):
        self.crear(fecha=dias_atras(1), animo=0, ansiedad=10, estres=0)
        self.assertEqual(Evaluacion.objects.count(), 1)

    def test_valor_mayor_a_10_lo_rechaza_la_base_de_datos(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.crear(animo=11)

    def test_valor_negativo_lo_rechaza_la_base_de_datos(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.crear(estres=-1)

    def test_validadores_de_rango(self):
        evaluacion = Evaluacion(
            usuario=self.usuario, fecha=hoy(), animo=11, ansiedad=-2, estres=5
        )
        with self.assertRaises(ValidationError) as ctx:
            evaluacion.full_clean()
        errores = ctx.exception.message_dict
        self.assertIn("animo", errores)
        self.assertIn("ansiedad", errores)

    def test_una_evaluacion_por_usuario_y_dia(self):
        self.crear()
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.crear()

    def test_otro_usuario_puede_evaluar_el_mismo_dia(self):
        self.crear()
        otro = crear_usuario("otro@correo.com", "1055555555")
        self.crear(usuario=otro)
        self.assertEqual(Evaluacion.objects.count(), 2)

    def test_fecha_futura_invalida(self):
        evaluacion = Evaluacion(
            usuario=self.usuario,
            fecha=hoy() + datetime.timedelta(days=2),
            animo=5,
            ansiedad=5,
            estres=5,
        )
        with self.assertRaises(ValidationError):
            evaluacion.full_clean()

    def test_borrar_usuario_borra_sus_evaluaciones(self):
        self.crear()
        self.usuario.delete()
        self.assertEqual(Evaluacion.objects.count(), 0)


class ActividadModeloTests(TestCase):
    def test_categoria_invalida_la_rechaza_la_base_de_datos(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Actividad.objects.create(
                titulo="X", categoria="Yoga", duracion=5, descripcion="d"
            )

    def test_duracion_fuera_de_rango(self):
        for duracion in (0, 61):
            with self.assertRaises(IntegrityError), transaction.atomic():
                Actividad.objects.create(
                    titulo=f"T{duracion}",
                    categoria="Mindfulness",
                    duracion=duracion,
                    descripcion="d",
                )

    def test_validadores_de_duracion(self):
        actividad = Actividad(
            titulo="X", categoria="Journaling", duracion=90, descripcion="d"
        )
        with self.assertRaises(ValidationError) as ctx:
            actividad.full_clean()
        self.assertIn("duracion", ctx.exception.message_dict)

    def test_titulo_unico(self):
        crear_actividades()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Actividad.objects.create(
                titulo="Escaneo corporal",
                categoria="Mindfulness",
                duracion=5,
                descripcion="d",
            )

    def test_no_se_borra_una_actividad_realizada(self):
        crear_actividades()
        usuario = crear_usuario()
        actividad = Actividad.objects.first()
        ActividadRealizada.objects.create(
            usuario=usuario, actividad=actividad, fecha=hoy()
        )
        with self.assertRaises(ProtectedError):
            actividad.delete()

    def test_no_se_borra_una_actividad_recomendada(self):
        crear_actividades()
        usuario = crear_usuario()
        actividad = Actividad.objects.first()
        Recomendacion.objects.create(
            usuario=usuario, actividad=actividad, fecha=hoy(), motivo="m"
        )
        with self.assertRaises(ProtectedError):
            actividad.delete()


class EntradaDiarioModeloTests(TestCase):
    def test_emocion_invalida_la_rechaza_la_base_de_datos(self):
        usuario = crear_usuario()
        with self.assertRaises(IntegrityError), transaction.atomic():
            EntradaDiario.objects.create(
                usuario=usuario, fecha=hoy(), emocion="Furiosa", texto="x"
            )

    def test_texto_largo_invalido(self):
        usuario = crear_usuario()
        entrada = EntradaDiario(
            usuario=usuario, fecha=hoy(), emocion="Feliz", texto="a" * 2001
        )
        with self.assertRaises(ValidationError) as ctx:
            entrada.full_clean()
        self.assertIn("texto", ctx.exception.message_dict)

    def test_borrar_usuario_borra_su_diario(self):
        usuario = crear_usuario()
        EntradaDiario.objects.create(
            usuario=usuario, fecha=hoy(), emocion="Feliz", texto="Hola"
        )
        usuario.delete()
        self.assertEqual(EntradaDiario.objects.count(), 0)


class TokenModeloTests(TestCase):
    def test_crear_token(self):
        usuario = crear_usuario()
        token = Token.crear_para(usuario)
        self.assertEqual(len(token.clave), 40)
        self.assertEqual(Token.objects.get(clave=token.clave).usuario, usuario)

    def test_tablas_del_modelo_relacional(self):
        tablas = {
            Usuario._meta.db_table,
            Evaluacion._meta.db_table,
            Actividad._meta.db_table,
            ActividadRealizada._meta.db_table,
            EntradaDiario._meta.db_table,
            Recomendacion._meta.db_table,
        }
        self.assertEqual(
            tablas,
            {
                "usuario",
                "evaluacion",
                "actividad",
                "actividad_realizada",
                "entrada_diario",
                "recomendacion",
            },
        )
