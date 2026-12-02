import streamlit as st

from motor.modelos import Escenario
from motor.simulador import Resultado, evaluar, precio_equilibrio, sensibilidad
from ui.bcg import mostrar_bcg
from ui.controles import escenario_desde_controles
from ui.estilo import aplicar_estilo
from ui.graficos import CONFIG_GRAFICO, figura_margenes, figura_sensibilidad
from ui.tablas import filas_comparativas, formato_cop, formato_pct

st.set_page_config(page_title="Simulador de coco · USC", page_icon="🥥", layout="wide")
aplicar_estilo()
st.markdown('<div class="franja-superior"></div>', unsafe_allow_html=True)
st.title("Cooperativa de coco")
st.write("Simulador de decisiones: vender coco fresco o transformarlo en un derivado.")


@st.cache_data
def cargar_referencia() -> Escenario:
    return Escenario.desde_json()


def mostrar_recomendacion(resultado: Resultado, escenario: Escenario) -> None:
    recomendado = resultado.recomendado
    comparado = recomendado or next(iter(resultado.ranking), None)
    margen = comparado.margen if comparado is not None else None
    fresco = resultado.fresco

    with st.container(border=True):
        st.caption("Decisión del modelo · Bajo supuestos académicos")
        st.subheader(resultado.recomendacion)
        if recomendado is not None:
            st.write(
                "Es el primero del ranking entre los derivados que tienen margen no negativo "
                "y superan estrictamente al coco fresco."
            )
        else:
            if resultado.fresco_recomendado:
                st.info("Ningún derivado supera al coco fresco con margen no negativo.")
            else:
                st.warning("El coco fresco pierde y ningún derivado tiene margen no negativo en el escenario.")
            if comparado is not None:
                st.caption(f"Derivado comparado: {comparado.derivado.nombre}, líder del ranking, no recomendado.")

        volumen = f"{escenario.volumen_toneladas:g}".replace(".", ",")
        st.caption(f"Márgenes en COP/t de coco · Volumen: {volumen} t")
        with st.container(horizontal=True, gap="medium", horizontal_alignment="distribute"):
            st.metric("Derivado comparado", formato_cop(margen.por_tonelada) if margen else "—", width="content")
            st.metric("Coco fresco", formato_cop(fresco.por_tonelada), width="content")
            st.metric(
                "Diferencia vs. fresco",
                formato_cop(resultado.diferencia_frente_al_fresco(comparado)) if comparado else "—",
                width="content",
            )

        totales = f"Fresco: **{formato_cop(fresco.total_volumen)}**"
        if margen is not None:
            totales = f"Derivado: **{formato_cop(margen.total_volumen)}** · {totales}"
        st.write(f"**Margen total (COP)** · {totales}")
        mejora = resultado.mejora_porcentual
        if mejora is not None:
            st.caption(f"Mejora frente al fresco: +{formato_pct(mejora)}")


def mostrar_sensibilidad(resultado: Resultado, escenario: Escenario, referencia: Escenario) -> None:
    nombres = {derivado.nombre: derivado for derivado in escenario.derivados}
    recomendado = resultado.recomendado
    predeterminado = list(nombres).index(recomendado.derivado.nombre) if recomendado else 0
    with st.container(border=True):
        st.subheader("Sensibilidad al precio")
        derivado = nombres[st.selectbox("Derivado", list(nombres), index=predeterminado)]
        precio_base = next(item.precio_unitario for item in referencia.derivados if item.id == derivado.id)
        margen = next(posicion.margen for posicion in resultado.ranking if posicion.derivado.id == derivado.id)
        equilibrio = precio_equilibrio(derivado, escenario)
        unidad = derivado.receta.unidad

        st.caption(f"Precios unitarios (COP/{unidad})")
        with st.container(horizontal=True, gap="medium", horizontal_alignment="distribute"):
            st.metric("De referencia", formato_cop(precio_base, 2), width="content")
            st.metric("Evaluado", formato_cop(derivado.precio_unitario, 2), width="content")
            st.metric("Umbral aprox. vs. fresco", f"≈ {formato_cop(equilibrio, 2)}", width="content")
        st.write(f"**Margen al precio evaluado:** {formato_cop(margen.por_tonelada)} COP/t.")

        puntos = sensibilidad(derivado, escenario)
        st.plotly_chart(
            figura_sensibilidad(puntos, resultado.fresco.por_tonelada, equilibrio, unidad),
            theme=None, config=CONFIG_GRAFICO,
            alt="Curva de margen por tonelada según el precio del derivado. Valores en «Puntos de la curva».",
        )
        linea_cero = " La horizontal punteada marca margen cero." if resultado.fresco.por_tonelada < 0 else ""
        st.caption(
            "La curva varía el precio evaluado entre −30 % y +30 %, con costos y precio del fresco fijos. "
            "La horizontal discontinua marca el margen del fresco; la vertical punteada, el umbral."
            + linea_cero
        )
        with st.expander("Puntos de la curva"):
            st.table([
                {
                    "Variación": f"{punto.variacion_pct:g} %",
                    f"Precio (COP/{unidad})": formato_cop(punto.precio_unitario, 2),
                    "Margen (COP/t)": formato_cop(punto.margen_por_tonelada),
                }
                for punto in puntos
            ], hide_index=True)
        st.write(
            "**Cómo leer el umbral.** Es el precio mínimo no negativo para alcanzar el margen del fresco, "
            "mostrado redondeado. Empatar con el fresco no basta para recomendar un derivado. "
            "Superar el umbral no garantiza margen no negativo si el fresco pierde."
        )
        if equilibrio == 0:
            st.caption(
                "Si el empate quedaría por debajo de cero, a precio cero el derivado ya supera "
                "al fresco, pero no necesariamente deja de perder."
            )


def mostrar_fichas() -> None:
    with st.expander("Fichas ilustrativas · Ejemplo académico"):
        st.markdown("**Oferta ilustrativa: aceite de coco**")
        st.write(
            "Criterio de calidad verificable: medir la humedad (% m/m) del lote y contrastarla "
            "con el límite que conste en la ficha técnica del comprador."
        )
        st.write(
            "**Evidencia pendiente:** ficha del comprador e informe de laboratorio trazable al lote. "
            "**Estado: comparabilidad no establecida.**"
        )
        st.markdown("**Harina de coco · hipótesis sin puntaje ni cálculo**")
        st.write(
            "Explorar si puede ser una alternativa. Faltan: rendimiento en kg vendibles por tonelada "
            "de coco de entrada, precio por kg, costo por tonelada de coco de entrada y un requisito "
            "de calidad del comprador con evidencia de cumplimiento. No forma parte del escenario ni del ranking."
        )


def mostrar_simulador() -> None:
    referencia = cargar_referencia()
    escenario = escenario_desde_controles(referencia)
    if escenario is None:
        st.info("Para ver la decisión, ajusta al menos un peso de decisión por encima de cero en la barra lateral.")
        return

    resultado = evaluar(escenario)
    mostrar_recomendacion(resultado, escenario)
    with st.container(border=True):
        st.subheader("Comparación de alternativas")
        st.caption(
            "La línea discontinua marca el margen del coco fresco. "
            "Las barras rayadas no cumplen el filtro de margen de la decisión."
        )
        st.plotly_chart(
            figura_margenes(resultado), theme=None, config=CONFIG_GRAFICO,
            alt="Márgenes de los cinco derivados por tonelada de coco. Los valores están en la tabla siguiente.",
        )
        st.markdown("#### Detalle por alternativa")
        st.caption(
            "Montos en COP. El margen total usa todo el volumen del escenario. "
            "El puntaje combina margen, demanda e inversión según los pesos. "
            "Un derivado es elegible si su margen no es negativo y supera estrictamente al del fresco."
        )
        st.dataframe(
            filas_comparativas(resultado),
            hide_index=True,
            column_config={
                "Alternativa": st.column_config.TextColumn(width=215),
                "Elegibilidad": st.column_config.TextColumn(width=96),
            },
        )
    if resultado.ranking:
        mostrar_sensibilidad(resultado, escenario, referencia)
    mostrar_fichas()


simulador, muestra_bcg = st.tabs(["Simulador", "Matriz BCG"])
with simulador:
    mostrar_simulador()
with muestra_bcg:
    mostrar_bcg()
