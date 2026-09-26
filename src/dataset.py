"""Descarga de datos crudos y registro de fuentes.

Uso:
    python -m src.dataset descargar [--forzar]

Fuentes:
    1. PROAES - Calidad del aire (API CKAN del portal de datos abiertos de Sonora).

Al terminar se genera ``data/raw/FUENTES.md`` con la descripción de cada fuente,
las fechas de descarga y la huella (SHA-256) de cada archivo.
"""

from datetime import datetime
import hashlib
import json
from pathlib import Path

from loguru import logger
import requests
from tqdm import tqdm
import typer

from src.config import PROJ_ROOT, RAW_DATA_DIR

app = typer.Typer()

# El portal responde 403 a clientes sin User-Agent de navegador.
HEADERS = {"User-Agent": "Mozilla/5.0 (proyecto academico calidad_del_aire_en_sonora)"}
TIMEOUT = 60

CKAN_API = "https://datos.sonora.gob.mx/api/3/action/package_show"
PROAES_DATASET_ID = "4a43c8af-fc5c-48a1-b16d-6c6bb02eb84d"
PROAES_URL = "https://datos.sonora.gob.mx/dataset/Calidad%20del%20aire"
PROAES_DIR = RAW_DATA_DIR / "calidad_del_aire"

FUENTES_PATH = RAW_DATA_DIR / "FUENTES.md"


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def descargar_archivo(url: str, destino: Path, forzar: bool = False) -> Path:
    """Descarga ``url`` a ``destino`` en bloques. Omite la descarga si ya existe."""
    if destino.exists() and not forzar:
        logger.info(f"Ya existe, se omite: {destino.relative_to(PROJ_ROOT)}")
        return destino

    destino.parent.mkdir(parents=True, exist_ok=True)
    temporal = destino.with_suffix(destino.suffix + ".part")
    with requests.get(url, headers=HEADERS, stream=True, timeout=TIMEOUT) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        with (
            open(temporal, "wb") as f,
            tqdm(total=total, unit="B", unit_scale=True, desc=destino.name) as barra,
        ):
            for bloque in r.iter_content(chunk_size=1 << 16):
                f.write(bloque)
                barra.update(len(bloque))
    temporal.replace(destino)
    logger.success(f"Descargado: {destino.relative_to(PROJ_ROOT)}")
    return destino


def describir_archivo(ruta: Path) -> dict:
    return {
        "archivo": str(ruta.relative_to(PROJ_ROOT)),
        "tamano_mb": round(ruta.stat().st_size / 1e6, 2),
        "fecha": datetime.fromtimestamp(ruta.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
        "sha256": sha256(ruta),
    }


# ---------------------------------------------------------------------------
# Fuente 1: PROAES (API CKAN)
# ---------------------------------------------------------------------------


def nombre_local(recurso: dict) -> str:
    """Nombre del archivo local: nombre del recurso en el portal + extensión original."""
    extension = Path(recurso["url"]).suffix or f".{recurso['format'].lower()}"
    return f"{recurso['name'].strip()}{extension}"


def descargar_proaes(forzar: bool = False) -> dict:
    logger.info("Consultando la API CKAN de datos.sonora.gob.mx ...")
    r = requests.get(CKAN_API, params={"id": PROAES_DATASET_ID}, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    paquete = r.json()["result"]

    PROAES_DIR.mkdir(parents=True, exist_ok=True)
    with open(PROAES_DIR / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(paquete, f, ensure_ascii=False, indent=2)

    archivos = []
    for recurso in paquete["resources"]:
        destino = PROAES_DIR / nombre_local(recurso)
        descargar_archivo(recurso["url"], destino, forzar=forzar)
        archivos.append({**describir_archivo(destino), "url": recurso["url"]})

    return {"paquete": paquete, "archivos": archivos}


# ---------------------------------------------------------------------------
# FUENTES.md
# ---------------------------------------------------------------------------


def tabla_archivos(archivos: list[dict]) -> str:
    if not archivos:
        return "_Sin archivos._\n"
    filas = [
        "| Archivo | Tamaño (MB) | Fecha de descarga | SHA-256 |",
        "|---|---|---|---|",
    ]
    for a in archivos:
        filas.append(
            f"| `{a['archivo']}` | {a['tamano_mb']} | {a['fecha']} | `{a['sha256'][:16]}…` |"
        )
    return "\n".join(filas) + "\n"


def escribir_fuentes(proaes: dict) -> None:
    p = proaes["paquete"]
    recursos = "\n".join(
        f"  - {r['name'].strip()} ({r['format']}): {r['url']}" for r in p["resources"]
    )
    texto = f"""# Fuentes de datos crudos

Generado automáticamente por `python -m src.dataset descargar` el
{datetime.now().strftime("%Y-%m-%d %H:%M")}. No editar a mano.

---

## 1. Calidad del aire — PROAES

- **Organización:** {p["organization"]["title"]} (PROAES)
- **Portal:** {PROAES_URL}
- **Método:** descarga automática vía API CKAN
  (`{CKAN_API}?id={PROAES_DATASET_ID}`)
- **Licencia:** {p["license_title"]} ({p["license_url"]})
- **Descripción oficial:** {p["notes"]}
- **Frecuencia de actualización declarada:** {p.get("frequency", "-")}
- **Última modificación en el portal:** {p["metadata_modified"][:10]}
- **Recursos:**
{recursos}
- **Metadatos completos:** `data/raw/calidad_del_aire/metadata.json`
- **Diccionario:** `references/calidad_del_aire/diccionario_calidad_aire.md`
  (el diccionario oficial es `Diccionario.csv`, pero sus descripciones están desfasadas
  respecto a las columnas)

**Explicación propia.** Son mediciones de un equipo **móvil**: se hacen recorridos por
municipio y el sensor registra una lectura **por segundo** con su posición (latitud,
longitud, altitud), variables meteorológicas (temperatura, humedad, presión) y
contaminantes (COV, SO₂, CO, O₃+NO₂, PM1.0, PM2.5, PM10, hidrocarburos inflamables y CO₂).
El periodo va de abril de 2024 a junio de 2025 y cubre 11 municipios, aunque Hermosillo
concentra más del 90% de los registros. La hora está en tiempo local de Sonora (UTC-7).

Particularidades del archivo crudo (se corrigen en `src/procesamiento.py`):
- Varios días de Hermosillo tienen **dos unidades midiendo al mismo tiempo**; sus
  registros vienen uno tras otro, por eso se repiten las marcas de tiempo.
- A partir de la fila 531,500 las fechas traen un carácter invisible (BOM, U+FEFF) y,
  en los recorridos de 2025, la presión viene en pascales en lugar de hectopascales.
- Naco (2024-12-11) tiene un tramo de 4,631 filas con marcas de tiempo corruptas
  (segundos de 60 a 460, minutos que se repiten), que no se pueden recuperar.

{tabla_archivos(proaes["archivos"])}"""
    FUENTES_PATH.write_text(texto, encoding="utf-8")
    logger.success(f"Registro de fuentes escrito en {FUENTES_PATH.relative_to(PROJ_ROOT)}")


@app.callback()
def main():
    """Descarga de datos crudos."""


@app.command()
def descargar(
    forzar: bool = typer.Option(False, "--forzar", help="Vuelve a descargar aunque exista."),
):
    """Descarga las fuentes automáticas y genera data/raw/FUENTES.md."""
    proaes = descargar_proaes(forzar=forzar)
    escribir_fuentes(proaes)


if __name__ == "__main__":
    app()
