"""Ranking multicriterio de los derivados y filtro de recomendación."""

from dataclasses import dataclass
from math import fsum

from .margenes import Margen, margen_derivado, margen_fresco
from .modelos import INVERSION, Derivado, Escenario, validar_numero


@dataclass(frozen=True)
class Posicion:
    derivado: Derivado
    margen: Margen
    score: float
    recomendable: bool


def normalizar_pesos(pesos: tuple[float, float, float]) -> tuple[float, float, float]:
    if len(pesos) != 3:
        raise ValueError("Se requieren tres pesos: margen, demanda e inversión.")
    for peso in pesos:
        validar_numero(peso, "Cada peso")
    mayor = max(pesos)
    if mayor == 0:
        raise ValueError("Aumenta al menos uno de los tres pesos de decisión.")
    margen, demanda, inversion = (peso / mayor for peso in pesos)
    suma = fsum((margen, demanda, inversion))
    return margen / suma, demanda / suma, inversion / suma


def ranking(escenario: Escenario) -> tuple[Posicion, ...]:
    peso_margen, peso_demanda, peso_inversion = normalizar_pesos(escenario.pesos)
    if not escenario.derivados:
        return ()
    base = margen_fresco(escenario).por_tonelada
    margenes = [(derivado, margen_derivado(derivado, escenario)) for derivado in escenario.derivados]
    minimo = min(margen.por_tonelada for _, margen in margenes)
    amplitud = max(margen.por_tonelada for _, margen in margenes) - minimo
    posiciones = []
    for derivado, margen in margenes:
        # Con márgenes empatados, todas las opciones reciben el mismo aporte.
        normalizado = (margen.por_tonelada - minimo) / amplitud if amplitud else 0.0
        score = 100 * fsum((
            peso_margen * normalizado,
            peso_demanda * derivado.demanda,
            peso_inversion * INVERSION[derivado.inversion],
        ))
        posiciones.append(
            Posicion(
                derivado=derivado,
                margen=margen,
                score=min(100.0, score),
                recomendable=margen.por_tonelada >= 0 and margen.por_tonelada > base,
            )
        )
    return tuple(sorted(
        posiciones,
        key=lambda posicion: (-posicion.score, -posicion.margen.por_tonelada, posicion.derivado.id),
    ))
