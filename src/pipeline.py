"""Canalización de datos: de ``data/raw/`` a los conjuntos tidy en ``data/processed/``.

    make data                                  # = python -m src.pipeline
    python -m src.pipeline --guardar-salidas   # además guarda las salidas en cada libreta
    python -m src.pipeline --forzar-extraccion # vuelve a extraer el ZIP aunque ya exista la carpeta

Lo único que necesita un usuario nuevo es el ZIP de REMAH en ``data/raw/``::

    data/raw/REMAH calidad del aire dataset-*.zip

A partir de ahí:

1. Crea ``data/raw/calidad_del_aire/`` y ``data/raw/inegi/``.
2. Extrae el ZIP (REMAH y RUOA) en ``data/raw/calidad_del_aire/``. Si la carpeta ``REMAH calidad del aire dataset/``
   ya existe, no lo vuelve a extraer.
3. Ejecuta, en orden, las libretas de procesamiento; cada una escribe su tidy en ``data/processed/``:

   - ``1.04-css-procesamiento-remah.ipynb`` -> ``calidad_aire_hmo_tidy.csv``
   - ``1.05-css-procesamiento-ruoa.ipynb``  -> ``ruoa_meteorologia_hmo_tidy.csv``
   - ``1.06-css-procesamiento-denue.ipynb`` -> ``denue_hmo_tidy.csv``, ``denue_fuentes_hmo.csv``,
     ``denue_conteos_hmo.csv``. Descarga el DENUE del INEGI en ``data/raw/inegi/denue/``.

4. Comprueba las salidas y muestra un resumen.

**Sin el ZIP:** si no está el ZIP ni la carpeta ya extraída, avisa que hay que conseguir la fuente de REMAH/RUOA y
ejecuta solo la parte del DENUE (no necesita nada local).

Las libretas son la única fuente del procesamiento: este script solo las ejecuta (con ``nbclient``), así que no hay
código duplicado. Por omisión no modifica las libretas; con ``--guardar-salidas`` las guarda con sus resultados.
"""

import asyncio
from pathlib import Path
import sys
import time
import zipfile

from loguru import logger
import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError
import typer

from src.config import PROCESSED_DATA_DIR, PROJ_ROOT, RAW_DATA_DIR

app = typer.Typer()

if sys.platform == "win32":
    # pyzmq (el canal con el kernel) no funciona con el event loop por omisión de Windows y avisa en cada ejecución
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

PATRON_ZIP = "REMAH calidad del aire dataset*.zip"
CALIDAD_AIRE_DIR = RAW_DATA_DIR / "calidad_del_aire"
INEGI_DIR = RAW_DATA_DIR / "inegi"
CARPETA_REMAH = CALIDAD_AIRE_DIR / "REMAH calidad del aire dataset"
ARCHIVOS_REMAH = ["remah_2022_2026_clean.csv", "geo_nodes_all.csv", "ruoa_complete_seasons_2022-2025.csv"]
NOTEBOOKS_DIR = PROJ_ROOT / "notebooks"

# (libreta, salidas, ¿necesita el ZIP de REMAH?)
LIBRETAS = [
    ("1.04-css-procesamiento-remah.ipynb", ["calidad_aire_hmo_tidy.csv"], True),
    ("1.05-css-procesamiento-ruoa.ipynb", ["ruoa_meteorologia_hmo_tidy.csv"], True),
    ("1.06-css-procesamiento-denue.ipynb", ["denue_hmo_tidy.csv", "denue_fuentes_hmo.csv", "denue_conteos_hmo.csv"],
     False),
]

MENSAJE_SIN_ZIP = f"""
No se encontró el ZIP de REMAH/RUOA en {RAW_DATA_DIR.relative_to(PROJ_ROOT).as_posix()}/.

  Para generar los tidy de calidad del aire (REMAH) y meteorología (RUOA) necesitas conseguir esa fuente:
    1. Pide al equipo el archivo '{PATRON_ZIP}'.
    2. Cópialo, sin extraerlo, en {RAW_DATA_DIR.relative_to(PROJ_ROOT).as_posix()}/
    3. Vuelve a ejecutar 'make data'.

  Mientras tanto se ejecuta solo la parte del INEGI (DENUE), que se descarga de internet.
"""


def _rel(ruta: Path) -> str:
    return ruta.relative_to(PROJ_ROOT).as_posix()


def _error(mensaje: str) -> int:
    logger.error(mensaje)
    return 1


def buscar_zip() -> Path | None:
    """El ZIP va en data/raw/. Por compatibilidad también se acepta en data/raw/calidad_del_aire/."""
    for carpeta in (RAW_DATA_DIR, CALIDAD_AIRE_DIR):
        zips = sorted(carpeta.glob(PATRON_ZIP))
        if zips:
            return zips[-1]  # el más reciente por nombre (lleva la fecha de exportación)
    return None


def preparar_raw(forzar: bool = False) -> bool:
    """Crea las carpetas de data/raw/ y extrae el ZIP. Regresa True si los crudos de REMAH/RUOA están disponibles."""
    for carpeta in (CALIDAD_AIRE_DIR, INEGI_DIR):
        carpeta.mkdir(parents=True, exist_ok=True)

    archivo = buscar_zip()
    if CARPETA_REMAH.is_dir() and not forzar:
        logger.info(f"Ya existe {_rel(CARPETA_REMAH)}/; no se extrae el ZIP.")
    elif archivo is None:
        if CARPETA_REMAH.is_dir():
            logger.warning(f"--forzar-extraccion: no hay ZIP que extraer; se usa {_rel(CARPETA_REMAH)}/ tal como está.")
        else:
            logger.warning(MENSAJE_SIN_ZIP)
            return False
    else:
        logger.info(f"Extrayendo {_rel(archivo)} en {_rel(CALIDAD_AIRE_DIR)}/ ...")
        destino = CALIDAD_AIRE_DIR.resolve()
        with zipfile.ZipFile(archivo) as z:
            nombres = z.namelist()
            for nombre in nombres:  # evita rutas que salgan de la carpeta destino
                if not (destino / nombre).resolve().is_relative_to(destino):
                    raise typer.Exit(_error(f"El ZIP contiene una ruta no permitida: {nombre}"))
            z.extractall(destino)
        logger.success(f"ZIP extraído: {len(nombres)} archivos en {_rel(CARPETA_REMAH)}/")

    faltan = [a for a in ARCHIVOS_REMAH if not (CARPETA_REMAH / a).exists()]
    if faltan:
        raise typer.Exit(_error(f"El ZIP no trae los archivos esperados en {_rel(CARPETA_REMAH)}/: {faltan}"))
    return True


def ejecutar_libreta(nombre: str, guardar: bool, timeout: int) -> float:
    """Ejecuta una libreta desde notebooks/ (su directorio de trabajo) y regresa los segundos que tardó."""
    ruta = NOTEBOOKS_DIR / nombre
    nb = nbformat.read(ruta, as_version=4)
    cliente = NotebookClient(nb, timeout=timeout, kernel_name="python3",
                             resources={"metadata": {"path": str(NOTEBOOKS_DIR)}})
    inicio = time.perf_counter()
    try:
        cliente.execute()
    except CellExecutionError as e:
        raise typer.Exit(_error(f"Falló {nombre}:\n{str(e)[:2000]}"))
    if guardar:
        nbformat.write(nb, ruta)
    return time.perf_counter() - inicio


@app.command()
def main(
    guardar_salidas: bool = typer.Option(False, "--guardar-salidas", help="Guarda las salidas en cada libreta."),
    forzar_extraccion: bool = typer.Option(False, "--forzar-extraccion", help="Vuelve a extraer el ZIP."),
    timeout: int = typer.Option(1800, help="Segundos máximos por celda."),
) -> None:
    """Crea data/raw/calidad_del_aire e inegi a partir del ZIP de REMAH y genera los tidy en data/processed/."""
    hay_remah = preparar_raw(forzar_extraccion)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    ejecutadas, omitidas = [], []
    for nombre, salidas, necesita_remah in LIBRETAS:
        if necesita_remah and not hay_remah:
            omitidas.append(nombre)
            logger.warning(f"Se omite {nombre}: falta el ZIP de REMAH/RUOA.")
            continue
        logger.info(f"Ejecutando {nombre} ...")
        segundos = ejecutar_libreta(nombre, guardar_salidas, timeout)
        faltan = [s for s in salidas if not (PROCESSED_DATA_DIR / s).exists()]
        if faltan:
            raise typer.Exit(_error(f"{nombre} terminó, pero no generó: {faltan}"))
        logger.success(f"{nombre} terminada en {segundos:.0f} s")
        ejecutadas.append((nombre, salidas))

    logger.info(f"Conjuntos tidy en {_rel(PROCESSED_DATA_DIR)}/:")
    for _, salidas in ejecutadas:
        for s in salidas:
            ruta = PROCESSED_DATA_DIR / s
            with open(ruta, encoding="utf-8-sig") as f:
                filas = sum(1 for _ in f) - 1
            logger.info(f"  {s:<34} {filas:>9,} filas  {ruta.stat().st_size / 1e6:6.1f} MB")
    if omitidas:
        logger.warning(f"Terminó solo la parte del INEGI. Faltan los tidy de REMAH y RUOA ({', '.join(omitidas)}): "
                       f"copia el ZIP en {_rel(RAW_DATA_DIR)}/ y vuelve a ejecutar 'make data'.")
    else:
        logger.success("Listo.")


if __name__ == "__main__":
    app()
