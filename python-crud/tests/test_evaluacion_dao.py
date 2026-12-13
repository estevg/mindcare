"""Prueba de integración del CRUD contra la base de datos real.

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.

Requiere MySQL encendido con mindcare.sql cargado. Todo lo que inserta se
elimina al terminar, así la base queda como estaba.
"""

import unittest
from datetime import date

import conexion
import evaluacion_dao as dao


class PruebasCrud(unittest.TestCase):
    """Ciclo insertar, consultar, actualizar y eliminar."""

    FECHA = date(2020, 1, 1)

    def setUp(self):
        self.cnx = conexion.conectar()
        self.ids = []

    def tearDown(self):
        for id_eval in self.ids:
            dao.eliminar(self.cnx, id_eval)
        self.cnx.close()

    def _crear(self, id_usuario=1, nota="prueba"):
        nuevo = dao.insertar(
            self.cnx, id_usuario, self.FECHA, 6, 4, 5, nota
        )
        self.ids.append(nuevo)
        return nuevo

    def test_ciclo_completo(self):
        nuevo = self._crear()
        fila = dao.obtener(self.cnx, nuevo)
        self.assertEqual(fila["animo"], 6)
        self.assertEqual(fila["fecha"], self.FECHA)
        self.assertIn("Laura", fila["usuario"])
        self.assertIn(nuevo, [f["id_evaluacion"] for f in dao.listar(self.cnx)])

        self.assertTrue(dao.actualizar(self.cnx, nuevo, 9, 1, 2, None))
        fila = dao.obtener(self.cnx, nuevo)
        self.assertEqual((fila["animo"], fila["ansiedad"]), (9, 1))
        self.assertIsNone(fila["nota"])

        self.assertTrue(dao.eliminar(self.cnx, nuevo))
        self.assertIsNone(dao.obtener(self.cnx, nuevo))
        self.assertFalse(dao.eliminar(self.cnx, nuevo))

    def test_busquedas(self):
        nuevo = self._crear()
        por_fecha = dao.buscar_por_fecha(self.cnx, self.FECHA)
        self.assertEqual([f["id_evaluacion"] for f in por_fecha], [nuevo])
        por_usuario = dao.buscar_por_usuario(self.cnx, 1)
        self.assertIn(nuevo, [f["id_evaluacion"] for f in por_usuario])

    def test_duplicado_mismo_dia(self):
        self._crear()
        with self.assertRaises(dao.ErrorDatos) as ctx:
            dao.insertar(self.cnx, 1, self.FECHA, 1, 1, 1, None)
        self.assertIn("Ya existe", str(ctx.exception))

    def test_usuario_inexistente(self):
        with self.assertRaises(dao.ErrorDatos) as ctx:
            dao.insertar(self.cnx, 99999, self.FECHA, 1, 1, 1, None)
        self.assertIn("no existe", str(ctx.exception))

    def test_valor_fuera_de_rango_en_base(self):
        with self.assertRaises(dao.ErrorDatos):
            dao.insertar(self.cnx, 1, self.FECHA, 11, 1, 1, None)

    def test_promedios(self):
        self._crear()
        usuarios = [p["usuario"] for p in dao.promedios_por_usuario(self.cnx)]
        self.assertTrue(any("Laura" in u for u in usuarios))


if __name__ == "__main__":
    unittest.main()
