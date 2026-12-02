import requests
import pandas as pd
import streamlit as st
import plotly.express as px
import time
import os
@st.cache_data
def obtener_coordenadas():

    estadios = pd.read_excel("Bloque4/estadiosWC26.xlsx")

    estadios["latitud"] = None
    estadios["longitud"] = None

    for i, fila in estadios.iterrows():

        tipo = fila["tipo"]
        id_estadio = int(fila["id"])

        if tipo == "node":
            URL = f"https://api.openstreetmap.org/api/0.6/node/{id_estadio}.json"
        else:
            URL = f"https://api.openstreetmap.org/api/0.6/{tipo}/{id_estadio}/full.json"

        r = requests.get(URL, timeout=30)
        r.raise_for_status()
        datos = r.json()

        latitudes = []
        longitudes = []

        for elemento in datos["elements"]:
            if elemento["type"] == "node":
                latitudes.append(elemento["lat"])
                longitudes.append(elemento["lon"])

        if len(latitudes) > 0:
            estadios.loc[i, "latitud"] = sum(latitudes) / len(latitudes)
            estadios.loc[i, "longitud"] = sum(longitudes) / len(longitudes)

        print(fila["estadio"], estadios.loc[i, "latitud"],
              estadios.loc[i, "longitud"])

        time.sleep(1)

    estadios.to_excel("Bloque4/estadios_coordenadas.xlsx", index=False)

    return estadios


st.set_page_config(layout="wide")
st.title("Estadios del Mundial 2026")

if os.path.exists("Bloque4/estadios_coordenadas.xlsx"):
    estadios = pd.read_excel("Bloque4/estadios_coordenadas.xlsx")
else:
    estadios = obtener_coordenadas()

partidos = pd.read_excel("Bloque1/partidosWC26.xlsx")

partidos["goles"] = partidos["marcador_local"] + partidos["marcador_visitante"]

# Selector de ronda
rondas = ["Todas"] + partidos["ronda"].unique().tolist()

ronda = st.selectbox("Selecciona la ronda", rondas)

if ronda == "Todas":
    filtrados = partidos.copy()
else:
    filtrados = partidos[partidos["ronda"] == ronda]

# Agrupación de partidos y goles por estadio
resumen = filtrados.groupby("estadio").agg(
    partidos_jugados=("index_partido", "count"),
    goles_marcados=("goles", "sum")
).reset_index()

# Unión de estadísticas y coordenadas
mapa = resumen.merge(estadios, on="estadio", how="left")

if mapa[["latitud", "longitud"]].isna().any().any():
    st.warning("Hay estadios sin coordenadas disponibles")

mapa = mapa.dropna(subset=["latitud", "longitud"])

# Creación del mapa
fig = px.scatter_geo(
    mapa,
    lat="latitud",
    lon="longitud",
    size="partidos_jugados",
    color="goles_marcados",
    hover_name="estadio",
    hover_data=["partidos_jugados", "goles_marcados"],
    scope="north america",
    color_continuous_scale="Viridis",
    size_max=35,
    title="Distribución de partidos y goles por estadio"
)

st.plotly_chart(fig)

st.caption("Coordenadas: © colaboradores de OpenStreetMap")