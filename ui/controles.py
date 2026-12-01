"""Controles de la barra lateral; devuelven el escenario ajustado por el usuario."""

from dataclasses import replace

import streamlit as st

from motor.modelos import PESOS_PREDETERMINADOS, Escenario
from motor.simulador import variar_escenario

RANGO_VARIACION = (-50, 50)


def _variacion(etiqueta: str, clave: str, ayuda: str | None = None) -> int:
    return st.slider(etiqueta, *RANGO_VARIACION, step=5, format="%d%%", key=clave, help=ayuda)


def escenario_desde_controles(referencia: Escenario) -> Escenario | None:
    """Devuelve el escenario ajustado, o None si los pesos no permiten decidir."""
    margen, demanda, inversion = (round(peso * 100) for peso in PESOS_PREDETERMINADOS)
    predeterminados = {
        "volumen": float(referencia.volumen_toneladas),
        "fresco": 0,
        "costos": 0,
        **{f"precio_{derivado.id}": 0 for derivado in referencia.derivados},
        "peso_margen": margen,
        "peso_demanda": demanda,
        "peso_inversion": inversion,
    }
    # Los valores iniciales y el reset vienen del estado, no del argumento value.
    for clave, valor in predeterminados.items():
        st.session_state.setdefault(clave, valor)

    st.sidebar.header("Escenario")
    st.sidebar.button(
        "Restablecer valores", width="stretch",
        on_click=st.session_state.update, args=(predeterminados,),
    )

    with st.sidebar:
        st.caption("Ajustes sobre el escenario de referencia.")
        volumen = st.number_input(
            "Volumen de coco (toneladas)",
            min_value=0.0,
            value=None,
            step=1.0,
            key="volumen",
        )
        variacion_fresco = _variacion(
            "Precio del coco fresco",
            "fresco",
            "Variación sobre el precio de referencia de venta en fresco.",
        )
        variacion_costos = _variacion(
            "Costos",
            "costos",
            "Se aplica a cosecha, materia prima, proceso, empaque y logística.",
        )

        st.subheader("Ajustes avanzados")
        with st.expander("Precios de los derivados"):
            variaciones_precios = {
                derivado.id: _variacion(derivado.nombre, f"precio_{derivado.id}")
                for derivado in referencia.derivados
            }

        with st.expander("Pesos de decisión"):
            pesos = (
                st.slider("Margen", 0, 100, key="peso_margen"),
                st.slider("Demanda", 0, 100, key="peso_demanda"),
                st.slider("Inversión baja", 0, 100, key="peso_inversion",
                          help="Favorece los derivados que requieren menos inversión."),
            )
        if not any(pesos):
            st.error("Aumenta al menos uno de los tres pesos de decisión.")
            return None

    escenario = variar_escenario(
        referencia,
        volumen_toneladas=volumen,
        variaciones_precios=variaciones_precios,
        variacion_fresco_pct=variacion_fresco,
        variacion_costos_pct=variacion_costos,
    )
    return replace(escenario, pesos=pesos, nombre="Ajustado")
