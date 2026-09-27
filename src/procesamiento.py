"""Transformación de los datos crudos a conjuntos tidy.

Uso:
    python -m src.procesamiento calidad-aire

Salidas:
    data/interim/calidad_aire_limpio.parquet   todas las lecturas, con banderas
    data/processed/calidad_aire.csv            una fila por lectura del sensor
    data/processed/recorridos.csv              una fila por recorrido
"""

import re
import unicodedata

from loguru import logger
import pandas as pd
import typer

from src.calidad import evaluar, reglas_calidad_aire
from src.config import INTERIM_DATA_DIR, PROCESSED_DATA_DIR, PROJ_ROOT, RAW_DATA_DIR

app = typer.Typer()

ZONA_HORARIA = "America/Hermosillo"  # UTC-7 todo el año (Sonora no usa horario de verano)

# Nombre original (sin espacios al inicio/fin) -> nombre tidy
COLUMNAS_CALIDAD_AIRE = {
    "Municipio": "municipio",
    "Fecha y Hora": "fecha_hora",
    "Altitud Absoluta en metros": "altitud_m",
    "Longitud": "longitud",
    "Latitud": "latitud",
    "Temperatura": "temperatura_c",
    "Humedad": "humedad_pct",
    "Hectopascal": "presion_hpa",
    "Compuestos Orgánicos Volátiles": "cov_ppm",
    "Dióxido de Azufre": "so2_ppm",
    "Monóxido de Carbono": "co_ppm",
    "Ozono y Dióxido de nitrógeno": "o3_no2_ppm",
    "Partículas Atmosférica 1.0 Micrómetros": "pm1_0",
    "Partículas Atmosféricas de 2.5 Micrómetros": "pm2_5",
    "Partículas Atmosféricas de 10 Micrómetros": "pm10",
    "Hidrocarburos Inflamables": "hidrocarburos_inflamables_pct",
    "Dióxido de Carbono": "co2_ppm",
}

# Un salto del reloj hacia atrás mayor a esto indica que empieza otro recorrido
# (otra unidad móvil del mismo día).
SALTO_NUEVO_RECORRIDO_S = 60


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def a_snake_case(texto: str) -> str:
    """'¿Cómo califica la Calidad del aire?' -> 'como_califica_la_calidad_del_aire'."""
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^0-9a-zA-Z]+", "_", texto).strip("_").lower()
    return texto or "columna"


def guardar_csv(df: pd.DataFrame, ruta) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(ruta, index=False)
    logger.success(f"Guardado: {ruta.relative_to(PROJ_ROOT)} ({len(df):,} filas)")


# ---------------------------------------------------------------------------
# Calidad del aire (PROAES)
# ---------------------------------------------------------------------------


def limpiar_fecha(serie: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Quita el BOM (U+FEFF) y convierte a datetime con zona horaria local.

    Regresa la fecha y una máscara de las marcas mal formadas (p. ej. ``10:21:100``).
    El notebook 1.01 sumaba los segundos sobrantes al minuto, pero esas marcas vienen
    de un bloque corrupto (ver ``marcar_bloques_corruptos``) y no son recuperables.
    """
    texto = serie.astype(str).str.replace("﻿", "", regex=False).str.strip()
    bien_formada = texto.str.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:[0-5]\d:[0-5]\d")
    fecha = pd.to_datetime(texto.where(bien_formada), format="%Y-%m-%d %H:%M:%S")
    # Las horas van de 08 a 15: el archivo ya está en hora local, no en UTC.
    fecha = fecha.dt.tz_localize(ZONA_HORARIA)
    return fecha, ~bien_formada


def marcar_bloques_corruptos(df: pd.DataFrame, mal_formada: pd.Series) -> pd.Series:
    """Marca como corrupto el tramo entre la primera y la última fecha mal formada de cada
    (municipio, día).

    En Naco (2024-12-11) el reloj se repite varias veces entre 10:20 y 10:33 con segundos
    de 60 a 460, como un autorrellenado de Excel; dentro de ese tramo incluso las marcas
    que parecen válidas están repetidas y no son confiables.
    """
    corrupto = pd.Series(False, index=df.index)
    dia = df["fecha_hora"].dt.date.ffill()
    for _, grupo in mal_formada.groupby([df["municipio"], dia]):
        filas = grupo[grupo].index
        if len(filas):
            corrupto.loc[filas.min() : filas.max()] = True
    return corrupto


def asignar_recorridos(df: pd.DataFrame) -> pd.DataFrame:
    """Numera los recorridos en el orden del archivo.

    Un recorrido nuevo empieza cuando cambia el municipio o el día, o cuando el reloj
    retrocede: algunos días hay dos unidades móviles midiendo al mismo tiempo en
    Hermosillo y sus registros vienen uno detrás del otro.
    """
    fecha = df["fecha_hora"]
    dia = fecha.dt.date
    nuevo = (
        (df["municipio"] != df["municipio"].shift())
        | (dia != dia.shift())
        | (fecha.diff().dt.total_seconds() < -SALTO_NUEVO_RECORRIDO_S)
    )
    bloque = nuevo.cumsum()
    primero = df.loc[nuevo, ["municipio"]].assign(dia=dia[nuevo], bloque=bloque[nuevo])
    primero["recorrido_del_dia"] = primero.groupby(["municipio", "dia"]).cumcount() + 1
    primero["id_recorrido"] = (
        primero["municipio"].map(a_snake_case)
        + "_"
        + primero["dia"].astype(str)
        + "_"
        + primero["recorrido_del_dia"].astype(str)
    )
    primero = primero.set_index("bloque")
    df = df.assign(
        id_recorrido=bloque.map(primero["id_recorrido"]),
        recorrido_del_dia=bloque.map(primero["recorrido_del_dia"]),
        fecha=dia,
    )
    df["lectura"] = df.groupby("id_recorrido").cumcount() + 1
    return df


def limpiar_calidad_aire(crudo: pd.DataFrame) -> pd.DataFrame:
    df = crudo.copy()
    df.columns = df.columns.str.strip()
    faltantes = set(COLUMNAS_CALIDAD_AIRE) - set(df.columns)
    if faltantes:
        raise KeyError(f"Columnas esperadas que no vienen en el archivo: {faltantes}")
    df = df.rename(columns=COLUMNAS_CALIDAD_AIRE)[list(COLUMNAS_CALIDAD_AIRE.values())]

    df["municipio"] = df["municipio"].astype(str).str.strip()
    df["fecha_hora"], mal_formada = limpiar_fecha(df["fecha_hora"])
    df["fecha_corrupta"] = marcar_bloques_corruptos(df, mal_formada)
    logger.info(
        f"Fechas mal formadas: {int(mal_formada.sum()):,}; "
        f"filas en tramos corruptos: {int(df['fecha_corrupta'].sum()):,}"
    )

    # Desde 2025 la presión viene en pascales en lugar de hectopascales.
    en_pascales = df["presion_hpa"] > 2000
    df.loc[en_pascales, "presion_hpa"] = df.loc[en_pascales, "presion_hpa"] / 100
    df["presion_corregida_de_pa"] = en_pascales
    logger.info(f"Presión convertida de Pa a hPa: {int(en_pascales.sum()):,} filas")

    return df


@app.callback()
def main():
    """Transformación de datos crudos a conjuntos tidy."""


@app.command("calidad-aire")
def calidad_aire():
    """Limpia las mediciones de PROAES y genera los conjuntos tidy."""
    ruta = RAW_DATA_DIR / "calidad_del_aire" / "Mediciones 2024 - 2025.xlsx"
    logger.info(f"Leyendo {ruta.relative_to(PROJ_ROOT)} (tarda ~1 min) ...")
    crudo = pd.read_excel(ruta)
    logger.info(f"Filas crudas: {len(crudo):,}")

    df = limpiar_calidad_aire(crudo)
    INTERIM_DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_parquet(INTERIM_DATA_DIR / "calidad_aire_limpio.parquet", index=False)

    df = df[~df["fecha_corrupta"]].drop(columns="fecha_corrupta").reset_index(drop=True)
    df = asignar_recorridos(df)
    evaluar(df, reglas_calidad_aire(), "calidad_aire")

    columnas = ["id_recorrido", "municipio", "fecha", "recorrido_del_dia", "lectura", "fecha_hora"]
    df = df[columnas + [c for c in df.columns if c not in columnas]]
    guardar_csv(df, PROCESSED_DATA_DIR / "calidad_aire.csv")
    guardar_csv(resumir_recorridos(df), PROCESSED_DATA_DIR / "recorridos.csv")


def resumir_recorridos(df: pd.DataFrame) -> pd.DataFrame:
    medidas = [
        "temperatura_c",
        "humedad_pct",
        "cov_ppm",
        "so2_ppm",
        "co_ppm",
        "o3_no2_ppm",
        "pm1_0",
        "pm2_5",
        "pm10",
        "co2_ppm",
    ]
    grupos = df.groupby("id_recorrido", sort=False)
    resumen = grupos.agg(
        municipio=("municipio", "first"),
        fecha=("fecha", "first"),
        recorrido_del_dia=("recorrido_del_dia", "first"),
        inicio=("fecha_hora", "min"),
        fin=("fecha_hora", "max"),
        lecturas=("lectura", "size"),
        latitud_centro=("latitud", "median"),
        longitud_centro=("longitud", "median"),
    )
    resumen["duracion_min"] = ((resumen["fin"] - resumen["inicio"]).dt.total_seconds() / 60).round(
        1
    )
    promedios = grupos[medidas].mean().round(4).add_suffix("_promedio")
    maximos = grupos[["pm2_5", "pm10", "co_ppm"]].max().add_suffix("_max")
    return resumen.join(promedios).join(maximos).reset_index()


if __name__ == "__main__":
    app()
