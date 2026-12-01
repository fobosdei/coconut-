# Contexto del proyecto: simulador de decisiones para la cooperativa de coco

Documento de contexto funcional y técnico. Está pensado para que un compañero o un asistente de IA pueda entender el proyecto y trabajar en él sin haber visto el código antes.

- **Repositorio:** https://github.com/fobosdei/coconut-
- **Tipo:** proyecto académico USC
- **Lenguaje:** Python (probado con 3.13; el README indica 3.12)
- **Interfaz:** Streamlit + Plotly
- **Idioma del código:** español (identificadores, textos de interfaz, docstrings y pruebas)
- **Moneda:** pesos colombianos (COP)

---

## 1. Qué problema resuelve

Una cooperativa cosecha coco y debe decidir entre dos caminos:

1. vender el coco fresco, o
2. transformarlo en uno de cinco derivados.

La aplicación calcula el margen de cada alternativa con las mismas reglas, ordena los derivados con un puntaje multicriterio y recomienda una opción. Además permite probar escenarios cambiando precios, costos, volumen y pesos de decisión.

### Alternativas comparadas

| Id | Nombre | Rendimiento | Unidad | Inversión |
|---|---|---|---|---|
| `aceite` | Aceite de coco | 0,15 | L | alta |
| `agua` | Agua de coco envasada | 0,30 | L | media |
| `leche` | Leche de coco | 0,25 | L | media |
| `rallado` | Coco rallado deshidratado | 0,12 | kg | baja |
| `carbon` | Carbón activado de cáscara | 0,08 | kg | baja |
| — | Coco fresco (línea base) | — | t | — |

El rendimiento se expresa en unidades vendibles por kg de coco. Se multiplica por 1.000 para obtener unidades por tonelada.

---

## 2. Datos de entrada

Los datos viven en tres archivos JSON dentro de `datos/`. Son valores académicos de ejemplo, no datos reales de mercado, y se pueden editar.

### `datos/precios.json`

| Campo | Valor |
|---|---|
| `precio_coco_fresco` | 1.400.000 COP por tonelada |
| `volumen_toneladas` | 10 |

| Derivado | `precio_unitario` (COP por L o kg) | `demanda` (0 a 1) |
|---|---|---|
| aceite | 22.000 | 0,80 |
| agua | 6.500 | 0,90 |
| leche | 11.500 | 0,72 |
| rallado | 17.500 | 0,70 |
| carbon | 15.500 | 0,55 |

### `datos/costos.json`

Todos los costos están en COP por tonelada de coco.

| Campo | Valor | Quién lo paga |
|---|---|---|
| `costo_cosecha` | 900.000 | La venta en fresco |
| `costo_coco_tonelada` | 900.000 | Cada derivado, como materia prima |

| Derivado | Proceso | Empaque | Logística |
|---|---|---|---|
| aceite | 650.000 | 270.000 | 180.000 |
| agua | 430.000 | 380.000 | 220.000 |
| leche | 550.000 | 330.000 | 170.000 |
| rallado | 450.000 | 190.000 | 130.000 |
| carbon | 400.000 | 85.000 | 100.000 |

### `datos/derivados.json`

Contiene id, nombre, rendimiento, unidad e inversión de cada derivado (la tabla de la sección 1).

---

## 3. Reglas de negocio

### 3.1 Margen del coco fresco

```
ingreso           = precio_coco_fresco
costo_total       = costo_cosecha
margen_por_ton    = ingreso - costo_total
margen_porcentual = margen_por_ton / ingreso * 100     (indefinido si ingreso = 0)
margen_total      = margen_por_ton * volumen_toneladas
```

### 3.2 Margen de un derivado

```
ingreso        = rendimiento * 1000 * precio_unitario
costo_total    = costo_coco_tonelada + proceso + empaque + logistica
margen_por_ton = ingreso - costo_total
```

El margen porcentual y el margen total se calculan igual que en el fresco.

### 3.3 Puntaje multicriterio

Cada derivado recibe un puntaje de 0 a 100 que combina tres criterios:

```
puntaje = 100 * ( peso_margen    * margen_normalizado
                + peso_demanda   * demanda
                + peso_inversion * valor_inversion )
```

- **Pesos predeterminados:** margen 0,5; demanda 0,3; inversión 0,2. Los pesos se normalizan para que sumen 1, así que el usuario puede ingresar cualquier escala (por ejemplo 50/30/20).
- **`margen_normalizado`:** `(margen - mínimo) / (máximo - mínimo)` entre los derivados del escenario. El peor recibe 0 y el mejor 1. Si todos los márgenes son iguales, vale 0 para todos.
- **`valor_inversion`:** baja = 1,0; media = 0,5; alta = 0,2. Menos inversión puntúa mejor.
- **Validación:** se necesitan exactamente tres pesos, finitos, no negativos y al menos uno positivo.

### 3.4 Ranking

Los derivados se ordenan por:

1. puntaje descendente,
2. margen por tonelada descendente,
3. identificador ascendente.

El coco fresco no participa del ranking; es la línea base.

### 3.5 Recomendación

Un derivado es **recomendable** si cumple las dos condiciones:

- su margen por tonelada es mayor o igual a cero, y
- su margen por tonelada supera **estrictamente** al del coco fresco.

La recomendación es el primer derivado recomendable del ranking. Si ninguno cumple, se recomienda "Vender coco fresco" solo si su margen no es negativo; de lo contrario se informa que no hay opción con margen no negativo en el escenario. Un derivado puede liderar el ranking y aun así no ser recomendable.

La **mejora porcentual** frente al fresco se calcula solo si hay un recomendado y el margen del fresco es positivo:

```
mejora = (margen_recomendado - margen_fresco) / margen_fresco * 100
```

### 3.6 Variación de escenarios

A partir del escenario de referencia se puede crear uno ajustado con:

- un volumen nuevo,
- una variación porcentual del precio del coco fresco,
- una variación porcentual por derivado sobre su precio,
- una variación porcentual de costos, que se aplica a cosecha, materia prima, proceso, empaque y logística.

Toda variación debe ser mayor o igual a −100 %. El escenario de referencia nunca se modifica.

### 3.7 Sensibilidad y precio de equilibrio

- **Sensibilidad:** recalcula el margen de un derivado variando su precio evaluado de −30 % a +30 % en pasos de 5 % (13 puntos). El punto 0 % es el precio evaluado del escenario, no necesariamente el del JSON. Mantiene fijos los costos y el precio del fresco.
- **Umbral frente al fresco (`precio_equilibrio`):** precio mínimo no negativo al que el derivado iguala o supera el margen del fresco. La interfaz lo muestra redondeado. Si el empate algebraico sería a un precio negativo, en cero el derivado ya supera al fresco. Superar un margen fresco negativo no garantiza dejar de perder.

```
precio_equilibrio = max(0, (costo_total + margen_fresco) / (rendimiento * 1000))
```

### 3.8 Matriz BCG didáctica

La muestra de `ui/bcg.py` representa ventas sintéticas en COP, para un mismo canal y región hipotéticos, durante dos años completos y comparables. Por categoría:

- **Cuota relativa (X):** ventas propias del Año 2 ÷ ventas del mayor competidor externo del Año 2.
- **Crecimiento del mercado (Y):** `(total del Año 2 − total del Año 1) / total del Año 1`, expresado como porcentaje en la vista. El total incluye a todos los vendedores del canal.
- **Cortes ilustrativos:** cuota alta desde **1×** y crecimiento alto desde **10 %**, ambos inclusivos. La clase se decide antes de redondear los indicadores.

La muestra ubica a Aceite en Estrella, Leche en Vaca lechera, Agua en Interrogante y Coco rallado en Perro. No usa márgenes ni demanda del simulador, no altera sus recomendaciones y no representa datos de mercado ni una posición competitiva real.

---

## 4. Resultado del escenario de referencia

Con los datos actuales y 10 toneladas:

| Puesto | Derivado | Ingreso / t | Costo / t | Margen / t | Puntaje | Recomendable | Precio actual | Umbral aprox. vs. fresco |
|---|---|---|---|---|---|---|---|---|
| 1 | Aceite | 3.300.000 | 2.000.000 | 1.300.000 | 78,0 | Sí | 22.000 / L | 16.666,67 / L |
| 2 | Leche | 2.875.000 | 1.950.000 | 925.000 | 69,5 | Sí | 11.500 / L | 9.800,00 / L |
| 3 | Rallado | 2.100.000 | 1.670.000 | 430.000 | 62,8 | No | 17.500 / kg | 18.083,33 / kg |
| 4 | Agua | 1.950.000 | 1.930.000 | 20.000 | 45,6 | No | 6.500 / L | 8.100,00 / L |
| 5 | Carbón | 1.240.000 | 1.485.000 | −245.000 | 36,5 | No | 15.500 / kg | 24.812,50 / kg |
| — | Coco fresco | 1.400.000 | 900.000 | 500.000 | — | — | — | — |

- **Recomendación:** Aceite de coco, con una diferencia de +800.000 COP/t sobre el fresco.
- **Margen total del recomendado:** 13.000.000 COP, frente a 5.000.000 COP del fresco.
- **Mejora frente al fresco:** 160 %.

Si solo se baja el precio del aceite un 25 %, su precio evaluado es 16.500 COP/L y su margen cae a 475.000 COP/t, por debajo de los 500.000 COP/t del fresco. La recomendación cambia a Leche de coco (925.000 COP/t). El umbral del aceite sigue en aproximadamente 16.666,67 COP/L.

---

## 5. Limitaciones del modelo

- **Todo o nada:** cada alternativa usa el 100 % del volumen. No se evalúa repartir el coco entre varios productos.
- **La demanda no limita las ventas:** es un índice de 0 a 1 que solo suma al puntaje. El modelo supone que todo lo producido se vende.
- **La inversión no tiene monto:** es una categoría (baja, media, alta). No se calcula el costo de montar la planta ni el tiempo de recuperación.
- **Sin validación real:** precios, demanda, costos y rendimientos son supuestos académicos. Las fichas no certifican calidad y la matriz BCG no mide un mercado real.
- **El puntaje es relativo:** el margen se normaliza entre el peor y el mejor derivado, aunque la diferencia real sea pequeña. El coco fresco no entra en esa normalización.
- **Sin dimensión temporal:** no hay estacionalidad, vida útil del producto ni flujo de caja.
- **Dos costos del mismo concepto:** `costo_cosecha` y `costo_coco_tonelada` valen lo mismo hoy. Si se edita solo uno, la comparación entre fresco y derivados queda desbalanceada.

---

## 6. Arquitectura

`app.py` orquesta el motor y la interfaz. Las vistas dependen del motor; el motor no importa la app ni la interfaz.

```
app.py → ui/
app.py → motor/
ui/    → motor/
motor/ → datos/*.json (lectura mediante Escenario.desde_json)
```

### Estructura de archivos

```
app.py                  Streamlit; compone el simulador y la vista BCG en pestañas
.streamlit/config.toml  Tema claro local (colores, tipografía y barra lateral)
requirements.txt        streamlit, plotly, streamlit-option-menu, pandas, pytest (sin versiones fijas)
pytest.ini              testpaths = tests, pythonpath = .
datos/
  precios.json
  costos.json
  derivados.json
motor/                  Lógica de negocio; Python puro, sin librerías externas
  modelos.py            Receta, Derivado, Escenario, validación y carga desde JSON
  margenes.py           Margen, margen_derivado, margen_fresco
  scoring.py            Posicion, normalizar_pesos, ranking
  simulador.py          Resultado, evaluar, variar_escenario, sensibilidad, precio_equilibrio
  bcg.py                Indicadores y clasificación de la BCG didáctica, sin depender del escenario
ui/
  controles.py          Barra lateral; devuelve el Escenario ajustado
  tablas.py             Formato COP y porcentaje; filas de la tabla comparativa (sin Streamlit ni pandas)
  graficos.py           Figuras de Plotly
  bcg.py                Datos sintéticos y vista independiente de la matriz BCG
tests/
  test_motor.py         Pruebas del simulador y de la BCG
  test_ui.py            Pruebas de formato y tabla
  test_app.py           Pruebas de la app con Streamlit AppTest
docs/                   Guía de presentación en PDF y fuente HTML imprimible
```

### API del motor

**`motor/modelos.py`**

| Elemento | Descripción |
|---|---|
| `INVERSION` | `{"baja": 1.0, "media": 0.5, "alta": 0.2}` |
| `PESOS_PREDETERMINADOS` | `(0.5, 0.3, 0.2)` en orden margen, demanda, inversión |
| `validar_numero(valor, etiqueta, minimo=0)` | Lanza `ValueError` si el valor no es finito o es menor al mínimo |
| `Receta(rendimiento, unidad)` | Propiedad `unidades_por_tonelada = rendimiento * 1000`. El rendimiento debe ser mayor que cero |
| `Derivado(id, nombre, receta, inversion, precio_unitario, demanda, costo_proceso, costo_empaque, costo_logistica)` | Valida inversión, precios, costos y demanda entre 0 y 1 |
| `Escenario(derivados, volumen_toneladas, precio_coco_fresco, costo_cosecha, costo_coco_tonelada, pesos, nombre)` | Valida números e ids únicos |
| `Escenario.desde_json(carpeta=None)` | Carga los tres JSON; por defecto usa `datos/` |

**`motor/margenes.py`**

| Elemento | Descripción |
|---|---|
| `Margen(ingreso, costo_total, por_tonelada, porcentaje, total_volumen)` | `porcentaje` es `None` si el ingreso es cero |
| `margen_derivado(derivado, escenario) -> Margen` | Regla 3.2 |
| `margen_fresco(escenario) -> Margen` | Regla 3.1 |

**`motor/scoring.py`**

| Elemento | Descripción |
|---|---|
| `Posicion(derivado, margen, score, recomendable)` | Una fila del ranking |
| `normalizar_pesos(pesos) -> tuple` | Devuelve tres pesos que suman 1 |
| `ranking(escenario) -> tuple[Posicion, ...]` | Reglas 3.3, 3.4 y la condición de 3.5 |

**`motor/simulador.py`**

| Elemento | Descripción |
|---|---|
| `Resultado(fresco, ranking)` | `recomendado`, `fresco_recomendado`, `recomendacion`, `diferencia_frente_al_fresco` y `mejora_porcentual` |
| `evaluar(escenario) -> Resultado` | Punto de entrada principal |
| `variar_escenario(escenario, *, volumen_toneladas, variaciones_precios, variacion_fresco_pct, variacion_costos_pct) -> Escenario` | Regla 3.6 |
| `sensibilidad(derivado, escenario) -> tuple[PuntoSensibilidad, ...]` | Regla 3.7 |
| `precio_equilibrio(derivado, escenario) -> float` | Regla 3.7 |
| `PuntoSensibilidad(variacion_pct, precio_unitario, margen_por_tonelada)` | Un punto de la curva |

### API de la interfaz

| Elemento | Archivo | Descripción |
|---|---|---|
| `escenario_desde_controles(referencia) -> Escenario \| None` | `ui/controles.py` | Dibuja la barra lateral. Devuelve `None` y muestra un error si los tres pesos son cero |
| `formato_cop(valor, decimales=0) -> str` | `ui/tablas.py` | `1300000` → `"$ 1.300.000"`; `-245000` → `"-$ 245.000"` |
| `formato_pct(valor) -> str` | `ui/tablas.py` | `39.39` → `"39,4 %"`; `None` → `"—"` |
| `filas_comparativas(resultado) -> list[dict]` | `ui/tablas.py` | Ranking con elegibilidad y recomendación; fresco al final como línea base |
| `figura_margenes(resultado)` | `ui/graficos.py` | Barras horizontales, rayadas si el derivado no cumple el filtro de margen |
| `figura_sensibilidad(puntos, margen_base, precio_equilibrio, unidad)` | `ui/graficos.py` | Curva de margen según precio, con líneas de margen del fresco y umbral de comparación |

### Pantalla de la aplicación

- **Barra lateral:**
  - Volumen de coco en toneladas.
  - Variación del precio del coco fresco y de los costos, de −50 % a +50 % en pasos de 5 %.
  - **Ajustes avanzados:** desplegables **Precios de los derivados** y **Pesos de decisión** (margen, demanda e inversión baja, de 0 a 100).
  - **Restablecer valores:** borra el estado de la sesión y reejecuta la app; hay una incidencia visual del deslizador (sección 11).
- **Recomendación:** márgenes comparados por tonelada, diferencia y volumen, con motivo de la decisión, totales y mejora porcentual cuando se define.
- **Comparación de alternativas:** gráfico de márgenes con línea del fresco y barras rayadas para los no elegibles; **Detalle por alternativa** ordenado por puntaje, con elegibilidad y recomendación separadas.
- **Sensibilidad al precio:** selector **Derivado**, precios unitarios de referencia y evaluado, umbral frente al fresco, gráfico y desplegable **Puntos de la curva**.
- **Fichas ilustrativas · Ejemplo académico:** humedad del aceite según ficha técnica del comprador, con evidencia pendiente; harina como hipótesis fuera del escenario y del ranking.
- **Matriz BCG:** pestaña separada con gráfico, tabla y desglose de ventas sintéticas, independientes del escenario (sección 3.8).

---

## 7. Decisiones de diseño

- **Datos inmutables:** todas las clases del motor son `dataclass(frozen=True)`. Variar un escenario crea una copia con `replace`.
- **Validación al construir:** los valores inválidos fallan con `ValueError` al crear el objeto, no durante un cálculo.
- **El motor no conoce la interfaz:** `motor/` no importa Streamlit, Plotly ni pandas.
- **Las reglas de negocio viven en `motor/`:** `app.py` y `ui/` orquestan los cálculos del motor, leen controles, formatean y renderizan. `ui/bcg.py` aloja la muestra didáctica y delega su clasificación a `motor/bcg.py`.
- **Pruebas sin dependencias:** el motor y `ui/tablas.py` corren con `unittest` sin instalar nada; AppTest se omite si faltan sus dependencias.
- **Streamlit reejecuta `app.py` completo** cada vez que cambia un control. Los datos de referencia se cargan con `st.cache_data`.

---

## 8. Cómo ejecutar

En Windows, con PowerShell en la carpeta del repositorio:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

- Si no está instalado Python 3.12, sirve otra versión reciente cambiando `-3.12` (por ejemplo `-3.13`).
- La app queda en `http://localhost:8501`.
- Las pruebas que no usan AppTest también corren sin instalar dependencias: `python -m unittest discover -s tests -v`.
- En Linux o WSL: `python3.12 -m venv .venv` y `.venv/bin/python` en lugar de `.\.venv\Scripts\python.exe`.

---

## 9. Pruebas

Las pruebas usan `unittest.TestCase`:

- **`tests/test_motor.py`:** márgenes, recomendación, ranking, sensibilidad y validaciones; cuatro cuadrantes de BCG, fronteras y entradas inválidas.
- **`tests/test_ui.py`:** formato de COP y porcentajes, orden de las filas, fila del coco fresco y marca del recomendado.
- **`tests/test_app.py`:** arranque, variación de aceite, coherencia entre curva y tabla, márgenes negativos, separación de la BCG y restablecimiento del estado de widgets en AppTest.

`streamlit.testing.v1.AppTest` ejecuta la app sin navegador. Comprueba estado y datos de interfaz, no la posición visual de los deslizadores ni la legibilidad en proyector.

---

## 10. Presentación del MVP

La demo académica guiada es viable para el escenario conocido: sesión nueva, 10 t, variaciones en 0 %, y luego solo aceite a −25 %. El ensayo manual en el entorno final y con proyector sigue pendiente. La [guía de presentación en PDF](docs/guia-presentacion-mvp.pdf) contiene el guion, las mitigaciones y los puntos de decisión; es un respaldo explicativo para acompañar la demostración.

En términos de Arquitectura Empresarial, el motor, la interfaz y las pruebas apoyan la comparación. Comercial valida precio y canal; Producción valida calidad, rendimiento y costos; el comité decide si corresponde un piloto con esa evidencia, no con el ranking por sí solo.

---

## 11. Deuda técnica conocida

- **`requirements.txt` sin versiones fijas:** una versión futura de Streamlit o Plotly puede romper la app.
- **Dependencias sin uso:** `streamlit-option-menu` no se importa en ningún archivo; `pandas` tampoco se importa directamente.
- **Caché de datos:** si se edita un JSON con la app abierta, hay que reiniciarla para ver el cambio.
- **Restablecimiento visual:** el cálculo puede volver al caso base sin que el deslizador vuelva visualmente a su posición inicial. Para el recorrido en vivo, iniciar una sesión nueva del navegador o volver a abrir la app, sin depender del botón.
- **Empates con rendimientos decimales:** `rendimiento * 1000` se calcula como `float` antes de la conversión a `Decimal`. Residuos de representación pueden romper un empate estricto; no afectan el caso base ni el recorrido de aceite a −25 % verificados con la muestra local.
- **Cobertura visual pendiente:** AppTest no sustituye un ensayo de gráficos y controles renderizados en el entorno de presentación.
- **Historial de git heredado:** debajo del primer commit del proyecto hay commits de otro repositorio sin relación con el simulador.

---

## 12. Convenciones para contribuir

- Código, textos de interfaz y pruebas en español, como el resto del proyecto.
- Mensajes de commit en formato Conventional Commits (`feat:`, `fix:`, `docs:`, etc.).
- Las reglas de negocio nuevas van en `motor/`, con su prueba en `tests/test_motor.py`.
- La interfaz no debe duplicar cálculos del motor.
- Trabajar sobre `develop`; `main` solo recibe cambios por pull request.
