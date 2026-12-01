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

La recomendación es el primer derivado recomendable del ranking. Si ninguno cumple, se recomienda "Vender coco fresco". Un derivado puede liderar el ranking y aun así no ser recomendable.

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

- **Sensibilidad:** recalcula el margen de un derivado variando su precio de −30 % a +30 % en pasos de 5 % (13 puntos). Mantiene fijos los costos y el precio del fresco.
- **Precio de equilibrio:** precio mínimo al que el derivado iguala el margen del fresco.

```
precio_equilibrio = max(0, (costo_total + margen_fresco) / (rendimiento * 1000))
```

---

## 4. Resultado del escenario de referencia

Con los datos actuales y 10 toneladas:

| Puesto | Derivado | Ingreso / t | Costo / t | Margen / t | Puntaje | Recomendable | Precio actual | Precio de equilibrio |
|---|---|---|---|---|---|---|---|---|
| 1 | Aceite | 3.300.000 | 2.000.000 | 1.300.000 | 78,0 | Sí | 22.000 / L | 16.667 / L |
| 2 | Leche | 2.875.000 | 1.950.000 | 925.000 | 69,5 | Sí | 11.500 / L | 9.800 / L |
| 3 | Rallado | 2.100.000 | 1.670.000 | 430.000 | 62,8 | No | 17.500 / kg | 18.083 / kg |
| 4 | Agua | 1.950.000 | 1.930.000 | 20.000 | 45,6 | No | 6.500 / L | 8.100 / L |
| 5 | Carbón | 1.240.000 | 1.485.000 | −245.000 | 36,5 | No | 15.500 / kg | 24.812 / kg |
| — | Coco fresco | 1.400.000 | 900.000 | 500.000 | — | — | — | — |

- **Recomendación:** Aceite de coco.
- **Margen total del recomendado:** 13.000.000 COP, frente a 5.000.000 COP del fresco.
- **Mejora frente al fresco:** 160 %.

---

## 5. Limitaciones del modelo

- **Todo o nada:** cada alternativa usa el 100 % del volumen. No se evalúa repartir el coco entre varios productos.
- **La demanda no limita las ventas:** es un índice de 0 a 1 que solo suma al puntaje. El modelo supone que todo lo producido se vende.
- **La inversión no tiene monto:** es una categoría (baja, media, alta). No se calcula el costo de montar la planta ni el tiempo de recuperación.
- **El puntaje es relativo:** el margen se normaliza entre el peor y el mejor derivado, aunque la diferencia real sea pequeña. El coco fresco no entra en esa normalización.
- **Sin dimensión temporal:** no hay estacionalidad, vida útil del producto ni flujo de caja.
- **Dos costos del mismo concepto:** `costo_cosecha` y `costo_coco_tonelada` valen lo mismo hoy. Si se edita solo uno, la comparación entre fresco y derivados queda desbalanceada.

---

## 6. Arquitectura

Las dependencias van en un solo sentido:

```
app.py  →  ui/  →  motor/  →  datos/*.json
```

### Estructura de archivos

```
app.py                  Página de Streamlit; conecta controles, motor, tabla y gráficos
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
ui/
  controles.py          Barra lateral; devuelve el Escenario ajustado
  tablas.py             Formato COP y porcentaje; filas de la tabla comparativa (sin Streamlit ni pandas)
  graficos.py           Figuras de Plotly
tests/
  test_motor.py         10 pruebas del motor
  test_ui.py            6 pruebas de formato y tabla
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
| `Resultado(fresco, ranking)` | Propiedades `recomendado`, `recomendacion` y `mejora_porcentual` |
| `evaluar(escenario) -> Resultado` | Punto de entrada principal |
| `variar_escenario(escenario, *, volumen_toneladas, variaciones_precios, variacion_fresco_pct, variacion_costos_pct) -> Escenario` | Regla 3.6 |
| `sensibilidad(derivado, escenario) -> tuple[PuntoSensibilidad, ...]` | Regla 3.7 |
| `precio_equilibrio(derivado, escenario) -> float` | Regla 3.7 |
| `PuntoSensibilidad(variacion_pct, precio_unitario, margen_por_tonelada)` | Un punto de la curva |

### API de la interfaz

| Elemento | Archivo | Descripción |
|---|---|---|
| `escenario_desde_controles(referencia) -> Escenario \| None` | `ui/controles.py` | Dibuja la barra lateral. Devuelve `None` y muestra un error si los tres pesos son cero |
| `formato_cop(valor) -> str` | `ui/tablas.py` | `1300000` → `"$ 1.300.000"`; `-245000` → `"-$ 245.000"` |
| `formato_pct(valor) -> str` | `ui/tablas.py` | `39.39` → `"39,4 %"`; `None` → `"—"` |
| `filas_comparativas(resultado) -> list[dict]` | `ui/tablas.py` | Filas del ranking más la fila del coco fresco al final |
| `figura_margenes(resultado)` | `ui/graficos.py` | Barras horizontales; verde si supera al fresco, rojo si no |
| `figura_sensibilidad(puntos, margen_base, precio_equilibrio, unidad)` | `ui/graficos.py` | Curva de margen según precio, con líneas de margen del fresco y precio de equilibrio |

### Pantalla de la aplicación

- **Barra lateral:**
  - Volumen de coco en toneladas.
  - Variación del precio del coco fresco y de los costos, de −50 % a +50 % en pasos de 5 %.
  - Variación del precio de cada derivado, dentro de un desplegable.
  - Pesos de decisión de 0 a 100: margen, demanda e inversión baja.
  - Botón "Restablecer valores", que borra el estado de la sesión.
- **Recomendación:** cuatro indicadores (alternativa recomendada, margen total, margen del fresco y mejora porcentual).
- **Comparación de alternativas:** tabla y gráfico de márgenes.
- **Sensibilidad al precio:** selector de derivado, gráfico y texto con el precio de equilibrio.

---

## 7. Decisiones de diseño

- **Datos inmutables:** todas las clases del motor son `dataclass(frozen=True)`. Variar un escenario crea una copia con `replace`.
- **Validación al construir:** los valores inválidos fallan con `ValueError` al crear el objeto, no durante un cálculo.
- **El motor no conoce la interfaz:** `motor/` no importa Streamlit, Plotly ni pandas.
- **La interfaz no calcula:** toda regla de negocio vive en `motor/`. `ui/` solo lee controles, da formato y dibuja.
- **Pruebas sin dependencias:** `ui/tablas.py` no usa Streamlit ni pandas, así que toda la suite corre con `unittest` sin instalar nada.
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
- La suite también corre sin instalar dependencias: `python -m unittest discover -s tests -v`.
- En Linux o WSL: `python3.12 -m venv .venv` y `.venv/bin/python` en lugar de `.\.venv\Scripts\python.exe`.

---

## 9. Pruebas

Hay 16 pruebas, todas con `unittest.TestCase`:

- **`tests/test_motor.py` (10):** márgenes, línea base, recomendación, filtro de margen negativo, efecto de los pesos, normalización de pesos, precio de equilibrio, sensibilidad, variación de escenarios y validaciones.
- **`tests/test_ui.py` (6):** formato de pesos y porcentajes, orden de las filas, fila del coco fresco y marca del recomendado.

`ui/graficos.py` y `ui/controles.py` no tienen pruebas unitarias. Se comprobaron con una corrida automática de la app usando `streamlit.testing.v1.AppTest`.

---

## 10. Estado y ramas

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Motor de cálculo | En `main` |
| 2 | Interfaz interactiva | En `develop` (commit `0cf803f`), sin pull request hacia `main` |

El README menciona además capturas de la aplicación como fase posterior; no están hechas ni priorizadas.

---

## 11. Deuda técnica conocida

- **`requirements.txt` sin versiones fijas:** una versión futura de Streamlit o Plotly puede romper la app.
- **Dependencias sin uso:** `streamlit-option-menu` no se importa en ningún archivo; `pandas` tampoco se importa directamente.
- **Caché de datos:** si se edita un JSON con la app abierta, hay que reiniciarla para ver el cambio.
- **Sin pruebas unitarias para gráficos y controles.**
- **Historial de git heredado:** debajo del primer commit del proyecto hay commits de otro repositorio sin relación con el simulador.
- **No existe un documento de requerimientos** en el repositorio. Las fases se dedujeron del README y del código.

---

## 12. Convenciones para contribuir

- Código, textos de interfaz y pruebas en español, como el resto del proyecto.
- Mensajes de commit en formato Conventional Commits (`feat:`, `fix:`, `docs:`, etc.).
- Las reglas de negocio nuevas van en `motor/`, con su prueba en `tests/test_motor.py`.
- La interfaz no debe duplicar cálculos del motor.
- Trabajar sobre `develop`; `main` solo recibe cambios por pull request.
