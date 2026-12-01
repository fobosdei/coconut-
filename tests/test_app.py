"""Pruebas automatizadas de Streamlit, sin navegador."""

import json
from importlib.util import find_spec
from pathlib import Path
from unittest import TestCase, skipUnless

from ui.tablas import formato_cop

DEPENDENCIAS = all(find_spec(nombre) for nombre in ("streamlit", "plotly", "pandas"))


@skipUnless(DEPENDENCIAS, "AppTest requiere Streamlit, Plotly y pandas.")
class TestApp(TestCase):
    def setUp(self):
        from streamlit.testing.v1 import AppTest

        ruta = Path(__file__).resolve().parents[1] / "app.py"
        self.app = AppTest.from_file(str(ruta), default_timeout=30)
        self.ejecutar()

    def ejecutar(self):
        self.app.run()
        self.assertFalse(self.app.exception)

    def pestana(self, etiqueta):
        return next(pestana for pestana in self.app.tabs if pestana.label == etiqueta)

    @staticmethod
    def metricas(vista):
        return {metrica.label: metrica.value for metrica in vista.metric}

    @staticmethod
    def texto(vista):
        return " ".join(elemento.value for elemento in (*vista.markdown, *vista.caption))

    @staticmethod
    def graficos(vista):
        return [json.loads(elemento.proto.spec) for elemento in vista.get("plotly_chart")]

    @staticmethod
    def tabla_comparativa(simulador):
        return next(elemento.value for elemento in simulador.dataframe if "Alternativa" in elemento.value)

    def comprobar_puntos_curva(self, simulador, unidad):
        detalle = next(exp for exp in simulador.expander if exp.label == "Puntos de la curva")
        tabla, = (elemento.value for elemento in detalle.table)
        curva, = (traza for figura in self.graficos(simulador) for traza in figura["data"] if traza["type"] == "scatter")
        precio, margen = f"Precio (COP/{unidad})", "Margen (COP/t)"
        self.assertEqual(len(tabla), 13)
        self.assertEqual(tabla["Variación"].tolist(), [f"{pct:g} %" for pct in curva["customdata"]])
        self.assertEqual(tabla[precio].tolist(), [formato_cop(valor, 2) for valor in curva["x"]])
        self.assertEqual(tabla[margen].tolist(), [formato_cop(valor) for valor in curva["y"]])
        return tabla.set_index("Variación")

    def test_arranque_decision_precios_totales_y_fichas(self):
        simulador = self.pestana("Simulador")
        self.assertIn("Cooperativa de coco", [titulo.value for titulo in self.app.title])
        self.assertIn("Aceite de coco", [titulo.value for titulo in simulador.subheader])
        self.assertEqual(self.metricas(simulador), {
            "Derivado comparado": "$ 1.300.000", "Coco fresco": "$ 500.000", "Diferencia vs. fresco": "$ 800.000",
            "De referencia": "$ 22.000,00", "Evaluado": "$ 22.000,00", "Umbral aprox. vs. fresco": "≈ $ 16.666,67",
        })
        texto = self.texto(simulador)
        for esperado in (
            "Decisión del modelo", "Volumen: 10 t", "COP/t", "$ 13.000.000", "$ 5.000.000", "+160,0 %",
            "Precios unitarios (COP/L)", "Empatar con el fresco no basta",
            "Superar el umbral no garantiza margen no negativo", "comparabilidad no establecida",
            "Harina de coco · hipótesis sin puntaje ni cálculo",
        ):
            self.assertIn(esperado, texto)
        self.assertEqual(len(self.tabla_comparativa(simulador)), 6)
        self.assertEqual(len(self.graficos(simulador)), 2)
        puntos = self.comprobar_puntos_curva(simulador, "L")
        self.assertEqual(puntos.loc["-30 %", "Precio (COP/L)"], "$ 15.400,00")
        self.assertEqual(puntos.loc["0 %", "Margen (COP/t)"], "$ 1.300.000")
        self.assertEqual(puntos.loc["30 %", "Precio (COP/L)"], "$ 28.600,00")

    def test_aceite_menos_25_recomienda_leche_y_muestra_precio_evaluado(self):
        self.app.slider(key="precio_aceite").set_value(-25)
        self.ejecutar()
        simulador = self.pestana("Simulador")
        self.assertIn("Leche de coco", [titulo.value for titulo in simulador.subheader])
        self.assertEqual(self.metricas(simulador)["Derivado comparado"], "$ 925.000")
        aceite = self.tabla_comparativa(simulador).set_index("Alternativa").loc["Aceite de coco"]
        self.assertEqual(aceite["Margen / t"], "$ 475.000")
        self.assertEqual(aceite["Elegibilidad"], "No elegible")
        next(control for control in simulador.selectbox if control.label == "Derivado").select("Aceite de coco")
        self.ejecutar()
        simulador = self.pestana("Simulador")
        self.assertEqual(self.metricas(simulador)["De referencia"], "$ 22.000,00")
        self.assertEqual(self.metricas(simulador)["Evaluado"], "$ 16.500,00")
        self.assertIn("Margen al precio evaluado:** $ 475.000 COP/t", self.texto(simulador))
        puntos = self.comprobar_puntos_curva(simulador, "L")
        self.assertEqual(puntos.loc["0 %"].to_dict(), {"Precio (COP/L)": "$ 16.500,00", "Margen (COP/t)": "$ 475.000"})

    def test_margenes_negativos_no_recomiendan_aunque_superen_al_fresco(self):
        self.app.slider(key="fresco").set_value(-50)
        self.app.slider(key="costos").set_value(50)
        self.app.slider(key="precio_aceite").set_value(-20)
        self.ejecutar()
        simulador = self.pestana("Simulador")
        self.assertIn("Sin opción con margen no negativo", [titulo.value for titulo in simulador.subheader])
        self.assertTrue(any("El coco fresco pierde" in aviso.value for aviso in simulador.warning))
        self.assertEqual(self.metricas(simulador)["Coco fresco"], "-$ 650.000")
        tabla = self.tabla_comparativa(simulador).set_index("Alternativa")
        self.assertTrue((tabla["Recomendado"] == "").all())
        self.assertTrue((tabla.drop(index="Coco fresco")["Elegibilidad"] == "No elegible").all())
        self.assertEqual(tabla.loc["Coco fresco", "Elegibilidad"], "Línea base")
        grafico = next(traza for figura in self.graficos(simulador) for traza in figura["data"] if traza["type"] == "bar")
        leche = grafico["y"].index("Leche de coco")
        self.assertEqual(grafico["x"][leche], -50_000)
        self.assertEqual(grafico["customdata"][leche], "No cumple el filtro")
        self.assertEqual(grafico["marker"]["pattern"]["shape"][leche], "/")

    def test_bcg_en_otra_pestana_no_depende_de_los_controles(self):
        simulador, bcg = self.pestana("Simulador"), self.pestana("Matriz BCG")
        self.assertFalse(any("Cuadrante" in elemento.value for elemento in simulador.table))
        texto = self.texto(bcg)
        self.assertIn("Ejemplo académico · Datos sintéticos", texto)
        self.assertIn("No indican presencia real en el mercado", texto)
        tabla, = (elemento.value for elemento in bcg.table if "Cuadrante" in elemento.value)
        ventas, = (elemento.value for elemento in bcg.dataframe if "Mercado (Año 2)" in elemento.value)
        cuadrantes = {
            "Aceite": "Estrella", "Leche": "Vaca lechera", "Agua": "Interrogante", "Coco rallado": "Perro",
        }
        self.assertEqual(tabla.set_index("Categoría")["Cuadrante"].to_dict(), cuadrantes)
        grafico, = self.graficos(bcg)
        traza, = grafico["data"]
        self.assertEqual(dict(zip(traza["text"], traza["customdata"])), cuadrantes)
        layout = grafico["layout"]
        cortes = [forma for forma in layout["shapes"] if forma["type"] == "line"]
        self.assertTrue(any(linea["x0"] == linea["x1"] == 1 for linea in cortes))
        self.assertTrue(any(linea["y0"] == linea["y1"] == 0.10 for linea in cortes))
        self.assertIn("<b>1×</b>", layout["xaxis"]["ticktext"])
        self.assertIn("<b>10 %</b>", layout["yaxis"]["ticktext"])
        self.assertEqual(len([forma for forma in layout["shapes"] if forma["type"] == "rect"]), 4)
        self.assertEqual({nota["text"] for nota in layout["annotations"]}, {
            f"<b>{nombre}</b>" for nombre in cuadrantes.values()
        })
        for nombre in cuadrantes.values():
            self.assertIn(f"{nombre}: 1", texto)

        self.app.slider(key="precio_aceite").set_value(-25)
        self.ejecutar()
        self.assertTrue(any(tabla.equals(elemento.value) for elemento in self.pestana("Matriz BCG").table))
        for clave in ("peso_margen", "peso_demanda", "peso_inversion"):
            self.app.slider(key=clave).set_value(0)
        self.ejecutar()
        self.assertTrue(self.app.sidebar.error)
        self.assertFalse(self.pestana("Simulador").metric)
        self.assertTrue(any(tabla.equals(elemento.value) for elemento in self.pestana("Matriz BCG").table))
        self.assertTrue(any(ventas.equals(elemento.value) for elemento in self.pestana("Matriz BCG").dataframe))
        self.assertIn(grafico, self.graficos(self.pestana("Matriz BCG")))

    def test_restablecer_recupera_controles_y_decision(self):
        self.app.session_state["preferencia_ajena"] = "conservar"
        precios = {slider.key: 5 for slider in self.app.sidebar.slider if slider.key.startswith("precio_")}
        pesos_base = {"peso_margen": 50, "peso_demanda": 30, "peso_inversion": 20}
        predeterminados = dict.fromkeys(("fresco", "costos", *precios), 0) | pesos_base
        cambios = precios | {"precio_aceite": -25, "fresco": 5, "costos": 10} | dict.fromkeys(pesos_base, 0)
        self.app.number_input(key="volumen").set_value(8.0)
        for clave, valor in cambios.items():
            self.app.slider(key=clave).set_value(valor)
        self.ejecutar()
        self.assertTrue(self.app.sidebar.error)
        self.assertFalse(self.pestana("Simulador").metric)

        next(boton for boton in self.app.sidebar.button if boton.label == "Restablecer valores").click()
        self.ejecutar()
        self.assertFalse(self.app.sidebar.error)
        self.assertEqual(self.app.session_state["preferencia_ajena"], "conservar")
        self.assertEqual(self.app.number_input(key="volumen").value, 10)
        for clave, valor in predeterminados.items():
            self.assertEqual(self.app.slider(key=clave).value, valor, clave)
        simulador = self.pestana("Simulador")
        self.assertIn("Aceite de coco", [titulo.value for titulo in simulador.subheader])
        self.assertIn("Volumen: 10 t", self.texto(simulador))
        self.assertEqual(self.metricas(simulador)["Derivado comparado"], "$ 1.300.000")
        self.assertEqual(self.metricas(simulador)["Coco fresco"], "$ 500.000")

        self.app.slider(key="precio_aceite").set_value(-25)
        self.ejecutar()
        self.assertIn("Leche de coco", [titulo.value for titulo in self.pestana("Simulador").subheader])
