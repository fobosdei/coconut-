"""Figuras de Plotly construidas a partir de los resultados del motor."""

import plotly.graph_objects as go

from motor.simulador import PuntoSensibilidad, Resultado

VERDE = "#2E7D32"
ROJO = "#C62828"
GRIS = "#9E9E9E"


def figura_margenes(resultado: Resultado) -> go.Figure:
    posiciones = sorted(resultado.ranking, key=lambda posicion: posicion.margen.por_tonelada)
    base = resultado.fresco.por_tonelada
    figura = go.Figure(go.Bar(
        x=[posicion.margen.por_tonelada for posicion in posiciones],
        y=[posicion.derivado.nombre for posicion in posiciones],
        orientation="h",
        marker_color=[VERDE if posicion.margen.por_tonelada > base else ROJO for posicion in posiciones],
        hovertemplate="%{y}<br>Margen: $ %{x:,.0f} por tonelada<extra></extra>",
    ))
    figura.add_vline(
        x=base,
        line_dash="dash",
        line_color=GRIS,
        annotation_text="Coco fresco",
        annotation_position="top",
    )
    figura.update_layout(
        xaxis_title="Margen por tonelada de coco (COP)",
        margin={"l": 10, "r": 10, "t": 40, "b": 10},
        height=360,
    )
    return figura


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
        line_color=VERDE,
        customdata=[punto.variacion_pct for punto in puntos],
        hovertemplate=(
            "Precio: $ %{x:,.0f} / " + unidad
            + "<br>Variación: %{customdata}%<br>Margen: $ %{y:,.0f} / t<extra></extra>"
        ),
    ))
    figura.add_hline(
        y=margen_base,
        line_dash="dash",
        line_color=GRIS,
        annotation_text="Margen del coco fresco",
    )
    figura.add_vline(
        x=precio_equilibrio,
        line_dash="dot",
        line_color=ROJO,
        annotation_text="Precio de equilibrio",
        annotation_position="bottom right",
    )
    figura.update_layout(
        xaxis_title=f"Precio de venta (COP por {unidad})",
        yaxis_title="Margen por tonelada (COP)",
        margin={"l": 10, "r": 10, "t": 40, "b": 10},
        height=360,
    )
    return figura
