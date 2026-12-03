#BLOQUE 2 - ADQUISICIÓN Y VISUALIZACIÓN DE DATOS

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

import plotly.express as px
import streamlit as st

partidos = pd.read_excel("partidosWC26.xlsx")
eventos = pd.read_excel("eventosWC26.xlsx")
jugadores = pd.read_excel("jugadoresWC2026.xlsx")

#ANALISIS 1: Ventanas de partidos
#1
indice_partido = st.selectbox("Selecciona un partido", partidos["index_partido"])
eventos_partido = eventos[eventos["index_partido"] == indice_partido].copy()
eventos_partido["cantidad"] = 1

fig1 = px.bar(eventos_partido,
    x="minuto_evento",
    y="cantidad",
    color="tipo_evento",
    hover_data=["nombre_jugador", "minuto_evento"],
    title="Eventos del partido"
    )
st.plotly_chart(fig1)

#2
indice_evento = st.selectbox("Selecciona un evento", ["Todos"] + eventos["tipo_evento"].unique().tolist())
ronda_partido = st.selectbox("Selecciona una ronda", ["Todas"] + partidos["ronda"].unique().tolist())

eventos_filtrados = eventos.merge(partidos[["index_partido", "ronda"]], on="index_partido", how="left")

if indice_evento != "Todos":
    eventos_filtrados = eventos_filtrados[eventos_filtrados["tipo_evento"] == indice_evento]

if ronda_partido != "Todas":
    eventos_filtrados = eventos_filtrados[eventos_filtrados["ronda"] == ronda_partido]

fig2 = px.density_heatmap(eventos_filtrados,
    x="minuto_evento",
    y="tipo_evento",
    title="Densidad eventos"
    )
st.plotly_chart(fig2)

st.subheader("Conclusiones del mapa de calor")
# ¿En qué intervalo se producen más goles?
goles = eventos[eventos["tipo_evento"] == "Goal"].copy()
#dividimos en intervalos de 15 mimnutos
goles["intervalo"] = pd.cut(
    goles["minuto_evento"],
    bins=[0, 15, 30, 45, 60, 75, 90, 105, 120],
    labels=["0-15", "16-30", "31-45", "46-60",
            "61-75", "76-90", "91-105", "106-120"],
    include_lowest=True
)
conteo_goles = goles["intervalo"].value_counts().sort_index()

st.write("Goles por intervalo:")
st.write(conteo_goles)

#el maximo
intervalo_maximo = conteo_goles.idxmax()
st.write("El intervalo con más goles es:", intervalo_maximo)

# ¿Son las segundas partes más entretenidas que las primeras?
primera_parte = eventos[eventos["minuto_evento"] <= 45]
segunda_parte = eventos[(eventos["minuto_evento"] > 45) & (eventos["minuto_evento"] <= 90)]

#miramos en cual hay mas eventos para decidir
st.write("Eventos en la primera parte:", len(primera_parte))
st.write("Eventos en la segunda parte:", len(segunda_parte))

if len(segunda_parte) > len(primera_parte):
    st.write("La segunda parte tiene más eventos que la primera.")
elif len(segunda_parte) < len(primera_parte):
    st.write("La primera parte tiene más eventos que la segunda.")
else:
    st.write("Ambas partes tienen el mismo número de eventos.")

# ¿Qué ocurre durante las prórrogas?
#seleccionar los partidos con prorroga y luego filtrar solo los eventos en la prorroga
partidos_prorroga = partidos[partidos["prorroga"] == "SI"]
eventos_prorroga = eventos[
    (eventos["index_partido"].isin(partidos_prorroga["index_partido"])) &
    (eventos["minuto_evento"] > 90) &
    (eventos["minuto_evento"] <= 120) &
    (eventos["tipo_evento"] != "Penalty Shootout Goal") &
    (eventos["tipo_evento"] != "Penalty Shootout Miss")
]

#diferenciar eventos de la primera parte de la prroroga y la segunda
primera_parte_prorroga = eventos_prorroga[(eventos_prorroga["minuto_evento"] <= 105)]
segunda_parte_prorroga = eventos_prorroga[(eventos_prorroga["minuto_evento"] > 105)]

#miramos en cual hay mas eventos para decidir
st.write("Eventos en la primera parte:", len(primera_parte_prorroga))
st.write("Eventos en la segunda parte:", len(segunda_parte_prorroga))

if len(segunda_parte_prorroga) > len(primera_parte_prorroga):
    st.write("La segunda parte de la prorroga tiene más eventos que la primera.")
elif len(segunda_parte_prorroga) < len(primera_parte_prorroga):
    st.write("La primera parte de la prorroga tiene más eventos que la segunda.")
else:
    st.write("Ambas partes de la prorroga tienen el mismo número de eventos.")

#3
indice_seleccion = st.selectbox("Selecciona una seleccion", eventos["seleccion_evento"].unique())
# Buscamos los partidos en los que ha jugado la selección
partidos_seleccion = partidos[
    (partidos["seleccion_local"] == indice_seleccion) |
    (partidos["seleccion_visitante"] == indice_seleccion)
]

# Obtenemos todos los eventos de esos partidos
eventos_seleccion = eventos[eventos["index_partido"].isin(partidos_seleccion["index_partido"])].copy()

# Diferenciamos los eventos de la selección y de sus rivales
eventos_seleccion["resultado_evento"] = "En contra"

eventos_positivos = ["Goal", "Assist", "Penalty Shootout Goal"]
eventos_negativos = ["Yellow Card", "Red Card", "Penalty Shootout Miss"]

eventos_seleccion.loc[
    ((eventos_seleccion["seleccion_evento"] == indice_seleccion) & (eventos_seleccion["tipo_evento"].isin(eventos_positivos))) |
    ((eventos_seleccion["seleccion_evento"] != indice_seleccion) & (eventos_seleccion["tipo_evento"].isin(eventos_negativos))
    ), "resultado_evento"] = "A favor"

eventos_seleccion.loc[eventos_seleccion["tipo_evento"] == "VAR Review", "resultado_evento"] = "Neutral"

# Creamos una categoría que combine tipo de evento y resultado
eventos_seleccion["categoria"] = (eventos_seleccion["tipo_evento"] + " - " + eventos_seleccion["resultado_evento"])

fig3 = px.pie(
    eventos_seleccion,
    names="categoria",
    title="Distribución de eventos de "+ indice_seleccion
    )
fig3.update_traces(textinfo="label+value+percent")
st.plotly_chart(fig3)

#ANALISIS 2: Rendimiento de jugadores clave
#4
tipo_filtro = st.selectbox(
    "¿Por qué quieres filtrar?",
    ["Todos", "Posición", "Selección", "Partidos jugados"]
)
if tipo_filtro == "Posición":
    valor = st.selectbox("Selecciona una posición", jugadores["posicion"].unique())
    jugadores_filtrados = jugadores[jugadores["posicion"] == valor]

elif tipo_filtro == "Selección":
    valor = st.selectbox("Selecciona una selección", jugadores["seleccion_nacional"].unique())
    jugadores_filtrados = jugadores[jugadores["seleccion_nacional"] == valor]

elif tipo_filtro == "Partidos jugados":
    valor = st.selectbox("Selecciona los partidos jugados", jugadores["partidos_jugados"].unique())
    jugadores_filtrados = jugadores[jugadores["partidos_jugados"] == valor]
else:
    jugadores_filtrados = jugadores.copy()

jugadores_filtrados = jugadores_filtrados[
    jugadores_filtrados["minutos_jugados"] >= 180
]

fig4 = px.scatter(
    jugadores_filtrados,
    x="valor_mercado",
    y="calificacion_media",             
    title="Grafico comparacion Valor de mercado y Calificacion Media"              
    )
st.plotly_chart(fig4)

# Correlación
correlacion = jugadores_filtrados["valor_mercado"].corr(
    jugadores_filtrados["calificacion_media"]
)
st.write("Correlación:", correlacion)
st.write("La correlacion es debil, practicamente nula")
st.write("Viendo los graficos y la correlacion podemos apreciar que realmente no hay correlacion alguna entre le valor de mercado y la calificacion media. Realmente hay mucha dispersion en todos los casos.")

#5
#Para evitar jugadores con numeros altisimos por haber jugado casi ningun minuto ponemos de filtro 90 minutos o mas
jugadores_ranking = jugadores[jugadores["minutos_jugados"] >= 90].copy()

# Calculamos las métricas
jugadores_ranking["goles/minuto"] = jugadores_ranking["goles"] / jugadores_ranking["minutos_jugados"]
jugadores_ranking["goles+asistencias/minuto"] = ((jugadores_ranking["goles"] + jugadores_ranking["asistencias"]) /jugadores_ranking["minutos_jugados"])
jugadores_ranking["asistencias/minuto"] = jugadores_ranking["asistencias"] / jugadores_ranking["minutos_jugados"]
jugadores_ranking["goles_concedidos/minuto"] = jugadores_ranking["goles_concedidos"] / jugadores_ranking["minutos_jugados"]
jugadores_ranking["tarjetas_amarillas/minuto"] = jugadores_ranking["tarjetas_amarillas"] / jugadores_ranking["minutos_jugados"]
jugadores_ranking["tarjetas_rojas/minuto"] = jugadores_ranking["tarjetas_rojas"] / jugadores_ranking["minutos_jugados"]

jugadores_ranking["Todas"] = (
    3 * jugadores_ranking["goles/minuto"] +
    2 * jugadores_ranking["asistencias/minuto"] -
    jugadores_ranking["tarjetas_amarillas/minuto"] -
    3 * jugadores_ranking["tarjetas_rojas/minuto"] -
    jugadores_ranking["goles_concedidos/minuto"]
)

#seleccionamos la metrica
metricas = ["Todas", "goles/minuto", "goles+asistencias/minuto", "asistencias/minuto", "goles_concedidos/minuto", "tarjetas_amarillas/minuto", "tarjetas_rojas/minuto"]
indice_metrica = st.selectbox("Selecciona una de las metricas", metricas)

jugadores_ranking["ranking_mercado"] = jugadores_ranking["valor_mercado"].rank(ascending=False, method="min")

#seleccionamos el top15
top15 = jugadores_ranking.sort_values(by=indice_metrica,ascending=False).head(15)


#lo mostramos
fig5 = px.bar(
    top15,
    x="nombre_jugador",
    y=indice_metrica,
    hover_data=["valor_mercado", "ranking_mercado"],
    title="Top 15 mejores jugadores segun" + indice_metrica
    )
st.plotly_chart(fig5)

st.write("Es cierto que algunos de los jugadores mas valiosos se encuentran entre el top 15 como mbappe, bellignham o halland. Pero ya que el resto de jugadores no se encuentran entre los mas valiosos no podemos determinar que haya relacion.")

#6
# Selectores
indice_seleccion = st.selectbox("Selecciona una selección", ["Todas"] + jugadores["seleccion_nacional"].unique().tolist())
indice_posicion = st.selectbox("Selecciona una posición",["Todas"] + jugadores["posicion"].unique().tolist())

# Filtramos los jugadores
jugadores_burbujas = jugadores.copy()
if indice_seleccion != "Todas":
    jugadores_burbujas = jugadores_burbujas[jugadores_burbujas["seleccion_nacional"] == indice_seleccion]
if indice_posicion != "Todas":
    jugadores_burbujas = jugadores_burbujas[jugadores_burbujas["posicion"] == indice_posicion]

#creamos la columnas goleador si ha metido gol si, si no no
jugadores_burbujas["goleador"] = "No"
jugadores_burbujas.loc[jugadores_burbujas["goles"] > 0, "goleador"] = "Sí"

fig6 = px.scatter(
    jugadores_burbujas,
    x="minutos_jugados",
    y="calificacion_media",
    size="valor_mercado",
    color="goleador",
    hover_data=["nombre_jugador", "goles", "valor_mercado"],
    title="Rendimiento de jugadores según minutos y valor de mercado"
)
st.plotly_chart(fig6)
st.write("En el gráfico observamos que la mayoría de los jugadores tienen calificaciones medias comprendidas entre 6 y 8, independientemente de su valor de mercado. Podemos identificar posibles casos de sobrerendimiento en jugadores con valores de mercado bajos que obtienen calificaciones elevadas, mientras que algunos jugadores con valores de mercado altos presentan calificaciones inferiores a las esperadas. Por tanto, no se observa una relación claramente determinante entre el valor de mercado y el rendimiento durante el Mundial.")

#ANALISIS 3: Impacto arbitral
#7
tarjetas = eventos[(eventos["tipo_evento"]=="Yellow Card") | (eventos["tipo_evento"]=="Red Card")]
tarjetas_partido = tarjetas.groupby("index_partido").size().reset_index(name="total_tarjetas")

tarjetas_ronda = partidos[["index_partido", "ronda"]].merge(tarjetas_partido,on="index_partido",how="left")
tarjetas_ronda["total_tarjetas"] = tarjetas_ronda["total_tarjetas"].fillna(0)
fig7 = px.box(
    tarjetas_ronda,
    x="ronda",
    y="total_tarjetas",
    points="all",
    hover_data=["index_partido"],
    title="Distribución de tarjetas por ronda"
)
st.plotly_chart(fig7)

#8
indice_seleccion = st.selectbox("Selecciona una selección", ["Todas"] + jugadores["seleccion_nacional"].unique().tolist(),key="seleccion_8")
indice_ronda = st.selectbox("Selecciona una ronda",["Todas"] + partidos["ronda"].unique().tolist(),key="ronda_8")

# Filtramos los jugadores
arbitros_filtrados = partidos.copy()
if indice_seleccion != "Todas":
    arbitros_filtrados = arbitros_filtrados[(arbitros_filtrados["seleccion_local"] == indice_seleccion) | (arbitros_filtrados["seleccion_visitante"] == indice_seleccion)]
if indice_ronda != "Todas":
    arbitros_filtrados = arbitros_filtrados[arbitros_filtrados["ronda"] == indice_ronda]

eventos_arbitrales = eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card", "VAR Review", "Goal"])].copy()

pesos = {"Yellow Card": 1, "Red Card": 3, "VAR Review": 1, "Goal": 0.2}
eventos_arbitrales["puntos"] = eventos_arbitrales["tipo_evento"].map(pesos)

indice_partidos = eventos_arbitrales.groupby("index_partido")["puntos"].sum().reset_index(name="Indice de Intervención Arbitral")

arbitros_filtrados = arbitros_filtrados.merge(indice_partidos, on="index_partido", how="left")

arbitros_filtrados["Indice de Intervención Arbitral"] = arbitros_filtrados["Indice de Intervención Arbitral"].fillna(0)

media_arbitros = arbitros_filtrados.groupby("arbitro_partido")["Indice de Intervención Arbitral"].mean().reset_index(name="media")

arbitros_filtrados = arbitros_filtrados.merge(media_arbitros, on="arbitro_partido", how="left")

fig8 = px.scatter(
    arbitros_filtrados,
    x="Indice de Intervención Arbitral",
    y="arbitro_partido",
    hover_data=["index_partido", "ronda", "media"],
    title="Índice de intervención arbitral por partido"
)

fig8.update_traces(
    marker=dict(color="blue", size=9),
    name="Partidos"
)
fig8.add_scatter(
    x=media_arbitros["media"],
    y=media_arbitros["arbitro_partido"],
    mode="markers",
    marker=dict(
        color="red",
        size=11,
        symbol="diamond-open"
    ),
    name="Media por árbitro"
)
st.plotly_chart(fig8)