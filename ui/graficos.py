"""Figuras de Plotly construidas a partir de los resultados del motor."""

from textwrap import wrap

import plotly.graph_objects as go

from motor.bcg import CRECIMIENTO_ALTO, CUOTA_ALTA, IndicadoresBCG
from motor.simulador import PuntoSensibilidad, Resultado

TINTA = "#18313A"
PETROLEO = "#17646D"
VERDE = "#287055"
GRIS = "#4F646C"
REJILLA = "#DBE5E7"
CONFIG_GRAFICO = {"displayModeBar": False}


def _estilo(figura: go.Figure, *, altura: int) -> go.Figure:
    figura.update_layout(
        template="plotly_white",
        font={"family": "Inter, system-ui, sans-serif", "size": 12, "color": TINTA},
        separators=",.",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin={"l": 10, "r": 12, "t": 12, "b": 10},
        dragmode=False,
        height=altura,
    )
    for actualizar in (figura.update_xaxes, figura.update_yaxes):
        actualizar(automargin=True, gridcolor=REJILLA, zerolinecolor=GRIS, fixedrange=True)
    return figura


def figura_margenes(resultado: Resultado) -> go.Figure:
    posiciones = sorted(resultado.ranking, key=lambda posicion: posicion.margen.por_tonelada)
    base = resultado.fresco.por_tonelada
    nombres = [posicion.derivado.nombre for posicion in posiciones]
    figura = go.Figure(go.Bar(
        x=[posicion.margen.por_tonelada for posicion in posiciones],
        y=nombres,
        orientation="h",
        marker_color=[VERDE if posicion.recomendable else "#B5C5C9" for posicion in posiciones],
        marker_pattern_shape=["" if posicion.recomendable else "/" for posicion in posiciones],
        marker_pattern_fgcolor=GRIS,
        customdata=["Cumple el filtro" if posicion.recomendable else "No cumple el filtro"
                     for posicion in posiciones],
        hovertemplate="%{y}<br>Margen: $ %{x:,.0f} por tonelada<br>%{customdata}<extra></extra>",
    ))
    figura.add_vline(
        x=base,
        line_dash="dash",
        line_color=TINTA,
    )
    figura.update_xaxes(title="Margen (COP/t)", tickformat="~s", nticks=5)
    figura.update_yaxes(
        tickmode="array",
        tickvals=nombres,
        ticktext=["<br>".join(wrap(nombre, width=20)) for nombre in nombres],
    )
    return _estilo(figura, altura=300)


def figura_sensibilidad(
    puntos: tuple[PuntoSensibilidad, ...],
    margen_base: float,
    precio_equilibrio: float,
    unidad: str,
) -> go.Figure:
    figura = go.Figure(go.Scatter(
        x=[punto.precio_unitario for punto in puntos],
        y=[punto.margen_por_tonelada for punto in puntos],
        mode="lines+markers",
        line={"color": PETROLEO, "width": 2.5},
        marker_size=6,
        customdata=[punto.variacion_pct for punto in puntos],
        hovertemplate=(
            "Precio: $ %{x:,.2f} / " + unidad
            + "<br>Variación: %{customdata}%<br>Margen: $ %{y:,.0f} / t<extra></extra>"
        ),
    ))
    figura.add_hline(
        y=margen_base,
        line_dash="dash",
        line_color=TINTA,
    )
    if margen_base < 0:
        figura.add_hline(y=0, line_dash="dot", line_color=GRIS)
    figura.add_vline(
        x=precio_equilibrio,
        line_dash="dot",
        line_color=GRIS,
    )
    figura.update_xaxes(title=f"Precio (COP/{unidad})", tickformat="~s", nticks=5)
    figura.update_yaxes(title="Margen (COP/t)", tickformat="~s", nticks=5, zeroline=False)
    return _estilo(figura, altura=320)


def figura_bcg(indicadores: dict[str, IndicadoresBCG]) -> go.Figure:
    figura = go.Figure(go.Scatter(
        x=[punto.cuota_relativa for punto in indicadores.values()],
        y=[punto.crecimiento for punto in indicadores.values()],
        mode="markers+text",
        text=list(indicadores),
        textposition="top center",
        marker={"size": 10, "color": PETROLEO, "line": {"color": "#FFFFFF", "width": 1.5}},
        customdata=[punto.cuadrante for punto in indicadores.values()],
        hovertemplate="%{text}<br>Cuota: %{x:.2f}×<br>Crecimiento: %{y:.1%}<br>%{customdata}<extra></extra>",
    ))
    # Límites visuales con espacio para las etiquetas; no intervienen en la clasificación.
    cuotas = [CUOTA_ALTA, *(punto.cuota_relativa for punto in indicadores.values())]
    crecimientos = [CRECIMIENTO_ALTO, *(punto.crecimiento for punto in indicadores.values())]
    x_max = max(cuotas) + 0.35
    y_min, y_max = min(crecimientos) - 0.07, max(crecimientos) + 0.09
    cuadrantes = (
        ("Interrogante", 0, CUOTA_ALTA, CRECIMIENTO_ALTO, y_max, "#EDF5F7"),
        ("Estrella", CUOTA_ALTA, x_max, CRECIMIENTO_ALTO, y_max, "#E4F2EB"),
        ("Perro", 0, CUOTA_ALTA, y_min, CRECIMIENTO_ALTO, "#F2F4F5"),
        ("Vaca lechera", CUOTA_ALTA, x_max, y_min, CRECIMIENTO_ALTO, "#F2F4EA"),
    )
    for nombre, x0, x1, y0, y1, color in cuadrantes:
        figura.add_shape(
            type="rect", x0=x0, x1=x1, y0=y0, y1=y1,
            fillcolor=color, line_width=0, layer="below",
        )
        figura.add_annotation(
            x=(x0 + x1) / 2, y=y_max if y1 == y_max else y_min,
            yanchor="top" if y1 == y_max else "bottom", yshift=-8 if y1 == y_max else 8,
            text=f"<b>{nombre}</b>", showarrow=False,
        )
    figura.add_vline(x=CUOTA_ALTA, line_dash="dash", line_color=GRIS, line_width=1.5)
    figura.add_hline(y=CRECIMIENTO_ALTO, line_dash="dash", line_color=GRIS, line_width=1.5)
    figura.update_xaxes(
        title="Cuota relativa (×)", range=[0, x_max], tickmode="array",
        tickvals=[0, CUOTA_ALTA / 2, CUOTA_ALTA, CUOTA_ALTA * 1.5],
        ticktext=["0", "0,5", f"<b>{CUOTA_ALTA:g}×</b>", "1,5"],
        showgrid=False, zeroline=False,
    )
    figura.update_yaxes(
        title="Crecimiento del mercado", range=[y_min, y_max], tickmode="array",
        tickvals=[-0.10, 0, CRECIMIENTO_ALTO, 0.20],
        ticktext=["−10 %", "0 %", f"<b>{CRECIMIENTO_ALTO * 100:g} %</b>", "20 %"],
        showgrid=False, zeroline=False,
    )
    return _estilo(figura, altura=380)
