"""Figuras del reporte de la fase 2 (EDA).

Genera los PNG que usa ``reports/fase-2/reporte-fase-2/reporte_fase_2.tex`` en ``reports/figures/``, incluidas las
figuras de los casos de estudio de incendios (``src/casos.py``).

    python -m src.plots            # o: make figures

Las figuras de datos faltantes y outliers reproducen los pasos de
``notebooks/1.04-css-procesamiento-remah.ipynb`` sobre el archivo crudo de la
REMAH; el resto usa el conjunto tidy ``calidad_aire_hmo_tidy.csv``.
"""

from pathlib import Path

from loguru import logger
import matplotlib.dates as mdates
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


def fig_presion_faltante(crudo: pd.DataFrame, salida: Path) -> None:
    d = crudo.assign(mes=crudo.Time.dt.to_period("M"))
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


@app.command()
def main(salida: Path = FIGURES_DIR) -> None:
    """Genera todas las figuras del reporte de la fase 2."""
    salida.mkdir(parents=True, exist_ok=True)
    _estilo()
    df = cargar_tidy()
    crudo = cargar_crudo()
    fig_hallazgo_principal(df, salida)
    fig_presion_faltante(crudo, salida)
    fig_boxplots_crudos(crudo, salida)
    fig_isolation_forest(crudo, salida)
    fig_ciclo_diario(df, salida)
    fig_serie_diaria(df, salida)
    fig_spearman(df, salida)
    fig_pca(df, salida)
    generar_casos(df, salida)
    logger.success(f"Figuras en {salida}")


if __name__ == "__main__":
    app()
