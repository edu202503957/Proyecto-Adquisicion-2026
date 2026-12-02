# Proyecto colaborativo - Mundial 2026

Asignatura: Adquisición y Visualización.

## Descripción

Análisis de los datos del Mundial 2026 mediante técnicas
de tratamiento de datos, visualización y extracción
de información a través de APIs.

## Estructura del repositorio

- Bloque 1: Limpieza y tratamiento de datos.
- Bloque 2: Análisis y visualización de datos.
- Bloque 3: Cuadro de mando mediante Power BI.
- Bloque 4: Extracción de información mediante APIs
  y visualización geográfica de los estadios.

## Instalación de librerías

```bash
python -m pip install pandas openpyxl requests matplotlib streamlit plotly
```

## Ejecución del Bloque 4

Todos los comandos deben ejecutarse desde la raíz
del repositorio.

### Análisis de jugadores

```bash
python Bloque4/api_futbol.py
```

Se requiere una API Key de Football-Data, que se
introduce durante la ejecución del programa.

### Obtención de identificadores de estadios

```bash
python Bloque4/buscar_id.py
```

Se utiliza Nominatim para obtener los identificadores
de los estadios de OpenStreetMap.

### Extracción de coordenadas y dashboard

```bash
python -m streamlit run Bloque4/api_estadios.py
```

Se utiliza la API v0.6 de OpenStreetMap para obtener
las coordenadas de los estadios.

El dashboard permite visualizar el número de partidos
y goles por estadio y filtrar por ronda del Mundial.

Si ya existe estadios_coordenadas.xlsx, se reutilizan
las coordenadas para evitar consultas innecesarias.

## Fuentes de información

- https://www.football-data.org/
- https://www.openstreetmap.org/
- https://wiki.openstreetmap.org/wiki/API_v0.6
- https://nominatim.org/
- https://plotly.com/python/
- https://streamlit.io/
