"""
MindCare - Pruebas de los formularios (validaciones en español).

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import datetime

from django.test import TestCase

from bienestar.forms import (
    EntradaDiarioForm,
    EvaluacionForm,
    FiltroCategoriaForm,
    RegistroForm,
    RegistroWebForm,
)
from bienestar.models import Evaluacion

from .base import CONTRASENA, crear_usuario, hoy


def datos_registro(**cambios):
    datos = {
        "nombres": "Laura",
        "apellidos": "Gómez Díaz",
        "cedula": "1045678123",
        "fecha_nacimiento": "2001-03-14",
        "correo": "Laura@Correo.com",
        "contrasena": CONTRASENA,
    }
    datos.update(cambios)
    return datos


class RegistroFormTests(TestCase):
    def test_datos_validos(self):
        form = RegistroForm(datos_registro())
        self.assertTrue(form.is_valid(), form.errors)

    def test_correo_se_guarda_en_minusculas(self):
        form = RegistroForm(datos_registro())
        form.is_valid()
        self.assertEqual(form.cleaned_data["correo"], "laura@correo.com")

    def test_guardar_crea_usuario_con_hash(self):
        form = RegistroForm(datos_registro())
        form.is_valid()
        usuario = form.guardar()
        self.assertTrue(usuario.verificar_contrasena(CONTRASENA))
        self.assertNotEqual(usuario.contrasena, CONTRASENA)

    def test_correo_invalido(self):
        form = RegistroForm(datos_registro(correo="sin-arroba"))
        self.assertFalse(form.is_valid())
        self.assertIn("correo válido", form.errors["correo"][0])

    def test_correo_repetido(self):
        crear_usuario("laura@correo.com", "1000000001")
        form = RegistroForm(datos_registro())
        self.assertFalse(form.is_valid())
        self.assertIn(
            "Ya existe una cuenta con ese correo", form.errors["correo"][0]
        )

    def test_cedula_con_letras(self):
        form = RegistroForm(datos_registro(cedula="10A5678123"))
        self.assertFalse(form.is_valid())
        self.assertIn("cedula", form.errors)

    def test_cedula_con_puntos(self):
        form = RegistroForm(datos_registro(cedula="1.045.678"))
        self.assertFalse(form.is_valid())
        self.assertIn("cedula", form.errors)

    def test_cedula_corta(self):
        form = RegistroForm(datos_registro(cedula="12345"))
        self.assertFalse(form.is_valid())
        self.assertIn("6 y 15", form.errors["cedula"][0])

    def test_cedula_repetida(self):
        crear_usuario("otra@correo.com", "1045678123")
        form = RegistroForm(datos_registro())
        self.assertFalse(form.is_valid())
        self.assertIn("cedula", form.errors)

    def test_fecha_nacimiento_futura(self):
        manana = (hoy() + datetime.timedelta(days=1)).isoformat()
        form = RegistroForm(datos_registro(fecha_nacimiento=manana))
        self.assertFalse(form.is_valid())
        self.assertIn("futura", form.errors["fecha_nacimiento"][0])

    def test_fecha_con_formato_incorrecto(self):
        form = RegistroForm(datos_registro(fecha_nacimiento="14/03/2001"))
        self.assertFalse(form.is_valid())
        self.assertIn("AAAA-MM-DD", form.errors["fecha_nacimiento"][0])

    def test_contrasena_corta(self):
        form = RegistroForm(datos_registro(contrasena="abc123"))
        self.assertFalse(form.is_valid())
        self.assertIn("contrasena", form.errors)

    def test_nombres_demasiado_largos(self):
        form = RegistroForm(datos_registro(nombres="a" * 61))
        self.assertFalse(form.is_valid())
        self.assertIn("nombres", form.errors)

    def test_campos_obligatorios(self):
        form = RegistroForm({})
        self.assertFalse(form.is_valid())
        for campo in (
            "nombres",
            "apellidos",
            "cedula",
            "fecha_nacimiento",
            "correo",
            "contrasena",
        ):
            self.assertIn(campo, form.errors)

    def test_caracteres_especiales_en_nombres_son_validos(self):
        form = RegistroForm(
            datos_registro(nombres="María José", apellidos="O'Brien <b>Ñ</b>")
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_registro_web_confirmacion_distinta(self):
        datos = datos_registro(confirmar="otra-cosa-distinta")
        form = RegistroWebForm(datos)
        self.assertFalse(form.is_valid())
        self.assertIn("no coinciden", form.errors["confirmar"][0])


class EvaluacionFormTests(TestCase):
    def setUp(self):
        self.usuario = crear_usuario()

    def datos(self, **cambios):
        datos = {
            "fecha": hoy().isoformat(),
            "animo": "6",
            "ansiedad": "4",
            "estres": "5",
            "nota": "Un día tranquilo",
        }
        datos.update(cambios)
        return datos

    def form(self, **cambios):
        return EvaluacionForm(self.datos(**cambios), usuario=self.usuario)

    def test_datos_validos(self):
        self.assertTrue(self.form().is_valid())

    def test_limites_validos(self):
        self.assertTrue(self.form(animo="0", ansiedad="10").is_valid())

    def test_numero_fuera_de_rango(self):
        for campo, valor in (
            ("animo", "11"),
            ("ansiedad", "-1"),
            ("estres", "99"),
        ):
            form = self.form(**{campo: valor})
            self.assertFalse(form.is_valid(), campo)
            self.assertIn(campo, form.errors)

    def test_numero_no_entero(self):
        form = self.form(animo="abc")
        self.assertFalse(form.is_valid())
        self.assertIn("número entero", form.errors["animo"][0])

    def test_numero_obligatorio(self):
        form = self.form(estres="")
        self.assertFalse(form.is_valid())
        self.assertIn("obligatorio", form.errors["estres"][0])

    def test_fecha_futura(self):
        manana = (hoy() + datetime.timedelta(days=1)).isoformat()
        form = self.form(fecha=manana)
        self.assertFalse(form.is_valid())
        self.assertIn("futura", form.errors["fecha"][0])

    def test_fecha_invalida(self):
        form = self.form(fecha="2026-13-45")
        self.assertFalse(form.is_valid())
        self.assertIn("AAAA-MM-DD", form.errors["fecha"][0])

    def test_nota_demasiado_larga(self):
        form = self.form(nota="x" * 1001)
        self.assertFalse(form.is_valid())
        self.assertIn("nota", form.errors)

    def test_nota_con_caracteres_especiales(self):
        form = self.form(nota="<script>alert('x')</script> & \"comillas\"")
        self.assertTrue(form.is_valid())

    def test_nota_vacia_queda_como_none(self):
        form = self.form(nota="")
        form.is_valid()
        self.assertIsNone(form.cleaned_data["nota"])

    def test_una_por_dia(self):
        Evaluacion.objects.create(
            usuario=self.usuario, fecha=hoy(), animo=1, ansiedad=1, estres=1
        )
        form = self.form()
        self.assertFalse(form.is_valid())
        self.assertIn("Ya registraste", form.errors["fecha"][0])

    def test_editar_la_misma_evaluacion_no_choca_consigo_misma(self):
        existente = Evaluacion.objects.create(
            usuario=self.usuario, fecha=hoy(), animo=1, ansiedad=1, estres=1
        )
        form = EvaluacionForm(
            self.datos(), instance=existente, usuario=self.usuario
        )
        self.assertTrue(form.is_valid(), form.errors)


class EntradaDiarioFormTests(TestCase):
    def datos(self, **cambios):
        datos = {
            "fecha": hoy().isoformat(),
            "emocion": "Feliz",
            "texto": "Hoy me sentí bien.",
        }
        datos.update(cambios)
        return datos

    def test_datos_validos(self):
        self.assertTrue(EntradaDiarioForm(self.datos()).is_valid())

    def test_emocion_invalida(self):
        form = EntradaDiarioForm(self.datos(emocion="Furiosa"))
        self.assertFalse(form.is_valid())
        self.assertIn("emocion", form.errors)

    def test_texto_obligatorio(self):
        form = EntradaDiarioForm(self.datos(texto="   "))
        self.assertFalse(form.is_valid())
        self.assertIn("Escribe tu entrada", form.errors["texto"][0])

    def test_texto_demasiado_largo(self):
        form = EntradaDiarioForm(self.datos(texto="x" * 2001))
        self.assertFalse(form.is_valid())
        self.assertIn("texto", form.errors)

    def test_fecha_futura(self):
        manana = (hoy() + datetime.timedelta(days=1)).isoformat()
        form = EntradaDiarioForm(self.datos(fecha=manana))
        self.assertFalse(form.is_valid())
        self.assertIn("futura", form.errors["fecha"][0])

    def test_caracteres_especiales_permitidos(self):
        texto = "<b>Hola</b> & ¿cómo estás? 'ñandú' \"ok\""
        form = EntradaDiarioForm(self.datos(texto=texto))
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["texto"], texto)


class FiltroCategoriaFormTests(TestCase):
    def test_categoria_valida_y_vacia(self):
        self.assertTrue(
            FiltroCategoriaForm({"categoria": "Mindfulness"}).is_valid()
        )
        self.assertTrue(FiltroCategoriaForm({}).is_valid())

    def test_categoria_invalida(self):
        form = FiltroCategoriaForm({"categoria": "Yoga"})
        self.assertFalse(form.is_valid())
        self.assertIn("categoria", form.errors)
