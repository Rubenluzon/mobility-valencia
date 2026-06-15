import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_trafico, load_bicis, load_zonas_verdes

st.set_page_config(page_title="Análisis Exploratorio", page_icon="📊", layout="wide")
st.title("📊 Análisis Exploratorio de Movilidad Urbana")
st.markdown("Datos reales del Ayuntamiento de València · Fuente: [opendata.vlci.valencia.es](https://opendata.vlci.valencia.es)")

with st.spinner("Cargando datos..."):
    df_trafico = load_trafico()
    df_bicis   = load_bicis()
    df_verde   = load_zonas_verdes()

tab1, tab2, tab3 = st.tabs(["🚗 Tráfico", "🚴 Bicicletas", "🌳 Zonas Verdes"])

# ── Tab 1: Tráfico ─────────────────────────────────────────────────────────
with tab1:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total puntos de medida", f"{len(df_trafico)}")
    col2.metric("Intensidad media", f"{df_trafico['ih'].mean():.0f} vh/h")
    col3.metric("Intensidad máxima", f"{df_trafico['ih'].max():.0f} vh/h")

    st.subheader("Distribución de intensidad de tráfico")
    fig1 = px.histogram(df_trafico, x="ih", nbins=40,
                        labels={"ih": "Intensidad (vh/h)", "count": "Nº puntos"},
                        color_discrete_sequence=["#e74c3c"],
                        title="¿Cómo se distribuye el tráfico en Valencia?")
    fig1.add_vline(x=df_trafico["ih"].mean(), line_dash="dash",
                   annotation_text=f"Media: {df_trafico['ih'].mean():.0f}", line_color="orange")
    fig1.update_layout(height=380)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Top 20 puntos con mayor intensidad de tráfico")
    top20 = df_trafico.nlargest(20, "ih")[["idpm", "ih", "lat", "lon"]].copy()
    top20["idpm"] = top20["idpm"].astype(str)
    fig2 = px.bar(top20, x="idpm", y="ih",
                  labels={"idpm": "ID punto de medida", "ih": "Intensidad (vh/h)"},
                  color="ih", color_continuous_scale="RdYlGn_r")
    fig2.update_layout(height=380, showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Mapa de calor de intensidad")
    fig3 = px.scatter(df_trafico, x="lon", y="lat", color="ih",
                      color_continuous_scale="RdYlGn_r",
                      size_max=8, opacity=0.7,
                      labels={"lon": "Longitud", "lat": "Latitud", "ih": "Intensidad (vh/h)"},
                      title="Distribución geográfica del tráfico")
    fig3.update_layout(height=420)
    st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: Bicicletas ──────────────────────────────────────────────────────
with tab2:
    col1, col2, col3 = st.columns(3)
    col1.metric("Puntos de medida bici", f"{len(df_bicis)}")
    col2.metric("Intensidad media bici", f"{df_bicis['ih'].mean():.1f} bici/h")
    col3.metric("Intensidad máxima bici", f"{df_bicis['ih'].max():.0f} bici/h")

    st.subheader("Distribución de uso de bicicletas")
    fig4 = px.histogram(df_bicis[df_bicis["ih"] > 0], x="ih", nbins=30,
                        labels={"ih": "Bicis/hora", "count": "Nº puntos"},
                        color_discrete_sequence=["#3498db"],
                        title="Intensidad de uso de bicicletas por punto de medida")
    fig4.update_layout(height=380)
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Top 15 puntos con más tráfico de bicicletas")
    top_bici = df_bicis.nlargest(15, "ih")[["idpm", "ih"]].copy()
    top_bici["idpm"] = top_bici["idpm"].astype(str)
    fig5 = px.bar(top_bici, x="idpm", y="ih",
                  labels={"idpm": "ID punto", "ih": "Bicis/hora"},
                  color="ih", color_continuous_scale="Blues")
    fig5.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig5, use_container_width=True)

    st.subheader("¿Coinciden las zonas con más bicicletas con menos tráfico?")
    # Unir tráfico y bicis por proximidad geográfica aproximada
    df_trafico["zona"] = (df_trafico["lat"].round(2).astype(str) + "_" +
                          df_trafico["lon"].round(2).astype(str))
    df_bicis["zona"]   = (df_bicis["lat"].round(2).astype(str) + "_" +
                          df_bicis["lon"].round(2).astype(str))
    merged = df_trafico.groupby("zona")["ih"].mean().reset_index().rename(columns={"ih": "trafico"})
    merged_b = df_bicis.groupby("zona")["ih"].mean().reset_index().rename(columns={"ih": "bicis"})
    combined = merged.merge(merged_b, on="zona")
    if len(combined) > 0:
        fig6 = px.scatter(combined, x="trafico", y="bicis",
                          trendline="ols",
                          labels={"trafico": "Tráfico medio (vh/h)", "bicis": "Bicis/hora"},
                          title="Correlación tráfico motorizado vs uso bicicleta")
        corr = combined["trafico"].corr(combined["bicis"])
        fig6.update_layout(height=400)
        st.plotly_chart(fig6, use_container_width=True)
        st.info(f"📈 Correlación de Pearson: **{corr:.3f}**")
    else:
        st.info("No hay zonas con datos solapados de tráfico y bicicletas.")

# ── Tab 3: Zonas Verdes ────────────────────────────────────────────────────
with tab3:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total jardines", f"{len(df_verde)}")
    col2.metric("Área media", f"{df_verde['st_area(shape)'].mean():.0f} m²")
    col3.metric("Área total", f"{df_verde['st_area(shape)'].sum()/1e6:.2f} km²")

    st.subheader("Tipos de espacios verdes en Valencia")
    tipo_count = df_verde["tipologia"].value_counts().reset_index()
    tipo_count.columns = ["Tipología", "Cantidad"]
    fig7 = px.pie(tipo_count, values="Cantidad", names="Tipología",
                  title="Distribución por tipología",
                  color_discrete_sequence=px.colors.sequential.Greens_r)
    fig7.update_layout(height=400)
    st.plotly_chart(fig7, use_container_width=True)

    st.subheader("Barrios con más zonas verdes")
    barrio_count = df_verde.groupby("barrio").agg(
        num_jardines=("nombre", "count"),
        area_total=("st_area(shape)", "sum")
    ).sort_values("area_total", ascending=False).head(20).reset_index()

    fig8 = px.bar(barrio_count, x="barrio", y="area_total",
                  color="num_jardines",
                  labels={"barrio": "Barrio", "area_total": "Área total (m²)",
                          "num_jardines": "Nº jardines"},
                  color_continuous_scale="Greens",
                  title="Top 20 barrios por área verde total")
    fig8.update_layout(height=420, xaxis_tickangle=-45)
    st.plotly_chart(fig8, use_container_width=True)