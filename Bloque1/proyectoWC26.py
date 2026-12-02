import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

#1 lectura de csv, crear fatasets para mostrar la informacion pedidad de cada csv
"""eurocopa = pd.read_csv("2001eurocopa_fem_stats.csv")
lineups = pd.read_csv("2026match_lineups.csv", sep=";")
registro = pd.read_csv("2026match_register.csv", sep=";")
selecciones = pd.read_csv("2026nationalteams.csv")
estadisticas_jugadores = pd.read_csv("2026player_stats.csv", sep=";")
jugadores = pd.read_csv("2026squads_and_players.csv", sep=";")
arbitros = pd.read_csv("index_referees.csv", sep=";")
mundiales = pd.read_csv("matches_mundial202.csv")
partidos_2026 = pd.read_csv("matches_mundial2026.csv", sep=";")
fases = pd.read_csv("tournament_stages.csv")
estadios = pd.read_csv("worldcup_venues.csv", sep=";")
"""

eurocopa = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\2001eurocopa_fem_stats.csv", sep= ",")
lineups = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\2026match_lineups.csv", sep=";")
registro = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\2026match_register.csv", sep=";")
selecciones = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\2026nationalteams.csv", sep= ",")
estadisticas_jugadores = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\2026player_stats.csv", sep=";")
jugadores = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\2026squads_and_players.csv", sep=";")
arbitros = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\index_referees.csv", sep=";")
mundiales = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\matches_mundial202.csv", sep= ",")
partidos_2026 = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\matches_mundial2026.csv", sep=";")
fases = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\tournament_stages.csv", sep= ",")
estadios = pd.read_csv(r"C:\Users\dcabo\OneDrive\Documentos\UNIVERSIDAD\SEGUNDO\ADQUISICION_Y_VISUALIZACION_DE_DATOS\TRABAJO_COLABORATIVO\datasetsWC26\worldcup_venues.csv", sep=";")

datasets = {"eurocopa": eurocopa,
            "lineups": lineups,
            "registro": registro,
            "selecciones": selecciones,
            "estadisticas_jugadores": estadisticas_jugadores,
            "jugadores": jugadores, "arbitros": arbitros,
            "mundiales": mundiales,
            "partidos_2026": partidos_2026,
            "fases": fases,
            "estadios": estadios }

for nombre, df in datasets.items():
    print("\nNombre:", nombre)
    print(df.head())
    print()
    print("Columnas:", df.columns.tolist())
    print()
    print("Formato:\n", df.dtypes)
    print()
    print("Dimensiones:", df.shape)

#2 Crear 3 df con la informacion de partidos, eventos y jugadores
#partidos
partidos = partidos_2026[[
    "match_id",
    "date",
    "stage_id",
    "venue_id",
    "home_team_id",
    "away_team_id",
    "home_score",
    "away_score",
    "home_penalty_score",
    "away_penalty_score",
    "result_type",
    "referee_id"
]].copy()

#eventos
eventos = registro[[
    "match_id",
    "minute",
    "event_type",
    "team_id",
    "player_id",
]].copy()

#jugadores
jugadores = jugadores[[
    "player_id",
    "player_name",
    "team_id",
    "position",
    "club_team",
    "market_value_eur",
    "caps"
]].copy()


#3 Seleccionar columnas para cada dataframe (merge, ...)

#PARTIDOS
#fases
partidos = partidos.merge(fases[["stage_id", "stage_name"]], on="stage_id", how="left")

#estadio
partidos = partidos.merge(estadios[["venue_id", "stadium_name", "city", "country"]], on="venue_id", how="left")

#away y home 
partidos = partidos.merge(selecciones[["team_id", "team_name"]], left_on="home_team_id", right_on="team_id", how="left")
partidos = partidos.drop(columns="team_id")
partidos = partidos.merge(selecciones[["team_id", "team_name"]], left_on="away_team_id", right_on="team_id", how="left")
partidos = partidos.drop(columns="team_id")

#arbitros
partidos = partidos.merge(arbitros[["referee_id", "name"]], on="referee_id", how="left")

#renombrar columnas
partidos = partidos.rename(columns={
    "match_id": "index_partido",
    "date": "fecha_partido",
    "stage_name": "ronda",
    "stadium_name": "estadio",
    "city": "ciudad_partido",
    "country": "pais_partido",
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante",
    "team_name_x": "seleccion_local",
    "team_name_y": "seleccion_visitante",
    "name": "arbitro_partido",
    "result_type": "prorroga"
})

#tipos de datos
partidos["penalty_local"] = pd.to_numeric(partidos["penalty_local"], errors= "coerce")
partidos["penalty_visitante"] = pd.to_numeric(partidos["penalty_visitante"], errors= "coerce")

#cambiamos el contenido de la columna prorroga segun en el partido haya habido prorroga o no
partidos["prorroga"] = partidos["prorroga"].map(
    lambda celda: "NO" if celda == "Regular" else "SI"
)

#eliminar columnas de id
partidos = partidos.drop(columns=[
    "stage_id",
    "venue_id",
    "home_team_id",
    "away_team_id",
    "referee_id"
])

#EVENTOS
#nombre jugador
eventos = eventos.merge(jugadores[["player_id", "player_name"]], on="player_id", how="left")

#nombre seleccion
eventos = eventos.merge(selecciones[["team_id", "team_name"]], on="team_id", how="left")

#renombrar columnas
eventos = eventos.rename(columns={
    "minute": "minuto_evento",
    "player_name": "nombre_jugador",
    "team_name": "seleccion_evento",
    "match_id": "index_partido",
    "event_type": "tipo_evento",
})
eventos.index.name = "index_evento"

#tipo de datos
eventos["index_partido"] = eventos["index_partido"].astype("Int64")
eventos["minuto_evento"] = eventos["minuto_evento"].astype("Int64")

#eliminar columnas de id
eventos = eventos.drop(columns=[
    "player_id",
    "team_id",
])

#JUGADORES
#estadisticas jugadores
jugadores = jugadores.merge(
    estadisticas_jugadores[[
        "player_id",
        "matches_played",
        "minutes_played",
        "goals",
        "assists",
        "shots",
        "yellow_cards",
        "red_cards",
        "saves",
        "goals_conceded",
        "average_rating"
    ]], on="player_id", how="left")

#seleccion
jugadores = jugadores.merge(selecciones[["team_id", "team_name"]], on="team_id", how="left")


jugadores = jugadores.rename(columns={
    "player_name": "nombre_jugador",
    "team_name": "seleccion_nacional",
    "club_team": "club_jugador",
    "caps": "partidos_seleccion",
    "position": "posicion",
    "market_value_eur": "valor_mercado",
    "matches_played": "partidos_jugados",
    "minutes_played": "minutos_jugados",
    "goals": "goles",
    "assists": "asistencias",
    "shots": "tiros",
    "yellow_cards": "tarjetas_amarillas",
    "red_cards": "tarjetas_rojas",
    "saves": "paradas",
    "goals_conceded": "goles_concedidos",
    "average_rating": "calificacion_media"}
)
jugadores = jugadores.set_index("nombre_jugador")

jugadores = jugadores.drop(columns=["player_id", "team_id"])

#comprobar resultados
print()
print("COMPROBACION RESULTADOS ESTRUCTURA DF:")
for nombre, df in [
    ("PARTIDOS", partidos),
    ("EVENTOS", eventos),
    ("JUGADORES", jugadores)
]:
    print(f"\n{nombre}")
    print("Dimensiones:", df.shape)
    print("Índice:", df.index.name)
    print("Columnas:", df.columns.tolist())


print("\nTIPOS DE DATOS DE PARTIDOS")
print(partidos.dtypes)

print("\nTIPOS DE DATOS DE EVENTOS")
print(eventos.dtypes)

print("\nTIPOS DE DATOS DE JUGADORES")
print(jugadores.dtypes)


#4 Limpieza y tratamiento de duplicados, nulos y anomalos
#PARTIDOS  
print("\nANÁLISIS INICIAL DE PARTIDOS")
# Información general
print(partidos.info())
print(partidos.describe(include="all"))
print("\nValores nulos:")
print(partidos.isnull().sum())
print("\nFilas duplicadas:")
print(partidos.duplicated().sum())
 
#se observa que en las filas en las que penalties no es nulo, coincide con que el partido se decidió en los penalties, de modo que basaría con
#coger la primera cifra entera de las celdas ya que los valores 40 y 30 por ejemplo, hacen referencia muy probablemente a un resultado de 4-3 en penalties

#1) Tipo datos de las columnas


print(partidos.dtypes)

#pasamos a numericas las columnas de penaltis

partidos["penalty_local"] = pd.to_numeric(partidos["penalty_local"], errors= "coerce")
partidos["penalty_visitante"] = pd.to_numeric(partidos["penalty_visitante"], errors= "coerce")

#2) VEMOS NULOS Y DUPLICADOS

partidos.isna().sum()

partidos[partidos.penalty_local.notna()] #así vemos las pocas filas en las que penalties no es nulo

#se observa que en las filas en las que penalties no es nulo, coincide con que el partido se decidió en los penalties, de modo que basaría con
#coger la primera cifra entera de las celdas ya que los valores 40 y 30 por ejemplo, hacen referencia muy probablemente a un resultado de 4-3 en penalties

#primero rellenamos las celdas vacías con ceros pues no se tiró penalti alguno

partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)
partidos[partidos.penalty_local != 0.0] #así vemos las pocas filas en las que penalties ya es != 0

partidos = partidos.astype({ #tipificamos a enteros positivos
    "penalty_local": "int",
    "penalty_visitante": "int"
})

partidos["prorroga"] = partidos["prorroga"].map(
    lambda celda: "NO" if celda == "Regular" else "SI"
) #cambiamos el contenido de la columna prorroga segun en el partido haya habido prorroga o no

partidos[partidos["arbitro_partido"].isna()] #mejor pondremos árbitro desconocido
partidos["arbitro_partido"] = partidos["arbitro_partido"].fillna("Árbitro Desconocido")

partidos.isna().sum() #ya no quedan nulos
partidos.dtypes #tipos bien definidos

#procedemos a la eliminación de las filas que están duplicadas:
#pues tras observar lsa filas que pandas consideran como duplicadas se observa que efectivamente son duplicados literales y por tanto podemos eliminar las filas repetidas

partidos = partidos.drop_duplicates()

#Comprobación
print("\nDimensiones de partidos:", partidos.shape)
print("\nTipos de datos de partidos:", partidos.dtypes)
print("\nValores nulos restantes:")
print(partidos.isnull().sum())

#EVENTOS
print("\nANÁLISIS INICIAL DE EVENTOS")

# Información general
print(eventos.info())
print(eventos.describe(include="all"))
print("\nValores nulos:")
print(eventos.isnull().sum())
print("\nFilas duplicadas:")
print(eventos.duplicated().sum())

#limpieza duplicados
eventos = eventos.drop_duplicates()
eventos = eventos.reset_index(drop=True)
eventos.index = eventos.index + 1
eventos.index.name = "index_evento"

# Comprobación
print("Dimensiones:", eventos.shape)
print("Duplicados restantes:", eventos.duplicated().sum())

# Análisis de valores nulos
print("\nValores nulos después de eliminar duplicados:")
print(eventos.isnull().sum())

#limpieza nulos 
eventos = eventos.dropna(subset=["index_partido", "tipo_evento", "nombre_jugador"])

#Comprobación
print("\nDimensiones de eventos:", eventos.shape)
print("\nValores nulos restantes:")
print(eventos.isnull().sum())
#"No eliminamos los nulos de minuto_evento ya que en el apartado 5 piden que se conserven para imputarlos depsues

#JUGADORES

columnas_jugadores = list(jugadores.columns)

#primero vemos los valores ausentes

jugadores.isna().sum()

#de aquí observamos que las columnas que tienen celdas vacías hay varias que podemos immputarlas con ceros
#debido a que para columnas como goles, asistencias, tarjetas, paradas, que este vacío es un indicador
#de que el valor que debería haber es 0, exceptuando la columna calficación_media y valor_mercado en las que es extraña
#la presencia de valores nulos, quizá pueda tratarse de jugadores lesionados o que no fueron a la convocatoria mundialista por cualquier razón

#veamos que para las columnas numéricas mencionadas efectivamente contiene información que permita cambiar los vacíos por ceros:

subset = ["goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos"]
jugadores[jugadores[subset].isna().any(axis=1)] #vemos que los nulos proceden efectivamente de no haber sumado puntos en esas categorías

#además en cuanto a las columnas de calificacion_media y valor_mercado siempre se cumple que los minutos jugados es 0, lo que
#confirma la sospecha de que se trata de jugadores ausentes en la convocatoria y que por lo tanto no jugaron, se procedera a eliminar a dichos jugadores del df
#pues al no estar presentes en el mundial no afectan al análisis que se aplica

subset = ["valor_mercado", "calificacion_media"]
jugadores[jugadores[subset].isna().any(axis= 1)] #muestra las filas en las que la celda de valor de mercado o califiacion media está vacía

#de esta observación vemos que no podemos eliminar a jugadores en los cuales haya alguna o esas dos celdas vacias porque hay algunos
#que si tienen registros de minutos y estadísticas, de modo que como se dice en el apartado 7) se imputarán esos valores posteriormente en el análisis
#procedemos con la imputación de valores en goles, asistencias, tiros, tarjetas_amarillas, tarjetas_rojas, paradas, goles_concedidos.

subset = ["goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas", "paradas", "goles_concedidos"]
jugadores[subset] = jugadores[subset].fillna(0)

#esas mismas columnas están en formato float las pasaremos a int pues resulta más conveniente al no contener decimales

jugadores = jugadores.astype({
    "goles": "int",
    "asistencias": "int",
    "tiros":"int",
    "tarjetas_amarillas":"int",
    "tarjetas_rojas":"int",
    "paradas":"int",
    "goles_concedidos":"int"
})

#deberíamos cambiar el tipo de dato de valor de mercado también para hacerlo más legible pero como siguen existiendo huecos vacíos y se procederá a la imputación más tarde
#se ajustará el tipo de dato una vez se haya completado la imputación

#procedemos a la eliminación de duplicados

jugadores = jugadores.drop_duplicates()

#5 Identificar anomalos
#PARTIDOS

#COMPROBAREMOS VALORES ANÓMALOS EN CUANTO A INCOHERENCIAS EN LOS DATOS O DATOS NO NULOS QUE PUDIERAN VENIR DE UN FALLO EN LA RECOPILACIÓN O CUALUQIER OTRA CAUSA ANÓMALA

#por la naturaleza de las columnas, deberemos comporbar de manera casi exlcusiva inconsistencias en las columnas numéricas
#para las columnas categóricas veamos si los valores están correctos

for col in ["ronda", "estadio", "ciudad_partido", "pais_partido", "seleccion_local", "seleccion_visitante", "arbitro_partido"]:

    print(partidos[col].value_counts())
    print()

#de la observación general, vemos que en país_partido simplemente se ha empleado el nombre usa escrito en mayúscula y luego en minúscula, por lo que normalizamos a mayúscula

partidos["pais_partido"] = partidos["pais_partido"].replace("usa", "USA")

#para las columnas numéricas comprobaremos que no existan valores negativos, y por medio del rango intercuartílico veremos si los datos son coherentes o existen
#datos anómalos que debamos considerar tratar:

subset = ["marcador_local", "marcador_visitante", "penalty_local", "penalty_visitante"]

partidos[partidos[subset].gt(10).any(axis = 1)]

#se observa que en estas filas penalty reesulta demasiado elevado, seguramente se deba a un error que se ha añadido un cero de más a los resultados, por lo que
#nos quedaremos con la primera de las cifras en esas filas

for col in ["penalty_local", "penalty_visitante"]:

    partidos[col] = partidos[col].map(
        lambda val: int(str(val)[0]) if val > 10 else val
    )

#hacemos lo mismo para valores negativos

partidos[partidos[subset].lt(0).any(axis = 1)]
#devuelve fila vacía así que terminamos la comprobación de anómalos en el df partidos, ahora se proseguirá con el df jugadores

#EVENTOS
print()
print(eventos["minuto_evento"].describe())
print(eventos["minuto_evento"].sort_values().unique())

comprobacion = eventos.merge(
    partidos[["prorroga"]],
    left_on="index_partido",
    right_index=True,
    how="left"
)

anomalos = comprobacion[
    (comprobacion["minuto_evento"] < 0) |
    (comprobacion["minuto_evento"] > 125) |
    (
        (comprobacion["minuto_evento"] > 100) &
        (comprobacion["prorroga"] == "NO")
    )
]
print(anomalos)
print("Número de eventos sospechosos:", len(anomalos))

# Eliminamos los eventos con minutos claramente anómalos
#Como hemos visto que no hay elementos que correspondan a minutos de la proroga pero que el partido no llegue a la prorroga, salvo 1 que puede corresponder al 90+13
#  nos quedamos con todos los nulos para imputarlos y todos los que van entre el minuto 1 y 125 asumiendo un descuento de 5 minutos en la proroga.
eventos = eventos[
    (eventos["minuto_evento"].isna()) |
    (
        (eventos["minuto_evento"] >= 0) &
        (eventos["minuto_evento"] <= 125)
    )
]

#comprobamos que los tipos de eventos sean consistentes, como hay VAR review y Review VAR los unificamos ya que se refieren a los mismo
print(eventos["tipo_evento"].value_counts(dropna=False))

# Unificar nombres de tipos de evento
eventos["tipo_evento"] = eventos["tipo_evento"].replace(
    "Review VAR", "VAR Review"
)
print(eventos["tipo_evento"].value_counts())

# Reconstruir el índice después de eliminar anomalías
eventos = eventos.reset_index(drop=True)
eventos.index = eventos.index + 1
eventos.index.name = "index_evento"

#JUGADORES

#7. TÉCNICAS DE IMPUTACIÓN:

#7.1:
#VALOR MERCADO - DF JUGADORES - IMPUTACIÓN POR MEDIA

#como se pide que se realice la imputación empleando la media de los jugadores de la misma selección, primero deberemos obtener la media de valor de mercado de los jugadores
#por cada selección, lo cual realizaremos de manera sencilla agrupando por selecciones

df_selecciones = jugadores.groupby("seleccion_nacional", observed= True).agg(
    media_valor_mercado = ("valor_mercado", "mean")
)

#ya tenemos las medias ahora imputamos:

#filtramos las filas en las que debemos imputar por estar valor de mercado vacío

diccionario_medias = df_selecciones.media_valor_mercado.to_dict() #creamos diccionario con valores medios de mercado por selecciones a partir de la columna del groupby

jugadores["valor_mercado"] = jugadores["valor_mercado"].fillna(
    jugadores["seleccion_nacional"].map(diccionario_medias) #se hace de esta manera porque se crea una columna paralela que nos va a decir cualees tienen que ser los remplazos
    #en el caso de que la columna original haya nulos en las celdas, sería un mapeo con diccionario
)

jugadores

#7.2:
#CALIFICACIÓN MEDIA - DF JUGADORES - IMPUTACIÓN POR REGRESIÓN LINEAL

from sklearn.linear_model import LinearRegression
import numpy as np

#Separamos por tipo de jugador, jugador de campo y portero

players = jugadores[jugadores["posicion"] != "GK"]

gk = jugadores[jugadores["posicion"] == "GK"]

#seleccionamos las variables sobre las que vamos a basar nuestro modelo de regresión lineal, que son las mencionadas en el enunciado:

X_players = players[["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"]]
Y_players = players["calificacion_media"]

X_gk = gk[["paradas", "goles_concedidos"]]
Y_gk = gk["calificacion_media"]

#ahora entrenamos al modelo

modelo_players = LinearRegression()
modelo_gk = LinearRegression()

mask_players = Y_players.notna() #tomamos los que queremos usar para entrenar al modelo, evitando nulos claramente
mask_gk = Y_gk.notna()

modelo_players.fit(X_players[mask_players], Y_players[mask_players]) #entrenamos modelo con datos no nulos de ambos tipos
modelo_gk.fit(X_gk[mask_gk], Y_gk[mask_gk])

#una vez entrenado el modelo predecimos los valores con modelo

mask_faltantes_players = Y_players.isna()
mask_faltantes_gk = Y_gk.isna()

predictions_players = modelo_players.predict(X_players[mask_faltantes_players])
predictions_gk = modelo_gk.predict(X_gk[mask_faltantes_gk])

#una vez tenemos los valores tras la predicción simplemente metemos los valores donde deben estar en el df

players.loc[mask_faltantes_players, "calificacion_media"] = predictions_players
gk.loc[mask_faltantes_gk, "calificacion_media"] = predictions_gk

#volvemos a juntar los dos tipos de jugadores para reconstruir el dataframe entero y lo renombramos para tener constancia de que es el imputado (auditar)

jugadores_imputado = pd.concat([players, gk]).sort_index()

#NOTA: SE HA REALIZADO EL APARTADO DE TÉCNICAS DE IMPUTACIÓN PREVIAMENTE PARA EMPLEAR DICHO DF IMPUTADO EN EL TRATAMIENTO DE ANÓMALOS

#7.3:
#Minuto_evento
eventos_inter = eventos.copy()
eventos_inter["minuto_evento"] = (eventos_inter.groupby("index_partido")["minuto_evento"].transform(lambda minutos: minutos.interpolate("linear").bfill()))
#utilizamos bfill para completar los valores que se encuentran al inicio 

print("Nulos antes:", eventos["minuto_evento"].isna().sum())
print("Nulos después:", eventos_inter["minuto_evento"].isna().sum())

eventos = eventos_inter.copy()

#TRATAMIENTO DE ANÓMALOS - CONTINUACIÓN POR NECESITAR DE LA IMPUTACIÓN - DF JUGADORES (IMPUTADO): 

#se trabajará con jugadores_imputado por ser el df con la imputación efectuada y totalmente tratado en el análisis exploratorio inicial

jugadores_imputado[(jugadores_imputado["partidos_jugados"] > 0) & (jugadores_imputado["minutos_jugados"] <= 0)] #comprobamos inconsistencias -> no hay
jugadores_imputado[jugadores_imputado["minutos_jugados"] > (100 * jugadores_imputado["partidos_jugados"])] #tampoco hay inconsistencias entre minutos y partidos
jugadores_imputado[(jugadores_imputado["posicion"] != "GK") & (jugadores_imputado["goles_concedidos"] > 0) ] #comprobamos inconsistencias entre no ser portero y haber encajado goles -> no hay
jugadores_imputado[(jugadores_imputado["posicion"] != "GK") & (jugadores_imputado["goles_concedidos"] > 0) ] #comprobamos inconsistencias entre no ser portero y haber encajado goles -> no hay
jugadores_imputado[jugadores_imputado["partidos_jugados"] > jugadores_imputado["partidos_seleccion"]] #resulta que aquí aparecen inconsistencias
#pues resulta incoherente que un futbolista haya jugado individualmente más partidos en el mundial que su selección en conjunto, por lo que deberemos ver que hacemos con dichas filas
#como primera conclusión, podríamos efectuar una comparación entre los partidos ambas columnas y minutos jugados y en función de la incoherencia presente ejecutar
#una eliminación o una sustitución de partidos jugados por partidos jugados por la selección
#se puede pensar que al existir tantas filas con este tipo de anomalía puede tratarse de jugadores que han jugado amistosos no reflejados en los partidos de la selección 
#o partidos con categorías inferiores que no aparezcan en el df, pero por ser un df que debe reflejar los datos de los jugadores del mundial de manera exclusiva
#se procederá a una imputación con evidencia basada en contexto para sustituir aquellos valores extraños de esas filas.

jugadores_imputado["partidos_jugados"] = jugadores_imputado.apply(
    lambda row: row["partidos_seleccion"] if (row["partidos_jugados"] > row["partidos_seleccion"]) and (row["partidos_seleccion"] * 120 >= row["minutos_jugados"]) else row["partidos_jugados"],
    axis = 1
)

jugadores_imputado[jugadores_imputado["partidos_jugados"] > jugadores_imputado["partidos_seleccion"]] #comprobamos y efectivamente se ha realizado la imputación
#hemos imputado con evidencia basada en contexto como se ha mencionado anteriormente, pues en este análisis, consideramos relevantes los partidos que el jugador
#haya jugado con su selección, con independencia de si ha jugado amistosos o en categorías inferiores, de modo que esa información no resulta del todo relevante
#en este análsisi y por ello se ha procedido con la imputación por partidos de la selección teniendo en cuenta los minutos jugados para ver si efectivamente era posible 
#que el jugador hubiese podido jugar ese número de partidos según el rango de minutos que ha jugado.

#tras realizar la imputación vemos qque hay 5 casos en los que el rango de minutos jugados se sale fuera del límite establecido junto con la prórroga (120 minutos),
#en estos casos se puede llegar a inferir que ha habido algún tipo de error en la recopilación de los datos y que por ello deberemos ajustar los minutos jugados del futbolista dentro
#de un rango razonable de 90-100 minutos, pues no debemos modificar en absoluto la columna de partidos seleccion, pues dicha acción introduciría incosistencias graves 
#en el dataset

mask = (
    (jugadores_imputado["partidos_jugados"] > jugadores_imputado["partidos_seleccion"]) &
    (jugadores_imputado["partidos_seleccion"] * 120 < jugadores_imputado["minutos_jugados"])
)

jugadores_imputado.loc[mask, "minutos_jugados"] = \
    jugadores_imputado.loc[mask, "partidos_jugados"] * 95

#emplamos una serie booleana para modificar los anómalos en este caso pues se ha probado a usar el apply pero resutlaba error por emplearse en la función una columna que
#estaba siendo reasignada

jugadores_imputado

#CON LAS IMPUTACIONES REALIZADAS, FINALIZAMOS EL TRATAMIENTO DE ANÓMALOS EN EL DATAFRAME DE JUGADORES Y PARTIDOS


#6 Formato fecha partidos - función para normalizar formatos de fechas

#Se diseñará una función que identifique mediante expresiones regulares patrones de fechas para ser normalizadas en la columna de fechas de los partidos

#primero deberemos ver que valores distintos contiene la columna de fecha_partido, para ver como indetificaremos patrones con regex

print(partidos.fecha_partido.value_counts())

import re

meses = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12
} #diccionario para mapear meses

meses_inverso = {v: k.capitalize() for k, v in meses.items()} #diccionario iverso numero mes: nombre

def date_parser(date: str) -> str:
    date = date.strip().lower()

    #formato dd/mm/2026
    if re.match(r"^([0-2]\d|3[0-1])/(0\d|1[0-2])/2026$", date):
        d, m, _ = date.split("/")
        return f"{d}/{meses_inverso[int(m)]}/26"

    #formato dd-mm-2026 o dd/mm/2026
    elif re.match(r"^([0-2]\d|3[0-1])[-\/](0\d|1[0-2])[-\/]2026$", date):
        d, m, _ = re.split("[-/]", date)
        return f"{d}/{meses_inverso[int(m)]}/26"

    #formato dd-mm-26 o dd/mm/26
    elif re.match(r"^([0-2]\d|3[0-1])[-\/](0\d|1[0-2])[-\/]26$", date):
        d, m, _ = re.split("[-/]", date)
        return f"{d}/{meses_inverso[int(m)]}/26"

    #formato dd Month 2026
    elif re.match(r"^([0-2]\d|3[0-1])\s?(january|february|march|april|may|june|july|august|september|october|november|december)\s?2026$", date):
        partes = date.split()
        return f"{partes[0]}/{partes[1].capitalize()}/26"
    
    #formato dd Month 26 o dd Month, 26
    elif re.match(r"^([0-2]\d|3[0-1])\s?(january|february|march|april|may|june|july|august|september|october|november|december),?\s?26$", date):
        partes = date.replace(",", "").split()
        return f"{partes[0]}/{partes[1].capitalize()}/26"

    #formato Month dd, 2026
    elif re.match(r"^(january|february|march|april|may|june|july|august|september|october|november|december)\s?([0-2]\d|3[0-1]),?\s?2026$", date):
        partes = date.replace(",", "").split()
        return f"{partes[1]}/{partes[0].capitalize()}/26"

    #formato Month-dd-2026 o Month/dd/2026
    elif re.match(r"^(january|february|march|april|may|june|july|august|september|october|november|december)[-\/]([0-2]\d|3[0-1])[-\/]2026$", date):
        mes, d, _ = re.split("[-/]", date)
        return f"{d}/{mes.capitalize()}/26"

    #formato dd-mmm-26 o dd/mmm/26
    elif re.match(r"^([0-2]\d|3[0-1])[-\/][a-z]{3}[-\/]26$", date):
        sep = "-" if "-" in date else "/"
        d, abbr, _ = date.split(sep)
        for nombre, num in meses.items():
            if nombre.startswith(abbr):
                return f"{d}/{meses_inverso[num]}/26"

    # formato 2026-07-10T19:00:00Z
    elif re.match(r"^2026-\d{2}-\d{2}(t|\s)?\d{2}:\d{2}(:\d{2})?(z)?$", date):
        fecha = re.split("t| ", date)[0]
        _, m, d = fecha.split("-")
        return f"{d}/{meses_inverso[int(m)]}/26"

    #formato 2026-07-10T19:00
    elif re.match(r"^2026-\d{2}-\d{2}t?\d{2}:\d{2}$", date):
        fecha = re.split("t| ", date)[0]
        _, m, d = fecha.split("-")
        return f"{d}/{meses_inverso[int(m)]}/26"

    #formato 2026-07-10
    elif re.match(r"^2026-\d{2}-\d{2}$", date):
        _, m, d = date.split("-")
        return f"{d}/{meses_inverso[int(m)]}/26"

    #formato 2026/07/10 o 2026.07.10
    elif re.match(r"^2026[-\/\.]\d{2}[-\/\.]\d{2}$", date):
        _, m, d = re.split("[-/\.]", date)
        return f"{d}/{meses_inverso[int(m)]}/26"

    #formato 2026-7-1
    elif re.match(r"^2026-\d{1,2}-\d{1,2}$", date):
        _, m, d = date.split("-")
        return f"{int(d)}/{meses_inverso[int(m)]}/26"

    #formato 10th July 2026
    elif re.match(r"^([0-2]\d|3[0-1])(st|nd|rd|th)\s(january|february|march|april|may|june|july|august|september|october|november|december)\s2026$", date):
        partes = date.split()
        d = re.sub(r"(st|nd|rd|th)", "", partes[0])
        return f"{d}/{partes[1].capitalize()}/26"

    #si no coincide
    return None

partidos["fecha_partido"] = partidos["fecha_partido"].map(date_parser)
#observamos que se ha normalizado correctamente la columna de fechas, de modo que el df queda listo para exportación
#comprobamos que efectivamente se encuentra listo, y por último, reseteamos el índice y ponemos como índice el índice del partido

partidos.reset_index()
partidos.set_index("index_partido")
#8. EXPORTACIONES FINALES:
#Expartar csv a partidosWC26.xlsx, eventosWC26.xlsx y jugadoresWC2026.xlsx
partidos.to_excel("partidosWC26.xlsx")
eventos.to_excel("eventosWC26.xlsx")
jugadores_imputado.to_excel("jugadoresWC2026.xlsx")