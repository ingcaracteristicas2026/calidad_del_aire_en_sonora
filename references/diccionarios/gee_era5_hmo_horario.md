# Diccionario de datos: `gee_era5_hmo_horario.csv`

**Reanálisis ERA5-Land en el centro de Hermosillo (horario)**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/gee_era5_hmo_horario.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` |
| Fuente | Google Earth Engine (<https://earthengine.google.com/>). Caché versionada en `data/external/gee/` (un `csv.gz` por producto y año); la libreta solo se conecta a GEE para bajar lo que falte. Colección `ECMWF/ERA5_LAND/HOURLY` (Copernicus C3S), pixel de ~11 km que contiene el centro de la red de REMAH. |
| Unidad de observación | Una hora de ERA5-Land en el centro de la red. |
| Llave | `Time` (sin duplicados) |
| Filas × columnas | 38,352 × 13 |
| Periodo | 2022-07-01 00:00 a 2026-11-15 16:00 |
| Tamaño | 7.7 MB |
| SHA-256 del CSV | `02ab7345f4c9c8906bcf05f80d5fafe6a31301275391b1248084256d3f925f12` |
| Diccionario generado | 2026-11-20 08:25 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `Time` | fecha-hora | hora local | Inicio de la hora | 0.0 % | 2022-07-01 00:00 a 2026-11-15 16:00 |
| 2 | `temperature` | decimal | °C | Temperatura del aire a 2 m | 0.0 % | 2.25 a 46.11 (mediana 26.33) |
| 3 | `dewpoint` | decimal | °C | Temperatura de punto de rocío a 2 m | 0.0 % | -19.62 a 26.78 (mediana 7.94) |
| 4 | `humidity` | decimal | % | Humedad relativa calculada | 0.0 % | 2.77 a 99.88 (mediana 37.45) |
| 5 | `wind_speed` | decimal | m/s | Velocidad del viento a 10 m | 0.0 % | 0 a 8.75 (mediana 2.34) |
| 6 | `wind_dir` | decimal | grados | Dirección de donde viene el viento (0 = norte, 90 = este) | 0.0 % | 0.05 a 360 (mediana 204.19) |
| 7 | `u10` | decimal | m/s | Componente este-oeste del viento a 10 m (positivo hacia el este) | 0.0 % | -8.45 a 7.75 (mediana 0.48) |
| 8 | `v10` | decimal | m/s | Componente norte-sur del viento a 10 m (positivo hacia el norte) | 0.0 % | -5.71 a 7.49 (mediana 0.44) |
| 9 | `rain` | decimal | mm | Lluvia acumulada en la hora | 0.0 % | 0 a 18.4 (mediana 0) |
| 10 | `pressure` | decimal | hPa | Presión en superficie | 0.0 % | 971.25 a 997.56 (mediana 985) |
| 11 | `season` | texto | — | Temporada: `01-Winter` (dic-feb), `02-Spring` (mar-may), `03-Summer` (jun-ago), `04-Fall` (sep-nov). Mismos códigos en los tidy de REMAH y RUOA | 0.0 % | `04-Fall` (10,536), `03-Summer` (10,320), `02-Spring` (8,832), `01-Winter` (8,664) |
| 12 | `year_for_season` | entero | año | Año de la temporada; diciembre cuenta para el invierno del año siguiente | 0.0 % | 2022 a 2026 (mediana 2024) |
| 13 | `year_season` | texto | — | Año y temporada juntos (p. ej. `2026-01-Winter`), útil para agrupar | 0.0 % | 18 valores distintos; los más frecuentes: `2023-03-Summer`, `2023-02-Spring`, `2026-02-Spring` |

## Notas de procesamiento

- `Time` es la hora local (UTC−7, Sonora no cambia de horario) de **inicio** del intervalo, como en REMAH y la RUOA: se une directamente por `Time`.
- Las variables instantáneas (viento, temperatura, punto de rocío, presión) son el valor de ERA5 a esa hora. La lluvia de ERA5 en la hora t es la acumulada de t−1 a t, así que se recorrió −1 h.
- Humedad relativa calculada con la fórmula de Magnus (Alduchov y Eskridge, 1996) a partir de la temperatura y el punto de rocío, acotada a 100 %.
- Es un reanálisis (modelo con asimilación de observaciones) a ~11 km: representa la región, no un punto de la ciudad. Para el detalle local, la RUOA.
