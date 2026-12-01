"""Filas de texto listas para mostrar; no dependen de Streamlit ni de pandas."""

from motor.simulador import Resultado


def formato_cop(valor: float, decimales: int = 0) -> str:
    texto = f"{abs(valor):,.{decimales}f}".translate(str.maketrans(",.", ".,"))
    return f"-$ {texto}" if round(valor, decimales) < 0 else f"$ {texto}"


def formato_pct(valor: float | None) -> str:
    if valor is None:
        return "—"
    return f"{valor:.1f} %".replace(".", ",")


def filas_comparativas(resultado: Resultado) -> list[dict[str, str]]:
    recomendado = resultado.recomendado
    filas = []
    for puesto, posicion in enumerate(resultado.ranking, start=1):
        derivado, margen = posicion.derivado, posicion.margen
        filas.append({
            "Alternativa": derivado.nombre,
            "Elegibilidad": "Elegible" if posicion.recomendable else "No elegible",
            "Puesto": str(puesto),
            "Precio unitario": f"{formato_cop(derivado.precio_unitario)} / {derivado.receta.unidad}",
            "Ingreso / t": formato_cop(margen.ingreso),
            "Costo / t": formato_cop(margen.costo_total),
            "Margen / t": formato_cop(margen.por_tonelada),
            "Margen %": formato_pct(margen.porcentaje),
            "Margen total": formato_cop(margen.total_volumen),
            "Puntaje": f"{posicion.score:.1f}".replace(".", ","),
            "Recomendado": "✅" if posicion is recomendado else "",
        })
    fresco = resultado.fresco
    filas.append({
        "Alternativa": "Coco fresco",
        "Elegibilidad": "Línea base",
        "Puesto": "—",
        "Precio unitario": f"{formato_cop(fresco.ingreso)} / t",
        "Ingreso / t": formato_cop(fresco.ingreso),
        "Costo / t": formato_cop(fresco.costo_total),
        "Margen / t": formato_cop(fresco.por_tonelada),
        "Margen %": formato_pct(fresco.porcentaje),
        "Margen total": formato_cop(fresco.total_volumen),
        "Puntaje": "—",
        "Recomendado": "✅" if resultado.fresco_recomendado else "",
    })
    return filas
