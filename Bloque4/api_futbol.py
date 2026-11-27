import requests
from getpass import getpass
URL = "https://api.football-data.org/v4/competitions/WC/teams"
API_KEY = getpass("Introduce tu API Key: ")
r = requests.get(URL,headers={"X-Auth-Token": API_KEY},params={"season": 2026},timeout=10)
r.raise_for_status()
datos = r.json()
print(datos.keys())
print(datos["count"])
print(datos["teams"][0].keys())
print(datos["teams"][0]["squad"][0])
for equipo in datos["teams"]:
    print(equipo["name"], len(equipo.get("squad", [])))