"""Estilos visuales de la aplicación: barra lateral flotante, tarjetas y tipografía.

Solo presentación: no altera textos, controles ni cálculos. Se inyecta una vez
por ejecución con ``aplicar_estilo()`` desde ``app.py``.
"""

import streamlit as st

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ============ Base y fondo ============ */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(900px 420px at 85% -8%, rgba(23, 100, 109, 0.10), transparent 60%),
        linear-gradient(180deg, #F3F8F8 0%, #EAF1F1 100%);
}

header[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stMainBlockContainer"] {
    padding-top: 1.4rem;
    max-width: 1240px;
}

/* ============ Encabezado tipo hero ============ */
.franja-superior {
    height: 6px;
    border-radius: 999px;
    background: linear-gradient(90deg, #17646D 0%, #2E8B6E 55%, #8AB661 100%);
    box-shadow: 0 2px 10px rgba(23, 100, 109, 0.25);
    margin-bottom: 1.3rem;
}

h1 {
    font-weight: 800 !important;
    letter-spacing: -0.025em;
    color: #123C44;
    background: linear-gradient(90deg, #0F3B42 0%, #17646D 60%, #2E8B6E 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}

@supports not ((-webkit-background-clip: text) or (background-clip: text)) {
    h1 { color: #123C44; -webkit-text-fill-color: currentColor; }
}

h2, h3 {
    font-weight: 700 !important;
    letter-spacing: -0.01em;
    color: #14333B;
}

h4 {
    font-weight: 700 !important;
    color: #17646D;
}

[data-testid="stCaptionContainer"] {
    color: #6A838B;
}

/* ============ Barra lateral flotante ============ */
section[data-testid="stSidebar"] {
    background-color: transparent !important;
    border-right: none !important;
    box-shadow: none !important;
}

section[data-testid="stSidebar"] > div:first-child {
    background: linear-gradient(165deg, #FFFFFF 0%, #F0F6F6 100%) !important;
    border: 1px solid rgba(18, 60, 68, 0.10);
    border-radius: 20px;
    box-shadow: 0 20px 45px rgba(18, 60, 68, 0.14), 0 2px 6px rgba(18, 60, 68, 0.06);
    margin: 14px 10px 14px 14px;
    height: calc(100% - 28px) !important;
    backdrop-filter: blur(10px);
}

section[data-testid="stSidebar"] ::-webkit-scrollbar {
    width: 8px;
}
section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
    background: rgba(23, 100, 109, 0.25);
    border-radius: 8px;
}
section[data-testid="stSidebar"] ::-webkit-scrollbar-track {
    background: transparent;
}

.marca {
    font-size: 1.1rem;
    font-weight: 800;
    letter-spacing: -0.01em;
    color: #123C44;
    margin-bottom: .1rem;
}
.marca span {
    background: linear-gradient(90deg, #17646D, #2E8B6E);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}

section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    font-size: .8rem !important;
    font-weight: 700 !important;
    letter-spacing: .1em;
    text-transform: uppercase;
    color: #52707A !important;
    border-bottom: 1px solid rgba(18, 60, 68, 0.08);
    padding-bottom: .45rem;
}

/* ============ Controles ============ */
[data-testid="stWidgetLabel"] p {
    font-weight: 600;
    color: #2C4A52;
    font-size: .88rem;
}

section[data-testid="stSidebar"] .stButton > button {
    background: linear-gradient(135deg, #17646D 0%, #0F4C53 100%);
    color: #FFFFFF;
    border: none;
    border-radius: 12px;
    font-weight: 600;
    letter-spacing: .01em;
    padding: .55rem 1rem;
    box-shadow: 0 6px 16px rgba(23, 100, 109, 0.30);
    transition: transform .15s ease, box-shadow .15s ease;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 9px 22px rgba(23, 100, 109, 0.38);
    color: #FFFFFF;
}
section[data-testid="stSidebar"] .stButton > button:active {
    transform: translateY(0);
}

[data-testid="stNumberInput"] input,
[data-baseweb="select"] > div {
    border-radius: 10px !important;
}

/* ============ Tarjetas ============ */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid rgba(18, 60, 68, 0.09) !important;
    border-radius: 18px !important;
    box-shadow: 0 12px 32px rgba(18, 60, 68, 0.07), 0 1px 3px rgba(18, 60, 68, 0.05);
    padding: 1.1rem 1.35rem 1.35rem;
    transition: box-shadow .25s ease;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: 0 16px 40px rgba(18, 60, 68, 0.10), 0 2px 6px rgba(18, 60, 68, 0.06);
}

/* ============ Métricas tipo KPI ============ */
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #F6FAFA 0%, #EDF4F4 100%);
    border: 1px solid rgba(23, 100, 109, 0.14);
    border-left: 4px solid #17646D;
    border-radius: 14px;
    padding: .85rem 1.05rem;
    box-shadow: 0 2px 8px rgba(18, 60, 68, 0.05);
}
[data-testid="stMetricLabel"] * {
    font-size: .72rem !important;
    font-weight: 700 !important;
    letter-spacing: .05em;
    text-transform: uppercase;
    color: #52707A !important;
}
[data-testid="stMetricValue"] * {
    font-weight: 800 !important;
    color: #123C44 !important;
}

/* ============ Pestañas tipo píldora ============ */
.stTabs [data-baseweb="tab-list"] {
    gap: .25rem;
    background: #E3EEEE;
    border: 1px solid rgba(18, 60, 68, 0.06);
    border-radius: 999px;
    padding: .3rem;
    width: fit-content;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 999px;
    background: transparent;
    border: none;
    font-weight: 600;
    color: #52707A;
    padding: .4rem 1.2rem;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #123C44;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background: #FFFFFF;
    color: #123C44;
    box-shadow: 0 2px 8px rgba(18, 60, 68, 0.12);
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none;
}

/* ============ Tablas y desplegables ============ */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid rgba(18, 60, 68, 0.08);
}

[data-testid="stExpander"] {
    border: 1px solid rgba(18, 60, 68, 0.10) !important;
    border-radius: 14px !important;
    background: #FBFDFD;
    box-shadow: 0 2px 8px rgba(18, 60, 68, 0.04);
    overflow: hidden;
}
[data-testid="stExpander"] summary {
    font-weight: 600;
    color: #2C4A52;
}
[data-testid="stExpander"] summary:hover {
    color: #17646D;
}

/* ============ Alertas y divisores ============ */
[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(18, 60, 68, 0.16), transparent);
    margin: 1.6rem 0;
}
</style>
"""


def aplicar_estilo() -> None:
    """Inyecta la hoja de estilos de la aplicación."""
    st.markdown(_CSS, unsafe_allow_html=True)
