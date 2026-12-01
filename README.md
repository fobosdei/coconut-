# Simulador de decisiones para la cooperativa de coco

Proyecto académico USC. Compara la venta de coco fresco con la producción de cinco derivados a partir de precios, rendimientos y costos de ejemplo. El repositorio incluye el arranque de Streamlit y el motor de cálculo. Los controles interactivos y las capturas corresponden a fases posteriores.

## Instalación en Windows

Abre PowerShell en la carpeta del repositorio con Python 3.12 instalado.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

En Linux o WSL, usa `python3.12 -m venv .venv` y `.venv/bin/python` para los tres comandos siguientes. La suite también se puede ejecutar sin instalar dependencias con `python -m unittest discover -s tests -v`.

## Supuestos del motor

- Los JSON contienen datos académicos editables. Los rendimientos se expresan en L o kg vendibles por kg de coco y se multiplican por 1.000 al calcular el ingreso por tonelada.
- Cada alternativa usa todo el volumen del escenario. Los precios de derivados están en COP por unidad vendible y los costos en COP por tonelada de coco.
- La recomendación toma el derivado mejor puntuado entre los que tienen margen no negativo y superan estrictamente al coco fresco. Cuando ninguno cumple, recomienda vender fresco.
- Si todos los márgenes están empatados, su aporte al puntaje es cero para todos. Los empates de puntaje se ordenan por margen descendente y luego por identificador. Se requiere al menos un peso positivo.
- El margen porcentual se muestra como indefinido si el ingreso es cero. La mejora porcentual frente al coco fresco se calcula cuando su margen es positivo.
- La variación de costos se aplica a cosecha, materia prima, proceso, empaque y logística. La sensibilidad mantiene fijos esos costos y el precio de venta fresca. Si el precio que igualaría la línea base fuese negativo, el umbral comercial devuelto es cero.
