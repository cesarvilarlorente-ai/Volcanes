import streamlit as st
import pandas as pd

# Configuración de la página
st.set_page_config(
    page_title="Volcanes y Clima | Exposición",
    page_icon="🌋",
    layout="wide"
)

# Título principal
st.title("🌋 Cómo afectan los volcanes al clima")
st.markdown("Material interactivo de apoyo para la exposición (15 min) basado en la conferencia de **Alan Robock** (*Rutgers University*).")

# Menú lateral de navegación
st.sidebar.header("Navegación de la exposición")
seccion = st.sidebar.radio(
    "Ir a:",
    [
        "1. Inicio y Reparto (15 min)",
        "2. Grandes Erupciones (Gráfica)",
        "3. Mecanismo y Calentamiento Invernal",
        "4. Historia y Geoingeniería",
        "5. Guion Rápido por Turnos"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("⏱️ **Control de tiempo**\n- Persona 1: 0:00 – 7:30\n- Persona 2: 7:30 – 15:00")

# ---------------------------------------------------------
# SECCIÓN 1: INICIO Y REPARTO
# ---------------------------------------------------------
if seccion == "1. Inicio y Reparto (15 min)":
    st.header("Estructura de la presentación")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👩 Parte 1: Persona 1 (0:00 – 7:30)")
        st.markdown("""
        * **Introducción:** Grandes erupciones de los últimos 250 años.
        * **Mecanismo físico:** El *Winter Warming* (calentamiento invernal) y el vórtice polar.
        * **Modelos climáticos:** Testigos de hielo e Índice Volcánico (CMIP5).
        * **Supererupciones:** El caso del Toba y las extinciones masivas.
        """)
        
    with col2:
        st.subheader("👩 Parte 2: Persona 2 (7:30 – 15:00)")
        st.markdown("""
        * **Impacto histórico:** Pequeña Edad de Hielo, Laki, Tambora y Krakatau.
        * **Radiación y ríos:** Caída del caudal del Nilo y el Níger.
        * **Geoingeniería solar (SRM):** Riesgos frente a beneficios.
        * **Cierre:** Preguntas de investigación pendientes.
        """)

# ---------------------------------------------------------
# SECCIÓN 2: GRANDES ERUPCIONES (GRÁFICA INTERACTIVA)
# ---------------------------------------------------------
elif seccion == "2. Grandes Erupciones (Gráfica)":
    st.header("Inyección de aerosoles de sulfato estratosférico (últimos 250 años)")
    st.write("Datos presentados por Alan Robock en teragramos (Tg) de aerosoles de sulfato:")

    datos = pd.DataFrame({
        "Erupción": [
            "Tambora (1815, Indonesia)",
            "Laki (1783, Islandia)",
            "Desconocida (1809)",
            "Monte Pinatubo (1991, Filipinas)",
            "Krakatau (1883, Indonesia)",
            "Monte Santa Helena (1980, EE. UU.)"
        ],
        "Sulfato (Tg)": [109.8, 93.0, 53.7, 30.1, 21.9, 0.0],
        "Tipo": ["Tropical", "Latitud alta", "Tropical", "Tropical", "Tropical", "Lateral / Sin impacto global"]
    })

    # Filtro interactivo
    filtro = st.selectbox("Filtrar por tipo de erupción:", ["Todas", "Tropical", "Latitud alta", "Lateral / Sin impacto global"])
    if filtro != "Todas":
        datos_mostrar = datos[datos["Tipo"] == filtro]
    else:
        datos_mostrar = datos

    st.bar_chart(data=datos_mostrar.set_index("Erupción")["Sulfato (Tg)"])
    st.dataframe(datos_mostrar, use_container_width=True)
    
    st.warning("💡 **Nota clave para el profesor:** El Monte Santa Helena (1980) aparece con **0,0 Tg** de sulfato estratosférico porque no inyectó suficiente SO₂ en la estratosfera como para alterar el clima global.")

# ---------------------------------------------------------
# SECCIÓN 3: MECANISMO Y CALENTAMIENTO INVERNAL
# ---------------------------------------------------------
elif seccion == "3. Mecanismo y Calentamiento Invernal":
    st.header("La paradoja del 'Calentamiento Invernal' (Winter Warming)")
    st.markdown("""
    Aunque la temperatura media global **baja** tras una gran erupción tropical (como el Pinatubo en 1991), los inviernos en el norte de Europa y Eurasia son sorprendentemente **más cálidos**.
    """)

    st.subheader("Cadena física paso a paso:")
    paso = st.slider("Avanza para explicar el mecanismo:", 1, 4, 1)

    if paso == 1:
        st.info("**Paso 1:** Los aerosoles de sulfato (H₂SO₄) en la estratosfera tropical absorben radiación infrarroja y calientan esa zona.")
    elif paso == 2:
        st.info("**Paso 2:** Esto aumenta el gradiente de temperatura entre el ecuador y el polo en la estratosfera.")
    elif paso == 3:
        st.info("**Paso 3:** Se intensifica la corriente en chorro (*jet stream*) y se fortalece el **vórtice polar**.")
    else:
        st.success("**Paso 4:** Se amplifica la fase positiva de la **Oscilación del Ártico (AO)**, trayendo inviernos más cálidos a latitudes medias y altas del hemisferio norte.")

    st.markdown("---")
    st.subheader("Supererupciones: El caso Toba (hace 74.000 años)")
    st.write("Simulaciones 100x y 300x Pinatubo muestran que el tamaño de los aerosoles limita la respuesta climática: **no inicia una nueva glaciación**, pero sí provoca un 'invierno volcánico' severo durante varios años.")

# ---------------------------------------------------------
# SECCIÓN 4: HISTORIA Y GEOINGENIERÍA
# ---------------------------------------------------------
elif seccion == "4. Historia y Geoingeniería":
    tab1, tab2 = st.tabs(["📜 Impacto Histórico", "🌍 Geoingeniería (SRM)"])

    with tab1:
        st.subheader("Hitos históricos clave")
        st.markdown("""
        * **Siglo XIII (Samalas y otras):** 4 grandes erupciones combinadas con menor radiación solar iniciaron la **Pequeña Edad de Hielo**.
        * **Laki (1783, Islandia):** Documentada por Benjamin Franklin. Provocó nieblas secas, crisis de mortalidad en Europa y debilitó el monzón africano.
        * **Tambora (1815):** El *año sin verano* (1816). Hambrunas globales durante tres años.
        * **Krakatau (1883):** Atardeceres rojizos que inspiraron el cuadro *Desesperación* de Edvard Munch.
        * **Katmai (1912):** Reducción drástica del caudal de los ríos **Nilo y Níger**.
        """)

    with tab2:
        st.subheader("Geoingeniería estratosférica: ¿Imitar a los volcanes?")
        col_b, col_r = st.columns(2)
        with col_b:
            st.success("### ✅ Beneficios potenciales\n- Reduce la temperatura superficial.\n- Revierte algunos impactos del calentamiento.\n- Aumenta la radiación difusa.")
        with col_r:
            st.error("### ❌ Riesgos y dilemas\n- Sequías en Asia y África (altera monzones).\n- Destrucción de la capa de ozono.\n- No frena la acidificación oceánica.\n- *¿De quién es la mano en el termostato?*")

# ---------------------------------------------------------
# SECCIÓN 5: GUION RÁPIDO POR TURNOS
# ---------------------------------------------------------
elif seccion == "5. Guion Rápido por Turnos":
    st.header("Chuleta rápida para la exposición")
    with st.expander("Ver guion de la Persona 1 (0:00 – 7:30)"):
        st.write("""
        1. **0:00 – 1:45:** Presentar a Alan Robock y la gráfica de erupciones (destacar Pinatubo vs. Santa Helena).
        2. **1:45 – 4:00:** Explicar el *Winter Warming* usando el deslizador interactivo de la pestaña 3.
        3. **4:00 – 5:30:** Testigos de hielo (24 en Groenlandia, 19 en la Antártida) y modelos CMIP5.
        4. **5:30 – 7:30:** Caso Toba y transición a la compañera.
        """)
    with st.expander("Ver guion de la Persona 2 (7:30 – 15:00)"):
        st.write("""
        1. **7:30 – 10:15:** Pequeña Edad de Hielo, Laki (1783), Tambora (1815) y Krakatau (1883).
        2. **10:15 – 12:15:** Radiación difusa, caída del caudal del Nilo/Níger y diferencia frente al CO₂ humano.
        3. **12:15 – 14:30:** Tabla de beneficios vs. riesgos de la geoingeniería solar.
        4. **14:30 – 15:00:** Conclusión y turno de preguntas.
        """)
