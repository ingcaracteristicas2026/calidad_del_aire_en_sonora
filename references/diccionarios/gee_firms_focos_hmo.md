# Diccionario de datos: `gee_firms_focos_hmo.csv`

**Focos de incendio de FIRMS con ubicación, alrededor de Hermosillo**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/gee_firms_focos_hmo.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` |
| Fuente | Google Earth Engine (<https://earthengine.google.com/>). Caché versionada en `data/external/gee/` (un `csv.gz` por producto y año); la libreta solo se conecta a GEE para bajar lo que falte. Colección `FIRMS` (MODIS MOD14/MYD14 rasterizado por NASA LANCE). |
| Unidad de observación | Un pixel de ~1 km con un foco de incendio de confianza ≥ 30 en un día (UTC), en una caja de ±1.5° alrededor del centro de la red de REMAH. |
| Llave | `fecha, longitude, latitude` (sin duplicados) |
| Filas × columnas | 79,468 × 9 |
| Periodo | 2000-11-09 00:00 a 2026-11-20 00:00 |
| Tamaño | 6.8 MB |
| SHA-256 del CSV | `31dd39f1523af9e4badeeb920349ae88d5994a7aea756686ad6dd3c377ed9c7c` |
| Diccionario generado | 2026-12-05 21:14 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `fecha` | fecha-hora | día UTC | Día de la detección | 0.0 % | 2000-11-09 00:00 a 2026-11-20 00:00 |
| 2 | `longitude` | decimal | grados | Longitud del centro del pixel (WGS84) | 0.0 % | -112.46 a -109.47 (mediana -109.65) |
| 3 | `latitude` | decimal | grados | Latitud del centro del pixel (WGS84) | 0.0 % | 27.59 a 30.59 (mediana 30.47) |
| 4 | `t21` | decimal | K | Temperatura de brillo del pixel (canales 21/22 de MODIS) | 0.0 % | 300.16 a 434.3 (mediana 323.2) |
| 5 | `confianza` | entero | % | Confianza de la detección (30-80 nominal, > 80 alta) | 0.0 % | 30 a 100 (mediana 74) |
| 6 | `km_centro` | decimal | km | Distancia aproximada al centro de la red de REMAH | 0.0 % | 1.53 a 220.55 (mediana 195.75) |
| 7 | `season` | texto | — | Temporada: `01-Winter` (dic-feb), `02-Spring` (mar-may), `03-Summer` (jun-ago), `04-Fall` (sep-nov). Mismos códigos en los tidy de REMAH y RUOA | 0.0 % | `03-Summer` (25,704), `02-Spring` (21,335), `01-Winter` (17,649), `04-Fall` (14,780) |
| 8 | `year_for_season` | entero | año | Año de la temporada; diciembre cuenta para el invierno del año siguiente | 0.0 % | 2000 a 2026 (mediana 2017) |
| 9 | `year_season` | texto | — | Año y temporada juntos (p. ej. `2026-01-Winter`), útil para agrupar | 0.0 % | 105 valores distintos; los más frecuentes: `2017-03-Summer`, `2023-02-Spring`, `2019-03-Summer` |

## Notas de procesamiento

- Las coordenadas son el centro del pixel en la proyección nativa de FIRMS (sinusoidal, ~0.93 km), no la ubicación exacta del fuego.
- FIRMS es un producto casi en tiempo real que el catálogo describe como «no de calidad científica»: sirve para contar y ubicar eventos, no para medir emisiones.
- `km_centro` es una distancia aproximada (equirrectangular) al centro de la red (mediana de los sensores: 29.0834 N, 110.9703 W). Para recortar con perímetros oficiales, usar `src/perimetro.py`.
