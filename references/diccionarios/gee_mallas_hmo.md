# Diccionario de datos: `gee_mallas_hmo.csv`

**Mallas de satélite y viento alrededor de Hermosillo (promedios por año y por temporada)**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/gee_mallas_hmo.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` |
| Fuente | Google Earth Engine (<https://earthengine.google.com/>). Caché versionada en `data/external/gee/` (un `csv.gz` por producto y año); la libreta solo se conecta a GEE para bajar lo que falte. Colecciones: `MODIS/061/MCD19A2_GRANULES`, `COPERNICUS/S5P/OFFL/L3_NO2`, `L3_CO`, `L3_AER_AI` y `ECMWF/ERA5_LAND/MONTHLY_AGGR`. |
| Unidad de observación | Un pixel de una malla EPSG:4326 con el promedio de una variable en un año o una temporada. |
| Llave | `variable, tipo, periodo, longitude, latitude` (sin duplicados) |
| Filas × columnas | 448,109 × 6 |
| Tamaño | 26.5 MB |
| SHA-256 del CSV | `0e1caabe004a6a49f43b9469748ef86633a4c37b007d1bb46a645ed83774c9dd` |
| Diccionario generado | 2026-12-05 21:14 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `variable` | texto | — | `aod_055`, `no2_trop` (µmol/m²), `co` (mmol/m²), `aer_ai`, `u10` o `v10` (m/s) | 0.0 % | `aod_055` (229,709), `aer_ai` (70,400), `co` (70,400), `no2_trop` (70,400), `u10` (3,600), `v10` (3,600) |
| 2 | `tipo` | texto | — | `anual` o `temporada` | 0.0 % | `anual` (332,425), `temporada` (115,684) |
| 3 | `periodo` | texto | — | Año (`2019`) o temporada (`01-Winter`, `02-Spring`, `03-Summer`, `04-Fall`) | 0.0 % | 29 valores distintos; los más frecuentes: `02-Spring`, `03-Summer`, `04-Fall` |
| 4 | `longitude` | decimal | grados | Longitud del centro del pixel (WGS84) | 0.0 % | -112.45 a -109.55 (mediana -110.97) |
| 5 | `latitude` | decimal | grados | Latitud del centro del pixel (WGS84) | 0.0 % | 27.65 a 30.55 (mediana 29.08) |
| 6 | `valor` | decimal | según `variable` | Promedio de la variable en el pixel y el periodo | 0.4 % | -3.48 a 71.15 (mediana 0.1) |

## Notas de procesamiento

- Satélite (AOD, NO₂, CO, índice de aerosoles): caja de ±0.4° alrededor del centro de la red, pixeles de ~1 km (AOD) y ~1.1 km (Sentinel-5P, cuya medición nativa es de ~5 km). Viento: caja de ±1.5°, pixeles de ~11 km.
- `tipo = anual`: promedio del año (AOD 2001-2025; Sentinel-5P 2019-2025). `tipo = temporada`: promedio de los promedios de esa temporada en cada año (cada año pesa igual): 2019-2025 para el satélite (el invierno, 2020-2025, porque el de 2019 empezaría en dic-2018) y del invierno de 2023 al verano de 2026 para el viento. El detalle por año y temporada está en la caché (`data/external/gee/mallas/`).
- El viento es el promedio de las componentes `u10` y `v10` (viento resultante): su magnitud es menor que la velocidad media si la dirección cambia mucho.
- Un pixel faltante es un pixel sin ninguna observación válida en el periodo. En el viento, el ~18 % de faltantes es el Golfo de California: ERA5-Land solo cubre tierra.
