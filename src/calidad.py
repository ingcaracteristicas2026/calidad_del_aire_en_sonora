"""Reglas sencillas de calidad de datos.

Cada regla devuelve una máscara booleana con las filas que la **incumplen**. El resultado
se guarda en ``reports/calidad_<dataset>.csv`` con el número y porcentaje de filas que
fallan cada regla. Las reglas marcadas como críticas detienen el proceso si fallan.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from loguru import logger
import pandas as pd
from pydantic import BaseModel, Field, ValidationError

from src.config import PROJ_ROOT, REPORTS_DIR

# ---------------------------------------------------------------------------
# Modelo de un registro (validación por fila con pydantic)
# ---------------------------------------------------------------------------


class RegistroCalidadAire(BaseModel):
    """Límites aproximados del estado de Sonora.

    Fuente: INEGI, https://en.www.inegi.org.mx/contenidos/app/areasgeograficas/resumen/resumen_26.pdf
    """

    longitud: float = Field(ge=-116, le=-108)
    latitud: float = Field(ge=26, le=33)
    fecha_hora: datetime


def validar_registros(df: pd.DataFrame, modelo: type[BaseModel]) -> pd.DataFrame:
    """Valida cada fila con ``modelo`` y regresa el detalle de los errores.

    Se usa sobre una muestra o sobre los registros sospechosos, porque recorrer fila por
    fila es lento; las reglas vectorizadas de ``evaluar`` cubren el conjunto completo.
    """
    campos = list(modelo.model_fields)
    errores = []
    for indice, fila in df[campos].iterrows():
        try:
            modelo(**fila.to_dict())
        except ValidationError as e:
            for error in e.errors():
                errores.append(
                    {
                        "indice": indice,
                        "campo": error["loc"][0],
                        "valor": error["input"],
                        "tipo_error": error["type"],
                        "mensaje": error["msg"],
                    }
                )
    return pd.DataFrame(errores, columns=["indice", "campo", "valor", "tipo_error", "mensaje"])


# ---------------------------------------------------------------------------
# Reglas vectorizadas
# ---------------------------------------------------------------------------


@dataclass
class Regla:
    nombre: str
    descripcion: str
    falla: Callable[[pd.DataFrame], pd.Series]
    critica: bool = False


def fuera_de_rango(columna: str, minimo=None, maximo=None) -> Callable:
    def falla(df):
        serie = df[columna]
        mascara = serie.isna()
        if minimo is not None:
            mascara |= serie < minimo
        if maximo is not None:
            mascara |= serie > maximo
        return mascara

    return falla


def evaluar(df: pd.DataFrame, reglas: list[Regla], nombre_dataset: str) -> pd.DataFrame:
    """Aplica las reglas, guarda el reporte y lanza error si falla alguna crítica."""
    filas = []
    for regla in reglas:
        n = int(regla.falla(df).sum())
        filas.append(
            {
                "regla": regla.nombre,
                "descripcion": regla.descripcion,
                "critica": regla.critica,
                "filas_que_fallan": n,
                "porcentaje": round(100 * n / max(len(df), 1), 4),
            }
        )
    reporte = pd.DataFrame(filas)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ruta = REPORTS_DIR / f"calidad_{nombre_dataset}.csv"
    reporte.to_csv(ruta, index=False)
    logger.info(f"Reporte de calidad: {ruta.relative_to(PROJ_ROOT)}")

    for r in reporte.itertuples():
        if r.filas_que_fallan == 0:
            logger.info(f"  OK    {r.regla}")
        elif r.critica:
            logger.error(f"  FALLA {r.regla}: {r.filas_que_fallan} filas ({r.porcentaje}%)")
        else:
            logger.warning(f"  AVISO {r.regla}: {r.filas_que_fallan} filas ({r.porcentaje}%)")

    criticas = reporte[reporte["critica"] & (reporte["filas_que_fallan"] > 0)]
    if not criticas.empty:
        raise ValueError(f"Fallaron reglas críticas de calidad: {list(criticas['regla'])}")
    return reporte


# ---------------------------------------------------------------------------
# Reglas por conjunto de datos
# ---------------------------------------------------------------------------

MUNICIPIOS_CALIDAD_AIRE = {
    "Agua Prieta",
    "Alamos",
    "Bacum",
    "Cajeme",
    "Cananea",
    "Empalme",
    "Guaymas",
    "Hermosillo",
    "Huatabampo",
    "Naco",
    "Navojoa",
}

CONTAMINANTES = [
    "cov_ppm",
    "so2_ppm",
    "co_ppm",
    "o3_no2_ppm",
    "pm1_0",
    "pm2_5",
    "pm10",
    "hidrocarburos_inflamables_pct",
    "co2_ppm",
]


def reglas_calidad_aire() -> list[Regla]:
    reglas = [
        Regla(
            "fecha_valida",
            "fecha_hora no nula y dentro de 2024-01-01 a 2025-12-31",
            lambda df: df["fecha_hora"].isna()
            | (df["fecha_hora"] < pd.Timestamp("2024-01-01", tz="America/Hermosillo"))
            | (df["fecha_hora"] > pd.Timestamp("2025-12-31 23:59:59", tz="America/Hermosillo")),
            critica=True,
        ),
        Regla(
            "longitud_en_sonora",
            "longitud entre -116 y -108 grados",
            fuera_de_rango("longitud", -116, -108),
            critica=True,
        ),
        Regla(
            "latitud_en_sonora",
            "latitud entre 26 y 33 grados",
            fuera_de_rango("latitud", 26, 33),
            critica=True,
        ),
        Regla(
            "municipio_en_catalogo",
            "municipio dentro de los 11 municipios con recorridos",
            lambda df: ~df["municipio"].isin(MUNICIPIOS_CALIDAD_AIRE),
            critica=True,
        ),
        Regla(
            "sin_duplicados",
            "sin repetir (id_recorrido, fecha_hora)",
            lambda df: df.duplicated(["id_recorrido", "fecha_hora"]),
        ),
        Regla(
            "humedad_valida",
            "humedad_pct entre 0 y 100",
            fuera_de_rango("humedad_pct", 0, 100),
        ),
        Regla(
            "temperatura_plausible",
            "temperatura_c entre -10 y 60",
            fuera_de_rango("temperatura_c", -10, 60),
        ),
        Regla(
            "pm_ordenadas",
            "pm1_0 <= pm2_5 <= pm10 (por definición)",
            lambda df: (df["pm1_0"] > df["pm2_5"]) | (df["pm2_5"] > df["pm10"]),
        ),
    ]
    reglas += [
        Regla(f"{c}_no_negativo", f"{c} >= 0 y no nulo", fuera_de_rango(c, minimo=0))
        for c in CONTAMINANTES
    ]
    return reglas
