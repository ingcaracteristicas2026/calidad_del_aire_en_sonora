"""Simulación aproximada de la nube de humo de un incendio con el viento por minuto de la RUOA.

    from src.humo import viento_minuto, simular
    viento = viento_minuto("2026-02-12")
    sim = simular(viento, coord=(29.067461, -110.965210), inicio="2026-02-12 03:30", duracion_h=3)

Modelo (deliberadamente sencillo; **no** calcula concentraciones):

1. **Bocanadas (puffs).** Mientras dura el incendio se suelta una bocanada cada ``PASO_EMISION_MIN`` minutos. Cada
   minuto, el viento de la RUOA la mueve (rapidez × 60 s, hacia ``dirección + 180°``). Se supone que el viento de la
   estación vale para toda la ciudad.
2. **Extensión de la nube.** Cada bocanada es una mancha gaussiana; su región del 95 % es un círculo de radio
   ``2.448 σ``. σ crece con la distancia recorrida según las curvas urbanas de Briggs (1973) y la clase de estabilidad
   de Pasquill-Turner de cada hora (rapidez del viento y altura del sol). Cuando la clase cambia, se usa la distancia
   virtual que da el mismo σ (método habitual en modelos de puffs). Con calma se usa 0.5 m/s para que la nube siga
   abriéndose.
   **Dilución:** con las curvas verticales de Briggs (σz, con tope de ``SIGMA_Z_MAX_M``) se sigue la concentración
   relativa de cada bocanada, proporcional a 1 / (σy² σz). Una bocanada deja de dibujarse cuando queda
   ``1 / UMBRAL_DILUCION`` veces más diluida que a 500 m del incendio en atmósfera neutra (clase D); si no, el humo de
   hace muchas horas, ya imperceptible, seguiría cubriendo la ciudad.
3. **Incertidumbre.** Un ensamble de ``N_MIEMBROS`` simulaciones perturba la dirección (proceso AR(1), τ = 30 min,
   desviación igual a la variabilidad medida del viento en esa hora, σθ, con piso de 10°) y la rapidez (factor
   lognormal, σ = 0.3, mismo τ). El miembro 0 no se perturba: es la nube "central". Para cada punto se calcula la
   probabilidad de humo: la fracción de simulaciones en que cae dentro de la región del 95 % de alguna bocanada.

Reloj: los archivos ``RUOA_erno_2026_*`` están en UTC−7 (verificado con el mediodía solar). El tramo por minuto de
2025 del archivo completo viene 1 h atrasado; se corrige igual que en ``1.05-css-procesamiento-ruoa.ipynb``.
"""

from __future__ import annotations

import math

from contourpy import contour_generator
import numpy as np
import pandas as pd
from shapely.geometry import Polygon

from src.config import RAW_DATA_DIR

RUOA_DIR = RAW_DATA_DIR / "calidad_del_aire" / "REMAH calidad del aire dataset"
ESTACION_RUOA = (29.0814, -110.9706)  # encabezado de los archivos RUOA_erno_2026_* (Universidad de Sonora)
DESFASE_MINUTOS_2025 = pd.Timedelta(hours=1)

PASO_EMISION_MIN = 10
N_MIEMBROS = 100
TAU_MIN = 30
SIGMA_DIR_MIN = 10.0     # grados: piso de la incertidumbre de dirección (representatividad de una sola estación)
SIGMA_RAPIDEZ_LN = 0.3   # desviación del logaritmo del factor de rapidez
SIGMA_INICIAL_M = 50.0   # tamaño inicial de la bocanada (el edificio en llamas)
CALMA_MS = 0.5
K95 = math.sqrt(-2 * math.log(0.05))  # 2.448: radio (en σ) que encierra el 95 % de una gaussiana circular
MALLA_KM = 8.0
MALLA_N = 121            # celdas de ~133 m
NIVELES = (0.05, 0.5)    # probabilidad de humo: ≥ 5 % (envolvente del 95 %) y ≥ 50 % (lo más probable)

SIGMA_Z_MAX_M = 1000.0   # tope de la dispersión vertical (capa de mezcla típica)
UMBRAL_DILUCION = 0.01   # fracción de la concentración relativa de referencia por debajo de la cual se deja de dibujar

# Briggs (1973), condiciones urbanas, x en m
BRIGGS_URBANO = {"A": 0.32, "B": 0.32, "C": 0.22, "D": 0.16, "E": 0.11, "F": 0.11}  # σy = k·x·(1 + 0.0004x)^(-1/2)


# --------------------------------------------------------------------------------------------- viento
def _leer_2026(mes: int) -> pd.DataFrame:
    ruta = RUOA_DIR / "RUOA Meteorología 2026" / f"RUOA_erno_2026_{mes:02d}.csv"
    d = pd.read_csv(ruta, skiprows=[0, 1, 2, 3, 4, 5, 7], encoding="latin-1", parse_dates=["TIMESTAMP"])
    return d.rename(columns={"TIMESTAMP": "Time", "WSpeed_Avg": "ws", "WDir_Avg": "wd"})[["Time", "ws", "wd"]]


def _leer_2025() -> pd.DataFrame:
    d = pd.read_csv(RUOA_DIR / "ruoa_complete_seasons_2022-2025.csv", parse_dates=["Time"])
    d = d[d["Time"] >= "2025-10-01"].rename(columns={"Windspeed_Avg": "ws", "WindDirection_Avg": "wd"})
    return d.assign(Time=d["Time"] + DESFASE_MINUTOS_2025)[["Time", "ws", "wd"]]


def viento_minuto(fecha) -> pd.DataFrame:
    """Viento por minuto de la RUOA para un día (hora local, UTC−7), con el reloj corregido."""
    dia = pd.Timestamp(fecha).normalize()
    if dia >= pd.Timestamp("2026-01-01"):
        d = _leer_2026(dia.month)
    elif dia >= pd.Timestamp("2025-10-01"):
        d = _leer_2025()
    else:
        raise ValueError("La RUOA solo tiene datos por minuto desde 2025-10-01")
    d = d[(d["Time"] >= dia) & (d["Time"] < dia + pd.Timedelta(days=1))].set_index("Time").sort_index()
    d.loc[(d["ws"] < 0) | (d["ws"] > 40), "ws"] = np.nan
    d.loc[(d["wd"] < 0) | (d["wd"] > 360), "wd"] = np.nan
    minutos = pd.date_range(dia, periods=24 * 60, freq="min")
    d = d.reindex(minutos).interpolate(limit=10)  # huecos de hasta 10 min
    d.index.name = "Time"
    return d


def _sigma_yamartino(direcciones) -> float:
    r = np.radians(np.asarray(direcciones, dtype=float))
    r = r[~np.isnan(r)]
    if len(r) < 10:
        return np.nan
    e = math.sqrt(max(0.0, 1 - (np.sin(r).mean() ** 2 + np.cos(r).mean() ** 2)))
    return math.degrees(math.asin(min(e, 1.0)) * (1 + 0.1547 * e ** 3))


def elevacion_sol(t: pd.DatetimeIndex, lat=ESTACION_RUOA[0], lon=ESTACION_RUOA[1], utc=-7) -> np.ndarray:
    """Altura del sol (grados) con las fórmulas aproximadas de NOAA."""
    g = 2 * np.pi / 365 * (t.dayofyear - 1 + (t.hour - 12) / 24)
    eot = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g)
                    - 0.040849 * np.sin(2 * g))
    decl = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g)
            + 0.000907 * np.sin(2 * g) - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    minutos = t.hour * 60 + t.minute + eot + 4 * lon - 60 * utc
    ha = np.radians(minutos / 4 - 180)
    la = np.radians(lat)
    return np.degrees(np.arcsin(np.sin(la) * np.sin(decl) + np.cos(la) * np.cos(decl) * np.cos(ha)))


def clase_pasquill(ws: float, elev: float) -> str:
    """Clase de estabilidad de Pasquill-Turner (cielo despejado, como es habitual en Hermosillo)."""
    if np.isnan(ws):
        return "D"
    if elev > 15:  # día: insolación fuerte (> 60°), moderada (35-60°) o ligera (15-35°)
        fila = 0 if ws < 2 else 1 if ws < 3 else 2 if ws < 5 else 3 if ws < 6 else 4
        tabla = {"fuerte": "A A B C C", "moderada": "A B B C D", "ligera": "B C C D D"}
        ins = "fuerte" if elev > 60 else "moderada" if elev > 35 else "ligera"
        return tabla[ins].split()[fila]
    if elev > 0:  # amanecer y atardecer
        return "D"
    return "F" if ws < 3 else "E" if ws < 5 else "D"  # noche despejada


def horas_viento(viento: pd.DataFrame) -> pd.DataFrame:
    """Resumen horario: rapidez, σθ (variabilidad de la dirección), altura del sol y clase de estabilidad."""
    sig15 = viento["wd"].resample("15min").apply(_sigma_yamartino)
    h = pd.DataFrame({
        "ws": viento["ws"].resample("h").mean(),
        "sigma_theta": np.sqrt((sig15 ** 2).resample("h").mean()),
    })
    centro = h.index + pd.Timedelta(minutes=30)
    h["elev_sol"] = elevacion_sol(centro)
    h["clase"] = [clase_pasquill(w, e) for w, e in zip(h["ws"], h["elev_sol"])]
    h["sigma_dir"] = h["sigma_theta"].fillna(SIGMA_DIR_MIN).clip(lower=SIGMA_DIR_MIN)
    return h


# --------------------------------------------------------------------------------------------- dispersión
_X = np.concatenate([[0.0], np.geomspace(1, 200_000, 2000)])


def _sigma_y(clase: str, x):
    return BRIGGS_URBANO[clase] * x / np.sqrt(1 + 0.0004 * x)


def _sigma_z(clase: str, x):
    if clase in "AB":
        return 0.24 * x * np.sqrt(1 + 0.001 * x)
    if clase == "C":
        return 0.20 * x
    if clase == "D":
        return 0.14 * x / np.sqrt(1 + 0.0003 * x)
    return 0.08 * x / np.sqrt(1 + 0.0015 * x)


_TABLAS_Y = {c: _sigma_y(c, _X) for c in BRIGGS_URBANO}
_TABLAS_Z = {c: _sigma_z(c, _X) for c in BRIGGS_URBANO}
_REFERENCIA = 1 / (_sigma_y("D", 500.0) ** 2 * _sigma_z("D", 500.0))  # concentración relativa a 500 m, clase D


def _avanzar(sigma, tabla, dx):
    """σ tras recorrer dx metros con la curva `tabla` (método de la distancia virtual)."""
    xv = np.interp(sigma, tabla, _X)
    return np.interp(xv + dx, _X, tabla)


# --------------------------------------------------------------------------------------------- simulación
def _ar1(rng, n_pasos, n_miembros, tau):
    """Ruido AR(1) estándar (varianza 1) con tiempo de correlación tau (en pasos)."""
    phi = math.exp(-1 / tau)
    z = np.empty((n_pasos, n_miembros))
    z[0] = rng.standard_normal(n_miembros)
    e = rng.standard_normal((n_pasos, n_miembros)) * math.sqrt(1 - phi ** 2)
    for k in range(1, n_pasos):
        z[k] = phi * z[k - 1] + e[k]
    return z


def simular(viento: pd.DataFrame, coord, inicio, duracion_h: float, puntos: dict | None = None,
            paso_cuadro_min: int = 10, n_miembros: int = N_MIEMBROS, semilla: int = 42) -> dict:
    """Simula la nube del incendio en `coord` desde `inicio` durante `duracion_h` horas.

    Devuelve los campos de probabilidad en cuadros cada `paso_cuadro_min` minutos (hasta el fin del día), la nube
    central (miembro 0), la probabilidad en `puntos` ({nombre: (lat, lon)}) y el resumen horario del viento.
    """
    rng = np.random.default_rng(semilla)
    inicio = pd.Timestamp(inicio)
    dia = inicio.normalize()
    h = horas_viento(viento)
    t = viento.index[viento.index >= inicio.floor("min")]
    n_t = len(t)
    hora = t.hour.to_numpy()

    # Perturbaciones del ensamble (miembro 0 sin perturbar)
    sig_dir = h["sigma_dir"].to_numpy()[hora][:, None]
    ddir = _ar1(rng, n_t, n_miembros, TAU_MIN) * sig_dir
    frap = np.exp(_ar1(rng, n_t, n_miembros, TAU_MIN) * SIGMA_RAPIDEZ_LN - SIGMA_RAPIDEZ_LN ** 2 / 2)
    ddir[:, 0], frap[:, 0] = 0.0, 1.0

    ws = viento["ws"].reindex(t).to_numpy()[:, None] * frap
    hacia = np.radians(viento["wd"].reindex(t).to_numpy()[:, None] + 180 + ddir)
    ws = np.nan_to_num(ws, nan=0.0)
    u, v = ws * np.sin(hacia), ws * np.cos(hacia)  # m/s hacia el este y el norte
    clases_t = h["clase"].to_numpy()[hora]

    # Bocanadas
    emisiones = pd.date_range(inicio, inicio + pd.Timedelta(hours=duracion_h), freq=f"{PASO_EMISION_MIN}min",
                              inclusive="left")
    k_emision = np.searchsorted(t, emisiones)
    n_p = len(emisiones)
    x = np.zeros((n_miembros, n_p))
    y = np.zeros((n_miembros, n_p))
    sigma = np.full((n_miembros, n_p), SIGMA_INICIAL_M)
    sigma_z = np.full((n_miembros, n_p), SIGMA_INICIAL_M)

    # Malla local (m) centrada en el incendio y conversión a lat/lon
    eje = np.linspace(-MALLA_KM * 1000, MALLA_KM * 1000, MALLA_N)
    lat0, lon0 = coord
    m_lat, m_lon = 111_320.0, 111_320.0 * math.cos(math.radians(lat0))
    puntos = puntos or {}
    pxy = {n: ((lon - lon0) * m_lon, (lat - lat0) * m_lat) for n, (lat, lon) in puntos.items()}

    cuadros, prob_puntos = [], []
    tiempos_cuadro = pd.date_range(dia, dia + pd.Timedelta(days=1), freq=f"{paso_cuadro_min}min", inclusive="left")
    idx_cuadro = {tc: i for i, tc in enumerate(tiempos_cuadro)}
    for k in range(n_t):
        activos = k_emision <= k  # bocanadas ya emitidas (la del minuto k sale en el centro del incendio)
        tk = t[k]
        if tk in idx_cuadro and activos.any():
            vivo = (1 / (sigma ** 2 * sigma_z)) >= UMBRAL_DILUCION * _REFERENCIA
            r95 = np.where(vivo, K95 * sigma, -1.0)[:, activos]   # radio negativo: la bocanada ya no cuenta
            xa, ya = x[:, activos], y[:, activos]
            dx2 = (eje[None, None, :] - xa[..., None]) ** 2
            dy2 = (eje[None, None, :] - ya[..., None]) ** 2
            dentro = np.zeros((n_miembros, MALLA_N, MALLA_N), dtype=bool)
            for j in range(xa.shape[1]):
                dentro |= (dy2[:, j, :, None] + dx2[:, j, None, :]) <= (r95[:, j] ** 2)[:, None, None]
            prob = dentro.mean(axis=0)
            cuadros.append({"Time": tk, "prob": prob, "central": dentro[0],
                            "bocanadas_vivas": int(vivo[0, activos].sum())})
            fila = {"Time": tk}
            for n, (px, py) in pxy.items():
                d2 = (xa - px) ** 2 + (ya - py) ** 2
                fila[n] = float((d2 <= r95 ** 2).any(axis=1).mean())
            prob_puntos.append(fila)
        # Mover las bocanadas durante el minuto k (el viento de ese minuto)
        if activos.any():
            dx_paso = np.maximum(ws[k], CALMA_MS)[:, None] * 60 * np.ones((1, n_p))
            mov = np.broadcast_to(activos[None, :], sigma.shape)
            x += np.where(mov, u[k][:, None] * 60, 0)
            y += np.where(mov, v[k][:, None] * 60, 0)
            c = clases_t[k]
            sigma = np.where(mov, _avanzar(sigma, _TABLAS_Y[c], dx_paso), sigma)
            sigma_z = np.where(mov, np.minimum(_avanzar(sigma_z, _TABLAS_Z[c], dx_paso), SIGMA_Z_MAX_M), sigma_z)

    return {"cuadros": cuadros, "eje_m": eje, "coord": coord, "m_lat": m_lat, "m_lon": m_lon,
            "prob_puntos": pd.DataFrame(prob_puntos).set_index("Time") if prob_puntos else pd.DataFrame(),
            "horas": h, "emisiones": emisiones, "n_miembros": n_miembros}


# --------------------------------------------------------------------------------------------- contornos
def contornos(sim: dict, campo, nivel: float, tolerancia_m: float = 40) -> list:
    """Polígonos [lat, lon] (formato multipolígono de Leaflet) donde `campo` ≥ `nivel`."""
    eje = sim["eje_m"]
    z = np.pad(np.asarray(campo, dtype=float), 1)  # borde en cero: contornos siempre cerrados
    paso = eje[1] - eje[0]
    ejep = np.concatenate([[eje[0] - paso], eje, [eje[-1] + paso]])
    if z.max() < nivel:
        return []
    segmentos = contour_generator(ejep, ejep, z).lines(nivel)   # filas = y (norte), columnas = x (este)
    lat0, lon0 = sim["coord"]
    poligonos = []
    for seg in segmentos:
        if len(seg) < 4:
            continue
        p = Polygon(seg).simplify(tolerancia_m)
        if p.is_empty or p.area < paso ** 2:
            continue
        anillo = [[round(lat0 + yy / sim["m_lat"], 5), round(lon0 + xx / sim["m_lon"], 5)]
                  for xx, yy in p.exterior.coords]
        poligonos.append([anillo])
    return poligonos
