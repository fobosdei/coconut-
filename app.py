import streamlit as st

from motor.modelos import Escenario
from motor.simulador import evaluar, precio_equilibrio, sensibilidad
from ui.controles import escenario_desde_controles
from ui.graficos import figura_margenes, figura_sensibilidad
from ui.tablas import filas_comparativas, formato_cop, formato_pct

st.set_page_config(page_title="Simulador de coco · USC", page_icon="🥥", layout="wide")
st.title("🥥 Simulador de decisiones para la cooperativa de coco")
st.write("Proyecto académico USC para comparar la venta de coco fresco con su transformación.")


@st.cache_data
def cargar_referencia() -> Escenario:
    return Escenario.desde_json()


escenario = escenario_desde_controles(cargar_referencia())
if escenario is None:
    st.stop()

resultado = evaluar(escenario)
recomendado = resultado.recomendado

# Recomendación
st.subheader("Recomendación")
columnas = st.columns(4)
columnas[0].metric("Alternativa recomendada", resultado.recomendacion)
margen_elegido = recomendado.margen if recomendado else resultado.fresco
columnas[1].metric("Margen total", formato_cop(margen_elegido.total_volumen))
columnas[2].metric("Margen del coco fresco", formato_cop(resultado.fresco.total_volumen))
mejora = resultado.mejora_porcentual
columnas[3].metric("Mejora frente al fresco", formato_pct(mejora) if mejora is not None else "—")
if recomendado is None:
    st.warning("Ningún derivado supera al coco fresco con margen no negativo: conviene vender fresco.")

# Comparación
st.subheader("Comparación de alternativas")
st.dataframe(filas_comparativas(resultado), hide_index=True, width="stretch")
st.caption(
    "Montos en COP. Ingreso, costo y margen por tonelada de coco; el margen total usa "
    f"{escenario.volumen_toneladas:g} t. El puntaje combina margen, demanda e inversión según los pesos."
)
st.plotly_chart(figura_margenes(resultado), width="stretch")

# Sensibilidad
st.subheader("Sensibilidad al precio")
nombres = {derivado.nombre: derivado for derivado in escenario.derivados}
predeterminado = list(nombres).index(recomendado.derivado.nombre) if recomendado else 0
derivado = nombres[st.selectbox("Derivado", list(nombres), index=predeterminado)]
equilibrio = precio_equilibrio(derivado, escenario)
st.plotly_chart(
    figura_sensibilidad(
        sensibilidad(derivado, escenario),
        resultado.fresco.por_tonelada,
        equilibrio,
        derivado.receta.unidad,
    ),
    width="stretch",
)
st.info(
    f"**{derivado.nombre}** necesita venderse por encima de "
    f"**{formato_cop(equilibrio)} / {derivado.receta.unidad}** para superar la venta en fresco "
    f"(precio actual: {formato_cop(derivado.precio_unitario)} / {derivado.receta.unidad})."
)
