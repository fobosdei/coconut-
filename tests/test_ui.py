from unittest import TestCase

from motor.modelos import Escenario
from motor.simulador import evaluar
from ui.tablas import filas_comparativas, formato_cop, formato_pct


class TestFormato(TestCase):
    def test_formato_cop_usa_punto_de_miles(self):
        self.assertEqual(formato_cop(1_300_000), "$ 1.300.000")
        self.assertEqual(formato_cop(0), "$ 0")

    def test_formato_cop_negativo(self):
        self.assertEqual(formato_cop(-245_000), "-$ 245.000")

    def test_formato_pct(self):
        self.assertEqual(formato_pct(39.393939), "39,4 %")
        self.assertEqual(formato_pct(None), "—")


class TestFilasComparativas(TestCase):
    def setUp(self):
        self.resultado = evaluar(Escenario.desde_json())
        self.filas = filas_comparativas(self.resultado)

    def test_incluye_ranking_y_linea_base_al_final(self):
        nombres = [fila["Alternativa"] for fila in self.filas]
        esperados = [posicion.derivado.nombre for posicion in self.resultado.ranking]
        self.assertEqual(nombres, esperados + ["Coco fresco"])
        self.assertEqual(self.filas[-1]["Puesto"], "—")
        self.assertEqual(self.filas[-1]["Margen / t"], "$ 500.000")

    def test_marca_solo_al_recomendado(self):
        marcados = [fila["Alternativa"] for fila in self.filas if fila["Recomendado"] == "✅"]
        self.assertEqual(marcados, ["Aceite de coco"])

    def test_fila_del_aceite(self):
        aceite = next(fila for fila in self.filas if fila["Alternativa"] == "Aceite de coco")
        self.assertEqual(aceite["Ingreso / t"], "$ 3.300.000")
        self.assertEqual(aceite["Costo / t"], "$ 2.000.000")
        self.assertEqual(aceite["Margen total"], "$ 13.000.000")
        self.assertEqual(aceite["Margen %"], "39,4 %")
