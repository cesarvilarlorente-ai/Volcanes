"""Aplicación web interactiva de Física Climática · Universidad de Santiago de Compostela.

Estructura:
  01 problema -> 02 modelo EBM -> 03 laboratorio -> 04 experimentos -> 05 historia y geoingeniería

Modelos físicos: modelo.py. Gráficas: graficos.py.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
import streamlit as st

from modelo import (
    ERUPCIONES_HISTORICAS,
    simular_ebm,
    mapa_anomalia_2d,
)
from graficos import (
    grafica_erupciones,
    grafica_ebm_doble,
    grafica_mapa_anomalia,
    comparar_escenarios_ebm,
)

st.set_page_config(
    page_title="Volcanes y Clima · Laboratorio Virtual",
    page_icon="🌋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Estilo general (idéntico al laboratorio de Biofísica) ----------
st.markdown(
    """
<style>
  .block-container {padding-top:1.35rem; padding-bottom:3rem; max-width:1380px}
  h1,h2,h3 {letter-spacing:-.025em}
  h1 {font-size:2.25rem !important; line-height:1.17 !important}
  .hero {background:linear-gradient(105deg,#0E2940,#126878);
         border-radius:18px; padding:30px 34px; color:white; margin-bottom:20px}
  .hero h1 {color:white !important;margin:0.25rem 0 .8rem 0 !important}
  .hero p {color:#CEE8EE;font-size:1.04rem;margin-bottom:0}
  .eyebrow {letter-spacing:0.12em;text-transform:uppercase;color:#8BDFD6;
            font-weight:800;font-size:.79rem}
  .stTabs [data-baseweb="tab"] {font-weight:700; padding-left:10px; padding-right:10px}
  a {color:#087A87}

  /* Barra lateral de parámetros */
  [data-testid="stSidebar"] {
      background-color: #374151 !important;
  }
  [data-testid="stSidebar"] h1,
  [data-testid="stSidebar"] h2,
  [data-testid="stSidebar"] h3,
  [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
  [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
  [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
      color: #F9FAFB !important;
  }

  /* Recuadros de indicadores numéricos */
  div[data-testid="stMetric"] {
      background-color: #374151 !important;
      border: 1px solid #4B5563 !important;
      padding: 16px;
      border-radius: 14px;
  }
  div[data-testid="stMetric"] [data-testid="stMetricLabel"],
  div[data-testid="stMetric"] [data-testid="stMetricLabel"] *,
  div[data-testid="stMetric"] [data-testid="stMetricValue"],
  div[data-testid="stMetric"] [data-testid="stMetricValue"] * {
      color: #F9FAFB !important;
  }

  /* Botones de la barra lateral */
  [data-testid="stSidebar"] .stButton button {
      background-color: #FFFFFF !important;
      border: 1px solid #D1D5DB !important;
      border-radius: 10px !important;
  }
  [data-testid="stSidebar"] .stButton button p,
  [data-testid="stSidebar"] .stButton button span {
      color: #374151 !important;
      font-weight: 600 !important;
  }
</style>
""",
    unsafe_allow_html=True,
)

# ---------- Estado inicial y parámetros ----------
if "sulfato_tg" not in st.session_state:
    st.session_state.sulfato_tg = 30.1  # Monte Pinatubo
if "tau_anos" not in st.session_state:
    st.session_state.tau_anos = 1.2
if "lam" not in st.session_state:
    st.session_state.lam = 1.25
if "cap_c" not in st.session_state:
    st.session_state.cap_c = 7.5
if "t_max" not in st.session_state:
    st.session_state.t_max = 10.0


def restaurar():
    st.session_state.sulfato_tg = 30.1
    st.session_state.tau_anos = 1.2
    st.session_state.lam = 1.25
    st.session_state.cap_c = 7.5
    st.session_state.t_max = 10.0


with st.sidebar:
    st.markdown("### ⚙️ Parámetros volcánicos")
    st.caption("Modifica los valores para simular la respuesta climática del modelo EBM.")
    sulfato_tg = st.slider(
        "Inyección de sulfato (Tg)",
        0.0,
        150.0,
        step=1.0,
        key="sulfato_tg",
        help="Pinatubo ≈ 30.1 Tg; Tambora ≈ 109.8 Tg; Santa Helena ≈ 0.0 Tg.",
    )
    tau_anos = st.slider(
        "Vida estratosférica τ (años)",
        0.3,
        3.5,
        step=0.1,
        key="tau_anos",
        help="Tiempo característico de residencia de los aerosoles H₂SO₄ en la estratosfera.",
    )
    lam = st.slider(
        "Feedback climático λ (W·m⁻²·K⁻¹)",
        0.6,
        2.5,
        step=0.05,
        key="lam",
        help="Parámetro de amortiguación radiativa de la Tierra.",
    )
    cap_c = st.slider(
        "Capacidad calorífica C (W·año·m⁻²·K⁻¹)",
        2.0,
        15.0,
        step=0.5,
        key="cap_c",
        help="Inercia térmica efectiva de la capa de mezcla oceánica.",
    )
    t_max = st.slider("Horizonte temporal (años)", 5.0, 20.0, step=1.0, key="t_max")
    lat_tropical = st.toggle("Erupción tropical", value=True)
    st.button("↺ Restaurar Pinatubo (1991)", on_click=restaurar, use_container_width=True)
    st.divider()
    st.markdown("**Escalas físicas**")
    st.write(f"Tiempo térmico C/λ: **{cap_c/lam:.2f} años**")
    st.write(f"Sensibilidad eq. (3.7/λ): **{3.7/lam:.2f} °C**")

res = simular_ebm(
    sulfato_tg=sulfato_tg,
    tau_anos=tau_anos,
    lam=lam,
    cap_c=cap_c,
    t_max=t_max,
    latitud_tropical=lat_tropical,
)

# ---------- Hero Banner ----------
st.markdown(
    """<section class="hero">
<div class="eyebrow">FÍSICA DEL CLIMA · LABORATORIO VIRTUAL</div>
<h1>Cómo afectan las erupciones volcánicas al clima</h1>
<p>Simulación interactiva de forzamiento radiativo estratosférico y respuesta térmica ·<br>
Basado en la conferencia de Alan Robock (Rutgers University) · Exposición de 15 minutos.</p>
</section>""",
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "01 · El problema",
        "02 · Modelo EBM",
        "03 · Laboratorio",
        "04 · Experimentos",
        "05 · Historia y geoingeniería",
    ]
)

# ===== 01 =====
with tab1:
    st.header("01 — El problema físico")
    st.subheader("¿Por qué un volcán enfría el planeta en lugar de calentarlo?")
    st.markdown(
        """
    Las grandes erupciones volcánicas son el mayor impulsor natural del cambio climático
    a corto plazo. Sin embargo, **no todas las erupciones famosas alteran el clima global**:
    la ceniza es pesada y precipita en días o semanas. El verdadero protagonista climático es
    el **dióxido de azufre ($SO_2$)** inyectado por encima de la tropopausa, en la **estratosfera**.

    Una vez allí, el $SO_2$ se oxida y forma aerosoles de **ácido sulfúrico ($H_2SO_4$)** que
    permanecen en suspensión entre 1 y 3 años. Estos aerosoles reflejan radiación solar entrante
    (enfriando la superficie) y absorben radiación infrarroja saliente (calentando la estratosfera).
    """
    )

    df_erup = pd.DataFrame(ERUPCIONES_HISTORICAS)
    st.plotly_chart(grafica_erupciones(df_erup), use_container_width=True)

    c1, c2, c3 = st.columns(3)
    c1.info("**Pinatubo (1991)**\n\nInyectó **30,1 Tg** de sulfato en el trópico y enfrió la superficie global en ~0,5 °C durante casi 2 años.")
    c2.info("**Tambora (1815)**\n\nLa mayor erupción de los últimos 250 años (**109,8 Tg**). Provocó el famoso *año sin verano* en 1816.")
    c3.warning("**Santa Helena (1980)**\n\nPese a ser muy explosiva, fue una erupción lateral: **0,0 Tg** de sulfato estratosférico global.")

# ===== 02 =====
with tab2:
    st.header("02 — El modelo de balance energético (EBM)")
    st.markdown(
        """
    Para cuantificar la respuesta térmica global ante un pulso volcánico utilizamos
    un **modelo de balance energético de una capa** (atmósfera + capa de mezcla oceánica):
    """
    )
    st.latex(r"\boxed{C \frac{d\Delta T}{dt} = \Delta F(t) - \lambda\,\Delta T(t)}")
    st.markdown(
        r"""
    * $\Delta F(t)$ **(W/m²)**: forzamiento radiativo volcánico negativo generado por los aerosoles de sulfato.
    * $C$ **(W·año·m⁻²·K⁻¹)**: capacidad calorífica efectiva del océano superficial (inercia térmica).
    * $\lambda$ **(W·m⁻²·K⁻¹)**: parámetro de retroalimentación climática (amortiguación radiativa hacia el espacio).
    """
    )
    st.markdown("### La paradoja del *Winter Warming* (Calentamiento Invernal)")
    st.markdown(
        """
    Según el mecanismo descrito por **Alan Robock** (y *Coupe & Robock, 2021*), aunque la temperatura media
    global **baja** tras una erupción tropical, los inviernos en el norte de Europa y Eurasia son **más cálidos**:
    1. Los aerosoles en la estratosfera tropical absorben radiación y calientan el ecuador estratosférico.
    2. Aumenta el gradiente térmico **ecuador–polo**.
    3. Se intensifica la corriente en chorro (*jet stream*) y se fortalece el **vórtice polar**.
    4. Se amplifica la fase positiva de la **Oscilación del Ártico (AO)**, trayendo inviernos cálidos a latitudes altas.
    """
    )

# ===== 03 =====
with tab3:
    st.header("03 — Laboratorio interactivo")
    st.markdown("Modifica la **inyección de sulfato**, la **vida estratosférica τ** o la **capacidad calorífica C** en la barra lateral.")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Forzamiento pico ΔF", f"{res.forzamiento_pico:.2f} W/m²")
    m2.metric("Enfriamiento máximo ΔT", f"{res.pico_enfriamiento:.3f} °C")
    m3.metric("Tiempo hasta el pico", f"{res.tiempo_pico:.2f} años")
    m4.metric("Escala térmica C/λ", f"{res.tiempo_respuesta_c_lam:.2f} años")

    st.plotly_chart(grafica_ebm_doble(res), use_container_width=True)

    st.subheader("Distribución espacial esquemática (Media anual vs. Winter Warming)")
    estacion = st.radio(
        "Selecciona el patrón estacional:",
        ["Media anual", "Invierno boreal (Winter Warming)"],
        horizontal=True,
    )
    lons, lats, anom = mapa_anomalia_2d(
        res.pico_enfriamiento, res.invierno_calido, estacion=estacion
    )
    st.plotly_chart(
        grafica_mapa_anomalia(lons, lats, anom, f"Anomalía térmica estimada · {estacion}"),
        use_container_width=True,
    )

# ===== 04 =====
with tab4:
    st.header("04 — Experimentos numéricos")
    exp = st.tabs(["A · Comparativa histórica", "B · Efecto de la inercia térmica C", "C · Supererupción (Toba)"])

    with exp[0]:
        st.markdown("**Comparación entre tres erupciones reales con el mismo sistema climático (λ y C fijos):**")
        casos_hist = [
            ("Krakatau 1883 (21.9 Tg)", simular_ebm(21.9, tau_anos, lam, cap_c, t_max, latitud_tropical=True)),
            ("Pinatubo 1991 (30.1 Tg)", simular_ebm(30.1, tau_anos, lam, cap_c, t_max, latitud_tropical=True)),
            ("Tambora 1815 (109.8 Tg)", simular_ebm(109.8, tau_anos, lam, cap_c, t_max, latitud_tropical=True)),
        ]
        st.plotly_chart(comparar_escenarios_ebm(casos_hist), use_container_width=True)

    with exp[1]:
        st.markdown("**¿Cómo cambia el pico de enfriamiento si el océano tiene más o menos inercia térmica ($C$)?**")
        casos_c = [
            ("Baja inercia (C = 3)", simular_ebm(sulfato_tg, tau_anos, lam, 3.0, t_max, latitud_tropical=lat_tropical)),
            (f"Referencia (C = {cap_c})", simular_ebm(sulfato_tg, tau_anos, lam, cap_c, t_max, latitud_tropical=lat_tropical)),
            ("Alta inercia (C = 14)", simular_ebm(sulfato_tg, tau_anos, lam, 14.0, t_max, latitud_tropical=lat_tropical)),
        ]
        st.plotly_chart(comparar_escenarios_ebm(casos_c), use_container_width=True)

    with exp[2]:
        st.markdown(
            """
        **El caso de la supererupción de Toba (hace 74.000 años):**
        En las diapositivas de Robock se muestran simulaciones de **100×** y **300×** la inyección del Pinatubo.
        Aunque el enfriamiento es severo (*invierno volcánico*), el tamaño de los aerosoles limita la respuesta radiativa:
        **no inicia una nueva Edad de Hielo**.
        """
        )
        casos_toba = [
            ("Pinatubo (1×)", simular_ebm(30.1, 1.2, lam, cap_c, 15.0, latitud_tropical=True)),
            ("Supererupción (5× sat.)", simular_ebm(150.0, 2.2, lam, cap_c, 15.0, latitud_tropical=True)),
        ]
        st.plotly_chart(comparar_escenarios_ebm(casos_toba), use_container_width=True)

# ===== 05 =====
with tab5:
    st.header("05 — Impacto histórico, geoingeniería y reparto (15 min)")
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Hitos históricos (Robock)")
        st.markdown(
            """
        * **Pequeña Edad de Hielo:** 4 grandes erupciones a finales del siglo XIII (incl. *Samalas*) + menor radiación solar.
        * **Laki (1783, Islandia):** Documentada por Benjamin Franklin; nieblas secas y bajo caudal del Nilo.
        * **Tambora (1815):** *Año sin verano* (1816), heladas en julio y hambrunas globales.
        * **Krakatau (1883):** Atardeceres rojos que inspiraron *Desesperación* de Edvard Munch.
        * **Katmai (1912):** Reducción drástica del caudal de los ríos **Nilo y Níger**.
        """
        )
    with col_b:
        st.subheader("Geoingeniería estratosférica (SRM)")
        st.success("**Beneficios potenciales:** Reduce la temperatura superficial, revierte impactos del calentamiento y aumenta la radiación difusa.")
        st.error("**Riesgos y dilemas:** Sequías en Asia y África (alteración de monzones), destrucción de ozono, no frena la acidificación oceánica y *¿de quién es la mano en el termostato?*")

    st.divider()
    st.markdown("**Control de la exposición (15 minutos totales):**")
    st.markdown(
        """
    * **Persona 1 (0:00 – 7:30):** Pestañas **01**, **02** y laboratorio **03** (Pinatubo vs. Santa Helena, ecuación EBM y *Winter Warming*).
    * **Persona 2 (7:30 – 15:00):** Experimentos **04** (comparativa histórica, inercia oceánica, Toba) y pestaña **05** (historia y geoingeniería).
    """
    )
