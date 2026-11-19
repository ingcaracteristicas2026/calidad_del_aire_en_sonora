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

Los datos de terceros que no se pueden regenerar (consultas del MCP de INEGI) están documentados en [`data/external/denue_mcp/README.md`](../data/external/denue_mcp/README.md).

## Otros documentos

| Archivo | Contenido |
|---|---|
| [`fase_1.md`](fase_1.md), [`fase_2.md`](fase_2.md), [`fase_3.md`](fase_3.md) | Consignas de cada fase del curso |
| [`Notebook notations.md`](Notebook%20notations.md) | Convención de nombres de las libretas |
| [`preguntas_investigacion.md`](preguntas_investigacion.md) | Preguntas de investigación |
