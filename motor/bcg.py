"""Indicadores de la matriz BCG didáctica, independientes del simulador."""

from dataclasses import dataclass
from fractions import Fraction
from math import isfinite

from .modelos import validar_numero

CUOTA_ALTA = 1.0
CRECIMIENTO_ALTO = 0.10


@dataclass(frozen=True)
class IndicadoresBCG:
    cuota_relativa: float
    crecimiento: float
    cuadrante: str


def calcular_bcg(
    ventas_propias: float,
    ventas_mayor_competidor: float,
    mercado_anterior: float,
    mercado_actual: float,
) -> IndicadoresBCG:
    """Clasifica con ventas de una misma categoría; los cortes incluyen la igualdad."""
    validar_numero(ventas_propias, "Las ventas propias")
    validar_numero(mercado_actual, "Las ventas del mercado actual")
    for denominador, etiqueta in (
        (ventas_mayor_competidor, "Las ventas del mayor competidor externo"),
        (mercado_anterior, "Las ventas del mercado anterior"),
    ):
        if denominador is None or not isfinite(denominador) or denominador <= 0:
            raise ValueError(f"{etiqueta} deben ser finitas y mayores que cero.")

    # Usa la representación decimal de las entradas sin redondear los cocientes.
    propias, competidor, anterior, actual = (
        Fraction(str(valor))
        for valor in (ventas_propias, ventas_mayor_competidor, mercado_anterior, mercado_actual)
    )
    if actual < propias + competidor:
        raise ValueError("Las ventas del mercado actual deben incluir las propias y las del mayor competidor externo.")
    cuota = propias / competidor
    crecimiento = (actual - anterior) / anterior

    crecimiento_alto = crecimiento >= Fraction(str(CRECIMIENTO_ALTO))
    if cuota >= Fraction(str(CUOTA_ALTA)):
        cuadrante = "Estrella" if crecimiento_alto else "Vaca lechera"
    else:
        cuadrante = "Interrogante" if crecimiento_alto else "Perro"
    try:
        return IndicadoresBCG(float(cuota), float(crecimiento), cuadrante)
    except OverflowError:
        raise ValueError("La cuota relativa y el crecimiento deben ser finitos.") from None
