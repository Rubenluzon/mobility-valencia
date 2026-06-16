import streamlit as st

st.set_page_config(
    page_title="Urban Mobility Valencia",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Urban Mobility Dashboard — València")
st.markdown("""
Welcome to the Urban Mobility Dashboard of València.
Use the left menu to navigate between sections.
""")

col1, col2, col3 = st.columns(3)

with col1:
    st.info("🗺️ **Interactive Map**\n\nVisualize traffic intensity, bike measurement points and green spaces across the city.")

with col2:
    st.info("📊 **Exploratory Analysis**\n\nTraffic distribution, bicycle usage patterns and green space analysis by neighbourhood.")

with col3:
    st.info("🔴 **Risk Zones**\n\nK-Means clustering of areas by urban risk level based on traffic intensity and proximity to green spaces.")
