"""Canalización de datos: de ``data/raw/`` a los conjuntos tidy en ``data/processed/``.

    make data                 # = python -m src.pipeline
    make data FORZAR=1        # = python -m src.pipeline --forzar  (regenera aunque ya existan los tidy)

    python -m src.pipeline --guardar-salidas    # además guarda las salidas en cada libreta
    python -m src.pipeline --forzar-extraccion  # vuelve a extraer el ZIP aunque ya exista la carpeta

Lo único que necesita un usuario nuevo es el ZIP de REMAH en ``data/raw/``::

    data/raw/REMAH calidad del aire dataset-*.zip

Se trabaja en dos fases, en este orden. **Si los tidy de una fase ya existen, avisa y se salta a la siguiente** (con
``FORZAR=1`` los regenera):

1. **INEGI (DENUE)** — ``1.06-css-procesamiento-denue.ipynb``: descarga el DENUE en ``data/raw/inegi/denue/`` (si no
   está) y escribe ``denue_hmo_tidy.csv``, ``denue_fuentes_hmo.csv`` y ``denue_conteos_hmo.csv``. No necesita nada local.
2. **REMAH y RUOA** — busca el ZIP en ``data/raw/``. Si no está (ni la carpeta ya extraída), avisa que hay que conseguir
   la fuente y se salta la fase. Si está, lo extrae en ``data/raw/calidad_del_aire/`` y ejecuta
   ``1.04-css-procesamiento-remah.ipynb`` (``calidad_aire_hmo_tidy.csv``) y ``1.05-css-procesamiento-ruoa.ipynb``
   (``ruoa_meteorologia_hmo_tidy.csv``).

Después de cada libreta escribe el diccionario de datos de cada tidy en ``references/diccionarios/``; si una fase se
salta pero le falta algún diccionario, también lo escribe. Al final regenera el índice ``references/README.md`` y
muestra qué se generó, qué se saltó y qué falta.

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
from src.diccionarios import DICCIONARIOS_DIR, generar_diccionario, generar_indice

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

# Fases en orden de ejecución: (nombre, necesita el ZIP de REMAH, [(libreta, [tidy que escribe])])
FASES = [
    ("INEGI (DENUE)", False, [
        ("1.06-css-procesamiento-denue.ipynb", ["denue_hmo_tidy.csv", "denue_fuentes_hmo.csv", "denue_conteos_hmo.csv"]),
    ]),
    ("REMAH y RUOA", True, [
        ("1.04-css-procesamiento-remah.ipynb", ["calidad_aire_hmo_tidy.csv"]),
        ("1.05-css-procesamiento-ruoa.ipynb", ["ruoa_meteorologia_hmo_tidy.csv"]),  # usa el tidy de REMAH para validar
    ]),
]


def _rel(ruta: Path) -> str:
    return ruta.relative_to(PROJ_ROOT).as_posix()


MENSAJE_SIN_ZIP = f"""
No se encontró el ZIP de REMAH/RUOA en {_rel(RAW_DATA_DIR)}/.

  Para generar los tidy de calidad del aire (REMAH) y meteorología (RUOA) necesitas conseguir esa fuente:
    1. Pide al equipo el archivo '{PATRON_ZIP}'.
    2. Cópialo, sin extraerlo, en {_rel(RAW_DATA_DIR)}/
    3. Vuelve a ejecutar 'make data'.
"""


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


def preparar_remah(forzar_extraccion: bool = False) -> bool:
    """Extrae el ZIP de REMAH/RUOA si hace falta. Regresa True si los crudos están disponibles."""
    archivo = buscar_zip()
    if CARPETA_REMAH.is_dir() and not forzar_extraccion:
        logger.info(f"Los crudos de REMAH/RUOA ya están extraídos en {_rel(CARPETA_REMAH)}/; no se extrae el ZIP.")
    elif archivo is None:
        if not CARPETA_REMAH.is_dir():
            logger.warning(MENSAJE_SIN_ZIP)
            return False
        logger.warning(f"--forzar-extraccion: no hay ZIP que extraer; se usa {_rel(CARPETA_REMAH)}/ tal como está.")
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


def ejecutar_fase(libretas, guardar: bool, timeout: int) -> None:
    """Ejecuta las libretas de una fase y escribe el diccionario de cada tidy en cuanto se genera."""
    for nombre, salidas in libretas:
        logger.info(f"Ejecutando {nombre} ...")
        segundos = ejecutar_libreta(nombre, guardar, timeout)
        faltan = [s for s in salidas if not (PROCESSED_DATA_DIR / s).exists()]
        if faltan:
            raise typer.Exit(_error(f"{nombre} terminó, pero no generó: {faltan}"))
        logger.success(f"{nombre} terminada en {segundos:.0f} s")
        for s in salidas:
            generar_diccionario(Path(s).stem)


def _filas(ruta: Path) -> int:
    with open(ruta, encoding="utf-8-sig") as f:
        return sum(1 for _ in f) - 1


@app.command()
def main(
    forzar: bool = typer.Option(False, "--forzar", help="Regenera los tidy aunque ya existan (make data FORZAR=1)."),
    guardar_salidas: bool = typer.Option(False, "--guardar-salidas", help="Guarda las salidas en cada libreta."),
    forzar_extraccion: bool = typer.Option(False, "--forzar-extraccion", help="Vuelve a extraer el ZIP."),
    timeout: int = typer.Option(1800, help="Segundos máximos por celda."),
) -> None:
    """Genera los tidy del INEGI (DENUE) y de REMAH/RUOA en data/processed/, con sus diccionarios en references/."""
    for carpeta in (CALIDAD_AIRE_DIR, INEGI_DIR, PROCESSED_DATA_DIR):
        carpeta.mkdir(parents=True, exist_ok=True)

    estado = {}  # fase -> "generada" | "ya existía" | "falta la fuente"
    restaurados = []  # diccionarios que faltaban en fases que se saltaron
    for fase, necesita_zip, libretas in FASES:
        salidas = [s for _, ss in libretas for s in ss]
        logger.info(f"── Fase {fase} " + "─" * max(0, 60 - len(fase)))

        if not forzar and all((PROCESSED_DATA_DIR / s).exists() for s in salidas):
            logger.warning(f"Los tidy de {fase} ya existen ({', '.join(salidas)}); se salta esta fase. "
                           "Para regenerarlos: make data FORZAR=1")
            for s in salidas:  # el tidy ya está, pero su diccionario podría faltar
                if not (DICCIONARIOS_DIR / f"{Path(s).stem}.md").exists():
                    generar_diccionario(Path(s).stem)
                    restaurados.append(Path(s).stem)
            estado[fase] = "ya existía"
            continue

        if necesita_zip and not preparar_remah(forzar_extraccion):
            logger.warning(f"Se salta la fase {fase}: falta la fuente.")
            estado[fase] = "falta la fuente"
            continue

        ejecutar_fase(libretas, guardar_salidas, timeout)
        estado[fase] = "generada"

    generar_indice()

    # Resumen
    logger.info("── Resumen " + "─" * 55)
    for fase, _, libretas in FASES:
        logger.info(f"{fase}: {estado[fase]}")
        for _, salidas in libretas:
            for s in salidas:
                ruta = PROCESSED_DATA_DIR / s
                if ruta.exists():
                    logger.info(f"    {s:<34} {_filas(ruta):>9,} filas  {ruta.stat().st_size / 1e6:6.1f} MB")
                else:
                    logger.info(f"    {s:<34} {'no existe':>15}")
    logger.info(f"Diccionarios en {_rel(DICCIONARIOS_DIR)}/ e índice en references/README.md")

    if "falta la fuente" in estado.values():
        logger.warning(f"Faltan los tidy de REMAH y RUOA: copia el ZIP en {_rel(RAW_DATA_DIR)}/ y vuelve a ejecutar "
                       "'make data'.")
    elif all(e == "ya existía" for e in estado.values()):
        extra = f" Solo se restauraron diccionarios faltantes: {restaurados}." if restaurados else ""
        logger.success(f"Todos los tidy ya estaban generados; no se reprocesó nada.{extra} Para regenerar: make data FORZAR=1")
    else:
        logger.success("Listo.")


if __name__ == "__main__":
    app()
