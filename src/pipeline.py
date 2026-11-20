"""Canalización de datos: de ``data/raw/`` a los conjuntos tidy en ``data/processed/``.

    make data                 # = python -m src.pipeline
    make data FORZAR=1        # = python -m src.pipeline --forzar  (regenera aunque ya existan los tidy)

    python -m src.pipeline --guardar-salidas    # además guarda las salidas en cada libreta
    python -m src.pipeline --forzar-extraccion  # vuelve a extraer el ZIP aunque ya exista la carpeta
    python -m src.pipeline --solo gee --forzar   # solo una fase (inegi, remah o gee)
    make data_gee                                # = GEE_ACTUALIZAR=1 ... --solo gee --forzar (actualiza la caché)

Lo único que necesita un usuario nuevo es el ZIP de REMAH en ``data/raw/``::

    data/raw/REMAH calidad del aire dataset-*.zip

Se trabaja en tres fases, en este orden. **Si los tidy de una fase ya existen, avisa y se salta a la siguiente** (con
``FORZAR=1`` los regenera):

1. **INEGI (DENUE)** — ``1.06-css-procesamiento-denue.ipynb``: descarga el DENUE en ``data/raw/inegi/denue/`` (si no
   está) y escribe ``denue_hmo_tidy.csv``, ``denue_fuentes_hmo.csv`` y ``denue_conteos_hmo.csv``. No necesita nada local.
2. **REMAH y RUOA** — busca el ZIP en ``data/raw/``. Si no está (ni la carpeta ya extraída), avisa que hay que conseguir
   la fuente y se salta la fase. Si está, lo extrae en ``data/raw/calidad_del_aire/`` y ejecuta
   ``1.04-css-procesamiento-remah.ipynb`` (``calidad_aire_hmo_tidy.csv``) y ``1.05-css-procesamiento-ruoa.ipynb``
   (``ruoa_meteorologia_hmo_tidy.csv``).
3. **Google Earth Engine** — ``1.07-mcmt-procesamiento-gee.ipynb``: AOD de MODIS, Sentinel-5P, focos de FIRMS y
   ERA5-Land. Arma los tidy con la caché versionada en ``data/external/gee/``; solo se conecta a GEE para bajar lo que
   falte (necesita ``GEE_PROJECT`` en ``.env`` y ``earthengine authenticate``). Sin caché ni credenciales, se salta.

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

from src.config import EXTERNAL_DATA_DIR, PROCESSED_DATA_DIR, PROJ_ROOT, RAW_DATA_DIR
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
GEE_CACHE_DIR = EXTERNAL_DATA_DIR / "gee"

# Fases en orden de ejecución: (clave, nombre, requisito, [(libreta, [tidy que escribe])])
# requisito: None (nada local), "zip" (el ZIP de REMAH) o "gee" (caché de GEE o credenciales)
FASES = [
    ("inegi", "INEGI (DENUE)", None, [
        ("1.06-css-procesamiento-denue.ipynb", ["denue_hmo_tidy.csv", "denue_fuentes_hmo.csv", "denue_conteos_hmo.csv"]),
    ]),
    ("remah", "REMAH y RUOA", "zip", [
        ("1.04-css-procesamiento-remah.ipynb", ["calidad_aire_hmo_tidy.csv"]),
        ("1.05-css-procesamiento-ruoa.ipynb", ["ruoa_meteorologia_hmo_tidy.csv"]),  # usa el tidy de REMAH para validar
    ]),
    ("gee", "Google Earth Engine", "gee", [  # después de REMAH: toma de ahí las coordenadas de los sensores
        ("1.07-mcmt-procesamiento-gee.ipynb",
         ["gee_satelite_hmo_diario.csv", "gee_satelite_nodos_diario.csv", "gee_era5_hmo_horario.csv",
          "gee_firms_focos_hmo.csv", "gee_mallas_hmo.csv"]),
    ]),
]
FALTA_FUENTE = {
    "zip": f"copia el ZIP de REMAH en {RAW_DATA_DIR.relative_to(PROJ_ROOT).as_posix()}/",
    "gee": "pon GEE_PROJECT=<id> en .env y ejecuta 'earthengine authenticate', o consigue la caché data/external/gee/",
}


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


def preparar_gee() -> bool:
    """La fase GEE puede correr si hay caché versionada o si hay con qué conectarse (proyecto y credenciales)."""
    import os

    if any(GEE_CACHE_DIR.glob("*/*.csv.gz")):
        logger.info(f"Caché de GEE en {_rel(GEE_CACHE_DIR)}/; la libreta solo baja lo que falte (si hay credenciales).")
        return True
    credenciales = Path.home() / ".config" / "earthengine" / "credentials"
    if os.getenv("GEE_PROJECT") and (credenciales.exists() or os.getenv("GOOGLE_APPLICATION_CREDENTIALS")):
        logger.info("Sin caché de GEE: se descargará todo (la primera vez tarda de 20 a 40 minutos).")
        return True
    logger.warning(f"No hay caché de GEE en {_rel(GEE_CACHE_DIR)}/ ni credenciales: {FALTA_FUENTE['gee']}.")
    return False


def ejecutar_libreta(nombre: str, guardar: bool, timeout: int | None) -> float:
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


def ejecutar_fase(libretas, guardar: bool, timeout: int | None) -> None:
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
    timeout: int = typer.Option(1800, help="Segundos máximos por celda (la fase GEE no tiene límite: descarga)."),
    solo: str = typer.Option(None, "--solo", help="Ejecuta solo una fase: inegi, remah o gee."),
) -> None:
    """Genera los tidy del INEGI (DENUE), REMAH/RUOA y GEE en data/processed/, con sus diccionarios en references/."""
    fases = [f for f in FASES if solo is None or f[0] == solo]
    if not fases:
        raise typer.BadParameter(f"Fase desconocida: {solo}. Opciones: {[f[0] for f in FASES]}")
    for carpeta in (CALIDAD_AIRE_DIR, INEGI_DIR, PROCESSED_DATA_DIR):
        carpeta.mkdir(parents=True, exist_ok=True)

    estado = {}  # fase -> "generada" | "ya existía" | "falta la fuente"
    restaurados = []  # diccionarios que faltaban en fases que se saltaron
    for _, fase, requisito, libretas in fases:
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

        listo = {None: lambda: True, "zip": lambda: preparar_remah(forzar_extraccion), "gee": preparar_gee}[requisito]
        if not listo():
            logger.warning(f"Se salta la fase {fase}: falta la fuente.")
            estado[fase] = "falta la fuente"
            continue

        ejecutar_fase(libretas, guardar_salidas, None if requisito == "gee" else timeout)
        estado[fase] = "generada"

    generar_indice()

    # Resumen
    logger.info("── Resumen " + "─" * 55)
    for _, fase, _, libretas in fases:
        logger.info(f"{fase}: {estado[fase]}")
        for _, salidas in libretas:
            for s in salidas:
                ruta = PROCESSED_DATA_DIR / s
                if ruta.exists():
                    logger.info(f"    {s:<34} {_filas(ruta):>9,} filas  {ruta.stat().st_size / 1e6:6.1f} MB")
                else:
                    logger.info(f"    {s:<34} {'no existe':>15}")
    logger.info(f"Diccionarios en {_rel(DICCIONARIOS_DIR)}/ e índice en references/README.md")

    faltantes = [(fase, req) for _, fase, req, _ in fases if estado[fase] == "falta la fuente"]
    for fase, req in faltantes:
        logger.warning(f"Faltan los tidy de {fase}: {FALTA_FUENTE[req]} y vuelve a ejecutar 'make data'.")
    if faltantes:
        return
    if all(e == "ya existía" for e in estado.values()):
        extra = f" Solo se restauraron diccionarios faltantes: {restaurados}." if restaurados else ""
        logger.success(f"Todos los tidy ya estaban generados; no se reprocesó nada.{extra} Para regenerar: make data FORZAR=1")
    else:
        logger.success("Listo.")


if __name__ == "__main__":
    app()
