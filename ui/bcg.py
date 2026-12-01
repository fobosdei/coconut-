"""Vista de la matriz BCG: ejemplo sintético ajeno al escenario y al ranking."""

from collections import Counter

import streamlit as st

from motor.bcg import CRECIMIENTO_ALTO, CUOTA_ALTA, calcular_bcg
from ui.graficos import CONFIG_GRAFICO, figura_bcg
from ui.tablas import formato_cop, formato_pct

# Ventas propias, del mayor competidor externo, del mercado anterior y actual (COP).
MUESTRA = {
    "Aceite": (120_000_000, 80_000_000, 320_000_000, 380_000_000),
    "Leche": (100_000_000, 80_000_000, 300_000_000, 315_000_000),
    "Agua": (45_000_000, 100_000_000, 250_000_000, 300_000_000),
    "Coco rallado": (30_000_000, 90_000_000, 260_000_000, 247_000_000),
}
INDICADORES = {categoria: calcular_bcg(*ventas) for categoria, ventas in MUESTRA.items()}


def mostrar_bcg() -> None:
    st.subheader("Matriz BCG")
    st.caption("Ejemplo académico · Datos sintéticos")
    st.write("No indican presencia real en el mercado ni intervienen en el simulador o su ranking.")
    with st.container(border=True):
        st.markdown("#### Cuadrantes por categoría")
        st.caption(
            f"Cortes ilustrativos: cuota alta desde {CUOTA_ALTA:g}× (derecha) y crecimiento alto desde "
            f"{CRECIMIENTO_ALTO * 100:g} % (arriba). La igualdad cuenta como alta."
        )
        st.plotly_chart(
            figura_bcg(INDICADORES), theme=None, config=CONFIG_GRAFICO,
            alt="Matriz de cuota relativa y crecimiento. La tabla siguiente incluye los valores y cuadrantes.",
        )
        conteos = Counter(punto.cuadrante for punto in INDICADORES.values())
        resumen = " · ".join(f"{nombre}: {cantidad}" for nombre, cantidad in conteos.items())
        st.caption(f"Categorías por cuadrante · {resumen}")

        st.markdown("#### Datos por categoría")
        st.table([
            {
                "Categoría": categoria,
                "Cuadrante": punto.cuadrante,
                "Cuota": f"{punto.cuota_relativa:.2f}×".replace(".", ","),
                "Crecimiento": formato_pct(punto.crecimiento * 100),
            }
            for categoria, punto in INDICADORES.items()
        ], hide_index=True)

    with st.expander("Cómo leer la matriz · Alcance, ejes y ventas"):
        st.write(
            "Mercado ficticio: venta minorista de derivados de coco en supermercados de una misma "
            "región hipotética. Las ventas en COP por categoría se comparan entre dos años completos "
            "con el mismo alcance. El total de mercado incluye a todos los vendedores del canal."
        )
        st.markdown(
            "- **Cuota relativa (X):** ventas propias ÷ ventas del mayor competidor externo, ambas del Año 2.\n"
            "- **Crecimiento (Y):** (total de mercado del Año 2 − total del Año 1) ÷ total del Año 1."
        )
        st.caption("Ventas de la muestra (COP) · Año 1: anterior · Año 2: actual")
        st.dataframe([
            {
                "Categoría": categoria,
                "Propias (Año 2)": formato_cop(ventas[0]),
                "Mayor competidor (Año 2)": formato_cop(ventas[1]),
                "Mercado (Año 1)": formato_cop(ventas[2]),
                "Mercado (Año 2)": formato_cop(ventas[3]),
            }
            for categoria, ventas in MUESTRA.items()
        ], hide_index=True)
        st.caption(
            "Para reemplazar el ejemplo, usa registros de ventas propios, del mayor competidor "
            "externo y del total de mercado por categoría, con el mismo canal, región, moneda y períodos."
        )
