"""Pruebas unitarias de validaciones.py.

Proyecto: MindCare, tu entrenador emocional diario.
Evidencia: GA7-220501096-AA2-EV01 (CRUD de consola en Python con MySQL).
Autor: Esteban David Vega Iriarte. Ficha: 3235908.
"""

import unittest
from datetime import date

import validaciones as val


class PruebasValidaciones(unittest.TestCase):
    """Casos válidos e inválidos de cada validación."""

    def test_escala_valida(self):
        self.assertEqual(val.validar_escala("0", "El ánimo"), 0)
        self.assertEqual(val.validar_escala(" 10 ", "El ánimo"), 10)

    def test_escala_fuera_de_rango(self):
        for texto in ("-1", "11", "100"):
            with self.assertRaises(ValueError):
                val.validar_escala(texto, "El ánimo")

    def test_escala_no_numerica(self):
        for texto in ("", "abc", "3.5"):
            with self.assertRaises(ValueError):
                val.validar_escala(texto, "La ansiedad")

    def test_fecha_valida(self):
        hoy = date(2026, 12, 13)
        self.assertEqual(
            val.validar_fecha("2026-12-13", hoy), date(2026, 12, 13)
        )
        self.assertEqual(
            val.validar_fecha("2026-01-05", hoy), date(2026, 1, 5)
        )

    def test_fecha_futura(self):
        with self.assertRaises(ValueError):
            val.validar_fecha("2026-12-14", date(2026, 12, 13))

    def test_fecha_formato_incorrecto(self):
        for texto in ("13/12/2026", "2026-13-01", "2026-02-30", "hoy", ""):
            with self.assertRaises(ValueError):
                val.validar_fecha(texto, date(2026, 12, 13))

    def test_nota(self):
        self.assertIsNone(val.validar_nota("   "))
        self.assertEqual(val.validar_nota(" Buen día "), "Buen día")
        self.assertEqual(len(val.validar_nota("a" * 500)), 500)
        with self.assertRaises(ValueError):
            val.validar_nota("a" * 501)

    def test_id(self):
        self.assertEqual(val.validar_id("7"), 7)
        for texto in ("0", "-2", "x"):
            with self.assertRaises(ValueError):
                val.validar_id(texto)


if __name__ == "__main__":
    unittest.main()
