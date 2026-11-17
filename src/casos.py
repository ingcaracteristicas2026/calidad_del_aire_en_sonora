"""Casos de estudio: incendios en Waldo's (01-nov-2025) y Sam's (12-feb-2026).

Reproduce el método de ``notebooks/2.03-css-caso-estudio-incendios.ipynb`` (línea base de 28 días,
% sobre lo habitual a la misma hora, días vecinos) y genera las figuras del reporte:

    python -m src.casos          # también lo llama: python -m src.plots

El mapa es estático (matplotlib + teselas públicas de Esri, guardadas en ``data/interim/tiles``).
"""

from io import BytesIO
import math
from pathlib import Path

from loguru import logger
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.dates as mdates
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe
import numpy as np
import pandas as pd
from PIL import Image
import requests
import seaborn as sns
import typer

from src.config import FIGURES_DIR, INTERIM_DATA_DIR, PROCESSED_DATA_DIR
from src.features import asegurar_indice

app = typer.Typer()

TIDY = PROCESSED_DATA_DIR / "calidad_aire_hmo_tidy.csv"
TILES_DIR = INTERIM_DATA_DIR / "tiles"
ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}"

CASOS = {
    "waldos": {"nombre": "Waldo's", "fecha": "2025-11-01", "hora": "15:03",
               "coord": (29.080129, -110.952058)},
    "sams": {"nombre": "Sam's", "fecha": "2026-02-12", "hora": "03:30",
             "coord": (29.067461, -110.965210)},
}
HORAS_FRANJA = 11  # horas que resume el mapa, desde la primera hora completa tras el incendio
for _c in CASOS.values():
    _c["fecha"] = pd.Timestamp(_c["fecha"])
    _c["t_incendio"] = pd.Timestamp(f"{_c['fecha']:%Y-%m-%d} {_c['hora']}")
    # Franja del mapa (ambas horas incluidas). Sam's: 04:00-14:00; Waldo's: 16:00-02:00 del día siguiente
    _ini = _c["t_incendio"].ceil("h")
    _c["franja"] = (_ini, _ini + pd.Timedelta(hours=HORAS_FRANJA - 1))

DIAS_BASE = 28
HORAS_POST = 12
UMBRAL_DUPLICADO = 99.5  # % de horas idénticas para considerar dos series duplicadas
RADIOS_KM = (2, 5)

TINTA = "#0b0b0b"
TINTA_2 = "#52514e"
GRIS = "#b0b7bf"
AZUL = "#2a78d6"
# Rampa secuencial de un tono (naranja) para "% sobre lo habitual"
NARANJAS = LinearSegmentedColormap.from_list(
    "naranjas", ["#fde3d6", "#f6a47f", "#eb6834", "#b8461b", "#7a2a0c"])
DPI = 200
NOMBRES = {"Ley del Rio": "Ley del Río", "Panteon Yanez": "Panteón Yáñez",
           "Panteon Yanez (R)": "Panteón Yáñez (R)", "Carcamo": "Cárcamo", "Cuauhtemoc": "Cuauhtémoc",
           "Paseo San Angel": "Paseo San Ángel", "Milla Unison": "Milla Unisón"}


def nombre(nodo: str) -> str:
    return NOMBRES.get(nodo, nodo)


# ----------------------------------------------------------------- análisis
def haversine_km(coord, lat, lon):
    lat1, lon1 = np.radians(coord)
    lat2, lon2 = np.radians(lat), np.radians(lon)
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def ventana(df, ini, fin):
    return df[(df["Time"] >= ini) & (df["Time"] < fin)]


def series_duplicadas(df) -> set:
    """Nodos cuya serie de PM2.5 es idéntica a la de otro nodo (no se sabe su ubicación real)."""
    ancho = df.pivot_table(index="Time", columns="node", values="pm2_5")
    dup = set()
    cols = list(ancho.columns)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            comunes = ancho[[a, b]].dropna()
            if len(comunes) >= 100 and 100 * (comunes[a] == comunes[b]).mean() >= UMBRAL_DUPLICADO:
                dup |= {a, b}
    return dup


def exceso_horario(df, caso, ini, fin):
    """% sobre la mediana del mismo nodo a la misma hora en sus 28 días previos."""
    base = ventana(df, caso["fecha"] - pd.Timedelta(days=DIAS_BASE), caso["fecha"]).dropna(subset=["pm2_5"])
    med_h = base.groupby(["node", base["Time"].dt.hour])["pm2_5"].median()
    w = ventana(df, ini, fin).dropna(subset=["pm2_5"])
    esperado = med_h.reindex(pd.MultiIndex.from_arrays([w["node"], w["Time"].dt.hour])).to_numpy()
    razon = w["pm2_5"] / esperado
    return w.assign(esperado=esperado, razon=razon, pct=100 * (razon - 1))


def tabla_nodos(df, caso, duplicados) -> pd.DataFrame:
    """Una fila por nodo: distancia, horas con dato ese día, pico y % sobre lo habitual en la franja."""
    coords = df.groupby("node")[["latitude", "longitude"]].median()
    t = coords.assign(dist_km=haversine_km(caso["coord"], coords["latitude"], coords["longitude"]))
    dia = ventana(df, caso["fecha"], caso["fecha"] + pd.Timedelta(days=1))
    t["horas"] = dia.groupby("node")["pm2_5"].count().reindex(t.index, fill_value=0)
    t["pm2_5_max"] = dia.groupby("node")["pm2_5"].max()
    t["pm2_5_prom"] = dia.groupby("node")["pm2_5"].mean()
    ini, fin = caso["franja"]
    exc = exceso_horario(df, caso, ini, fin + pd.Timedelta(hours=1))
    t["pct_franja"] = exc.groupby("node")["pct"].mean()
    t["horas_franja"] = exc.groupby("node").size().reindex(t.index, fill_value=0)
    # Solo cuenta como duplicado si la serie gemela también reporta ese día (Deportivo Nacameri, que copia
    # a La Manga, empieza en dic-2025: el 01-nov-2025 La Manga es válida)
    activos_dup = t.index.isin(duplicados) & (t["horas"] > 0)
    t["duplicado"] = activos_dup & (activos_dup.sum() >= 2)
    return t.sort_values("dist_km")


def nodo_cercano_activo(tabla) -> str:
    return tabla[(tabla["horas"] > 0) & ~tabla["duplicado"]].index[0]


# ----------------------------------------------------------------- teselas
def _xy_tesela(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def _tesela(z, x, y) -> Image.Image:
    ruta = TILES_DIR / f"{z}_{x}_{y}.jpg"
    if not ruta.exists():
        TILES_DIR.mkdir(parents=True, exist_ok=True)
        r = requests.get(ESRI.format(z=z, x=x, y=y), timeout=20,
                         headers={"User-Agent": "calidad-del-aire-hmo (proyecto academico)"})
        r.raise_for_status()
        ruta.write_bytes(r.content)
    return Image.open(BytesIO(ruta.read_bytes())).convert("RGB")


def mapa_base(lat_min, lat_max, lon_min, lon_max, z=14):
    """Mosaico de teselas y una función que pasa (lat, lon) a píxeles de la imagen."""
    x0, y0 = _xy_tesela(lat_max, lon_min, z)
    x1, y1 = _xy_tesela(lat_min, lon_max, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    img = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(_tesela(z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))

    def a_pixel(lat, lon):
        x, y = _xy_tesela(lat, lon, z)
        return (x - tx0) * 256, (y - ty0) * 256

    recorte = (*a_pixel(lat_max, lon_min), *a_pixel(lat_min, lon_max))
    return img, a_pixel, recorte


# ----------------------------------------------------------------- figuras
def _estilo():
    sns.set_theme(style="whitegrid", font_scale=0.95)
    plt.rcParams.update({"axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlecolor": TINTA,
                         "axes.labelcolor": TINTA_2, "xtick.color": TINTA_2, "ytick.color": TINTA_2,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "savefig.facecolor": "white"})


def _guardar(fig, nombre, salida):
    fig.savefig(salida / nombre, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"Figura guardada: {nombre}")


LINEA_TIEMPO = ("2025-06-01", "2026-05-31")  # periodo de la línea del tiempo (ambos días incluidos)
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fig_linea_tiempo_incendios(df, salida) -> Path:
    """PM2.5 promedio diario de la ciudad (todos los nodos) con los dos incendios marcados."""
    _estilo()
    ini, fin = (pd.Timestamp(f) for f in LINEA_TIEMPO)
    w = ventana(df, ini, fin + pd.Timedelta(days=1)).set_index("Time")
    s = w["pm2_5"].resample("D").mean()

    fig, ax = plt.subplots(figsize=(11, 3.8))
    ax.plot(s.index, s, color=AZUL, lw=1.2, label="PM2.5 promedio diario (todos los nodos)")
    ax.axhline(15, color=TINTA_2, lw=1, ls=":")
    ax.text(ini + pd.Timedelta(days=3), 15.3, "Guía diaria OMS (15 µg/m³)", fontsize=8, color=TINTA_2,
            ha="left", va="bottom")
    tope = s.max() * 1.22
    for caso in CASOS.values():
        ax.axvline(caso["fecha"], color="#b8461b", lw=1.4, ls="--")
        ax.text(caso["fecha"] + pd.Timedelta(days=2), tope * 0.97,
                f"Incendio en {caso['nombre']}\n{caso['fecha']:%d-%m-%Y}, {caso['hora']} h",
                fontsize=8.5, color="#b8461b", va="top", ha="left", fontweight="bold")
    ax.set_xlim(ini, fin)
    ax.set_ylim(0, tope)
    def _mes(v, _):
        f = mdates.num2date(v)
        etiqueta = MESES[f.month - 1]
        return f"{etiqueta}\n{f:%Y}" if f.month in (1, 6) else etiqueta

    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_mes))
    ax.grid(axis="x", visible=False)
    ax.set(xlabel="", ylabel="PM2.5 (µg/m³)",
           title="PM2.5 promedio diario en Hermosillo, 1-jun-2025 a 31-may-2026")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    nombre_fig = "fig_linea_tiempo_incendios.png"
    _guardar(fig, nombre_fig, salida)
    return salida / nombre_fig


def _fecha_corta(t):
    return f"{t.day:02d}-{MESES[t.month - 1]}-{t.year}"


def _texto_franja(caso):
    ini, fin = caso["franja"]
    if ini.date() == fin.date():
        return f"Promedio {ini:%H:%M}-{fin:%H:%M} del {_fecha_corta(ini)}"
    return (f"Promedio del {ini.day:02d}-{MESES[ini.month - 1]} {ini:%H:%M}\n"
            f"al {_fecha_corta(fin)} {fin:%H:%M}")


ETIQUETAS_MAPA = {  # desplazamiento de la etiqueta en puntos (dx, dy) y alineación
    "sams": {
        "Ley del Rio": (-13, 4, "right"), "Panteon Yanez": (12, 2, "left"),
        "Cobach Reforma": (-12, 4, "right"), "UES": (12, 2, "left"), "Mariachi": (12, 2, "left"),
        "Dunas": (12, 2, "left"), "Palma Dorada": (-12, 8, "right"), "Pueblitos": (12, 2, "left"),
        "Cobach California": (-12, -4, "right"), "Deportivo Nacameri": (-12, -12, "right"),
        "La Manga": (-12, 0, "right"),
    },
    "waldos": {
        "Carcamo": (12, 2, "left"), "Cobach Reforma": (-12, 4, "right"), "UES": (12, 2, "left"),
        "Dunas": (12, 2, "left"), "Palma Dorada": (-12, 8, "right"), "Pueblitos": (12, 2, "left"),
        "La Manga": (-12, 0, "right"),
    },
}


def fig_mapa_sams(df, tabla, salida):
    fig_mapa_caso(df, tabla, "sams", salida)


def fig_mapa_caso(df, tabla, clave, salida):
    """Mapa apaisado de un incendio, a todo el ancho de la página: % sobre lo habitual de cada nodo
    en las 11 horas posteriores. Mismo encuadre, escala y leyenda para los dos casos."""
    caso = CASOS[clave]
    urb = tabla[tabla["dist_km"] < 15]
    vmax = 250
    norm = plt.Normalize(0, vmax)
    halo = [pe.withStroke(linewidth=3, foreground="white")]
    ancho, alto = 10.0, 5.3

    def color_de(v):
        return NARANJAS(norm(min(v, vmax))) if v > 0 else "#d9d8d3"

    # Encuadre apaisado: la latitud cubre todos los nodos urbanos; la longitud se amplía
    # hasta la proporción de la figura, centrada en los nodos.
    pad = 0.007
    lat_min, lat_max = urb.latitude.min() - pad, urb.latitude.max() + pad
    lat_c = math.radians((lat_min + lat_max) / 2)
    lon_span = (ancho / alto) * (lat_max - lat_min) / math.cos(lat_c)
    lon_c = (urb.longitude.min() + urb.longitude.max()) / 2
    img, a_px, (cx0, cy0, cx1, cy1) = mapa_base(lat_min, lat_max, lon_c - lon_span / 2, lon_c + lon_span / 2)

    fig = plt.figure(figsize=(ancho, alto))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(img, alpha=0.95)
    ax.set_xlim(cx0, cx1)
    ax.set_ylim(cy1, cy0)
    ax.set_axis_off()

    fx, fy = a_px(*caso["coord"])
    for r, alfa in zip(RADIOS_KM, (0.10, 0.05)):
        _, ry = a_px(caso["coord"][0] + r / 111.32, caso["coord"][1])
        radio = fy - ry
        ax.add_patch(plt.Circle((fx, fy), radio, color="#eb6834", alpha=alfa, lw=0, zorder=2))
        ax.add_patch(plt.Circle((fx, fy), radio, fill=False, ls=(0, (5, 3)), lw=1.4, color=TINTA_2, zorder=2))
        # Rótulo del anillo al sureste; en Waldo's al noreste, el único cuadrante libre de nodos
        arriba = clave == "waldos"
        ax.text(fx + radio * 0.71, fy + (-1 if arriba else 1) * radio * 0.71, f"{r} km", fontsize=10,
                fontweight="bold", color=TINTA_2, ha="left", va="bottom" if arriba else "top",
                path_effects=halo, zorder=3)

    etiquetas = ETIQUETAS_MAPA[clave]
    for nodo, f in urb.iterrows():
        x, y = a_px(f["latitude"], f["longitude"])
        if f["horas_franja"] == 0:
            ax.scatter(x, y, s=34, facecolor="white", edgecolor="#8f8e89", lw=1.2, zorder=3)
            continue
        dx, dy, ha = etiquetas.get(nodo, (12, 2, "left"))
        if f["duplicado"]:
            ax.scatter(x, y, s=120, facecolor="white", edgecolor=TINTA_2, lw=1.2, hatch="////", zorder=4)
            ax.annotate(f"{nombre(nodo)}*", (x, y), xytext=(dx, dy), textcoords="offset points",
                        fontsize=9, color=TINTA_2, ha=ha, va="center", path_effects=halo, zorder=6)
            continue
        v = f["pct_franja"]
        ax.scatter(x, y, s=240, facecolor=color_de(v), edgecolor="white", lw=1.8, zorder=5)
        if nodo == "Panteon Yanez (R)":
            continue  # mismo punto que Panteón Yáñez: se rotulan juntos
        valor = f"{v:+.0f} %"
        if nodo == "Panteon Yanez" and "Panteon Yanez (R)" in urb.index:
            valor += f"\n(R) {urb.loc['Panteon Yanez (R)', 'pct_franja']:+.0f} %"
        ax.annotate(nombre(nodo), (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=9.5,
                    color=TINTA, ha=ha, va="center", path_effects=halo, zorder=6)
        ax.annotate(valor, (x, y), xytext=(dx, dy - 11 - 5.5 * valor.count("\n")), textcoords="offset points",
                    fontsize=9.5, fontweight="bold", color=TINTA, ha=ha, va="center", path_effects=halo,
                    zorder=6)

    ax.scatter(fx, fy, marker="*", s=650, color=TINTA, edgecolor="white", lw=1.4, zorder=7)
    ax.annotate(f"Incendio en {caso['nombre']}\n{_fecha_corta(caso['fecha'])}, {caso['hora']} h", (fx, fy),
                xytext=(-16, 20), textcoords="offset points", fontsize=10.5, fontweight="bold", ha="right",
                va="bottom", color=TINTA, path_effects=halo, zorder=8)

    # Espacio lateral izquierdo: título y leyenda
    ax.text(0.015, 0.975, f"PM2.5 tras el incendio\nen {caso['nombre']}", transform=ax.transAxes, fontsize=12,
            fontweight="bold", color=TINTA, va="top", ha="left", path_effects=halo)
    ax.text(0.015, 0.855, f"{_texto_franja(caso)},\ncomo % sobre lo habitual de cada\nnodo a la misma hora",
            transform=ax.transAxes, fontsize=8.5, color=TINTA_2, va="top", ha="left", path_effects=halo)
    marcas = [
        Line2D([], [], marker="o", ls="", ms=11, mfc=NARANJAS(0.75), mec="white", label="Nodo activo"),
        Line2D([], [], marker="o", ls="", ms=11, mfc="#d9d8d3", mec="white", label="Normal o por debajo"),
        Line2D([], [], marker="o", ls="", ms=6, mfc="white", mec="#8f8e89", label="Sin datos en esas horas"),
        Line2D([], [], marker="o", ls="", ms=9, mfc="white", mec=TINTA_2, label="* Serie duplicada\n(no utilizable)"),
        Line2D([], [], marker="*", ls="", ms=15, mfc=TINTA, mec="white", label="Incendio"),
        Line2D([], [], ls=(0, (5, 3)), lw=1.4, color=TINTA_2, label="Anillos de 2 y 5 km"),
    ]
    if not urb["duplicado"].any():
        marcas.pop(3)  # sin series duplicadas en este caso: no se anuncia en la leyenda
    ax.legend(handles=marcas, loc="lower left", bbox_to_anchor=(0.008, 0.02), fontsize=8.5, frameon=True,
              framealpha=0.93, edgecolor="#d6d5d0", borderpad=0.8, labelspacing=0.7, handletextpad=0.6)

    # Espacio lateral derecho: escala de color
    cax = ax.inset_axes([0.925, 0.22, 0.018, 0.6])
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=NARANJAS, norm=norm), cax=cax, extend="max")
    cb.set_ticks([0, 50, 100, 150, 200, 250], labels=[f"+{t} %" for t in (0, 50, 100, 150, 200, 250)])
    cb.ax.tick_params(labelsize=8.5)
    cb.outline.set_edgecolor("#d6d5d0")
    ax.text(0.934, 0.86, "% sobre lo\nhabitual", transform=ax.transAxes, fontsize=9, fontweight="bold",
            color=TINTA, ha="center", va="bottom", path_effects=halo)
    ax.text(0.995, 0.008, "Teselas © Esri · Datos: REMAH", transform=ax.transAxes, fontsize=7,
            color=TINTA_2, ha="right", va="bottom")
    for lado in ax.spines.values():
        lado.set_visible(False)
    _guardar(fig, f"fig_{clave}_mapa.png", salida)


def _heatmap_pct(razon, ax, cbar=True):
    anot = razon.map(lambda v: "" if pd.isna(v) else f"{100 * (v - 1):+.0f}")
    sns.heatmap(np.log2(razon), cmap="RdBu_r", center=0, vmin=-3, vmax=3, annot=anot, fmt="",
                annot_kws={"fontsize": 6.5}, linewidths=0.5, linecolor="white", ax=ax, cbar=cbar,
                cbar_kws={"label": "% sobre lo habitual a esa hora", "shrink": 0.8})
    if cbar:
        barra = ax.collections[0].colorbar
        marcas = [-2, -1, 0, 1, 2, 3]
        barra.set_ticks(marcas, labels=[f"{100 * (2 ** m - 1):+.0f} %" for m in marcas])
    ax.grid(False)
    ax.set_facecolor("#f0efec")


def fig_exceso_sams(df, tabla, salida):
    caso = CASOS["sams"]
    exc = exceso_horario(df, caso, caso["fecha"], caso["fecha"] + pd.Timedelta(days=1))
    activos = tabla[(tabla["horas"] > 0) & ~tabla["duplicado"] & (tabla["dist_km"] < 15)]
    razon = (exc.pivot_table(index="node", columns=exc["Time"].dt.hour, values="razon")
             .reindex(index=activos.index, columns=range(24)))
    razon.index = [f"{nombre(n)} ({activos.loc[n, 'dist_km']:.1f} km)" for n in razon.index]
    fig, ax = plt.subplots(figsize=(11, 0.36 * len(razon) + 1.4))
    _heatmap_pct(razon, ax)
    ax.axvline(3.5, color=TINTA, lw=2)
    ax.set(xlabel="Hora local, 12-feb-2026", ylabel="",
           title="PM2.5 por hora frente a lo habitual (filas por distancia al incendio; línea = 03:30)")
    _guardar(fig, "fig_sams_exceso.png", salida)


def fig_dias_vecinos(df, nodo, salida):
    caso = CASOS["sams"]
    ini, fin = caso["fecha"] - pd.Timedelta(days=4), caso["fecha"] + pd.Timedelta(days=5)
    exc = exceso_horario(df, caso, ini, fin)
    exc = exc[exc["node"] == nodo]
    tabla = (exc.pivot_table(index=exc["Time"].dt.strftime("%d-%b"), columns=exc["Time"].dt.hour,
                             values="razon", sort=False).reindex(columns=range(24)))
    fig, ax = plt.subplots(figsize=(11, 0.36 * len(tabla) + 1.3))
    _heatmap_pct(tabla, ax)
    fila = list(tabla.index).index(caso["fecha"].strftime("%d-%b"))
    ax.add_patch(plt.Rectangle((0, fila), 24, 1, fill=False, edgecolor=TINTA, lw=2))
    ax.axvline(3.5, color=TINTA, lw=1, ls="--")
    ax.set(xlabel="Hora local", ylabel="",
           title=f"{nombre(nodo)}: la semana del incendio, día por día (recuadro = 12-feb)")
    _guardar(fig, "fig_sams_dias_vecinos.png", salida)


def fig_comparacion(df, tablas, salida):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), sharey=True)
    for ax, clave in zip(axes, ["waldos", "sams"]):
        caso, tabla = CASOS[clave], tablas[clave]
        nodo = nodo_cercano_activo(tabla)
        t0 = caso["t_incendio"].floor("h")
        rango = pd.date_range(t0 - pd.Timedelta(hours=6), t0 + pd.Timedelta(hours=HORAS_POST), freq="h")
        exc = exceso_horario(df, caso, rango[0], rango[-1] + pd.Timedelta(hours=1))
        serie = exc[exc["node"] == nodo].set_index("Time")["pct"].reindex(rango)
        h = (serie.index - caso["t_incendio"]) / pd.Timedelta(hours=1)
        ax.bar(h, serie.fillna(0), width=0.8, color=[AZUL if v > 0 else GRIS for v in serie.fillna(0)])
        faltan = h[serie.isna()]
        ax.scatter(faltan, np.zeros(len(faltan)), marker="x", color=TINTA_2, s=18, label="sin lectura")
        ax.axhline(0, color=TINTA, lw=0.8)
        ax.axvline(0, color=TINTA, lw=1.5, ls="--")
        ax.set(title=f"{caso['nombre']} ({caso['fecha']:%d-%m-%Y}): {nombre(nodo)}, "
                     f"a {tabla.loc[nodo, 'dist_km']:.1f} km", xlabel="Horas desde el incendio",
               xticks=range(-6, 13, 3))
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:+.0f} %"))
        ax.grid(axis="x", visible=False)
        if len(faltan):
            ax.legend(frameon=False, fontsize=8, loc="upper left")
    axes[0].set_ylabel("% sobre lo habitual")
    fig.suptitle("Respuesta del nodo activo más cercano a cada incendio", fontweight="bold", y=1.02)
    fig.tight_layout()
    _guardar(fig, "fig_comparacion_casos.png", salida)


def generar(df: pd.DataFrame, salida: Path) -> None:
    _estilo()
    df = asegurar_indice(df)
    dup = series_duplicadas(df)
    logger.info(f"Series duplicadas: {sorted(dup)}")
    tablas = {k: tabla_nodos(df, c, dup) for k, c in CASOS.items()}
    for clave, tabla in tablas.items():
        logger.info(f"{CASOS[clave]['nombre']}, % sobre lo habitual ({_texto_franja(CASOS[clave])}):\n"
                    + tabla.loc[tabla["horas_franja"] > 0, ["dist_km", "horas_franja", "pct_franja", "duplicado"]]
                    .round(1).to_string())
        fig_mapa_caso(df, tabla, clave, salida)
    t = tablas["sams"]
    fig_exceso_sams(df, t, salida)
    fig_dias_vecinos(df, nodo_cercano_activo(t), salida)
    fig_comparacion(df, tablas, salida)
    fig_linea_tiempo_incendios(df, salida)


@app.command()
def main(salida: Path = FIGURES_DIR) -> None:
    """Genera las figuras de los casos de estudio de incendios."""
    salida.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(TIDY, parse_dates=["Time"], encoding="utf-8-sig")
    generar(df, salida)
    logger.success(f"Figuras de casos en {salida}")


if __name__ == "__main__":
    app()
