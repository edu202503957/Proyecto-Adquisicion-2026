# Proyecto colaborativo - Mundial 2026
# Bloque 4: APIs y visualización interactiva
# Ejecutar desde la raíz: python -m streamlit run Bloque4/bloque4.py

import os
import time
import requests
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import plotly.express as px


# APARTADOS 2, 3 y 4: Football-Data, nacimientos y ligas
def analizar_jugadores(API_KEY):
    URL = "https://api.football-data.org/v4/competitions/WC/teams"
    r = requests.get(URL,headers={"X-Auth-Token": API_KEY},params={"season": 2026},timeout=10)
    r.raise_for_status()
    datos = r.json()
    jugadores = []
    for equipo in datos["teams"]:
        for jugador in equipo["squad"]:
            jugadores.append({
                "id": jugador["id"],
                "nombre": jugador["name"],
                "seleccion": equipo["name"],
                "fecha_nacimiento": jugador["dateOfBirth"]
            })

    df = pd.DataFrame(jugadores)

    df["fecha_nacimiento"] = pd.to_datetime(df["fecha_nacimiento"])
    df["mes"] = df["fecha_nacimiento"].dt.month
    nacimientos = df["mes"].value_counts().sort_index()

    plt.figure(figsize=(6,6))
    plt.bar(nacimientos.index, nacimientos.values)
    plt.xlabel("Mes de nacimiento")
    plt.ylabel("Número de jugadores")
    plt.title("Distribución de nacimientos - Mundial 2026")
    st.pyplot(plt.gcf())
    plt.close()

    st.write("Se observa una mayor representación de jugadores nacidos durante el primer semestre del año. Estos resultados son compatibles con el efecto de la edad relativa, según el cual los jugadores nacidos en los primeros meses del año pueden tener una ventaja física y madurativa durante las etapas de formación. Sin embargo, esta distribución por sí sola no demuestra una relación causal entre el mes de nacimiento y el éxito deportivo.")


    ligas = {
        "PL": "Premier League",
        "PD": "La Liga",
        "BL1": "Bundesliga",
        "SA": "Serie A",
        "FL1": "Ligue 1"
    }

    jugadores_top5 = []
    for liga in ligas:
        URL = f"https://api.football-data.org/v4/competitions/{liga}/teams"
        r = requests.get(URL,headers={"X-Auth-Token": API_KEY},params={"season": 2025},timeout=10)
        r.raise_for_status()
        datos = r.json()
        for equipo in datos["teams"]:
            for jugador in equipo["squad"]:
                jugadores_top5.append({
                    "id": jugador["id"],
                    "club": equipo["name"],
                    "liga": ligas[liga]
                })

    df_top5 = pd.DataFrame(jugadores_top5)
    top5_mundial = df.merge(df_top5, on="id", how="left")
    top5_mundial["liga"] = top5_mundial["liga"].fillna("Otras ligas")
    assert len(df) == len(top5_mundial)
    assert top5_mundial["id"].is_unique

    st.dataframe(top5_mundial["liga"].value_counts())

    conteo_ligas = top5_mundial["liga"].value_counts()

    plt.figure(figsize=(10, 5))
    plt.bar(conteo_ligas.index, conteo_ligas.values)
    plt.title("Distribución de jugadores por liga - Mundial 2026")
    plt.xlabel("Liga")
    plt.ylabel("Número de jugadores")
    plt.xticks(rotation=30)
    plt.tight_layout()
    st.pyplot(plt.gcf())
    plt.close()

    distribucion = top5_mundial.groupby("seleccion")["liga"].value_counts().unstack(fill_value=0)

    distribucion.plot(kind="bar", stacked=True, figsize=(18, 8))

    plt.title("Distribución de jugadores por selección y liga")
    plt.xlabel("Selección")
    plt.ylabel("Número de jugadores")
    plt.tight_layout()
    st.pyplot(plt.gcf())
    plt.close()

    total_2026 = len(df)

    grandes_2026 = (top5_mundial["liga"] != "Otras ligas").sum()

    mundiales = [2018, 2022, 2026]

    porcentajes = [
        385 / 736 * 100,
        417 / 831 * 100,
        grandes_2026 / total_2026 * 100
    ]

    plt.figure(figsize=(8, 5))
    plt.bar(mundiales, porcentajes, width=2)
    plt.xticks(mundiales)
    plt.ylabel("Porcentaje de jugadores (%)")
    plt.title("Representación de las cinco grandes ligas")
    plt.ylim(0, 100)
    st.pyplot(plt.gcf())
    plt.close()

    st.write("""Conclusiones de la ejecución original: La Premier League es la liga más representada en el Mundial de 2026, con 159 jugadores, seguida de la Bundesliga (102), La Liga (80), la Ligue 1 (78) y la Serie A (66). 
    La distribución de jugadores por selección muestra que no todas las selecciones tienen la misma presencia en las cinco grandes ligas europeas.
    En cuanto a la comparación histórica, el porcentaje de jugadores pertenecientes a estas ligas ha disminuido del 52,31 % en 2018 al 50,18 % en 2022 y al 38,86 % en 2026. Aunque el número absoluto de jugadores de las cinco grandes ligas ha aumentado, su representación porcentual ha disminuido.
    Por tanto, la ampliación del Mundial de 32 a 48 selecciones parece haber favorecido una mayor diversidad de ligas representadas, aunque no podemos afirmar que sea la única causa de esta disminución.""")


# APARTADO 5: Identificación de estadios mediante Nominatim
def buscar_identificadores():
    if os.path.exists("Bloque4/estadiosWC26.xlsx"):
        estadios = pd.read_excel("Bloque4/estadiosWC26.xlsx")
    else:
        partidos = pd.read_excel("Bloque1/partidosWC26.xlsx")
        estadios = partidos[["estadio"]].drop_duplicates().reset_index(drop=True)
        estadios["tipo"] = pd.NA
        estadios["id"] = pd.NA

    estadios["tipo"] = estadios["tipo"].astype("string")
    estadios["id"] = estadios["id"].astype("Int64")

    URL = "https://nominatim.openstreetmap.org/search"

    headers = {"User-Agent": "ProyectoAdquisicionMundial2026-ICAI/1.0"}

    for i, fila in estadios.iterrows():

        if pd.notna(fila["id"]) and pd.notna(fila["tipo"]):
            continue

        nombre = fila["estadio"].split("(")[-1].replace(")", "")

        params = {
            "q": nombre,
            "format": "jsonv2",
            "limit": 1,
            "countrycodes": "us,mx,ca"
        }

        r = requests.get(URL, params=params, headers=headers, timeout=30)
        r.raise_for_status()

        datos = r.json()

        if len(datos) > 0:
            resultado = datos[0]

            estadios.loc[i, "tipo"] = resultado["osm_type"]
            estadios.loc[i, "id"] = resultado["osm_id"]

            print(nombre, resultado["osm_type"], resultado["osm_id"])
            print(resultado["display_name"])

            estadios.to_excel("Bloque4/estadiosWC26.xlsx", index=False)

        else:
            print("No encontrado:", nombre)

        time.sleep(1.5)
    estadios.to_excel("Bloque4/estadiosWC26.xlsx", index=False)
    return estadios


# APARTADO 6: Coordenadas mediante la API v0.6 de OpenStreetMap
def obtener_coordenadas():

    estadios = buscar_identificadores()
    if estadios[["tipo", "id"]].isna().any().any():
        raise ValueError("Faltan identificadores de estadios. Revisa estadiosWC26.xlsx.")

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

    if estadios[["latitud", "longitud"]].isna().any().any():
        raise ValueError("No se han obtenido todas las coordenadas.")

    estadios.to_excel("Bloque4/estadios_coordenadas.xlsx", index=False)

    return estadios


# APARTADO 7: Dashboard de estadios
def dashboard():
    st.header("Estadios del Mundial 2026")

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

# Menú principal: solo se ejecuta la sección seleccionada.
st.set_page_config(page_title="Mundial 2026 - Bloque 4", layout="wide")
st.title("Mundial 2026 - Bloque 4")
opcion = st.sidebar.radio("Selecciona el análisis", ["Estadios", "Jugadores"])

if opcion == "Estadios":
    dashboard()
else:
    st.header("Análisis de jugadores")
    with st.form("football_data"):
        api_key = st.text_input("Introduce tu API Key de Football-Data", type="password")
        ejecutar = st.form_submit_button("Generar gráficos")
    if ejecutar:
        if api_key.strip():
            analizar_jugadores(api_key.strip())
        else:
            st.warning("Introduce una API Key válida.")
