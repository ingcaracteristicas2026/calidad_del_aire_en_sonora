# Referencias

> El índice de diccionarios se genera automáticamente con `src/diccionarios.py` (lo ejecuta `make data`).

## Diccionarios de datos

| Conjunto tidy | Contenido | Filas | Generado por | Diccionario |
|---|---|---|---|---|
| `data/processed/calidad_aire_hmo_tidy.csv` | Calidad del aire de la REMAH (horaria por sensor) | 329,461 | `notebooks/1.04-css-procesamiento-remah.ipynb` | [diccionarios/calidad_aire_hmo_tidy.md](diccionarios/calidad_aire_hmo_tidy.md) |
| `data/processed/ruoa_meteorologia_hmo_tidy.csv` | Meteorología de la RUOA, estación Hermosillo «erno» (horaria) | 36,389 | `notebooks/1.05-css-procesamiento-ruoa.ipynb` | [diccionarios/ruoa_meteorologia_hmo_tidy.md](diccionarios/ruoa_meteorologia_hmo_tidy.md) |
| `data/processed/denue_hmo_tidy.csv` | Establecimientos del DENUE en Hermosillo | 39,059 | `notebooks/1.06-css-procesamiento-denue.ipynb` | [diccionarios/denue_hmo_tidy.md](diccionarios/denue_hmo_tidy.md) |
| `data/processed/denue_fuentes_hmo.csv` | Fuentes fijas con potencial de emitir partículas (DENUE) | 122 | `notebooks/1.06-css-procesamiento-denue.ipynb` | [diccionarios/denue_fuentes_hmo.md](diccionarios/denue_fuentes_hmo.md) |
| `data/processed/denue_conteos_hmo.csv` | Conteos de establecimientos del DENUE en Hermosillo | 81 | `notebooks/1.06-css-procesamiento-denue.ipynb` | [diccionarios/denue_conteos_hmo.md](diccionarios/denue_conteos_hmo.md) |
| `data/processed/gee_satelite_hmo_diario.csv` | Satélite sobre la zona urbana de Hermosillo (diario): AOD, Sentinel-5P y focos de incendio | 9767 | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` | [diccionarios/gee_satelite_hmo_diario.md](diccionarios/gee_satelite_hmo_diario.md) |
| `data/processed/gee_satelite_nodos_diario.csv` | Satélite en la ubicación de cada sensor de REMAH (diario): AOD y Sentinel-5P | 214,874 | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` | [diccionarios/gee_satelite_nodos_diario.md](diccionarios/gee_satelite_nodos_diario.md) |
| `data/processed/gee_era5_hmo_horario.csv` | Reanálisis ERA5-Land en el centro de Hermosillo (horario) | 38,352 | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` | [diccionarios/gee_era5_hmo_horario.md](diccionarios/gee_era5_hmo_horario.md) |
| `data/processed/gee_firms_focos_hmo.csv` | Focos de incendio de FIRMS con ubicación, alrededor de Hermosillo | 79,468 | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` | [diccionarios/gee_firms_focos_hmo.md](diccionarios/gee_firms_focos_hmo.md) |
| `data/processed/gee_mallas_hmo.csv` | Mallas de satélite y viento alrededor de Hermosillo (promedios por año y por temporada) | 448,109 | `notebooks/1.07-mcmt-procesamiento-gee.ipynb` | [diccionarios/gee_mallas_hmo.md](diccionarios/gee_mallas_hmo.md) |

Los datos de terceros que no se pueden regenerar (consultas del MCP de INEGI) están documentados en [`data/external/denue_mcp/README.md`](../data/external/denue_mcp/README.md).

## Otros documentos

| Archivo | Contenido |
|---|---|
| [`fase_1.md`](fase_1.md), [`fase_2.md`](fase_2.md), [`fase_3.md`](fase_3.md) | Consignas de cada fase del curso |
| [`Notebook notations.md`](Notebook%20notations.md) | Convención de nombres de las libretas |
| [`preguntas_investigacion.md`](preguntas_investigacion.md) | Preguntas de investigación |
