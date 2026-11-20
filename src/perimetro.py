"""Perímetros oficiales de Hermosillo a partir del Marco Geoestadístico 2024 del INEGI.

    python -m src.perimetro          # descarga el Marco Geoestadístico de Sonora (si falta) y muestra los perímetros

    from src.perimetro import perimetros_hmo
    per = perimetros_hmo()           # GeoDataFrame en EPSG:4326 con una fila por perímetro

Perímetros (columna ``perimetro``):

- ``urbano``: localidad urbana de Hermosillo (CVEGEO 260300001, capa ``26l``), unos 204 km².
- ``periurbano_10km``: anillo de 10 km alrededor de la localidad urbana (sin incluirla).
- ``municipio``: municipio de Hermosillo (CVEGEO 26030, capa ``26mun``); incluye la Costa de Hermosillo y Bahía de Kino.

El ZIP del estado (~80 MB) se guarda en ``data/raw/inegi/marco_geo/`` (ignorado por git); su edición, URL y SHA-256
quedan en ``metadata.json`` (versionado). Las capas se leen directo del ZIP, sin extraerlo.
"""

from datetime import datetime
import hashlib
import json
from pathlib import Path

import geopandas as gpd
from loguru import logger
import requests
import typer

from src.config import RAW_DATA_DIR

app = typer.Typer()

MARCO_DIR = RAW_DATA_DIR / "inegi" / "marco_geo"
ZIP_SONORA = MARCO_DIR / "26_sonora.zip"
METADATA = MARCO_DIR / "metadata.json"
EDICION = "Marco Geoestadístico 2024 (actualización cartográfica de agosto de 2024)"
URL = ("https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/"
       "marcogeo/794551132173/26_sonora.zip")
CVEGEO_LOCALIDAD = "260300001"  # Hermosillo, localidad urbana
CVEGEO_MUNICIPIO = "26030"
CRS_METRICO = 6372  # México ITRF2008 / LCC: el mismo del Marco Geoestadístico, en metros
ANILLO_KM = 10


def _sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def descargar_marco(forzar: bool = False) -> Path:
    """Descarga el ZIP de Sonora si no está y registra su procedencia en metadata.json."""
    if ZIP_SONORA.exists() and not forzar:
        return ZIP_SONORA
    MARCO_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"Descargando {EDICION} de Sonora (~80 MB) ...")
    with requests.get(URL, stream=True, timeout=600, headers={"User-Agent": "Mozilla/5.0"}) as r:
        r.raise_for_status()
        if "zip" not in r.headers.get("Content-Type", ""):
            raise RuntimeError(f"El INEGI no devolvió un ZIP (Content-Type: {r.headers.get('Content-Type')}): {URL}")
        with open(ZIP_SONORA, "wb") as f:
            for bloque in r.iter_content(1 << 20):
                f.write(bloque)
    METADATA.write_text(json.dumps({
        "producto": EDICION,
        "url": URL,
        "archivo": ZIP_SONORA.name,
        "bytes": ZIP_SONORA.stat().st_size,
        "sha256": _sha256(ZIP_SONORA),
        "descargado": datetime.now().isoformat(timespec="seconds"),
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    logger.success(f"Marco Geoestadístico guardado en {ZIP_SONORA}")
    return ZIP_SONORA


def leer_capa(capa: str) -> gpd.GeoDataFrame:
    """Lee una capa del Marco Geoestadístico de Sonora (p. ej. '26l', '26mun') directo del ZIP."""
    return gpd.read_file(f"zip://{descargar_marco().as_posix()}!conjunto_de_datos/{capa}.shp")


def perimetros_hmo() -> gpd.GeoDataFrame:
    """Perímetros urbano, periurbano (anillo de 10 km) y municipal de Hermosillo, en EPSG:4326."""
    localidades = leer_capa("26l")
    urbano = localidades[localidades["CVEGEO"] == CVEGEO_LOCALIDAD]
    municipios = leer_capa("26mun")
    municipio = municipios[municipios["CVEGEO"] == CVEGEO_MUNICIPIO]
    if len(urbano) != 1 or len(municipio) != 1:
        raise ValueError("No se encontró la localidad o el municipio de Hermosillo en el Marco Geoestadístico.")

    u = urbano.to_crs(CRS_METRICO).geometry.iloc[0]
    anillo = u.buffer(ANILLO_KM * 1000).difference(u)
    per = gpd.GeoDataFrame({
        "perimetro": ["urbano", f"periurbano_{ANILLO_KM}km", "municipio"],
        "descripcion": ["Localidad urbana de Hermosillo (INEGI, CVEGEO 260300001)",
                        f"Anillo de {ANILLO_KM} km alrededor de la localidad urbana",
                        "Municipio de Hermosillo (INEGI, CVEGEO 26030)"],
    }, geometry=[u, anillo, municipio.to_crs(CRS_METRICO).geometry.iloc[0]], crs=CRS_METRICO)
    per["area_km2"] = (per.area / 1e6).round(1)
    return per.to_crs(4326)


@app.command()
def main(forzar: bool = typer.Option(False, "--forzar", help="Vuelve a descargar el ZIP del INEGI.")) -> None:
    descargar_marco(forzar)
    per = perimetros_hmo()
    for r in per.itertuples():
        logger.info(f"{r.perimetro:<16} {r.area_km2:>10,.1f} km²  {r.descripcion}")


if __name__ == "__main__":
    app()
