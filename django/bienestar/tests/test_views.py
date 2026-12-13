"""
MindCare - Pruebas de las páginas web (GET, POST y login requerido).

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import datetime

from django.test import TestCase
from django.urls import reverse

from bienestar.models import (
    Actividad,
    ActividadRealizada,
    EntradaDiario,
    Evaluacion,
    Recomendacion,
    Usuario,
)

from .base import (
    CONTRASENA,
    crear_actividades,
    crear_usuario,
    dias_atras,
    hoy,
)

PAGINAS_PRIVADAS = [
    "bienestar:panel",
    "bienestar:evaluacion",
    "bienestar:diario",
    "bienestar:actividades",
    "bienestar:recomendaciones",
]


class PaginasPublicasTests(TestCase):
    def test_inicio(self):
        respuesta = self.client.get(reverse("bienestar:inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Tu entrenador emocional diario")

    def test_login_y_registro_se_muestran(self):
        for nombre in ("bienestar:login", "bienestar:registro"):
            respuesta = self.client.get(reverse(nombre))
            self.assertEqual(respuesta.status_code, 200)

    def test_paginas_privadas_exigen_login(self):
        for nombre in PAGINAS_PRIVADAS:
            respuesta = self.client.get(reverse(nombre))
            self.assertEqual(respuesta.status_code, 302, nombre)
            self.assertIn(reverse("bienestar:login"), respuesta.url)

    def test_post_privado_sin_login_no_guarda(self):
        self.client.post(
            reverse("bienestar:diario"),
            {"fecha": hoy().isoformat(), "emocion": "Feliz", "texto": "x"},
        )
        self.assertEqual(EntradaDiario.objects.count(), 0)


class RegistroLoginWebTests(TestCase):
    datos = {
        "nombres": "Laura",
        "apellidos": "Gómez",
        "cedula": "1045678123",
        "fecha_nacimiento": "2001-03-14",
        "correo": "laura@correo.com",
        "contrasena": CONTRASENA,
        "confirmar": CONTRASENA,
    }

    def test_registro_crea_usuario_y_redirige_al_login(self):
        respuesta = self.client.post(reverse("bienestar:registro"), self.datos)
        self.assertRedirects(respuesta, reverse("bienestar:login"))
        usuario = Usuario.objects.get(correo="laura@correo.com")
        self.assertTrue(usuario.verificar_contrasena(CONTRASENA))

    def test_registro_con_errores_muestra_mensajes(self):
        datos = dict(self.datos, cedula="abc", correo="mal")
        respuesta = self.client.post(reverse("bienestar:registro"), datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "La cédula debe tener entre 6 y 15")
        self.assertContains(respuesta, "Escribe un correo válido")
        self.assertEqual(Usuario.objects.count(), 0)

    def test_login_correcto(self):
        crear_usuario()
        respuesta = self.client.post(
            reverse("bienestar:login"),
            {"correo": "ana@correo.com", "contrasena": CONTRASENA},
        )
        self.assertRedirects(respuesta, reverse("bienestar:panel"))

    def test_login_incorrecto(self):
        crear_usuario()
        respuesta = self.client.post(
            reverse("bienestar:login"),
            {"correo": "ana@correo.com", "contrasena": "mala-clave"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Correo o contraseña incorrectos")

    def test_login_vuelve_a_la_pagina_pedida(self):
        crear_usuario()
        respuesta = self.client.post(
            reverse("bienestar:login"),
            {
                "correo": "ana@correo.com",
                "contrasena": CONTRASENA,
                "siguiente": reverse("bienestar:diario"),
            },
        )
        self.assertRedirects(respuesta, reverse("bienestar:diario"))

    def test_login_no_redirige_a_sitios_externos(self):
        crear_usuario()
        respuesta = self.client.post(
            reverse("bienestar:login"),
            {
                "correo": "ana@correo.com",
                "contrasena": CONTRASENA,
                "siguiente": "https://sitio-malo.example/",
            },
        )
        self.assertRedirects(respuesta, reverse("bienestar:panel"))

    def test_logout(self):
        crear_usuario()
        self.client.post(
            reverse("bienestar:login"),
            {"correo": "ana@correo.com", "contrasena": CONTRASENA},
        )
        self.client.get(reverse("bienestar:logout"))
        respuesta = self.client.get(reverse("bienestar:panel"))
        self.assertEqual(respuesta.status_code, 302)


class VistasConSesionTests(TestCase):
    def setUp(self):
        crear_actividades()
        self.usuario = crear_usuario()
        self.client.post(
            reverse("bienestar:login"),
            {"correo": "ana@correo.com", "contrasena": CONTRASENA},
        )

    def test_paginas_privadas_responden_200(self):
        for nombre in PAGINAS_PRIVADAS:
            respuesta = self.client.get(reverse(nombre))
            self.assertEqual(respuesta.status_code, 200, nombre)

    def test_panel_saluda_al_usuario(self):
        respuesta = self.client.get(reverse("bienestar:panel"))
        self.assertContains(respuesta, "Hola, Ana")

    # --- Evaluación diaria ---
    def datos_evaluacion(self, **cambios):
        datos = {
            "fecha": hoy().isoformat(),
            "animo": "6",
            "ansiedad": "4",
            "estres": "5",
            "nota": "",
        }
        datos.update(cambios)
        return datos

    def test_evaluacion_se_guarda(self):
        respuesta = self.client.post(
            reverse("bienestar:evaluacion"), self.datos_evaluacion()
        )
        self.assertRedirects(respuesta, reverse("bienestar:evaluacion"))
        self.assertEqual(
            Evaluacion.objects.filter(usuario=self.usuario).count(), 1
        )

    def test_evaluacion_repetida_el_mismo_dia(self):
        self.client.post(
            reverse("bienestar:evaluacion"), self.datos_evaluacion()
        )
        respuesta = self.client.post(
            reverse("bienestar:evaluacion"), self.datos_evaluacion()
        )
        self.assertContains(respuesta, "Ya registraste una evaluación")
        self.assertEqual(Evaluacion.objects.count(), 1)

    def test_evaluacion_fuera_de_rango_muestra_error(self):
        respuesta = self.client.post(
            reverse("bienestar:evaluacion"), self.datos_evaluacion(animo="15")
        )
        self.assertContains(respuesta, "menor o igual a 10")
        self.assertEqual(Evaluacion.objects.count(), 0)

    def test_evaluacion_con_fecha_futura(self):
        manana = (hoy() + datetime.timedelta(days=1)).isoformat()
        respuesta = self.client.post(
            reverse("bienestar:evaluacion"),
            self.datos_evaluacion(fecha=manana),
        )
        self.assertContains(respuesta, "La fecha no puede ser futura")

    def test_evaluacion_alta_genera_recomendacion_de_respiracion(self):
        self.client.post(
            reverse("bienestar:evaluacion"),
            self.datos_evaluacion(ansiedad="8"),
        )
        recomendacion = Recomendacion.objects.get(usuario=self.usuario)
        self.assertEqual(recomendacion.actividad.categoria, "Respiración")

    def test_evaluacion_animo_bajo_genera_recomendacion_de_journaling(self):
        self.client.post(
            reverse("bienestar:evaluacion"), self.datos_evaluacion(animo="3")
        )
        recomendacion = Recomendacion.objects.get(usuario=self.usuario)
        self.assertEqual(recomendacion.actividad.categoria, "Journaling")

    def test_evaluacion_normal_no_genera_recomendaciones(self):
        self.client.post(
            reverse("bienestar:evaluacion"), self.datos_evaluacion()
        )
        self.assertEqual(Recomendacion.objects.count(), 0)

    def test_pagina_de_recomendaciones_lista_las_del_usuario(self):
        self.client.post(
            reverse("bienestar:evaluacion"), self.datos_evaluacion(estres="9")
        )
        respuesta = self.client.get(reverse("bienestar:recomendaciones"))
        self.assertContains(respuesta, "Respiración 4-7-8")

    # --- Diario (CRUD) ---
    def datos_diario(self, **cambios):
        datos = {
            "fecha": hoy().isoformat(),
            "emocion": "Feliz",
            "texto": "Un buen día.",
        }
        datos.update(cambios)
        return datos

    def test_diario_crear(self):
        respuesta = self.client.post(
            reverse("bienestar:diario"), self.datos_diario()
        )
        self.assertRedirects(respuesta, reverse("bienestar:diario"))
        self.assertEqual(EntradaDiario.objects.get().texto, "Un buen día.")

    def test_diario_listar(self):
        EntradaDiario.objects.create(
            usuario=self.usuario,
            fecha=hoy(),
            emocion="Triste",
            texto="Texto A",
        )
        respuesta = self.client.get(reverse("bienestar:diario"))
        self.assertContains(respuesta, "Texto A")

    def test_diario_crear_con_errores(self):
        respuesta = self.client.post(
            reverse("bienestar:diario"),
            self.datos_diario(emocion="", texto=""),
        )
        self.assertContains(respuesta, "Elige cómo te sientes")
        self.assertContains(respuesta, "Escribe tu entrada")
        self.assertEqual(EntradaDiario.objects.count(), 0)

    def test_diario_escapa_caracteres_especiales(self):
        self.client.post(
            reverse("bienestar:diario"),
            self.datos_diario(texto="<script>alert('x')</script>"),
        )
        respuesta = self.client.get(reverse("bienestar:diario"))
        self.assertNotContains(respuesta, "<script>alert")
        self.assertContains(respuesta, "&lt;script&gt;alert")

    def crear_entrada(self, usuario=None):
        return EntradaDiario.objects.create(
            usuario=usuario or self.usuario,
            fecha=dias_atras(1),
            emocion="Neutral",
            texto="Original",
        )

    def test_diario_editar(self):
        entrada = self.crear_entrada()
        url = reverse("bienestar:diario_editar", args=[entrada.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        respuesta = self.client.post(
            url, self.datos_diario(emocion="Ansiosa", texto="Cambiado")
        )
        self.assertRedirects(respuesta, reverse("bienestar:diario"))
        entrada.refresh_from_db()
        self.assertEqual(
            (entrada.emocion, entrada.texto), ("Ansiosa", "Cambiado")
        )

    def test_diario_eliminar_pide_confirmacion(self):
        entrada = self.crear_entrada()
        url = reverse("bienestar:diario_eliminar", args=[entrada.pk])
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "¿Eliminar esta entrada?")
        self.assertEqual(EntradaDiario.objects.count(), 1)
        self.client.post(url)
        self.assertEqual(EntradaDiario.objects.count(), 0)

    def test_no_se_edita_ni_elimina_entrada_de_otro_usuario(self):
        otro = crear_usuario("otro@correo.com", "1055555555")
        entrada = self.crear_entrada(otro)
        editar = reverse("bienestar:diario_editar", args=[entrada.pk])
        eliminar = reverse("bienestar:diario_eliminar", args=[entrada.pk])
        self.assertEqual(self.client.get(editar).status_code, 404)
        self.assertEqual(self.client.post(eliminar).status_code, 404)
        self.assertEqual(EntradaDiario.objects.count(), 1)

    # --- Actividades ---
    def test_actividades_sin_filtro_muestra_todas(self):
        respuesta = self.client.get(reverse("bienestar:actividades"))
        self.assertContains(respuesta, "Respiración 4-7-8")
        self.assertContains(respuesta, "Escaneo corporal")
        self.assertContains(respuesta, "Tres cosas buenas")

    def test_actividades_filtro_por_categoria(self):
        respuesta = self.client.get(
            reverse("bienestar:actividades"), {"categoria": "Mindfulness"}
        )
        self.assertContains(respuesta, "Escaneo corporal")
        self.assertNotContains(respuesta, "Respiración 4-7-8")

    def test_marcar_actividad_como_realizada(self):
        actividad = Actividad.objects.get(titulo="Escaneo corporal")
        respuesta = self.client.post(
            reverse("bienestar:actividad_realizar", args=[actividad.pk]),
            {"categoria": "Mindfulness"},
        )
        self.assertRedirects(
            respuesta,
            reverse("bienestar:actividades") + "?categoria=Mindfulness",
        )
        realizada = ActividadRealizada.objects.get()
        self.assertEqual(
            (realizada.usuario, realizada.fecha), (self.usuario, hoy())
        )

    def test_marcar_realizada_solo_por_post(self):
        actividad = Actividad.objects.first()
        respuesta = self.client.get(
            reverse("bienestar:actividad_realizar", args=[actividad.pk])
        )
        self.assertEqual(respuesta.status_code, 405)
