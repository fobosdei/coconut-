"""Evaluación de escenarios, cambios porcentuales y sensibilidad de precio."""

from collections.abc import Mapping
from dataclasses import dataclass, replace

from .margenes import Margen, margen_derivado, margen_fresco
from .modelos import Derivado, Escenario, validar_numero
from .scoring import Posicion, ranking


@dataclass(frozen=True)
class Resultado:
    fresco: Margen
    ranking: tuple[Posicion, ...]

    @property
    def recomendado(self) -> Posicion | None:
        return next((posicion for posicion in self.ranking if posicion.recomendable), None)

    @property
    def fresco_recomendado(self) -> bool:
        return self.recomendado is None and self.fresco.por_tonelada >= 0

    @property
    def recomendacion(self) -> str:
        recomendado = self.recomendado
        if recomendado is not None:
            return recomendado.derivado.nombre
        if self.fresco_recomendado:
            return "Vender coco fresco"
        return "Sin opción con margen no negativo"

    def diferencia_frente_al_fresco(self, posicion: Posicion) -> float:
        return posicion.margen.por_tonelada - self.fresco.por_tonelada

    @property
    def mejora_porcentual(self) -> float | None:
        recomendado = self.recomendado
        if recomendado is None or self.fresco.por_tonelada <= 0:
            return None
        return self.diferencia_frente_al_fresco(recomendado) / self.fresco.por_tonelada * 100


@dataclass(frozen=True)
class PuntoSensibilidad:
    variacion_pct: int
    precio_unitario: float
    margen_por_tonelada: float


def evaluar(escenario: Escenario) -> Resultado:
    return Resultado(margen_fresco(escenario), ranking(escenario))


def _factor(porcentaje: float) -> float:
    validar_numero(porcentaje, "La variación porcentual", -100)
    return 1 + porcentaje / 100


def variar_escenario(
    escenario: Escenario,
    *,
    volumen_toneladas: float | None = None,
    variaciones_precios: Mapping[str, float] | None = None,
    variacion_fresco_pct: float = 0,
    variacion_costos_pct: float = 0,
) -> Escenario:
    precios = variaciones_precios or {}
    if precios.keys() - {derivado.id for derivado in escenario.derivados}:
        raise ValueError("Hay variaciones de precio para derivados desconocidos.")
    costos = _factor(variacion_costos_pct)
    derivados = tuple(
        replace(
            derivado,
            precio_unitario=derivado.precio_unitario * _factor(precios.get(derivado.id, 0)),
            costo_proceso=derivado.costo_proceso * costos,
            costo_empaque=derivado.costo_empaque * costos,
            costo_logistica=derivado.costo_logistica * costos,
        )
        for derivado in escenario.derivados
    )
    return replace(
        escenario,
        derivados=derivados,
        volumen_toneladas=escenario.volumen_toneladas if volumen_toneladas is None else volumen_toneladas,
        precio_coco_fresco=escenario.precio_coco_fresco * _factor(variacion_fresco_pct),
        costo_cosecha=escenario.costo_cosecha * costos,
        costo_coco_tonelada=escenario.costo_coco_tonelada * costos,
    )


def precio_equilibrio(derivado: Derivado, escenario: Escenario) -> float:
    """Precio mínimo no negativo para igualar o superar la venta fresca."""
    costo = margen_derivado(derivado, escenario).costo_total
    margen_base = margen_fresco(escenario).por_tonelada
    # Despeje de ingreso - costo = margen base, limitado a precios factibles.
    return max(0.0, (costo + margen_base) / derivado.receta.unidades_por_tonelada)


def sensibilidad(derivado: Derivado, escenario: Escenario) -> tuple[PuntoSensibilidad, ...]:
    puntos = []
    for variacion in range(-30, 31, 5):
        precio = derivado.precio_unitario * _factor(variacion)
        margen = margen_derivado(replace(derivado, precio_unitario=precio), escenario)
        puntos.append(PuntoSensibilidad(variacion, precio, margen.por_tonelada))
    return tuple(puntos)
