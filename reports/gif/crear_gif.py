"""Genera el GIF del mapa animado para el artículo de Medium.

Captura el mapa de `docs/mapa_incendios.html` hora por hora con Edge o Chrome en modo
headless y arma el GIF con Pillow. No usa imageio (no está en el entorno del proyecto),
pero hace exactamente lo mismo: una lista de cuadros PNG -> un GIF en bucle.

Uso:
    python reports/gif/crear_gif.py                 # Sam's, 03:00 a 14:00
    python reports/gif/crear_gif.py --caso waldos   # Waldo's, 15:00 a 20:00

Requiere:
  - Edge o Chrome instalado (Windows: rutas habituales; Linux/macOS: en el PATH).
  - Conexión a internet: las teselas del mapa vienen de Esri.
  - Pillow (`pip install pillow`); el resto es biblioteca estándar.

Nota: cada captura abre el mapa en `#caso=<caso>&hora=HH&historia`, que oculta las
pestañas y los paneles. El reloj del panel puede caer en :20 o :30 según cuánto tarde
en cargar; el GIF se ve como una hora por cuadro.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
MAPA = RAIZ / "docs" / "mapa_incendios.html"
SALIDA = RAIZ / "reports" / "figures"

# Un cuadro por hora; el GIF se reproduce en bucle.
CASOS = {
    "sams": {"desde": 3, "hasta": 14, "archivo": "gif_humo_sams.gif"},
    "waldos": {"desde": 15, "hasta": 20, "archivo": "gif_humo_waldos.gif"},
}

ANCHO, ALTO = 960, 540          # 16:9, buen tamaño para la columna de Medium
COLORES = 256                    # 128 recorta el verde de los sensores a oliva oscuro
DURACION_MS = 900                # por cuadro; el primero y el último duran más
PAUSA_INICIAL_MS = 1400
PAUSA_FINAL_MS = 1800


def buscar_navegador() -> str:
    """Devuelve la ruta del primer Edge/Chrome que encuentre."""
    candidatos = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidatos:
        if Path(c).exists():
            return c
    for nombre in ("msedge", "microsoft-edge", "google-chrome", "chromium", "chrome"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    sys.exit("No encontré Edge ni Chrome. Instala uno o ajusta la ruta en buscar_navegador().")


def capturar(navegador: str, caso: str, hora: int, destino: Path, perfil: Path) -> None:
    """Abre el mapa en una hora y guarda una captura de 1280x720."""
    url = MAPA.as_uri() + f"#caso={caso}&hora={hora:02d}&historia"
    args = [
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={perfil}",
        "--window-size=1280,720",
        "--virtual-time-budget=25000",   # deja cargar teselas y terminar las transiciones
        f"--screenshot={destino}",
        url,
    ]
    for intento in (1, 2):
        subprocess.run([navegador, *args], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if destino.exists() and destino.stat().st_size > 10_000:
            return
        print(f"  reintento {intento} para las {hora:02d}:00")
    raise RuntimeError(f"No se pudo capturar la hora {hora:02d}")


def armar_gif(cuadros: list[Path], salida: Path) -> None:
    """Convierte los PNG en un GIF de 960x540 con pausas al inicio y al final."""
    imagenes = []
    for ruta in cuadros:
        im = Image.open(ruta).convert("RGB").resize((ANCHO, ALTO), Image.LANCZOS)
        imagenes.append(im.quantize(colors=COLORES, method=Image.Quantize.MEDIANCUT,
                                    dither=Image.Dither.NONE))
    duraciones = [PAUSA_INICIAL_MS] + [DURACION_MS] * (len(imagenes) - 2) + [PAUSA_FINAL_MS]
    imagenes[0].save(salida, save_all=True, append_images=imagenes[1:],
                     duration=duraciones, loop=0, optimize=True, disposal=2)
    print(f"GIF: {salida} ({salida.stat().st_size / 1e6:.2f} MB, {len(imagenes)} cuadros)")


def main() -> None:
    ap = argparse.ArgumentParser(description="GIF del mapa de incendios para Medium")
    ap.add_argument("--caso", choices=sorted(CASOS), default="sams")
    args = ap.parse_args()
    caso = CASOS[args.caso]
    navegador = buscar_navegador()
    SALIDA.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gif_mapa_") as tmp:
        tmp = Path(tmp)
        cuadros = []
        for hora in range(caso["desde"], caso["hasta"] + 1):
            destino = tmp / f"f_{hora:02d}.png"
            print(f"capturando {args.caso} {hora:02d}:00 ...")
            capturar(navegador, args.caso, hora, destino, tmp / f"perfil_{hora:02d}")
            cuadros.append(destino)
        armar_gif(cuadros, SALIDA / caso["archivo"])


if __name__ == "__main__":
    main()
