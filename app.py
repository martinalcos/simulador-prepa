import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

UMBRAL_KM = 5
ROJO = "#E0312B"
AZUL = "#1F6FEB"


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    return localidades, prepas


localidades, prepas = cargar_datos()

lejanas = localidades[localidades["km_prepa"] > UMBRAL_KM]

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
col1.metric(f"Localidades a más de {UMBRAL_KM} km", f"{len(lejanas):,}")
col2.metric("Jóvenes de 15 a 17 en ellas", f"{int(np.nansum(lejanas['jovenes_15a17'])):,}")
col3.metric("Preparatorias", f"{len(prepas):,}")

st.markdown(
    f"🔴 Localidades a más de {UMBRAL_KM} km de una preparatoria &nbsp;&nbsp; 🔵 Preparatorias"
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
