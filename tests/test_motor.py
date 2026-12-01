from dataclasses import replace
from math import inf, nextafter
from unittest import TestCase

from motor.bcg import calcular_bcg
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
        self.assertIsNone(resultado.recomendado)
        self.assertFalse(resultado.fresco_recomendado)
        self.assertEqual(resultado.recomendacion, "Sin opción con margen no negativo")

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

    def test_punto_equilibrio_periodico_es_una_aproximacion(self):
        precio = precio_equilibrio(self.aceite, self.escenario)
        self.assertAlmostEqual(precio, 16_666.6666667)
        # El umbral tiene un decimal periódico; sus vecinos quedan a lados opuestos.
        for precio_evaluado, recomendable in ((nextafter(precio, -inf), False), (nextafter(precio, inf), True)):
            with self.subTest(precio=precio_evaluado):
                derivado = replace(self.aceite, precio_unitario=precio_evaluado)
                escenario = replace(self.escenario, derivados=(derivado,))
                self.assertEqual(ranking(escenario)[0].recomendable, recomendable)

    def test_empate_decimal_exacto_no_pasa_el_filtro_pero_precio_superior_si(self):
        escenario = replace(self.escenario, costo_coco_tonelada=0, precio_coco_fresco=2, costo_cosecha=1)
        aceite = replace(
            self.aceite, receta=Receta(0.025, "L"), costo_proceso=6, costo_empaque=0, costo_logistica=0,
        )
        self.assertEqual(precio_equilibrio(aceite, escenario), 0.28)
        for precio, recomendable in ((0.28, False), (nextafter(0.28, inf), True)):
            with self.subTest(precio=precio):
                derivado = replace(aceite, precio_unitario=precio)
                resultado = evaluar(replace(escenario, derivados=(derivado,)))
                posicion = resultado.ranking[0]
                self.assertEqual(posicion.recomendable, recomendable)
                if recomendable:
                    self.assertGreater(posicion.margen.por_tonelada, resultado.fresco.por_tonelada)
                else:
                    self.assertEqual(posicion.margen.por_tonelada, resultado.fresco.por_tonelada)

    def test_umbral_acotado_a_cero_puede_superar_al_fresco_con_perdidas(self):
        aceite = replace(self.aceite, costo_proceso=100_000, costo_empaque=0, costo_logistica=0)
        escenario = replace(self.escenario, costo_coco_tonelada=0, precio_coco_fresco=0)
        self.assertEqual(precio_equilibrio(aceite, escenario), 0)
        for precio, margen_esperado in ((0, -100_000), (1, -99_850)):
            with self.subTest(precio=precio):
                derivado = replace(aceite, precio_unitario=precio)
                resultado = evaluar(replace(escenario, derivados=(derivado,)))
                posicion = resultado.ranking[0]
                self.assertEqual(posicion.margen.por_tonelada, margen_esperado)
                self.assertGreater(resultado.diferencia_frente_al_fresco(posicion), 0)
                self.assertFalse(posicion.recomendable)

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


class TestBCG(TestCase):
    def test_cuatro_cuadrantes_y_formulas(self):
        for propias, actual, cuota, crecimiento, cuadrante in (
            (150, 600, 1.5, 0.20, "Estrella"),
            (150, 525, 1.5, 0.05, "Vaca lechera"),
            (50, 600, 0.5, 0.20, "Interrogante"),
            (0, 400, 0, -0.20, "Perro"),
        ):
            with self.subTest(cuadrante=cuadrante):
                indicadores = calcular_bcg(propias, 100, 500, actual)
                self.assertAlmostEqual(indicadores.cuota_relativa, cuota)
                self.assertAlmostEqual(indicadores.crecimiento, crecimiento)
                self.assertEqual(indicadores.cuadrante, cuadrante)

    def test_fronteras_incluyen_igualdad_y_no_redondean_antes_de_clasificar(self):
        self.assertEqual(calcular_bcg(100, 100, 1_000, 1_100).cuadrante, "Estrella")
        self.assertEqual(calcular_bcg(100, 100, 1_000, 1_099).cuadrante, "Vaca lechera")
        self.assertEqual(calcular_bcg(99, 100, 1_000, 1_100).cuadrante, "Interrogante")

    def test_fronteras_decimales_iguales_y_apenas_inferiores(self):
        for propias, anterior, actual in ((1, 3.00, 3.30), (0.02, 0.10, 0.11)):
            with self.subTest(anterior=anterior, actual=actual):
                indicadores = calcular_bcg(propias, propias, anterior, actual)
                self.assertEqual(indicadores.cuota_relativa, 1)
                self.assertEqual(indicadores.crecimiento, 0.10)
                self.assertEqual(indicadores.cuadrante, "Estrella")
                inferior = calcular_bcg(propias, propias, anterior, nextafter(actual, -inf))
                self.assertEqual(inferior.cuadrante, "Vaca lechera")

    def test_total_actual_debe_incluir_ventas_propias_y_del_competidor(self):
        self.assertEqual(calcular_bcg(0.10, 0.20, 0.25, 0.30).cuadrante, "Interrogante")
        for ventas in ((80, 70, 100, 100), (0.10, 0.20, 0.25, nextafter(0.30, -inf))):
            with self.subTest(ventas=ventas), self.assertRaisesRegex(ValueError, "mercado actual"):
                calcular_bcg(*ventas)

    def test_denominadores_deben_ser_finitos_y_positivos(self):
        for invalido in (0, -1, float("inf"), float("nan"), None):
            with self.subTest(denominador="competidor", valor=invalido):
                with self.assertRaisesRegex(ValueError, "mayor competidor externo"):
                    calcular_bcg(100, invalido, 500, 550)
            with self.subTest(denominador="mercado anterior", valor=invalido):
                with self.assertRaisesRegex(ValueError, "mercado anterior"):
                    calcular_bcg(100, 100, invalido, 550)

    def test_valida_numeradores_y_resultados_no_finitos(self):
        for invalido in (-1, float("inf"), float("nan")):
            with self.subTest(campo="propias", valor=invalido):
                with self.assertRaisesRegex(ValueError, "ventas propias"):
                    calcular_bcg(invalido, 100, 500, 550)
            with self.subTest(campo="mercado actual", valor=invalido):
                with self.assertRaisesRegex(ValueError, "mercado actual"):
                    calcular_bcg(100, 100, 500, invalido)
        with self.assertRaisesRegex(ValueError, "cuota relativa y el crecimiento"):
            calcular_bcg(1e307, 1e-308, 500, 1e308)
