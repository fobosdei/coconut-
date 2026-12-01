from dataclasses import replace
from unittest import TestCase

from motor.margenes import margen_derivado, margen_fresco
from motor.modelos import Escenario, Receta
from motor.scoring import normalizar_pesos, ranking
from motor.simulador import evaluar, precio_equilibrio, sensibilidad, variar_escenario


class TestMotor(TestCase):
    def setUp(self):
        self.escenario = Escenario.desde_json()
        self.aceite, self.agua, _, self.rallado, self.carbon = self.escenario.derivados

    def test_margen_positivo_y_volumen(self):
        margen = margen_derivado(self.aceite, self.escenario)
        self.assertEqual(margen.ingreso, 3_300_000)
        self.assertEqual(margen.costo_total, 2_000_000)
        self.assertEqual(margen.por_tonelada, 1_300_000)
        self.assertEqual(margen.total_volumen, 13_000_000)
        self.assertAlmostEqual(margen.porcentaje, 39.393939, places=6)

    def test_margen_negativo_no_recomendado_aunque_lidere_el_ranking(self):
        escenario = replace(self.escenario, precio_coco_fresco=0, pesos=(0, 0, 1), derivados=(self.carbon,))
        resultado = evaluar(escenario)
        self.assertEqual(resultado.ranking[0].score, 100)
        self.assertEqual(resultado.ranking[0].margen.por_tonelada, -245_000)
        self.assertGreater(resultado.ranking[0].margen.por_tonelada, resultado.fresco.por_tonelada)
        self.assertEqual(resultado.recomendacion, "Vender coco fresco")

    def test_linea_base_y_recomendacion(self):
        resultado = evaluar(self.escenario)
        self.assertEqual(resultado.fresco.por_tonelada, 500_000)
        self.assertEqual(resultado.fresco.total_volumen, 5_000_000)
        self.assertEqual(resultado.recomendacion, "Aceite de coco")
        self.assertEqual(resultado.mejora_porcentual, 160)

    def test_sin_derivados_elegibles(self):
        escenario = replace(self.escenario, precio_coco_fresco=50_000_000)
        self.assertIsNone(evaluar(escenario).recomendado)
        self.assertEqual(evaluar(escenario).recomendacion, "Vender coco fresco")

    def test_ponderacion_cambia_ranking_y_filtra_recomendacion(self):
        escenario = replace(self.escenario, pesos=(0, 0, 100))
        resultado = evaluar(escenario)
        self.assertEqual(resultado.ranking[0].derivado, self.rallado)
        self.assertFalse(resultado.ranking[0].recomendable)
        self.assertEqual(resultado.recomendacion, "Leche de coco")

    def test_pesos_normalizados_y_validacion(self):
        pesos = normalizar_pesos((50, 30, 20))
        self.assertEqual(pesos, (0.5, 0.3, 0.2))
        self.assertAlmostEqual(sum(pesos), 1)
        for invalidos in ((0, 0, 0), (-1, 2, 3), (1, 2), (float("inf"), 0, 0)):
            with self.subTest(pesos=invalidos), self.assertRaises(ValueError):
                normalizar_pesos(invalidos)

    def test_punto_equilibrio_no_recomienda_en_empate(self):
        precio = precio_equilibrio(self.aceite, self.escenario)
        derivado = replace(self.aceite, precio_unitario=precio)
        escenario = replace(self.escenario, derivados=(derivado,))
        self.assertAlmostEqual(precio, 16_666.6666667)
        self.assertEqual(margen_derivado(derivado, escenario).por_tonelada, margen_fresco(escenario).por_tonelada)
        self.assertFalse(ranking(escenario)[0].recomendable)

    def test_sensibilidad_abarca_trece_puntos(self):
        puntos = sensibilidad(self.aceite, self.escenario)
        self.assertEqual([punto.variacion_pct for punto in puntos], list(range(-30, 31, 5)))
        self.assertAlmostEqual(puntos[0].margen_por_tonelada, 310_000)
        self.assertEqual(puntos[6].margen_por_tonelada, 1_300_000)
        self.assertAlmostEqual(puntos[-1].margen_por_tonelada, 2_290_000)

    def test_escenario_alternativo_preserva_referencia(self):
        variado = variar_escenario(
            self.escenario,
            volumen_toneladas=20,
            variaciones_precios={"aceite": 10},
            variacion_fresco_pct=-10,
            variacion_costos_pct=5,
        )
        aceite = variado.derivados[0]
        self.assertAlmostEqual(aceite.precio_unitario, 24_200)
        self.assertAlmostEqual(margen_derivado(aceite, variado).total_volumen, 30_600_000)
        self.assertEqual(margen_fresco(variado).por_tonelada, 315_000)
        self.assertEqual(self.escenario.derivados[0].precio_unitario, 22_000)

    def test_validacion_y_division_por_cero(self):
        with self.assertRaises(ValueError):
            Receta(0, "L")
        with self.assertRaises(ValueError):
            replace(self.aceite, precio_unitario=-1)
        with self.assertRaises(ValueError):
            replace(self.aceite, demanda=1.1)
        with self.assertRaises(ValueError):
            variar_escenario(self.escenario, variaciones_precios={"aceite": -101})
        derivado = replace(self.aceite, precio_unitario=0)
        escenario = replace(self.escenario, derivados=(derivado,), precio_coco_fresco=0)
        self.assertIsNone(margen_derivado(derivado, escenario).porcentaje)
        self.assertIsNone(margen_fresco(escenario).porcentaje)
        self.assertEqual(len(ranking(escenario)), 1)
