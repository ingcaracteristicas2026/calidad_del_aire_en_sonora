"""Figuras del reporte de la fase 2 (EDA).

Genera los PNG que usa ``reports/fase-2/reporte-fase-2/reporte_fase_2.tex`` en ``reports/figures/``, incluidas las
figuras de los casos de estudio de incendios (``src/casos.py``).

    python -m src.plots            # o: make figures

El conjunto tidy ``calidad_aire_hmo_tidy.csv`` (generado por
``notebooks/1.04-css-procesamiento-remah.ipynb``) es la fuente de verdad. Las únicas
excepciones son ``fig_boxplots_crudos`` y ``fig_isolation_forest``: muestran los datos
*antes* de la limpieza, así que reproducen los pasos previos a la imputación sobre el crudo.

``fig_temperatura_pm25`` y ``fig_nodos_mapa`` son para la presentación de la fase 2.
"""

import math
from pathlib import Path

from loguru import logger
import matplotlib

matplotlib.use("Agg")  # sin ventanas: evita los avisos de tkinter al guardar en lote
import matplotlib.dates as mdates  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import RobustScaler, StandardScaler
import typer

from src.casos import generar as generar_casos
from src.casos import mapa_base, nombre, series_duplicadas
from src.config import FIGURES_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR

app = typer.Typer()

TIDY = PROCESSED_DATA_DIR / "calidad_aire_hmo_tidy.csv"
REMAH_DIR = RAW_DATA_DIR / "calidad_del_aire" / "REMAH calidad del aire dataset"
RAW = REMAH_DIR / "remah_2022_2026_clean.csv"
CATALOGO = REMAH_DIR / "geo_nodes_all.csv"

MEDIDAS = ["temperature", "humidity", "pressure", "pm2_5", "pm10"]
ETIQUETAS = {
    "temperature": "Temperatura (°C)",
    "humidity": "Humedad (%)",
    "pressure": "Presión (hPa)",
    "pm2_5": "PM2.5 (µg/m³)",
    "pm10": "PM10 (µg/m³)",
}

# Paleta: azul secuencial de un solo tono + naranja como segundo color categórico
AZUL = "#2a78d6"
AZUL_OSCURO = "#104281"
NARANJA = "#eb6834"
TINTA = "#0b0b0b"
TINTA_2 = "#52514e"
AZULES = LinearSegmentedColormap.from_list(
    "azules", ["#f2f7fd", "#9ec5f4", "#3987e5", "#1c5cab", "#0d366b"]
)
DPI = 200


def _estilo() -> None:
    sns.set_theme(style="whitegrid", font_scale=0.95)
    plt.rcParams.update(
        {
            "axes.edgecolor": "#d6d5d0",
            "axes.labelcolor": TINTA_2,
            "axes.titlecolor": TINTA,
            "axes.titleweight": "bold",
            "axes.titlesize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": "#ebeae6",
            "xtick.color": TINTA_2,
            "ytick.color": TINTA_2,
            "savefig.facecolor": "white",
        }
    )


def _guardar(fig: plt.Figure, nombre: str, salida: Path) -> None:
    ruta = salida / nombre
    fig.savefig(ruta, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"Figura guardada: {ruta.name}")


def cargar_tidy() -> pd.DataFrame:
    return pd.read_csv(TIDY, parse_dates=["Time"], encoding="utf-8-sig")


def cargar_crudo() -> pd.DataFrame:
    """Crudo de la REMAH con los mismos pasos previos a la imputación de 1.04."""
    df = pd.read_csv(RAW, parse_dates=["Time"])
    df.columns = df.columns.str.strip()
    df = df.drop(columns=["Unnamed: 0", "idx"], errors="ignore")
    # Presión <= 0 es una lectura inválida del sensor -> faltante
    df["pressure"] = df["pressure"].mask(df["pressure"].le(0))
    # Completar coordenadas desde el catálogo y descartar nodos sin referencia
    cat = pd.read_csv(CATALOGO).set_index("node")
    for col in ("latitude", "longitude"):
        df[col] = df[col].fillna(df["node"].map(cat[col]))
    return df.dropna(subset=["latitude", "longitude"])


# ---------------------------------------------------------------- figuras
def fig_hallazgo_principal(df: pd.DataFrame, salida: Path) -> None:
    meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
             "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    piv = df.assign(mes=df.Time.dt.month, hora=df.Time.dt.hour).pivot_table(
        index="mes", columns="hora", values="pm2_5", aggfunc="median"
    )
    piv.index = meses
    fig, ax = plt.subplots(figsize=(11, 4.2))
    sns.heatmap(piv, cmap=AZULES, linewidths=0.5, linecolor="white",
                cbar_kws={"label": "Mediana de PM2.5 (µg/m³)", "shrink": 0.8}, ax=ax)
    ax.set(xlabel="Hora del día", ylabel="",
           title="Las partículas finas se concentran en noches y mañanas de invierno")
    ax.tick_params(axis="y", rotation=0)
    _guardar(fig, "fig_hallazgo_principal.png", salida)


def fig_presion_faltante(df: pd.DataFrame, salida: Path) -> None:
    # El tidy conserva como faltante la presión inválida (no se imputó): da lo mismo que el crudo
    d = df.assign(mes=df.Time.dt.to_period("M"))
    pct = d.groupby(["node", "mes"])["pressure"].apply(lambda s: s.isna().mean() * 100)
    tabla = pct.unstack("mes")
    # ordenar nodos por fecha de inicio
    orden = d.groupby("node").Time.min().sort_values().index
    tabla = tabla.loc[orden]
    tabla.columns = [str(c) for c in tabla.columns]
    fig, ax = plt.subplots(figsize=(12, 5.2))
    cmap = LinearSegmentedColormap.from_list("faltante", ["#9ec5f4", "#1c5cab", "#0d366b"])
    sns.heatmap(tabla, cmap=cmap, vmin=0, vmax=100, ax=ax,
                cbar_kws={"label": "% de presión faltante", "shrink": 0.8})
    ax.set_facecolor("#ebeae6")
    ax.grid(False)
    ax.set(xlabel="Mes (gris: el nodo no reportó)", ylabel="",
           title="Cobertura de la red y presión faltante por nodo y mes")
    ax.tick_params(axis="x", rotation=90, labelsize=7)
    ax.tick_params(axis="y", labelsize=8)
    _guardar(fig, "fig_presion_faltante.png", salida)


def fig_boxplots_crudos(crudo: pd.DataFrame, salida: Path) -> None:
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.6))
    for ax, col in zip(axes, ["temperature", "humidity", "pressure", "pm2_5"]):
        sns.boxplot(y=crudo[col], ax=ax, color="#b7d3f6", linewidth=1,
                    flierprops={"marker": "o", "markersize": 2.5, "alpha": 0.35,
                                "markerfacecolor": AZUL, "markeredgecolor": "none"})
        ax.set(title=ETIQUETAS[col], ylabel="")
    axes[2].set_yscale("log")
    axes[2].set_title("Presión (hPa, escala log)")
    fig.suptitle("Datos crudos: valores físicamente imposibles antes de la limpieza",
                 fontweight="bold", color=TINTA, y=1.03)
    fig.tight_layout()
    _guardar(fig, "fig_boxplots_crudos.png", salida)


def fig_isolation_forest(crudo: pd.DataFrame, salida: Path) -> None:
    d = crudo[MEDIDAS].replace([np.inf, -np.inf], np.nan).dropna().copy()
    X = RobustScaler().fit_transform(d)
    d["anomalia"] = IsolationForest(n_estimators=200, contamination=0.02,
                                    random_state=42, n_jobs=-1).fit_predict(X)
    n = int((d.anomalia == -1).sum())
    logger.info(f"Isolation Forest: {n:,} posibles anomalías de {len(d):,}")
    m = d.sample(n=20000, random_state=42)
    m = m[m.temperature.between(-10, 60)]  # recorte visual; los extremos ya se ven en los boxplots
    fig, ax = plt.subplots(figsize=(7, 4.2))
    norm, anom = m[m.anomalia == 1], m[m.anomalia == -1]
    ax.scatter(norm.temperature, norm.pm2_5, s=6, alpha=0.25, color=AZUL,
               linewidths=0, label="Sin señalar")
    ax.scatter(anom.temperature, anom.pm2_5, s=10, alpha=0.8, color=NARANJA,
               edgecolors="white", linewidths=0.4, label="Posible anomalía (2 %)")
    ax.set(xlabel=ETIQUETAS["temperature"], ylabel=ETIQUETAS["pm2_5"],
           title="Isolation Forest sobre las cinco mediciones")
    ax.legend(frameon=False, loc="upper left", markerscale=2)
    _guardar(fig, "fig_isolation_forest.png", salida)


def fig_ciclo_diario(df: pd.DataFrame, salida: Path) -> None:
    g = df.groupby(df.Time.dt.hour)["pm2_5"]
    med, q1, q3 = g.median(), g.quantile(0.25), g.quantile(0.75)
    fig, ax = plt.subplots(figsize=(6, 3.8))
    ax.fill_between(med.index, q1, q3, color=AZUL, alpha=0.15, linewidth=0,
                    label="Rango intercuartílico")
    ax.plot(med.index, med, color=AZUL, lw=2, marker="o", ms=4, label="Mediana")
    for h in (med.idxmax(), med.idxmin()):
        ax.annotate(f"{med[h]:.1f}", (h, med[h]), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=8, color=TINTA)
    ax.set(xlabel="Hora del día", ylabel=ETIQUETAS["pm2_5"], xticks=range(0, 24, 3),
           title="Ciclo diario de PM2.5")
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, fontsize=8)
    _guardar(fig, "fig_ciclo_diario.png", salida)


def fig_serie_diaria(df: pd.DataFrame, salida: Path) -> None:
    s = df.set_index("Time")["pm2_5"].resample("D").mean()
    fig, ax = plt.subplots(figsize=(6, 3.8))
    ax.plot(s.index, s, color="#9ec5f4", lw=0.8, label="Promedio diario")
    ax.plot(s.index, s.rolling(30, min_periods=15).mean(), color=AZUL_OSCURO, lw=2,
            label="Media móvil de 30 días")
    ax.axhline(15, color=TINTA_2, lw=1, ls="--")
    ax.text(s.index.max(), 15.5, "Guía diaria OMS (15 µg/m³)", fontsize=7.5,
            color=TINTA_2, ha="right", va="bottom")
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set(xlabel="", ylabel=ETIQUETAS["pm2_5"], title="PM2.5 diario, 2022-2026")
    ax.set_ylim(bottom=0)
    ax.set_ylim(0, s.max() * 1.25)
    ax.legend(frameon=False, fontsize=8, loc="upper left", ncols=2)
    _guardar(fig, "fig_serie_diaria_pm25.png", salida)


def fig_spearman(df: pd.DataFrame, salida: Path) -> None:
    corr = df[MEDIDAS].corr(method="spearman").rename(index=ETIQUETAS, columns=ETIQUETAS)
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    fig, ax = plt.subplots(figsize=(5.4, 4.4))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="vlag", vmin=-1, vmax=1,
                center=0, square=True, linewidths=1, linecolor="white",
                cbar_kws={"shrink": 0.75, "label": "ρ de Spearman"}, ax=ax)
    ax.set_title("Correlación de Spearman")
    ax.tick_params(axis="x", rotation=40)
    _guardar(fig, "fig_spearman.png", salida)


def fig_pca(df: pd.DataFrame, salida: Path) -> None:
    d = df[MEDIDAS].dropna()
    pca = PCA(n_components=2).fit(StandardScaler().fit_transform(d))
    comp = pca.transform(StandardScaler().fit_transform(d))
    var = pca.explained_variance_ratio_ * 100
    idx = np.random.default_rng(42).choice(len(d), 20000, replace=False)
    fig, ax = plt.subplots(figsize=(6, 4.4))
    sc = ax.scatter(comp[idx, 0], comp[idx, 1], c=d["pm2_5"].to_numpy()[idx],
                    cmap=AZULES, vmin=0, vmax=40, s=5, alpha=0.6, linewidths=0)
    fig.colorbar(sc, ax=ax, label=ETIQUETAS["pm2_5"], shrink=0.8)
    # cargas como flechas
    desfase = {"pm2_5": (0, 0.45), "pm10": (0, -0.45)}
    for var_name, (x, y) in zip(MEDIDAS, pca.components_.T):
        dx, dy = desfase.get(var_name, (0, 0))
        ax.arrow(0, 0, x * 4, y * 4, color=TINTA, width=0.02, head_width=0.18,
                 length_includes_head=True)
        ax.text(x * 4.6 + dx, y * 4.6 + dy, ETIQUETAS[var_name].split(" (")[0], fontsize=8,
                color=TINTA, ha="center", va="center")
    ax.set(xlabel=f"PC1 ({var[0]:.1f} %)", ylabel=f"PC2 ({var[1]:.1f} %)",
           title="PCA de las mediciones estandarizadas")
    _guardar(fig, "fig_pca.png", salida)


# ---------------------------------------------- distribuciones por variable
NOMBRES_VAR = {"temperature": "temperatura", "humidity": "humedad", "pressure": "presión",
               "pm2_5": "PM2.5", "pm10": "PM10"}


def fig_distribuciones(df: pd.DataFrame, salida: Path) -> list[Path]:
    """Por cada medición, un histograma y un diagrama de caja en archivos separados (10 figuras).

    Reproduce la sección de distribuciones de ``notebooks/2.02-css-EDA.ipynb`` (40 intervalos)
    sobre el conjunto tidy. Escribe ``fig_hist_<variable>.png`` y ``fig_box_<variable>.png``.
    """
    rutas = []
    for col in MEDIDAS:
        s = df[col].dropna()
        q1, med, q3 = s.quantile([0.25, 0.5, 0.75])
        ric = q3 - q1
        atipicos = int(((s < q1 - 1.5 * ric) | (s > q3 + 1.5 * ric)).sum())
        resumen = (f"n = {len(s):,} · mediana = {med:.1f} · RIC = {q1:.1f}–{q3:.1f}"
                   + (f" · faltantes = {df[col].isna().sum():,}" if df[col].isna().any() else ""))

        # Histograma
        fig, ax = plt.subplots(figsize=(6.4, 3.8))
        ax.hist(s, bins=40, color=AZUL, edgecolor="white", linewidth=0.4)
        ax.axvline(med, color=AZUL_OSCURO, lw=1.6, ls="--")
        ax.annotate(f"mediana {med:.1f}", (med, 1), xycoords=("data", "axes fraction"), xytext=(4, -4),
                    textcoords="offset points", ha="left", va="top", fontsize=8, color=AZUL_OSCURO)
        ax.yaxis.set_major_formatter(plt.matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        # Versión ligera: sin etiqueta del eje Y ni resumen al pie (el resumen va en el diagrama de caja)
        ax.set(title=f"Distribución de {NOMBRES_VAR[col]}", xlabel=ETIQUETAS[col], ylabel="")
        ax.grid(axis="x", visible=False)
        rutas.append(salida / f"fig_hist_{col}.png")
        _guardar(fig, rutas[-1].name, salida)

        # Diagrama de caja (bigotes a 1.5 × RIC, como la regla IQR de 1.04)
        fig, ax = plt.subplots(figsize=(6.4, 2.6))
        ax.boxplot(s, vert=False, widths=0.5, patch_artist=True,
                   boxprops={"facecolor": "#b7d3f6", "edgecolor": TINTA_2},
                   medianprops={"color": AZUL_OSCURO, "lw": 2}, whiskerprops={"color": TINTA_2},
                   capprops={"color": TINTA_2},
                   flierprops={"marker": "o", "markersize": 2.5, "alpha": 0.25, "markerfacecolor": AZUL,
                               "markeredgecolor": "none"})
        ax.set_yticks([])
        ax.set(title=f"Diagrama de caja de {NOMBRES_VAR[col]}", xlabel=ETIQUETAS[col])
        ax.text(1, -0.36, f"{resumen} · fuera de 1.5 × RIC = {atipicos:,} ({100 * atipicos / len(s):.1f} %)",
                transform=ax.transAxes, ha="right", fontsize=7.5, color=TINTA_2)
        ax.grid(axis="y", visible=False)
        rutas.append(salida / f"fig_box_{col}.png")
        _guardar(fig, rutas[-1].name, salida)
    return rutas


# ------------------------------------------------- figuras de la presentación
def fig_temperatura_pm25(df: pd.DataFrame, salida: Path) -> None:
    """PM2.5 por rango de temperatura (mediana y rango intercuartílico); versión legible del diagrama de
    dispersión de la libreta 2.02. Solo rangos con al menos 1,000 horas."""
    t = df.dropna(subset=["temperature", "pm2_5"])
    rangos = pd.cut(t["temperature"], np.arange(0, 51, 5))
    g = t.groupby(rangos, observed=True)["pm2_5"]
    tabla = pd.DataFrame({"mediana": g.median(), "q1": g.quantile(0.25), "q3": g.quantile(0.75), "n": g.size()})
    tabla = tabla[tabla["n"] >= 1000]
    centros = [iv.mid for iv in tabla.index]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.fill_between(centros, tabla["q1"], tabla["q3"], color=AZUL, alpha=0.15, lw=0, label="Rango intercuartílico")
    ax.plot(centros, tabla["mediana"], color=AZUL, lw=2.4, marker="o", ms=5, label="Mediana")
    for c, v in zip(centros, tabla["mediana"]):
        ax.annotate(f"{v:.1f}", (c, v), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8,
                    color=TINTA)
    ax.set_xticks(centros, [f"{iv.left:.0f}-{iv.right:.0f}" for iv in tabla.index], rotation=0, fontsize=8)
    ax.set(xlabel="Temperatura (°C)", ylabel=ETIQUETAS["pm2_5"], title="Más frío, más partículas finas")
    ax.set_ylim(0, tabla["q3"].max() * 1.12)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    _guardar(fig, "fig_temperatura_pm25.png", salida)


def exceso_por_nodo(df: pd.DataFrame) -> pd.DataFrame:
    """Mediana del % de PM2.5 de cada nodo sobre la mediana de la ciudad a la misma hora.

    Solo nodos con sensor anterior (los nuevos reportan enteros y miden más alto) y sin series
    duplicadas. Una hora cuenta si hay al menos 3 nodos activos.
    """
    d = df.dropna(subset=["pm2_5"])
    enteros = d.groupby("node")["pm2_5"].apply(lambda s: (s == s.round()).mean() * 100)
    # De cada par duplicado se conserva el nodo más antiguo: la copia aparece cuando entra el nuevo
    # (Deportivo Nacameri repite a La Manga desde dic-2025; La Manga mide desde 2022)
    inicio = d.groupby("node")["Time"].min()
    duplicados = series_duplicadas(df)
    nuevos_dup = {n for n in duplicados if inicio[n] > inicio[list(duplicados)].min()}
    excluir = set(enteros[enteros > 95].index) | nuevos_dup | {"Bahia Kino Cobach|UABC"}
    d = d[~d["node"].isin(excluir)]
    ciudad = d.groupby("Time")["pm2_5"].median()
    activos = d.groupby("Time")["node"].nunique()
    d = d.assign(ciudad=d["Time"].map(ciudad), activos=d["Time"].map(activos))
    d = d[(d["activos"] >= 3) & (d["ciudad"] > 0)]
    d["exceso"] = 100 * (d["pm2_5"] / d["ciudad"] - 1)
    tabla = d.groupby("node").agg(exceso=("exceso", "median"), horas=("exceso", "size"),
                                  latitude=("latitude", "median"), longitude=("longitude", "median"))
    otros = df[df["node"].isin(excluir - {"Bahia Kino Cobach|UABC"})].groupby("node")[["latitude", "longitude"]].median()
    return tabla, otros


def fig_nodos_mapa(df: pd.DataFrame, salida: Path) -> None:
    """Mapa de los nodos: PM2.5 de cada sensor frente a la ciudad a la misma hora."""
    tabla, otros = exceso_por_nodo(df)
    logger.info("Exceso de PM2.5 por nodo frente a la ciudad:\n" + tabla.sort_values("exceso").round(1).to_string())
    lim = 40
    norm = plt.Normalize(-lim, lim)
    cmap = LinearSegmentedColormap.from_list("div", ["#1c5cab", "#9ec5f4", "#e4e3de", "#f6a47f", "#b8461b"])
    halo = [pe.withStroke(linewidth=3, foreground="white")]
    ancho, alto = 10.0, 5.6
    todos = pd.concat([tabla[["latitude", "longitude"]], otros])
    pad = 0.008
    lat_min, lat_max = todos.latitude.min() - pad, todos.latitude.max() + pad
    lon_span = (ancho / alto) * (lat_max - lat_min) / math.cos(math.radians((lat_min + lat_max) / 2))
    lon_c = (todos.longitude.min() + todos.longitude.max()) / 2
    img, a_px, (cx0, cy0, cx1, cy1) = mapa_base(lat_min, lat_max, lon_c - lon_span / 2, lon_c + lon_span / 2)

    fig = plt.figure(figsize=(ancho, alto))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(img, alpha=0.95)
    ax.set_xlim(cx0, cx1)
    ax.set_ylim(cy1, cy0)
    ax.set_axis_off()

    for nodo, f in otros.iterrows():
        x, y = a_px(f["latitude"], f["longitude"])
        ax.scatter(x, y, s=60, facecolor="white", edgecolor="#8f8e89", lw=1.3, zorder=3)
    etiquetas = {"Palma Dorada": (-13, 4, "right"), "Cobach California": (-13, -6, "right"),
                 "Camino Nuevo La Choya": (-13, -10, "right"), "Villas del Real": (-13, 2, "right"),
                 "Pueblitos": (13, 2, "left"), "Dunas": (13, 2, "left"), "La Manga": (-13, 2, "right"),
                 "Panteon Yanez": (13, 2, "left"), "UES": (13, 2, "left"), "Cobach Reforma": (-13, 2, "right"),
                 "Milla Unison": (-13, 2, "right"), "Paseo San Angel": (-13, -2, "right"),
                 "Carcamo": (13, 2, "left"), "Cuauhtemoc": (-13, 2, "right"),
                 "Milla Sur-Ecologico": (13, -6, "left"), "Parque Industrial": (13, 2, "left")}
    for nodo, f in tabla.iterrows():
        x, y = a_px(f["latitude"], f["longitude"])
        v = f["exceso"]
        ax.scatter(x, y, s=260, facecolor=cmap(norm(np.clip(v, -lim, lim))), edgecolor="white", lw=1.8, zorder=5)
        dx, dy, ha = etiquetas.get(nodo, (13, 2, "left"))
        ax.annotate(nombre(nodo), (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=9, color=TINTA,
                    ha=ha, va="center", path_effects=halo, zorder=6)
        ax.annotate(f"{v:+.0f} %", (x, y), xytext=(dx, dy - 11), textcoords="offset points", fontsize=9.5,
                    fontweight="bold", color=TINTA, ha=ha, va="center", path_effects=halo, zorder=6)

    ax.text(0.015, 0.975, "PM2.5 de cada sensor\nfrente a la ciudad", transform=ax.transAxes, fontsize=12,
            fontweight="bold", color=TINTA, va="top", ha="left", path_effects=halo)
    ax.text(0.015, 0.855, "Mediana de la diferencia con la mediana\nde la ciudad a la misma hora, 2022-2026",
            transform=ax.transAxes, fontsize=8.5, color=TINTA_2, va="top", ha="left", path_effects=halo)
    marcas = [Line2D([], [], marker="o", ls="", ms=11, mfc=cmap(0.9), mec="white", label="Más que la ciudad"),
              Line2D([], [], marker="o", ls="", ms=11, mfc=cmap(0.1), mec="white", label="Menos que la ciudad"),
              Line2D([], [], marker="o", ls="", ms=7, mfc="white", mec="#8f8e89",
                     label="Sensor nuevo o serie\nduplicada (no comparable)")]
    ax.legend(handles=marcas, loc="lower left", bbox_to_anchor=(0.008, 0.02), fontsize=8.5, frameon=True,
              framealpha=0.93, edgecolor="#d6d5d0", borderpad=0.8, labelspacing=0.7)
    cax = ax.inset_axes([0.93, 0.22, 0.018, 0.6])
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=norm), cax=cax, extend="both")
    cb.set_ticks([-40, -20, 0, 20, 40], labels=["−40 %", "−20 %", "0 %", "+20 %", "+40 %"])
    cb.ax.tick_params(labelsize=8.5)
    cb.outline.set_edgecolor("#d6d5d0")
    ax.text(0.995, 0.008, "Teselas © Esri · Datos: REMAH", transform=ax.transAxes, fontsize=7, color=TINTA_2,
            ha="right", va="bottom")
    _guardar(fig, "fig_nodos_mapa.png", salida)


@app.command()
def main(salida: Path = FIGURES_DIR) -> None:
    """Genera todas las figuras del reporte de la fase 2."""
    salida.mkdir(parents=True, exist_ok=True)
    _estilo()
    df = cargar_tidy()
    crudo = cargar_crudo()
    fig_hallazgo_principal(df, salida)
    fig_presion_faltante(df, salida)
    fig_boxplots_crudos(crudo, salida)
    fig_isolation_forest(crudo, salida)
    fig_ciclo_diario(df, salida)
    fig_serie_diaria(df, salida)
    fig_spearman(df, salida)
    fig_pca(df, salida)
    fig_distribuciones(df, salida)
    fig_temperatura_pm25(df, salida)
    fig_nodos_mapa(df, salida)
    generar_casos(df, salida)
    logger.success(f"Figuras en {salida}")


if __name__ == "__main__":
    app()
