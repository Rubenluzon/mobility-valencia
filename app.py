import streamlit as st

st.set_page_config(
    page_title="Movilidad Urbana Valencia",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Dashboard de Movilidad Urbana — Valencia")
st.markdown("""
Bienvenido al dashboard de movilidad urbana de Valencia.
Usa el menú de la izquierda para navegar entre las secciones.
""")

col1, col2, col3 = st.columns(3)

with col1:
    st.info("🗺️ **Mapa Interactivo**\n\nVisualiza tráfico, calidad del aire, zonas verdes y carriles bici por distrito.")

with col2:
    st.info("📊 **Análisis Exploratorio**\n\nCorrelaciones entre tráfico y contaminación, rankings de distritos.")

with col3:
    st.info("🔴 **Zonas de Riesgo**\n\nClustering de zonas según niveles de tráfico, contaminación y verde urbano.")
