"""Cálculos por tonelada de coco y totales para el volumen del escenario."""

from dataclasses import dataclass

from .modelos import Derivado, Escenario


@dataclass(frozen=True)
class Margen:
    ingreso: float
    costo_total: float
    por_tonelada: float
    porcentaje: float | None
    total_volumen: float


def _calcular(ingreso: float, costo: float, volumen: float) -> Margen:
    margen = ingreso - costo
    return Margen(
        ingreso=ingreso,
        costo_total=costo,
        por_tonelada=margen,
        porcentaje=margen / ingreso * 100 if ingreso > 0 else None,
        total_volumen=margen * volumen,
    )


def margen_derivado(derivado: Derivado, escenario: Escenario) -> Margen:
    ingreso = derivado.receta.unidades_por_tonelada * derivado.precio_unitario
    costo = (
        escenario.costo_coco_tonelada
        + derivado.costo_proceso
        + derivado.costo_empaque
        + derivado.costo_logistica
    )
    return _calcular(ingreso, costo, escenario.volumen_toneladas)


def margen_fresco(escenario: Escenario) -> Margen:
    return _calcular(
        escenario.precio_coco_fresco,
        escenario.costo_cosecha,
        escenario.volumen_toneladas,
    )
