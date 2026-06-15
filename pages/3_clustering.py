import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import folium
from streamlit_folium import st_folium
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_trafico, load_bicis, load_zonas_verdes_con_coords

st.set_page_config(page_title="Zonas de Riesgo", page_icon="🔴", layout="wide")
st.title("🔴 Clustering de Zonas de Riesgo Urbano")
st.markdown("""
Aplicamos **K-Means** para agrupar los puntos de medida de València según su nivel de riesgo,
combinando intensidad de tráfico y proximidad a zonas verdes.
""")

# ── Cargar datos ─────────────────────────────────────────────────────────────
with st.spinner("Cargando datos..."):
    df_trafico = load_trafico()
    df_bicis   = load_bicis()
    df_verde   = load_zonas_verdes_con_coords()

# ── Preparar features para clustering ────────────────────────────────────────
# Distancia al jardín más cercano para cada punto de tráfico
def dist_jardin_cercano(lat, lon, df_verde):
    dists = np.sqrt((df_verde["lat"] - lat)**2 + (df_verde["lon"] - lon)**2)
    return dists.min() * 111  # aprox km

# Calcular distancia al jardín más cercano (muestra para velocidad)
df_cluster = df_trafico[["idpm", "ih", "lat", "lon"]].copy()
df_cluster = df_cluster[df_cluster["ih"] > 0].reset_index(drop=True)

with st.spinner("Calculando distancias a zonas verdes..."):
    df_cluster["dist_verde_km"] = df_cluster.apply(
        lambda r: dist_jardin_cercano(r["lat"], r["lon"], df_verde), axis=1
    )

# Intensidad bici más cercana
def ih_bici_cercana(lat, lon, df_bicis):
    dists = np.sqrt((df_bicis["lat"] - lat)**2 + (df_bicis["lon"] - lon)**2)
    idx = dists.idxmin()
    return df_bicis.loc[idx, "ih"]

df_cluster["ih_bici"] = df_cluster.apply(
    lambda r: ih_bici_cercana(r["lat"], r["lon"], df_bicis), axis=1
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.header("Parámetros del clustering")
n_clusters = st.sidebar.slider("Número de clusters (K)", 2, 5, 3)
variables = st.sidebar.multiselect(
    "Variables para el clustering",
    ["ih", "dist_verde_km", "ih_bici"],
    default=["ih", "dist_verde_km"],
    format_func=lambda x: {
        "ih": "Intensidad tráfico (vh/h)",
        "dist_verde_km": "Distancia zona verde (km)",
        "ih_bici": "Uso bicicleta cercano (bici/h)"
    }[x]
)

if len(variables) < 2:
    st.warning("Selecciona al menos 2 variables.")
    st.stop()

# ── K-Means ───────────────────────────────────────────────────────────────────
X = df_cluster[variables].copy()
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
df_cluster["cluster"] = kmeans.fit_predict(X_scaled)
sil = silhouette_score(X_scaled, df_cluster["cluster"])

# Etiquetar clusters por nivel de riesgo (más tráfico + menos verde = más riesgo)
cluster_stats = df_cluster.groupby("cluster")[["ih", "dist_verde_km"]].mean()
cluster_stats["riesgo"] = cluster_stats["ih"] + cluster_stats["dist_verde_km"] * 200
orden = cluster_stats["riesgo"].rank(method="first").astype(int)
etiquetas_list = ["🟢 Bajo riesgo", "🟡 Riesgo medio", "🔴 Alto riesgo",
                  "🟠 Riesgo moderado-alto", "⚫ Muy alto riesgo"]
etiquetas = {c: etiquetas_list[orden[c]-1] for c in range(n_clusters)}
df_cluster["etiqueta"] = df_cluster["cluster"].map(etiquetas)

COLOR_MAP = {
    "🟢 Bajo riesgo":          "#2ecc71",
    "🟡 Riesgo medio":         "#f1c40f",
    "🔴 Alto riesgo":          "#e74c3c",
    "🟠 Riesgo moderado-alto": "#e67e22",
    "⚫ Muy alto riesgo":      "#2c3e50",
}

# ── Métricas ──────────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Puntos analizados", f"{len(df_cluster)}")
col2.metric("Clusters", n_clusters)
col3.metric("Silhouette Score", f"{sil:.3f}")
col4.metric("Variables", len(variables))

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🗺️ Mapa de clusters", "📊 Análisis de clusters", "📋 Resultados"])

# ── Tab 1: Mapa ───────────────────────────────────────────────────────────────
with tab1:
    m = folium.Map(location=[39.470, -0.376], zoom_start=13, tiles="CartoDB positron")

    hex_colors = {
        "🟢 Bajo riesgo":          "#2ecc71",
        "🟡 Riesgo medio":         "#f1c40f",
        "🔴 Alto riesgo":          "#e74c3c",
        "🟠 Riesgo moderado-alto": "#e67e22",
        "⚫ Muy alto riesgo":      "#2c3e50",
    }

    for _, row in df_cluster.iterrows():
        color = hex_colors.get(row["etiqueta"], "#95a5a6")
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=7,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            tooltip=(
                f"<b>Punto {int(row['idpm'])}</b><br>"
                f"{row['etiqueta']}<br>"
                f"Tráfico: {int(row['ih'])} vh/h<br>"
                f"Dist. zona verde: {row['dist_verde_km']:.2f} km"
            )
        ).add_to(m)

    st_folium(m, width=950, height=520)

# ── Tab 2: Análisis ───────────────────────────────────────────────────────────
with tab2:
    st.subheader("Perfil medio de cada cluster")
    resumen = df_cluster.groupby("etiqueta")[variables].mean().round(2).reset_index()
    fig1 = px.bar(resumen.melt(id_vars="etiqueta", value_vars=variables),
                  x="etiqueta", y="value", color="variable", barmode="group",
                  labels={"etiqueta": "Cluster", "value": "Valor medio", "variable": "Variable"},
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig1.update_layout(height=380)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Dispersión: Tráfico vs Distancia a zona verde")
    fig2 = px.scatter(df_cluster, x="ih", y="dist_verde_km",
                      color="etiqueta", color_discrete_map=COLOR_MAP,
                      opacity=0.6,
                      labels={"ih": "Intensidad tráfico (vh/h)",
                              "dist_verde_km": "Distancia zona verde (km)",
                              "etiqueta": "Cluster"},
                      title="¿Las zonas con más tráfico están más lejos de zonas verdes?")
    fig2.update_layout(height=420)
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Método del codo")
    inercias = []
    for k in range(2, 7):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X_scaled)
        inercias.append(km.inertia_)
    fig3 = px.line(x=list(range(2, 7)), y=inercias, markers=True,
                   labels={"x": "Número de clusters (K)", "y": "Inercia"},
                   title="Método del codo — K óptimo")
    fig3.update_layout(height=320)
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 3: Resultados ─────────────────────────────────────────────────────────
with tab3:
    st.subheader("Distribución de puntos por cluster")
    dist = df_cluster["etiqueta"].value_counts().reset_index()
    dist.columns = ["Cluster", "Nº puntos"]
    fig4 = px.pie(dist, values="Nº puntos", names="Cluster",
                  color="Cluster", color_discrete_map=COLOR_MAP)
    fig4.update_layout(height=350)
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("💡 Conclusiones")
    alto = df_cluster[df_cluster["etiqueta"].str.contains("Alto")]
    bajo = df_cluster[df_cluster["etiqueta"].str.contains("Bajo")]

    if len(alto) > 0:
        st.error(f"⚠️ **{len(alto)} puntos de medida** están en zona de alto riesgo — "
                 f"alta intensidad de tráfico y/o lejos de zonas verdes.")
    if len(bajo) > 0:
        st.success(f"✅ **{len(bajo)} puntos de medida** están en zona de bajo riesgo — "
                   f"tráfico moderado y buena proximidad a zonas verdes.")
    st.info(f"📊 El modelo K-Means con K={n_clusters} obtiene un **Silhouette Score de {sil:.3f}**, "
            f"indicando clusters {'bien definidos ✓' if sil > 0.5 else 'moderadamente definidos'}.")
    st.markdown("""
    **Metodología:** Se han aplicado técnicas de *clustering* no supervisado (K-Means) 
    sobre datos reales de intensidad de tráfico y distancia a zonas verdes del 
    Ayuntamiento de València. Los datos han sido normalizados con StandardScaler 
    antes del clustering para evitar sesgos por escala.
    """)