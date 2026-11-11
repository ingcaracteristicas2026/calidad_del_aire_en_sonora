"""Variables derivadas del conjunto tidy.

Índice AIRE Y SALUD (NOM-172-SEMARNAT-2019), con el mismo cálculo que la sección 2.2 de
``notebooks/1.04-css-procesamiento-remah.ipynb``. Se usa para completar el tidy cuando se generó
con una versión anterior de esa libreta (sin las columnas ``nowcast_*`` e ``ias_*``).

    python -m src.features      # agrega las columnas al tidy y lo sobrescribe
"""

from pathlib import Path

from loguru import logger
import numpy as np
import pandas as pd
import typer

from src.config import PROCESSED_DATA_DIR

app = typer.Typer()

IAS_CATEGORIAS = ["Buena", "Aceptable", "Mala", "Muy mala", "Extremadamente mala"]
IAS_RIESGOS = ["Bajo", "Moderado", "Alto", "Muy alto", "Extremadamente alto"]
IAS_COLORES = ["#00E400", "#FFFF00", "#FF7E00", "#FF0000", "#8F3F97"]  # Tabla 11 de la norma (RGB)
IAS_CORTES = {"pm2_5": [25, 45, 79, 147], "pm10": [50, 75, 155, 235]}  # límites superiores, Tablas 5 y 4
COLUMNAS_IAS = ["nowcast_pm2_5", "nowcast_pm10", "ias_nivel", "ias_categoria", "ias_riesgo",
                "ias_contaminante"]


def nowcast_nom172(valores):
    """Promedio móvil ponderado de 12 h (numeral 5.2.5.3) sobre una serie horaria sin huecos de índice."""
    x = np.asarray(valores, dtype=float)
    ventanas = np.lib.stride_tricks.sliding_window_view(np.concatenate([np.full(11, np.nan), x]), 12)[:, ::-1]
    hay = ~np.isnan(ventanas)                      # columna 0 = hora más reciente (i = 1)
    suficiente = hay[:, :3].sum(axis=1) >= 2       # al menos 2 de las 3 horas más recientes
    c_max = np.where(hay, ventanas, -np.inf).max(axis=1)
    c_min = np.where(hay, ventanas, np.inf).min(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        w = np.where(c_max > 0, 1 - (c_max - c_min) / c_max, 1.0)
    W = np.maximum(w, 0.5)
    pesos = np.where(hay, W[:, None] ** np.arange(12), 0.0)
    with np.errstate(invalid="ignore"):
        promedio = np.nansum(np.where(hay, ventanas, 0.0) * pesos, axis=1) / pesos.sum(axis=1)
    return np.where(suficiente, promedio, np.nan)


def nivel_ias(concentracion, cortes):
    redondeada = np.floor(np.asarray(concentracion, dtype=float) + 0.5)  # 9.4 -> 9, 9.5 -> 10
    nivel = np.searchsorted(cortes, redondeada, side="left").astype(float)
    return np.where(np.isnan(redondeada), np.nan, nivel)


def agregar_indice_aire_salud(df_in: pd.DataFrame) -> pd.DataFrame:
    partes = []
    for nodo, grupo in df_in[["node", "Time", "pm2_5", "pm10"]].groupby("node"):
        grupo = grupo.set_index("Time").sort_index()
        horas = pd.date_range(grupo.index.min(), grupo.index.max(), freq="h")  # serie horaria completa
        grupo = grupo.reindex(horas)
        partes.append(pd.DataFrame({
            "node": nodo, "Time": horas,
            "nowcast_pm2_5": nowcast_nom172(grupo["pm2_5"]),
            "nowcast_pm10": nowcast_nom172(grupo["pm10"]),
        }))
    nc = pd.concat(partes, ignore_index=True)
    salida = df_in.merge(nc, on=["node", "Time"], how="left")

    nivel_25 = nivel_ias(salida["nowcast_pm2_5"], IAS_CORTES["pm2_5"])
    nivel_10 = nivel_ias(salida["nowcast_pm10"], IAS_CORTES["pm10"])
    nivel = np.fmax(nivel_25, nivel_10)  # el peor de los dos; si falta uno, se usa el otro
    salida["ias_nivel"] = pd.array(nivel, dtype="Int64")
    salida["ias_categoria"] = salida["ias_nivel"].map(dict(enumerate(IAS_CATEGORIAS)))
    salida["ias_riesgo"] = salida["ias_nivel"].map(dict(enumerate(IAS_RIESGOS)))
    salida["ias_contaminante"] = np.select(
        [np.isnan(nivel), np.nan_to_num(nivel_10, nan=-1) > np.nan_to_num(nivel_25, nan=-1)],
        [None, "pm10"], default="pm2_5")
    return salida


def asegurar_indice(df: pd.DataFrame) -> pd.DataFrame:
    """Devuelve el tidy con las columnas del índice, calculándolas si faltan."""
    if all(c in df.columns for c in COLUMNAS_IAS):
        return df
    logger.info("El tidy no trae el Índice AIRE Y SALUD; se calcula (NOM-172-SEMARNAT-2019).")
    return agregar_indice_aire_salud(df.drop(columns=[c for c in COLUMNAS_IAS if c in df.columns]))


@app.command()
def main(ruta: Path = PROCESSED_DATA_DIR / "calidad_aire_hmo_tidy.csv") -> None:
    """Agrega el Índice AIRE Y SALUD al tidy si no lo tiene."""
    df = pd.read_csv(ruta, parse_dates=["Time"], encoding="utf-8-sig")
    if all(c in df.columns for c in COLUMNAS_IAS):
        logger.info("El tidy ya tiene el índice; no se modifica.")
        return
    df = asegurar_indice(df)
    df.to_csv(ruta, index=False, encoding="utf-8-sig")
    logger.success(f"Índice agregado a {ruta.name}: {df['ias_nivel'].notna().sum():,} horas con índice")


if __name__ == "__main__":
    app()
