import streamlit as st
import pandas as pd
import plotly.express as px
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import load_trafico, load_bicis, load_zonas_verdes

st.set_page_config(page_title="Exploratory Analysis", page_icon="📊", layout="wide")
st.title("📊 Exploratory Analysis of Urban Mobility")
st.markdown("Real data from the City of València · Source: [opendata.vlci.valencia.es](https://opendata.vlci.valencia.es)")

with st.spinner("Loading data..."):
    df_trafico = load_trafico()
    df_bicis   = load_bicis()
    df_verde   = load_zonas_verdes()

tab1, tab2, tab3 = st.tabs(["🚗 Traffic", "🚴 Bicycles", "🌳 Green Spaces"])

with tab1:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total measurement points", f"{len(df_trafico)}")
    col2.metric("Average intensity", f"{df_trafico['ih'].mean():.0f} veh/h")
    col3.metric("Maximum intensity", f"{df_trafico['ih'].max():.0f} veh/h")

    st.subheader("Traffic intensity distribution")
    fig1 = px.histogram(df_trafico, x="ih", nbins=40,
                        labels={"ih": "Intensity (veh/h)", "count": "No. points"},
                        color_discrete_sequence=["#e74c3c"],
                        title="How is traffic distributed across València?")
    fig1.add_vline(x=df_trafico["ih"].mean(), line_dash="dash",
                   annotation_text=f"Mean: {df_trafico['ih'].mean():.0f}", line_color="orange")
    fig1.update_layout(height=380)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Top 20 busiest traffic points")
    top20 = df_trafico.nlargest(20, "ih")[["idpm", "ih"]].copy()
    top20["idpm"] = top20["idpm"].astype(str)
    fig2 = px.bar(top20, x="idpm", y="ih",
                  labels={"idpm": "Measurement point ID", "ih": "Intensity (veh/h)"},
                  color="ih", color_continuous_scale="RdYlGn_r")
    fig2.update_layout(height=380, showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Geographic intensity heatmap")
    fig3 = px.scatter(df_trafico, x="lon", y="lat", color="ih",
                      color_continuous_scale="RdYlGn_r",
                      size_max=8, opacity=0.7,
                      labels={"lon": "Longitude", "lat": "Latitude", "ih": "Intensity (veh/h)"},
                      title="Geographic distribution of traffic intensity")
    fig3.update_layout(height=420)
    st.plotly_chart(fig3, use_container_width=True)

with tab2:
    col1, col2, col3 = st.columns(3)
    col1.metric("Bike measurement points", f"{len(df_bicis)}")
    col2.metric("Average bike intensity", f"{df_bicis['ih'].mean():.1f} bikes/h")
    col3.metric("Maximum bike intensity", f"{df_bicis['ih'].max():.0f} bikes/h")

    st.subheader("Bicycle usage distribution")
    fig4 = px.histogram(df_bicis[df_bicis["ih"] > 0], x="ih", nbins=30,
                        labels={"ih": "Bikes/hour", "count": "No. points"},
                        color_discrete_sequence=["#3498db"],
                        title="Bicycle intensity per measurement point")
    fig4.update_layout(height=380)
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Top 15 busiest bike points")
    top_bici = df_bicis.nlargest(15, "ih")[["idpm", "ih"]].copy()
    top_bici["idpm"] = top_bici["idpm"].astype(str)
    fig5 = px.bar(top_bici, x="idpm", y="ih",
                  labels={"idpm": "Point ID", "ih": "Bikes/hour"},
                  color="ih", color_continuous_scale="Blues")
    fig5.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig5, use_container_width=True)

with tab3:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total gardens", f"{len(df_verde)}")
    col2.metric("Average area", f"{df_verde['st_area(shape)'].mean():.0f} m²")
    col3.metric("Total green area", f"{df_verde['st_area(shape)'].sum()/1e6:.2f} km²")

    st.subheader("Types of green spaces in València")
    tipo_count = df_verde["tipologia"].value_counts().reset_index()
    tipo_count.columns = ["Type", "Count"]
    fig7 = px.pie(tipo_count, values="Count", names="Type",
                  title="Distribution by type",
                  color_discrete_sequence=px.colors.sequential.Greens_r)
    fig7.update_layout(height=400)
    st.plotly_chart(fig7, use_container_width=True)

    st.subheader("Neighbourhoods with most green spaces")
    barrio_count = df_verde.groupby("barrio").agg(
        num_gardens=("nombre", "count"),
        total_area=("st_area(shape)", "sum")
    ).sort_values("total_area", ascending=False).head(20).reset_index()
    fig8 = px.bar(barrio_count, x="barrio", y="total_area",
                  color="num_gardens",
                  labels={"barrio": "Neighbourhood", "total_area": "Total area (m²)",
                          "num_gardens": "No. gardens"},
                  color_continuous_scale="Greens",
                  title="Top 20 neighbourhoods by total green area")
    fig8.update_layout(height=420, xaxis_tickangle=-45)
    st.plotly_chart(fig8, use_container_width=True)