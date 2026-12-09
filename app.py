import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

ROJO = "#E0312B"
AZUL = "#1F6FEB"


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


localidades, prepas = cargar_datos()

radio_km = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

lejanas = localidades[localidades["km_prepa"] > radio_km]

puntos = pd.concat(
    [
        pd.DataFrame(
            {"lat": lejanas["lat"], "lon": lejanas["lon"], "color": ROJO, "tamano": 300.0}
        ),
        pd.DataFrame(
            {"lat": prepas["lat"], "lon": prepas["lon"], "color": AZUL, "tamano": 500.0}
        ),
    ],
    ignore_index=True,
).dropna(subset=["lat", "lon"])

col1, col2, col3 = st.columns(3)
col1.metric(
    f"Jóvenes de 15 a 17 años a más de {radio_km} km",
    f"{int(np.nansum(lejanas['jovenes_15a17'])):,}",
)
col2.metric(f"Localidades a más de {radio_km} km", f"{len(lejanas):,}")
col3.metric("Preparatorias", f"{len(prepas):,}")

st.markdown(
    f"🔴 Localidades a más de {radio_km} km de una preparatoria &nbsp;&nbsp; 🔵 Preparatorias"
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
