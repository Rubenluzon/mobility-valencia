import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_trafico, load_bicis, load_zonas_verdes_con_coords

st.set_page_config(page_title="Mapa Interactivo", page_icon="🗺️", layout="wide")
st.title("🗺️ Mapa Interactivo de Movilidad Urbana — València")
st.markdown("Datos en tiempo real del Ayuntamiento de València · Fuente: [opendata.vlci.valencia.es](https://opendata.vlci.valencia.es)")

# ── Sidebar ─────────────────────────────────────────────────────────────────
st.sidebar.header("Capas del mapa")
mostrar_trafico = st.sidebar.checkbox("🚗 Intensidad de tráfico", value=True)
mostrar_bicis   = st.sidebar.checkbox("🚴 Puntos de medida bici", value=True)
mostrar_verde   = st.sidebar.checkbox("🌳 Jardines y espacios verdes", value=True)

st.sidebar.header("Filtros tráfico")
umbral = st.sidebar.slider("Mostrar puntos con intensidad > (vh/h)", 0, 2000, 0, step=50)

# ── Cargar datos ─────────────────────────────────────────────────────────────
with st.spinner("Cargando datos..."):
    df_trafico = load_trafico()
    df_bicis   = load_bicis()
    df_verde = load_zonas_verdes_con_coords()

df_trafico_f = df_trafico[df_trafico["ih"] >= umbral]

# ── Mapa ─────────────────────────────────────────────────────────────────────
m = folium.Map(location=[39.470, -0.376], zoom_start=13, tiles="CartoDB positron")

if mostrar_trafico:
    max_ih = df_trafico_f["ih"].max() if len(df_trafico_f) > 0 else 1
    for _, row in df_trafico_f.iterrows():
        ratio = row["ih"] / max_ih if max_ih > 0 else 0
        color = "#2ecc71" if ratio < 0.33 else "#f39c12" if ratio < 0.66 else "#e74c3c"
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=6,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            tooltip=f"🚗 Punto {row['idpm']}<br>Intensidad: {int(row['ih'])} vh/h"
        ).add_to(m)

if mostrar_bicis:
    max_bici = df_bicis["ih"].max() if len(df_bicis) > 0 else 1
    for _, row in df_bicis.iterrows():
        ratio = row["ih"] / max_bici if max_bici > 0 else 0
        color = "#3498db" if ratio < 0.5 else "#1a5276"
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=5,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            tooltip=f"🚴 Punto bici {row['idpm']}<br>Intensidad: {int(row['ih'])} bici/h"
        ).add_to(m)

if mostrar_verde:
    for _, row in df_verde.iterrows():
        if pd.isna(row.get("nombre", "")): continue
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=4,
            color="#27ae60",
            fill=True,
            fill_color="#27ae60",
            fill_opacity=0.6,
            tooltip=f"🌳 {row['nombre']}<br>Barrio: {row.get('barrio','')}<br>Tipo: {row.get('tipologia','')}"
        ).add_to(m)

st.sidebar.markdown("---")
st.sidebar.markdown("**Leyenda tráfico**")
st.sidebar.markdown("🟢 Fluido · 🟡 Moderado · 🔴 Denso")
st.sidebar.markdown("🔵 Puntos bici · 🟢 Zonas verdes")

col1, col2 = st.columns([3, 1])
with col1:
    st_folium(m, width=900, height=580)

with col2:
    st.markdown("### 📊 Resumen")
    st.metric("Puntos tráfico", f"{len(df_trafico)}")
    st.metric("Intensidad media", f"{df_trafico['ih'].mean():.0f} vh/h")
    st.metric("Intensidad máxima", f"{df_trafico['ih'].max():.0f} vh/h")
    st.metric("Puntos bici", f"{len(df_bicis)}")
    st.metric("Jardines", f"{len(df_verde)}")
    st.markdown("---")
    st.markdown("### 🏆 Top 5 puntos con más tráfico")
    top = df_trafico.nlargest(5, "ih")[["idpm", "ih"]]
    for _, r in top.iterrows():
        st.markdown(f"**Punto {int(r['idpm'])}**: {int(r['ih'])} vh/h")