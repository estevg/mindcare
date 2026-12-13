"""
MindCare - Pruebas de la API JSON.

Autor: Esteban David Vega Iriarte - Ficha 3235908
"""

import datetime
import json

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

from .base import (
    CONTRASENA,
    crear_actividades,
    crear_usuario,
    dias_atras,
    hoy,
)

DATOS_REGISTRO = {
    "nombres": "Laura",
    "apellidos": "Gómez Díaz",
    "cedula": "1045678123",
    "fecha_nacimiento": "2001-03-14",
    "correo": "laura@correo.com",
    "contrasena": "ClaveSegura2026",
}


class ApiBase(TestCase):
    """Atajos para llamar a la API con JSON y token."""

    def setUp(self):
        crear_actividades()
        self.usuario = crear_usuario()
        self.token = Token.crear_para(self.usuario).clave

    def llamar(self, metodo, ruta, cuerpo=None, token="usar", **extra):
        if token == "usar":
            token = self.token
        cabeceras = {}
        if token:
            cabeceras["HTTP_AUTHORIZATION"] = f"Token {token}"
        datos = None if cuerpo is None else json.dumps(cuerpo)
        funcion = getattr(self.client, metodo)
        return funcion(
            ruta,
            data=datos,
            content_type="application/json",
            **cabeceras,
            **extra,
        )

    def get(self, ruta, **kw):
        return self.llamar("get", ruta, **kw)

    def post(self, ruta, cuerpo=None, **kw):
        return self.llamar(
            "post", ruta, {} if cuerpo is None else cuerpo, **kw
        )

    def put(self, ruta, cuerpo, **kw):
        return self.llamar("put", ruta, cuerpo, **kw)

    def delete(self, ruta, **kw):
        return self.llamar("delete", ruta, **kw)


class RegistroApiTests(ApiBase):
    def test_registro_ok(self):
        respuesta = self.post("/api/registro", DATOS_REGISTRO, token=None)
        self.assertEqual(respuesta.status_code, 201)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["mensaje"], "Registro exitoso")
        self.assertEqual(
            set(cuerpo["usuario"]), {"id", "nombres", "apellidos", "correo"}
        )
        self.assertEqual(cuerpo["usuario"]["correo"], "laura@correo.com")
        nuevo = Usuario.objects.get(correo="laura@correo.com")
        self.assertNotEqual(nuevo.contrasena, "ClaveSegura2026")

    def test_registro_correo_duplicado(self):
        self.post("/api/registro", DATOS_REGISTRO, token=None)
        datos = dict(DATOS_REGISTRO, cedula="1099999999")
        respuesta = self.post("/api/registro", datos, token=None)
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("correo", respuesta.json()["errores"])

    def test_registro_cedula_duplicada(self):
        self.post("/api/registro", DATOS_REGISTRO, token=None)
        datos = dict(DATOS_REGISTRO, correo="otra@correo.com")
        respuesta = self.post("/api/registro", datos, token=None)
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("cedula", respuesta.json()["errores"])

    def test_registro_con_datos_invalidos(self):
        datos = dict(
            DATOS_REGISTRO, cedula="abc", correo="mal", contrasena="1"
        )
        respuesta = self.post("/api/registro", datos, token=None)
        self.assertEqual(respuesta.status_code, 400)
        errores = respuesta.json()["errores"]
        self.assertEqual(set(errores), {"cedula", "correo", "contrasena"})
        self.assertIsInstance(errores["cedula"], str)

    def test_registro_sin_campos(self):
        respuesta = self.post("/api/registro", {}, token=None)
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(len(respuesta.json()["errores"]), 6)

    def test_registro_json_invalido(self):
        respuesta = self.client.post(
            "/api/registro",
            data="{no es json",
            content_type="application/json",
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("errores", respuesta.json())

    def test_registro_valor_no_simple(self):
        datos = dict(DATOS_REGISTRO, nombres=["a", "b"])
        respuesta = self.post("/api/registro", datos, token=None)
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("nombres", respuesta.json()["errores"])

    def test_registro_solo_post(self):
        respuesta = self.get("/api/registro", token=None)
        self.assertEqual(respuesta.status_code, 405)


class LoginApiTests(ApiBase):
    def test_login_ok(self):
        respuesta = self.post(
            "/api/login",
            {"correo": "ana@correo.com", "contrasena": CONTRASENA},
            token=None,
        )
        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["mensaje"], "Autenticación satisfactoria")
        self.assertTrue(Token.objects.filter(clave=cuerpo["token"]).exists())
        self.assertEqual(cuerpo["usuario"]["id"], self.usuario.pk)

    def test_login_ignora_mayusculas_del_correo(self):
        respuesta = self.post(
            "/api/login",
            {"correo": "ANA@Correo.com", "contrasena": CONTRASENA},
            token=None,
        )
        self.assertEqual(respuesta.status_code, 200)

    def test_login_contrasena_incorrecta(self):
        respuesta = self.post(
            "/api/login",
            {"correo": "ana@correo.com", "contrasena": "mala"},
            token=None,
        )
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(
            respuesta.json(), {"error": "Correo o contraseña incorrectos"}
        )

    def test_login_usuario_inexistente(self):
        respuesta = self.post(
            "/api/login",
            {"correo": "nadie@correo.com", "contrasena": CONTRASENA},
            token=None,
        )
        self.assertEqual(respuesta.status_code, 401)

    def test_login_sin_datos(self):
        respuesta = self.post("/api/login", {}, token=None)
        self.assertEqual(respuesta.status_code, 401)

    def test_logout_invalida_el_token(self):
        respuesta = self.post("/api/logout")
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(Token.objects.filter(clave=self.token).exists())
        despues = self.get("/api/actividades")
        self.assertEqual(despues.status_code, 401)

    def test_logout_sin_token(self):
        respuesta = self.post("/api/logout", token=None)
        self.assertEqual(respuesta.status_code, 401)


class AutenticacionApiTests(ApiBase):
    RUTAS_GET = [
        "/api/actividades",
        "/api/evaluaciones",
        "/api/evaluaciones/1",
        "/api/diario",
        "/api/diario/1",
        "/api/recomendaciones",
    ]

    def test_sin_token_responde_401(self):
        for ruta in self.RUTAS_GET:
            respuesta = self.get(ruta, token=None)
            self.assertEqual(respuesta.status_code, 401, ruta)
            self.assertIn("error", respuesta.json())

    def test_token_invalido_responde_401(self):
        for ruta in self.RUTAS_GET:
            respuesta = self.get(ruta, token="falso123")
            self.assertEqual(respuesta.status_code, 401, ruta)

    def test_formato_de_cabecera_incorrecto(self):
        respuesta = self.client.get(
            "/api/actividades", HTTP_AUTHORIZATION=f"Bearer {self.token}"
        )
        self.assertEqual(respuesta.status_code, 401)

    def test_post_sin_token(self):
        for ruta in (
            "/api/evaluaciones",
            "/api/diario",
            "/api/actividades/1/realizada",
        ):
            respuesta = self.post(ruta, {}, token=None)
            self.assertEqual(respuesta.status_code, 401, ruta)

    def test_no_exige_csrf(self):
        cliente = self.client_class(enforce_csrf_checks=True)
        respuesta = cliente.post(
            "/api/login",
            data=json.dumps(
                {"correo": "ana@correo.com", "contrasena": CONTRASENA}
            ),
            content_type="application/json",
        )
        self.assertEqual(respuesta.status_code, 200)


class CorsApiTests(ApiBase):
    def test_origen_permitido(self):
        for origen in ("http://localhost:5173", "http://127.0.0.1:5173"):
            respuesta = self.client.get("/api/actividades", HTTP_ORIGIN=origen)
            self.assertEqual(respuesta["Access-Control-Allow-Origin"], origen)

    def test_origen_no_permitido(self):
        respuesta = self.client.get(
            "/api/actividades", HTTP_ORIGIN="http://sitio-malo.example"
        )
        self.assertNotIn("Access-Control-Allow-Origin", respuesta)

    def test_peticion_previa_options(self):
        respuesta = self.client.options(
            "/api/evaluaciones",
            HTTP_ORIGIN="http://localhost:5173",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertEqual(respuesta.status_code, 204)
        self.assertIn(
            "Authorization", respuesta["Access-Control-Allow-Headers"]
        )
        self.assertIn("DELETE", respuesta["Access-Control-Allow-Methods"])

    def test_las_paginas_web_no_llevan_cabeceras_cors(self):
        respuesta = self.client.get("/", HTTP_ORIGIN="http://localhost:5173")
        self.assertNotIn("Access-Control-Allow-Origin", respuesta)


class ActividadesApiTests(ApiBase):
    def test_lista_completa(self):
        respuesta = self.get("/api/actividades")
        self.assertEqual(respuesta.status_code, 200)
        lista = respuesta.json()["actividades"]
        self.assertEqual(len(lista), 3)
        self.assertEqual(
            set(lista[0]),
            {"id", "titulo", "categoria", "duracion", "descripcion"},
        )

    def test_filtro_por_categoria(self):
        respuesta = self.get("/api/actividades?categoria=Mindfulness")
        lista = respuesta.json()["actividades"]
        self.assertEqual([a["titulo"] for a in lista], ["Escaneo corporal"])

    def test_filtro_con_tilde_codificada(self):
        respuesta = self.get("/api/actividades?categoria=Respiraci%C3%B3n")
        self.assertEqual(len(respuesta.json()["actividades"]), 1)

    def test_categoria_invalida(self):
        respuesta = self.get("/api/actividades?categoria=Yoga")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("categoria", respuesta.json()["errores"])

    def test_marcar_realizada(self):
        actividad = self.get("/api/actividades").json()["actividades"][0]
        respuesta = self.post(f"/api/actividades/{actividad['id']}/realizada")
        self.assertEqual(respuesta.status_code, 201)
        cuerpo = respuesta.json()["realizada"]
        self.assertEqual(cuerpo["actividad_id"], actividad["id"])
        self.assertEqual(cuerpo["fecha"], hoy().isoformat())
        self.assertEqual(ActividadRealizada.objects.count(), 1)

    def test_marcar_realizada_con_fecha(self):
        actividad = self.get("/api/actividades").json()["actividades"][0]
        fecha = dias_atras(2).isoformat()
        respuesta = self.post(
            f"/api/actividades/{actividad['id']}/realizada", {"fecha": fecha}
        )
        self.assertEqual(respuesta.json()["realizada"]["fecha"], fecha)

    def test_marcar_realizada_fecha_futura(self):
        actividad = self.get("/api/actividades").json()["actividades"][0]
        manana = (hoy() + datetime.timedelta(days=1)).isoformat()
        respuesta = self.post(
            f"/api/actividades/{actividad['id']}/realizada", {"fecha": manana}
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("fecha", respuesta.json()["errores"])

    def test_marcar_realizada_actividad_inexistente(self):
        respuesta = self.post("/api/actividades/9999/realizada")
        self.assertEqual(respuesta.status_code, 404)
        self.assertIn("error", respuesta.json())


class EvaluacionesApiTests(ApiBase):
    def cuerpo(self, **cambios):
        datos = {
            "fecha": hoy().isoformat(),
            "animo": 6,
            "ansiedad": 4,
            "estres": 5,
            "nota": "Un día normal",
        }
        datos.update(cambios)
        return datos

    def test_crear(self):
        respuesta = self.post("/api/evaluaciones", self.cuerpo())
        self.assertEqual(respuesta.status_code, 201)
        evaluacion = respuesta.json()["evaluacion"]
        self.assertEqual(evaluacion["animo"], 6)
        self.assertEqual(evaluacion["fecha"], hoy().isoformat())
        self.assertEqual(Evaluacion.objects.get().usuario, self.usuario)

    def test_crear_sin_fecha_usa_hoy(self):
        datos = self.cuerpo()
        del datos["fecha"]
        respuesta = self.post("/api/evaluaciones", datos)
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(
            respuesta.json()["evaluacion"]["fecha"], hoy().isoformat()
        )

    def test_crear_sin_nota(self):
        datos = self.cuerpo()
        del datos["nota"]
        respuesta = self.post("/api/evaluaciones", datos)
        self.assertEqual(respuesta.status_code, 201)
        self.assertIsNone(respuesta.json()["evaluacion"]["nota"])

    def test_crear_duplicada_el_mismo_dia(self):
        self.post("/api/evaluaciones", self.cuerpo())
        respuesta = self.post("/api/evaluaciones", self.cuerpo())
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("fecha", respuesta.json()["errores"])

    def test_crear_fuera_de_rango(self):
        respuesta = self.post(
            "/api/evaluaciones", self.cuerpo(animo=11, ansiedad=-1)
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(
            set(respuesta.json()["errores"]), {"animo", "ansiedad"}
        )

    def test_crear_con_tipos_incorrectos(self):
        respuesta = self.post(
            "/api/evaluaciones", self.cuerpo(animo="mucho", estres=True)
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_crear_fecha_futura(self):
        manana = (hoy() + datetime.timedelta(days=1)).isoformat()
        respuesta = self.post("/api/evaluaciones", self.cuerpo(fecha=manana))
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("fecha", respuesta.json()["errores"])

    def test_crear_nota_muy_larga(self):
        respuesta = self.post(
            "/api/evaluaciones", self.cuerpo(nota="x" * 1001)
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("nota", respuesta.json()["errores"])

    def test_crear_alta_ansiedad_genera_recomendacion(self):
        self.post("/api/evaluaciones", self.cuerpo(ansiedad=9))
        respuesta = self.get("/api/recomendaciones")
        lista = respuesta.json()["recomendaciones"]
        self.assertEqual(len(lista), 1)
        self.assertEqual(lista[0]["actividad"]["categoria"], "Respiración")

    def test_listar_solo_las_propias_y_ordenadas(self):
        otro = crear_usuario("otro@correo.com", "1055555555")
        Evaluacion.objects.create(
            usuario=otro, fecha=hoy(), animo=1, ansiedad=1, estres=1
        )
        self.post(
            "/api/evaluaciones", self.cuerpo(fecha=dias_atras(3).isoformat())
        )
        self.post("/api/evaluaciones", self.cuerpo())
        lista = self.get("/api/evaluaciones").json()["evaluaciones"]
        self.assertEqual(
            [e["fecha"] for e in lista],
            [hoy().isoformat(), dias_atras(3).isoformat()],
        )

    def test_detalle(self):
        creada = self.post("/api/evaluaciones", self.cuerpo()).json()[
            "evaluacion"
        ]
        respuesta = self.get(f"/api/evaluaciones/{creada['id']}")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["evaluacion"], creada)

    def test_actualizar(self):
        creada = self.post("/api/evaluaciones", self.cuerpo()).json()[
            "evaluacion"
        ]
        respuesta = self.put(
            f"/api/evaluaciones/{creada['id']}",
            {"animo": 9, "ansiedad": 1, "estres": 2, "nota": "Mejor"},
        )
        self.assertEqual(respuesta.status_code, 200)
        evaluacion = respuesta.json()["evaluacion"]
        self.assertEqual(
            (evaluacion["animo"], evaluacion["nota"]), (9, "Mejor")
        )
        self.assertEqual(evaluacion["fecha"], hoy().isoformat())

    def test_actualizar_con_errores(self):
        creada = self.post("/api/evaluaciones", self.cuerpo()).json()[
            "evaluacion"
        ]
        respuesta = self.put(
            f"/api/evaluaciones/{creada['id']}",
            {"animo": 50, "ansiedad": 1, "estres": 2},
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("animo", respuesta.json()["errores"])

    def test_actualizar_a_una_fecha_ocupada(self):
        self.post("/api/evaluaciones", self.cuerpo())
        otra = self.post(
            "/api/evaluaciones", self.cuerpo(fecha=dias_atras(1).isoformat())
        ).json()["evaluacion"]
        respuesta = self.put(f"/api/evaluaciones/{otra['id']}", self.cuerpo())
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("fecha", respuesta.json()["errores"])

    def test_eliminar(self):
        creada = self.post("/api/evaluaciones", self.cuerpo()).json()[
            "evaluacion"
        ]
        respuesta = self.delete(f"/api/evaluaciones/{creada['id']}")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Evaluacion.objects.count(), 0)
        self.assertEqual(
            self.get(f"/api/evaluaciones/{creada['id']}").status_code, 404
        )

    def test_aislamiento_entre_usuarios(self):
        otro = crear_usuario("otro@correo.com", "1055555555")
        ajena = Evaluacion.objects.create(
            usuario=otro, fecha=hoy(), animo=5, ansiedad=5, estres=5
        )
        ruta = f"/api/evaluaciones/{ajena.pk}"
        self.assertEqual(self.get(ruta).status_code, 404)
        self.assertEqual(self.put(ruta, self.cuerpo()).status_code, 404)
        self.assertEqual(self.delete(ruta).status_code, 404)
        ajena.refresh_from_db()
        self.assertEqual(ajena.animo, 5)

    def test_metodo_no_permitido(self):
        respuesta = self.delete("/api/evaluaciones")
        self.assertEqual(respuesta.status_code, 405)


class DiarioApiTests(ApiBase):
    def cuerpo(self, **cambios):
        datos = {
            "fecha": hoy().isoformat(),
            "emocion": "Tranquila",
            "texto": "Salí a caminar.",
        }
        datos.update(cambios)
        return datos

    def test_crear(self):
        respuesta = self.post("/api/diario", self.cuerpo())
        self.assertEqual(respuesta.status_code, 201)
        entrada = respuesta.json()["entrada"]
        self.assertEqual(entrada["emocion"], "Tranquila")
        self.assertEqual(EntradaDiario.objects.get().usuario, self.usuario)

    def test_crear_sin_fecha_usa_hoy(self):
        datos = self.cuerpo()
        del datos["fecha"]
        respuesta = self.post("/api/diario", datos)
        self.assertEqual(
            respuesta.json()["entrada"]["fecha"], hoy().isoformat()
        )

    def test_crear_con_errores(self):
        respuesta = self.post(
            "/api/diario", self.cuerpo(emocion="Furiosa", texto="")
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(
            set(respuesta.json()["errores"]), {"emocion", "texto"}
        )

    def test_crear_texto_largo(self):
        respuesta = self.post("/api/diario", self.cuerpo(texto="a" * 2001))
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("texto", respuesta.json()["errores"])

    def test_caracteres_especiales_se_guardan_tal_cual(self):
        texto = "<b>Hola</b> & ¿qué tal? 'ñu' \"ok\""
        respuesta = self.post("/api/diario", self.cuerpo(texto=texto))
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.json()["entrada"]["texto"], texto)

    def test_listar_solo_las_propias(self):
        otro = crear_usuario("otro@correo.com", "1055555555")
        EntradaDiario.objects.create(
            usuario=otro, fecha=hoy(), emocion="Feliz", texto="Ajena"
        )
        self.post("/api/diario", self.cuerpo())
        lista = self.get("/api/diario").json()["entradas"]
        self.assertEqual(len(lista), 1)
        self.assertEqual(lista[0]["texto"], "Salí a caminar.")

    def test_detalle_actualizar_y_eliminar(self):
        creada = self.post("/api/diario", self.cuerpo()).json()["entrada"]
        ruta = f"/api/diario/{creada['id']}"
        self.assertEqual(self.get(ruta).json()["entrada"], creada)
        respuesta = self.put(ruta, {"emocion": "Triste", "texto": "Cambió"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["entrada"]["emocion"], "Triste")
        self.assertEqual(self.delete(ruta).status_code, 200)
        self.assertEqual(self.get(ruta).status_code, 404)

    def test_actualizar_con_errores(self):
        creada = self.post("/api/diario", self.cuerpo()).json()["entrada"]
        respuesta = self.put(
            f"/api/diario/{creada['id']}", {"emocion": "", "texto": "x"}
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("emocion", respuesta.json()["errores"])

    def test_aislamiento_entre_usuarios(self):
        otro = crear_usuario("otro@correo.com", "1055555555")
        ajena = EntradaDiario.objects.create(
            usuario=otro, fecha=hoy(), emocion="Feliz", texto="Ajena"
        )
        ruta = f"/api/diario/{ajena.pk}"
        self.assertEqual(self.get(ruta).status_code, 404)
        self.assertEqual(self.put(ruta, self.cuerpo()).status_code, 404)
        self.assertEqual(self.delete(ruta).status_code, 404)
        self.assertTrue(EntradaDiario.objects.filter(pk=ajena.pk).exists())


class RecomendacionesApiTests(ApiBase):
    def evaluar(self, **valores):
        datos = {"animo": 6, "ansiedad": 4, "estres": 4}
        datos.update(valores)
        return self.post("/api/evaluaciones", datos)

    def test_sin_recomendaciones(self):
        self.evaluar()
        respuesta = self.get("/api/recomendaciones")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {"recomendaciones": []})

    def test_estres_alto_recomienda_respiracion(self):
        self.evaluar(estres=7)
        lista = self.get("/api/recomendaciones").json()["recomendaciones"]
        self.assertEqual(lista[0]["actividad"]["categoria"], "Respiración")
        self.assertEqual(set(lista[0]), {"id", "fecha", "motivo", "actividad"})

    def test_animo_bajo_recomienda_journaling(self):
        self.evaluar(animo=3)
        lista = self.get("/api/recomendaciones").json()["recomendaciones"]
        self.assertEqual(lista[0]["actividad"]["categoria"], "Journaling")

    def test_limites_exactos(self):
        self.evaluar(ansiedad=6, estres=6, animo=4)
        self.assertEqual(Recomendacion.objects.count(), 0)

    def test_ambas_reglas_a_la_vez(self):
        self.evaluar(animo=2, ansiedad=9)
        categorias = {
            r["actividad"]["categoria"]
            for r in self.get("/api/recomendaciones").json()["recomendaciones"]
        }
        self.assertEqual(categorias, {"Respiración", "Journaling"})

    def test_no_duplica_al_actualizar(self):
        creada = self.evaluar(ansiedad=9).json()["evaluacion"]
        self.put(
            f"/api/evaluaciones/{creada['id']}",
            {"animo": 6, "ansiedad": 10, "estres": 4},
        )
        self.assertEqual(Recomendacion.objects.count(), 1)

    def test_solo_las_propias(self):
        otro = crear_usuario("otro@correo.com", "1055555555")
        Recomendacion.objects.create(
            usuario=otro,
            actividad=Actividad.objects.first(),
            fecha=hoy(),
            motivo="Ajena",
        )
        respuesta = self.get("/api/recomendaciones")
        self.assertEqual(respuesta.json()["recomendaciones"], [])
