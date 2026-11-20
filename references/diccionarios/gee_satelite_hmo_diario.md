# Diccionario de datos: `gee_satelite_hmo_diario.csv`

**Satélite sobre la zona urbana de Hermosillo (diario): AOD, Sentinel-5P y focos de incendio**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/gee_satelite_hmo_diario.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` |
| Fuente | Google Earth Engine (<https://earthengine.google.com/>). Caché versionada en `data/external/gee/` (un `csv.gz` por producto y año); la libreta solo se conecta a GEE para bajar lo que falte. Colecciones: `MODIS/061/MCD19A2_GRANULES` (MAIAC), `COPERNICUS/S5P/OFFL/L3_NO2`, `L3_CO`, `L3_AER_AI` y `FIRMS`. |
| Unidad de observación | Un día (UTC) sobre la zona urbana: envolvente convexa de los sensores de REMAH más 2 km. |
| Llave | `fecha` (sin duplicados) |
| Filas × columnas | 9,767 × 13 |
| Periodo | 2000-02-24 00:00 a 2026-11-20 00:00 |
| Tamaño | 1.0 MB |
| SHA-256 del CSV | `cd729f6ca9f0d92467eb0e18e39a8acbc47b2e23513a53a5a513b248767a20fc` |
| Diccionario generado | 2026-11-20 08:25 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `fecha` | fecha-hora | día UTC | Día del compuesto | 0.0 % | 2000-02-24 00:00 a 2026-11-20 00:00 |
| 2 | `aod_055` | decimal | adimensional | Espesor óptico de aerosoles a 550 nm (MAIAC), promedio de la zona | 19.9 % | 0.01 a 0.85 (mediana 0.14) |
| 3 | `aod_cobertura` | decimal | fracción | Fracción de la zona con AOD válido ese día (promedio de las pasadas) | 0.8 % | 0 a 1 (mediana 0.45) |
| 4 | `aod_frac_humo` | decimal | fracción | De los pixeles válidos, fracción calculada con el modelo de humo | 19.9 % | 0 a 0.52 (mediana 0) |
| 5 | `aod_frac_polvo` | entero | fracción | De los pixeles válidos, fracción calculada con el modelo de polvo | 19.9 % | 0 a 0 (mediana 0) |
| 6 | `no2_trop` | decimal | µmol/m² | Columna troposférica de NO₂ (Sentinel-5P), promedio de la zona | 71.4 % | -0.94 a 137.81 (mediana 38.69) |
| 7 | `co` | decimal | mmol/m² | Columna total de CO (Sentinel-5P), promedio de la zona | 72.2 % | 18.85 a 58.77 (mediana 29.66) |
| 8 | `aer_ai` | decimal | adimensional | Índice de aerosoles absorbentes UV (Sentinel-5P); positivo indica humo o polvo | 68.9 % | -2.34 a 4.08 (mediana 0.37) |
| 9 | `focos_50km` | entero | pixeles | Pixeles de 1 km con foco de incendio (confianza ≥ 30) a menos de 50 km | 2.6 % | 0 a 58 (mediana 0) |
| 10 | `focos_150km` | entero | pixeles | Pixeles de 1 km con foco de incendio (confianza ≥ 30) a menos de 150 km | 2.6 % | 0 a 178 (mediana 0) |
| 11 | `season` | texto | — | Temporada: `01-Winter` (dic-feb), `02-Spring` (mar-may), `03-Summer` (jun-ago), `04-Fall` (sep-nov). Mismos códigos en los tidy de REMAH y RUOA | 0.0 % | `02-Spring` (2,484), `03-Summer` (2,484), `04-Fall` (2,447), `01-Winter` (2,352) |
| 12 | `year_for_season` | entero | año | Año de la temporada; diciembre cuenta para el invierno del año siguiente | 0.0 % | 2000 a 2026 (mediana 2013) |
| 13 | `year_season` | texto | — | Año y temporada juntos (p. ej. `2026-01-Winter`), útil para agrupar | 0.0 % | 108 valores distintos; los más frecuentes: `2000-02-Spring`, `2000-03-Summer`, `2001-03-Summer` |

## Notas de procesamiento

- Compuesto diario: promedio de todas las imágenes del día (pasadas de Terra y Aqua; órbitas de Sentinel-5P). Las pasadas son de 10:30 a 13:30 hora local, así que el día UTC coincide con el día local.
- AOD: solo pixeles despejados (bits 0-2 de `AOD_QA` = 1) y sin nubes adyacentes (bits 5-7 = 0); `Optical_Depth_055` × 0.001. El tipo de aerosol sale de los bits 13-14 (1 = humo, 2 = polvo).
- Sentinel-5P: los L3 de GEE ya vienen filtrados por `qa_value` (≥ 75 % NO₂ troposférico, ≥ 80 % índice de aerosoles, ≥ 50 % CO). Hay datos desde 2018-07; antes, las columnas quedan vacías.
- FIRMS es un producto casi en tiempo real que el catálogo describe como «no de calidad científica»: sirve para contar eventos, no para medir emisiones. Las detecciones nocturnas cerca de medianoche pueden caer en el día UTC siguiente.
- `aod_frac_humo` y `aod_frac_polvo` son casi siempre 0: MAIAC solo cambia al modelo de humo o polvo en eventos intensos (se verificó que los bits sí marcan polvo sobre el Sahara). En Hermosillo, el humo aparece en el 0.1 % de los días y el polvo nunca (2000-2026).
- Los focos se cuentan en una malla EPSG:4326 de 1 km; el pixel nativo de FIRMS es de ~0.93 km (sinusoidal), así que el conteo es aproximado.
- El AOD y el NO₂ son columnas de toda la atmósfera, no concentraciones a nivel del suelo: se relacionan con la PM2.5 y el tráfico, pero no son equivalentes.
