import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")

ROJO = "#E0312B"
AZUL = "#1F6FEB"
VERDE = "#2DA44E"
AMARILLO = "#F5C518"
RADIO_TIERRA_KM = 6371.0
POBLACION_MINIMA = 200


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv")
    prepas = pd.read_csv("preparatorias_yucatan.csv")
    localidades["etiqueta"] = localidades["localidad"] + ", " + localidades["municipio"]
    return localidades, prepas


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta sobre la Tierra, en km (acepta arreglos de numpy)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


localidades, prepas = cargar_datos()

radio_km = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

candidatas = localidades[localidades["poblacion"] >= POBLACION_MINIMA].sort_values("etiqueta")
eleccion = st.selectbox(
    f"¿Dónde pongo la prepa nueva? (localidades de {POBLACION_MINIMA} habitantes o más)",
    candidatas["etiqueta"],
    index=None,
    placeholder="Elige una localidad",
)

if eleccion is None:
    nueva = None
    km_nueva = localidades["km_prepa"]
else:
    nueva = candidatas[candidatas["etiqueta"] == eleccion].iloc[0]
    distancia = haversine_km(
        localidades["lat"].to_numpy(), localidades["lon"].to_numpy(), nueva["lat"], nueva["lon"]
    )
    km_nueva = np.minimum(localidades["km_prepa"], distancia)

lejos_hoy = localidades["km_prepa"] > radio_km
lejos_despues = km_nueva > radio_km
acercadas = lejos_hoy & ~lejos_despues

jovenes = localidades["jovenes_15a17"]
jovenes_hoy = int(jovenes[lejos_hoy].sum())
jovenes_despues = int(jovenes[lejos_despues].sum())
jovenes_acercados = jovenes_hoy - jovenes_despues

col1, col2, col3 = st.columns(3)
col1.metric(f"Jóvenes de 15 a 17 años lejos hoy (> {radio_km} km)", f"{jovenes_hoy:,}")
col2.metric(
    "Jóvenes lejos con la prepa nueva",
    f"{jovenes_despues:,}",
    delta=f"-{jovenes_acercados:,}" if jovenes_acercados else None,
    delta_color="inverse",
)
col3.metric("Jóvenes que acercaste", f"{jovenes_acercados:,}")


def capa(df, color, tamano):
    return pd.DataFrame({"lat": df["lat"], "lon": df["lon"], "color": color, "tamano": tamano})


capas = [
    capa(localidades[lejos_despues], ROJO, 300.0),
    capa(localidades[acercadas], VERDE, 400.0),
    capa(prepas, AZUL, 500.0),
]
if nueva is not None:
    capas.append(capa(nueva.to_frame().T, AMARILLO, 1500.0))
puntos = pd.concat(capas, ignore_index=True).dropna(subset=["lat", "lon"])
puntos[["lat", "lon"]] = puntos[["lat", "lon"]].astype(float)

leyenda = [
    f"🔴 Localidades a más de {radio_km} km de una preparatoria",
    "🔵 Preparatorias",
]
if nueva is not None:
    leyenda += ["🟢 Localidades que acercaste", f"🟡 Prepa nueva en {eleccion}"]
st.caption(" &nbsp;&nbsp; ".join(leyenda))
st.map(puntos, latitude="lat", longitude="lon", color="color", size="tamano")
