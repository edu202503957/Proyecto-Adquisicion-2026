import requests
import pandas as pd
import time

estadios = pd.read_excel("Bloque4/estadiosWC26.xlsx")

estadios["tipo"] = estadios["tipo"].astype("string")
estadios["id"] = estadios["id"].astype("Int64")

URL = "https://nominatim.openstreetmap.org/search"

headers = {"User-Agent": "ProyectoAdquisicionMundial2026-ICAI/1.0"}

for i, fila in estadios.iterrows():

    if pd.notna(fila["id"]):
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
print(estadios)