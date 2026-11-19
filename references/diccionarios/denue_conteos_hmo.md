# Diccionario de datos: `denue_conteos_hmo.csv`

**Conteos de establecimientos del DENUE en Hermosillo**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/denue_conteos_hmo.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.06-css-procesamiento-denue.ipynb` |
| Fuente | Calculado a partir de `denue_hmo_tidy.csv` (INEGI, DENUE). |
| Unidad de observación | Un conteo de establecimientos para un código SCIAN (y, en `manufactura_tamano`, un rango de personal). |
| Llave | `tabla, codigo_scian, personal` (sin duplicados) |
| Filas × columnas | 81 × 6 |
| Tamaño | 0.0 MB |
| SHA-256 del CSV | `13da562964a6aa8b69740d01cda3e299a8bc224e4ea35c2dd03708f976db6144` |
| Diccionario generado | 2026-11-18 22:29 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `tabla` | texto | — | `sector`, `subsector_manufactura`, `clase_interes` o `manufactura_tamano` | 0.0 % | `sector` (23), `subsector_manufactura` (21), `manufactura_tamano` (21), `clase_interes` (16) |
| 2 | `codigo_scian` | código (texto) | — | Código SCIAN (2, 3 o 6 dígitos) | 0.0 % | 60 valores distintos; los más frecuentes: `32`, `33`, `31` |
| 3 | `nivel` | texto | — | Nivel del código: sector, subsector o clase | 0.0 % | `sector` (44), `subsector` (22), `clase` (15) |
| 4 | `nombre` | texto | — | Nombre del código SCIAN | 0.0 % | 57 valores distintos; los más frecuentes: `Industrias manufactureras`, `Transportes, correos y almacenamiento`, `Agricultura, cría y explotación de animales, aprovechamiento forestal, pesca y caza` |
| 5 | `personal` | texto | — | Rango de personal ocupado, o `todos` | 0.0 % | `todos` (60), `0 a 5 personas` (3), `6 a 10 personas` (3), `11 a 30 personas` (3), `31 a 50 personas` (3), `51 a 100 personas` (3), `101 a 250 personas` (3), `251 y más personas` (3) |
| 6 | `total` | entero | establecimientos | Número de establecimientos | 0.0 % | 0 a 11759 (mediana 59) |

## Notas de procesamiento

- Reproduce las consultas que se hicieron con el MCP de INEGI (`data/external/denue_mcp/conteos.csv`); la libreta `1.06` compara ambos conteos uno a uno.
- Los totales por código suman todos los establecimientos cuyo código SCIAN empieza con ese prefijo.
