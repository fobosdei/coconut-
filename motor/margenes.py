"""Cálculos por tonelada de coco y totales para el volumen del escenario."""

from dataclasses import dataclass
from decimal import Decimal

from .modelos import Derivado, Escenario


@dataclass(frozen=True)
class Margen:
    ingreso: float
    costo_total: float
    por_tonelada: float
    porcentaje: float | None
    total_volumen: float


def _decimal(valor: float) -> Decimal:
    return Decimal(str(valor))


def _calcular(ingreso: Decimal, costo: Decimal, volumen: float) -> Margen:
    # Opera con los importes decimales antes de volver a la API de float.
    margen = ingreso - costo
    return Margen(
        ingreso=float(ingreso),
        costo_total=float(costo),
        por_tonelada=float(margen),
        porcentaje=float(margen / ingreso * 100) if ingreso > 0 else None,
        total_volumen=float(margen * _decimal(volumen)),
    )


def margen_derivado(derivado: Derivado, escenario: Escenario) -> Margen:
    ingreso = _decimal(derivado.receta.unidades_por_tonelada) * _decimal(derivado.precio_unitario)
    costo = (
        _decimal(escenario.costo_coco_tonelada)
        + _decimal(derivado.costo_proceso)
        + _decimal(derivado.costo_empaque)
        + _decimal(derivado.costo_logistica)
    )
    return _calcular(ingreso, costo, escenario.volumen_toneladas)


def margen_fresco(escenario: Escenario) -> Margen:
    return _calcular(
        _decimal(escenario.precio_coco_fresco),
        _decimal(escenario.costo_cosecha),
        escenario.volumen_toneladas,
    )
