"""Entradas inmutables del simulador, con importes en pesos colombianos."""

import json
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

INVERSION = {"baja": 1.0, "media": 0.5, "alta": 0.2}
PESOS_PREDETERMINADOS = (0.5, 0.3, 0.2)


def validar_numero(valor: float, etiqueta: str, minimo: float = 0) -> None:
    if not isfinite(valor) or valor < minimo:
        raise ValueError(f"{etiqueta} debe ser un número finito mayor o igual a {minimo}.")


@dataclass(frozen=True)
class Receta:
    rendimiento: float
    unidad: str

    def __post_init__(self):
        validar_numero(self.rendimiento, "El rendimiento")
        if self.rendimiento == 0:
            raise ValueError("El rendimiento debe ser mayor que cero.")

    @property
    def unidades_por_tonelada(self) -> float:
        return self.rendimiento * 1000


@dataclass(frozen=True)
class Derivado:
    id: str
    nombre: str
    receta: Receta
    inversion: str
    precio_unitario: float
    demanda: float
    costo_proceso: float
    costo_empaque: float
    costo_logistica: float

    def __post_init__(self):
        if self.inversion not in INVERSION:
            raise ValueError("La inversión debe ser baja, media o alta.")
        validar_numero(self.precio_unitario, "El precio unitario")
        validar_numero(self.demanda, "La demanda")
        if self.demanda > 1:
            raise ValueError("La demanda debe estar entre 0 y 1.")
        validar_numero(self.costo_proceso, "El costo de proceso")
        validar_numero(self.costo_empaque, "El costo de empaque")
        validar_numero(self.costo_logistica, "El costo de logística")


@dataclass(frozen=True)
class Escenario:
    derivados: tuple[Derivado, ...]
    volumen_toneladas: float
    precio_coco_fresco: float
    costo_cosecha: float
    costo_coco_tonelada: float
    pesos: tuple[float, float, float] = PESOS_PREDETERMINADOS
    nombre: str = "Referencia"

    def __post_init__(self):
        validar_numero(self.volumen_toneladas, "El volumen")
        validar_numero(self.precio_coco_fresco, "El precio del coco fresco")
        validar_numero(self.costo_cosecha, "El costo de cosecha")
        validar_numero(self.costo_coco_tonelada, "El costo del coco por tonelada")
        ids = {derivado.id for derivado in self.derivados}
        if len(ids) != len(self.derivados):
            raise ValueError("Cada derivado debe tener un identificador único.")

    @classmethod
    def desde_json(cls, carpeta: Path | None = None) -> "Escenario":
        carpeta = carpeta if carpeta is not None else Path(__file__).resolve().parents[1] / "datos"
        recetas, costos, precios = (
            json.loads((carpeta / archivo).read_text(encoding="utf-8"))
            for archivo in ("derivados.json", "costos.json", "precios.json")
        )
        derivados = []
        for receta in recetas["derivados"]:
            codigo = receta["id"]
            costo = costos["derivados"][codigo]
            derivados.append(
                Derivado(
                    id=codigo,
                    nombre=receta["nombre"],
                    receta=Receta(receta["rendimiento"], receta["unidad"]),
                    inversion=receta["inversion"],
                    costo_proceso=costo["proceso"],
                    costo_empaque=costo["empaque"],
                    costo_logistica=costo["logistica"],
                    **precios["derivados"][codigo],
                )
            )
        return cls(
            derivados=tuple(derivados),
            volumen_toneladas=precios["volumen_toneladas"],
            precio_coco_fresco=precios["precio_coco_fresco"],
            costo_cosecha=costos["costo_cosecha"],
            costo_coco_tonelada=costos["costo_coco_tonelada"],
        )
