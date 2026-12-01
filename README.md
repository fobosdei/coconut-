# Simulador de decisiones para la cooperativa de coco

MVP académico USC. Compara la venta de coco fresco con la transformación en uno de cinco derivados. La interfaz en Streamlit muestra márgenes, ranking multicriterio, recomendación y sensibilidad al precio con datos de ejemplo. Las fichas explicitan evidencia pendiente y la matriz BCG es un ejercicio estratégico independiente.

**Presentación:** [Guía del MVP en PDF](docs/guia-presentacion-mvp.pdf) · [Contexto funcional y técnico](CONTEXTO.md)

## Estructura

- `app.py`: conecta la interfaz y el motor; organiza **Simulador** y **Matriz BCG**.
- `motor/`: modelos, márgenes, puntaje, simulación e indicadores BCG. No depende de Streamlit.
- `ui/`: controles, tablas, gráficos de Plotly y vista BCG con su muestra sintética.
- `.streamlit/config.toml`: tema claro local.
- `datos/`: JSON editables con precios, costos y rendimientos.
- `tests/`: pruebas del motor, formato y aplicación Streamlit sin navegador (AppTest).
- `docs/`: PDF de presentación y su fuente HTML editable.

## Instalación en Windows

Abre PowerShell en la carpeta del repositorio con Python 3.12 instalado.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

En Linux o WSL, usa `python3.12 -m venv .venv` y `.venv/bin/python` para los tres comandos siguientes. `python -m unittest discover -s tests -v` también funciona sin instalar dependencias; en ese caso omite AppTest.

## Demo rápida

1. Abre una sesión nueva del navegador. En **Simulador**, verifica 10 t y variaciones en 0 %. El caso base recomienda aceite: $ 1.300.000 COP/t frente a $ 500.000 COP/t del fresco (+160 %).
2. En **Ajustes avanzados → Precios de los derivados**, cambia solo **Aceite de coco** a −25 %. La leche pasa a ser la recomendación. Selecciona **Aceite de coco** en **Sensibilidad al precio** y abre **Puntos de la curva**.
3. Abre **Fichas ilustrativas · Ejemplo académico** para ver la evidencia pendiente del aceite y por qué la harina no entra en el ranking. Después, abre **Matriz BCG**: gráfico y tabla no cambian con el escenario.

**Antes de presentar:** no dependas de **Restablecer valores** en vivo: el cálculo puede volver al caso base sin que el deslizador vuelva visualmente a 0 %. Abre otra sesión o vuelve a abrir la app. El ensayo en el entorno final con proyector está pendiente. Conserva el PDF local como respaldo explicativo.

## Supuestos del motor

- Los JSON contienen datos académicos editables. Los rendimientos se expresan en L o kg vendibles por kg de coco y se multiplican por 1.000 al calcular el ingreso por tonelada.
- Las alternativas son excluyentes y se supone que se vende todo lo producido. La demanda solo aporta al puntaje y la inversión es cualitativa. Los resultados no validan precios, calidad ni una oportunidad comercial.
- Los precios de derivados están en COP por unidad vendible y los costos en COP por tonelada de coco.
- La recomendación toma el primer derivado del ranking con margen no negativo y que supere estrictamente al fresco. Si ninguno cumple, solo recomienda vender fresco si su margen no es negativo; de lo contrario no hay opción con margen no negativo en el modelo.
- Si todos los márgenes están empatados, su aporte al puntaje es cero para todos. Los empates de puntaje se ordenan por margen descendente y luego por identificador. Se requiere al menos un peso positivo.
- El margen porcentual se muestra como indefinido si el ingreso es cero. La mejora porcentual frente al coco fresco se calcula cuando su margen es positivo.
- La variación de costos se aplica a cosecha, materia prima, proceso, empaque y logística. La sensibilidad mantiene fijos esos costos y el precio de venta fresca. El umbral es de comparación, no de rentabilidad: si el empate algebraico se da por debajo de cero, el umbral es cero y allí el derivado ya supera al fresco. Si el fresco pierde, superar su margen no garantiza un margen no negativo.

## Regenerar la guía

Abre la [fuente HTML local](docs/guia-presentacion-mvp.html) en Chrome o Edge e imprime a PDF en A4 vertical, escala 100 %, márgenes predeterminados del documento, sin encabezados ni pies del navegador y con gráficos de fondo.
