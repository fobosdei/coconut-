"""Controles de la barra lateral; devuelven el escenario ajustado por el usuario.

Cada control muestra debajo el efecto concreto que produce (precio evaluado,
multiplicador o pesos normalizados), de modo que se entienda qué actualiza.
"""

from dataclasses import replace

import streamlit as st

from motor.modelos import PESOS_PREDETERMINADOS, Escenario
from motor.scoring import normalizar_pesos
from motor.simulador import variar_escenario
from ui.tablas import formato_cop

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

    st.sidebar.markdown(
        '<div class="marca">🥥 <span>Cooperativa de coco</span></div>',
        unsafe_allow_html=True,
    )
    st.sidebar.caption(
        "Mueve un control y la recomendación, los márgenes y el ranking "
        "se recalculan al instante."
    )
    st.sidebar.header("Escenario")
    st.sidebar.button(
        "Restablecer valores", width="stretch",
        on_click=st.session_state.update, args=(predeterminados,),
    )

    with st.sidebar:
        st.markdown("#### Cosecha y mercado")
        volumen = st.number_input(
            "Volumen de coco (toneladas)",
            min_value=0.0,
            value=None,
            step=1.0,
            key="volumen",
            help="Todo el volumen se asigna a una única alternativa; escala los márgenes totales.",
        )
        variacion_fresco = _variacion(
            "Precio del coco fresco",
            "fresco",
            "Variación sobre el precio de referencia de venta en fresco.",
        )
        st.caption(
            f"Precio evaluado: **{formato_cop(referencia.precio_coco_fresco * (1 + variacion_fresco / 100))}** "
            "por tonelada. Es el ingreso de la línea base."
        )
        variacion_costos = _variacion(
            "Costos",
            "costos",
            "Se aplica a cosecha, materia prima, proceso, empaque y logística.",
        )
        st.caption(
            f"Multiplicador de costos: **× {f'{1 + variacion_costos / 100:.2f}'.replace('.', ',')}**. "
            "Afecta por igual al fresco y a los derivados."
        )

        st.subheader("Ajustes avanzados")
        with st.expander("Precios de los derivados"):
            variaciones_precios = {}
            for derivado in referencia.derivados:
                variacion = _variacion(derivado.nombre, f"precio_{derivado.id}")
                precio = derivado.precio_unitario * (1 + variacion / 100)
                st.caption(f"Precio evaluado: **{formato_cop(precio, 2)}** / {derivado.receta.unidad}")
                variaciones_precios[derivado.id] = variacion

        with st.expander("Pesos de decisión"):
            pesos = (
                st.slider("Margen", 0, 100, key="peso_margen"),
                st.slider("Demanda", 0, 100, key="peso_demanda"),
                st.slider("Inversión baja", 0, 100, key="peso_inversion",
                          help="Favorece los derivados que requieren menos inversión."),
            )
            if any(pesos):
                peso_margen, peso_demanda, peso_inversion = normalizar_pesos(pesos)
                st.caption(
                    "Así pondera el puntaje: "
                    f"margen **{peso_margen:.0%}** · demanda **{peso_demanda:.0%}** · "
                    f"inversión **{peso_inversion:.0%}**."
                )

        if not any(pesos):
            st.error("Aumenta al menos uno de los tres pesos de decisión.")
            return None

        cambios = []
        if volumen != referencia.volumen_toneladas:
            cambios.append(f"volumen {f'{volumen:g}'.replace('.', ',')} t")
        if variacion_fresco:
            cambios.append(f"fresco {variacion_fresco:+d} %")
        if variacion_costos:
            cambios.append(f"costos {variacion_costos:+d} %")
        nombres = {derivado.id: derivado.nombre for derivado in referencia.derivados}
        for identificador, variacion in variaciones_precios.items():
            if variacion:
                cambios.append(f"{nombres[identificador]} {variacion:+d} %")
        if pesos != tuple(predeterminados[clave] for clave in ("peso_margen", "peso_demanda", "peso_inversion")):
            cambios.append("pesos personalizados")
        st.divider()
        if cambios:
            st.caption("**Escenario ajustado:** " + " · ".join(cambios) + ".")
        else:
            st.caption("**Escenario de referencia:** sin ajustes todavía.")

    escenario = variar_escenario(
        referencia,
        volumen_toneladas=volumen,
        variaciones_precios=variaciones_precios,
        variacion_fresco_pct=variacion_fresco,
        variacion_costos_pct=variacion_costos,
    )
    return replace(escenario, pesos=pesos, nombre="Ajustado")
