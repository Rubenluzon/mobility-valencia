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

st.set_page_config(page_title="Risk Zones", page_icon="🔴", layout="wide")
st.title("🔴 Urban Risk Zone Clustering")
st.markdown("""
We apply **K-Means clustering** to group traffic measurement points in València by urban risk level,
combining traffic intensity and proximity to green spaces.
""")

with st.spinner("Loading data..."):
    df_trafico = load_trafico()
    df_bicis   = load_bicis()
    df_verde   = load_zonas_verdes_con_coords()

def dist_nearest_green(lat, lon, df_verde):
    dists = np.sqrt((df_verde["lat"] - lat)**2 + (df_verde["lon"] - lon)**2)
    return dists.min() * 111

df_cluster = df_trafico[["idpm", "ih", "lat", "lon"]].copy()
df_cluster = df_cluster[df_cluster["ih"] > 0].reset_index(drop=True)

with st.spinner("Computing distances to green spaces..."):
    df_cluster["dist_green_km"] = df_cluster.apply(
        lambda r: dist_nearest_green(r["lat"], r["lon"], df_verde), axis=1
    )

def nearest_bike_intensity(lat, lon, df_bicis):
    dists = np.sqrt((df_bicis["lat"] - lat)**2 + (df_bicis["lon"] - lon)**2)
    return df_bicis.loc[dists.idxmin(), "ih"]

df_cluster["ih_bike"] = df_cluster.apply(
    lambda r: nearest_bike_intensity(r["lat"], r["lon"], df_bicis), axis=1
)

st.sidebar.header("Clustering parameters")
n_clusters = st.sidebar.slider("Number of clusters (K)", 2, 5, 3)
variables = st.sidebar.multiselect(
    "Variables for clustering",
    ["ih", "dist_green_km", "ih_bike"],
    default=["ih", "dist_green_km"],
    format_func=lambda x: {
        "ih": "Traffic intensity (veh/h)",
        "dist_green_km": "Distance to green space (km)",
        "ih_bike": "Nearby bicycle usage (bikes/h)"
    }[x]
)

if len(variables) < 2:
    st.warning("Please select at least 2 variables.")
    st.stop()

X = df_cluster[variables].copy()
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
df_cluster["cluster"] = kmeans.fit_predict(X_scaled)
sil = silhouette_score(X_scaled, df_cluster["cluster"])

cluster_stats = df_cluster.groupby("cluster")[["ih", "dist_green_km"]].mean()
cluster_stats["risk"] = cluster_stats["ih"] + cluster_stats["dist_green_km"] * 200
orden = cluster_stats["risk"].rank(method="first").astype(int)
labels_list = ["🟢 Low risk", "🟡 Medium risk", "🔴 High risk",
               "🟠 Moderate-high risk", "⚫ Very high risk"]
labels = {c: labels_list[orden[c]-1] for c in range(n_clusters)}
df_cluster["label"] = df_cluster["cluster"].map(labels)

COLOR_MAP = {
    "🟢 Low risk":           "#2ecc71",
    "🟡 Medium risk":        "#f1c40f",
    "🔴 High risk":          "#e74c3c",
    "🟠 Moderate-high risk": "#e67e22",
    "⚫ Very high risk":     "#2c3e50",
}

col1, col2, col3, col4 = st.columns(4)
col1.metric("Points analysed", f"{len(df_cluster)}")
col2.metric("Clusters", n_clusters)
col3.metric("Silhouette Score", f"{sil:.3f}")
col4.metric("Variables", len(variables))

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🗺️ Cluster map", "📊 Cluster analysis", "📋 Results"])

with tab1:
    m = folium.Map(location=[39.470, -0.376], zoom_start=13, tiles="CartoDB positron")
    for _, row in df_cluster.iterrows():
        color = COLOR_MAP.get(row["label"], "#95a5a6")
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=7,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            tooltip=(
                f"<b>Point {int(row['idpm'])}</b><br>"
                f"{row['label']}<br>"
                f"Traffic: {int(row['ih'])} veh/h<br>"
                f"Dist. green space: {row['dist_green_km']:.2f} km"
            )
        ).add_to(m)
    st_folium(m, width=950, height=520)

with tab2:
    st.subheader("Average profile per cluster")
    resumen = df_cluster.groupby("label")[variables].mean().round(2).reset_index()
    fig1 = px.bar(resumen.melt(id_vars="label", value_vars=variables),
                  x="label", y="value", color="variable", barmode="group",
                  labels={"label": "Cluster", "value": "Mean value", "variable": "Variable"},
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig1.update_layout(height=380)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Traffic vs Distance to green space")
    fig2 = px.scatter(df_cluster, x="ih", y="dist_green_km",
                      color="label", color_discrete_map=COLOR_MAP, opacity=0.6,
                      labels={"ih": "Traffic intensity (veh/h)",
                              "dist_green_km": "Distance to green space (km)",
                              "label": "Cluster"},
                      title="Do high-traffic zones have fewer green spaces nearby?")
    fig2.update_layout(height=420)
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Elbow method")
    inercias = []
    for k in range(2, 7):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X_scaled)
        inercias.append(km.inertia_)
    fig3 = px.line(x=list(range(2, 7)), y=inercias, markers=True,
                   labels={"x": "Number of clusters (K)", "y": "Inertia"},
                   title="Elbow method — optimal K")
    fig3.update_layout(height=320)
    st.plotly_chart(fig3, use_container_width=True)

with tab3:
    st.subheader("Points distribution by cluster")
    dist = df_cluster["label"].value_counts().reset_index()
    dist.columns = ["Cluster", "No. points"]
    fig4 = px.pie(dist, values="No. points", names="Cluster",
                  color="Cluster", color_discrete_map=COLOR_MAP)
    fig4.update_layout(height=350)
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("💡 Conclusions")
    alto = df_cluster[df_cluster["label"].str.contains("High")]
    bajo = df_cluster[df_cluster["label"].str.contains("Low")]
    if len(alto) > 0:
        st.error(f"⚠️ **{len(alto)} measurement points** are in high-risk zones — "
                 f"high traffic intensity and/or far from green spaces.")
    if len(bajo) > 0:
        st.success(f"✅ **{len(bajo)} measurement points** are in low-risk zones — "
                   f"moderate traffic and good proximity to green spaces.")
    st.info(f"📊 The K-Means model with K={n_clusters} achieves a **Silhouette Score of {sil:.3f}**, "
            f"indicating {'well-defined clusters ✓' if sil > 0.5 else 'moderately defined clusters'}.")
    st.markdown("""
    **Methodology:** Unsupervised K-Means clustering was applied to real traffic intensity data
    and distance to green spaces from the City of València open data portal.
    All features were normalised using StandardScaler before clustering to avoid scale bias.
    """)