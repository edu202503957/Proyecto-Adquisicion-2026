import requests
import pandas as pd
import matplotlib.pyplot as plt
API_KEY= "d698e60d73914fc8b71b215521180194"
URL = "https://api.football-data.org/v4/competitions/WC/teams"
#API_KEY = getpass("Introduce tu API Key: ")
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
plt.show()

print("Se observa una mayor representación de jugadores nacidos durante el primer semestre del año. Estos resultados son compatibles con el efecto de la edad relativa, según el cual los jugadores nacidos en los primeros meses del año pueden tener una ventaja física y madurativa durante las etapas de formación. Sin embargo, esta distribución por sí sola no demuestra una relación causal entre el mes de nacimiento y el éxito deportivo.")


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

print(top5_mundial["liga"].value_counts())

conteo_ligas = top5_mundial["liga"].value_counts()

plt.figure(figsize=(10, 5))
plt.bar(conteo_ligas.index, conteo_ligas.values)
plt.title("Distribución de jugadores por liga - Mundial 2026")
plt.xlabel("Liga")
plt.ylabel("Número de jugadores")
plt.xticks(rotation=30)
plt.tight_layout()
plt.show()

distribucion = top5_mundial.groupby("seleccion")["liga"].value_counts().unstack(fill_value=0)

distribucion.plot(kind="bar", stacked=True, figsize=(18, 8))

plt.title("Distribución de jugadores por selección y liga")
plt.xlabel("Selección")
plt.ylabel("Número de jugadores")
plt.tight_layout()
plt.show()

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
plt.show()

print("""La Premier League es la liga más representada en el Mundial de 2026, con 159 jugadores, seguida de la Bundesliga (102), La Liga (80), la Ligue 1 (78) y la Serie A (66). 
La distribución de jugadores por selección muestra que no todas las selecciones tienen la misma presencia en las cinco grandes ligas europeas.
En cuanto a la comparación histórica, el porcentaje de jugadores pertenecientes a estas ligas ha disminuido del 52,31 % en 2018 al 50,18 % en 2022 y al 38,86 % en 2026. Aunque el número absoluto de jugadores de las cinco grandes ligas ha aumentado, su representación porcentual ha disminuido.
Por tanto, la ampliación del Mundial de 32 a 48 selecciones parece haber favorecido una mayor diversidad de ligas representadas, aunque no podemos afirmar que sea la única causa de esta disminución.""")
