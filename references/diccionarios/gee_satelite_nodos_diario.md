# Diccionario de datos: `gee_satelite_nodos_diario.csv`

**Satélite en la ubicación de cada sensor de REMAH (diario): AOD y Sentinel-5P**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/gee_satelite_nodos_diario.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` |
| Fuente | Google Earth Engine (<https://earthengine.google.com/>). Caché versionada en `data/external/gee/` (un `csv.gz` por producto y año); la libreta solo se conecta a GEE para bajar lo que falte. Colecciones: `MODIS/061/MCD19A2_GRANULES` y `COPERNICUS/S5P/OFFL/L3_NO2`, `L3_CO`, `L3_AER_AI`. Coordenadas: mediana de cada nodo en el tidy de REMAH. |
| Unidad de observación | Un día (UTC) en el pixel que contiene a un sensor (`node`) de REMAH. |
| Llave | `fecha, node` (sin duplicados) |
| Filas × columnas | 214,874 × 8 |
| Periodo | 2000-02-24 00:00 a 2026-11-20 00:00 |
| Tamaño | 16.0 MB |
| SHA-256 del CSV | `548579178c148905c4fab19bc6698d0eedd5e0ed8c9b5a87f02aa816dc51a3ac` |
| Diccionario generado | 2026-11-20 08:25 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `fecha` | fecha-hora | día UTC | Día del compuesto | 0.0 % | 2000-02-24 00:00 a 2026-11-20 00:00 |
| 2 | `node` | texto | — | Nombre del sensor (nodo) de REMAH | 0.0 % | 22 valores distintos; los más frecuentes: `Bahia Kino Cobach/UABC`, `Camino Nuevo La Choya`, `Carcamo` |
| 3 | `latitude` | decimal | grados | Latitud del sensor (WGS84), mediana del tidy de REMAH | 0.0 % | 28.83 a 29.16 (mediana 29.08) |
| 4 | `longitude` | decimal | grados | Longitud del sensor (WGS84), mediana del tidy de REMAH | 0.0 % | -111.94 a -110.91 (mediana -110.97) |
| 5 | `aod_055` | decimal | adimensional | Espesor óptico de aerosoles a 550 nm (MAIAC) | 44.6 % | 0 a 1.32 (mediana 0.12) |
| 6 | `no2_trop` | decimal | µmol/m² | Columna troposférica de NO₂ (Sentinel-5P) | 73.6 % | -23.2 a 238.53 (mediana 38.74) |
| 7 | `co` | decimal | mmol/m² | Columna total de CO (Sentinel-5P) | 76.7 % | 12.57 a 65.28 (mediana 29.72) |
| 8 | `aer_ai` | decimal | adimensional | Índice de aerosoles absorbentes UV (Sentinel-5P) | 68.9 % | -2.96 a 4.19 (mediana 0.39) |

## Notas de procesamiento

- Los valores existen aunque el sensor no estuviera instalado: describen el lugar, no la medición de REMAH.
- Mismos filtros de calidad que `gee_satelite_hmo_diario`. El pixel del AOD es de 1 km; el de Sentinel-5P es de ~1.1 km en la malla L3, pero la medición nativa es de unos 5 km, así que sensores cercanos comparten valores parecidos.
