# Diccionario de datos: `denue_fuentes_hmo.csv`

**Fuentes fijas con potencial de emitir partículas (DENUE)**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/denue_fuentes_hmo.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.06-css-procesamiento-denue.ipynb` |
| Fuente | Subconjunto de `denue_hmo_tidy.csv` (INEGI, DENUE). |
| Unidad de observación | Un establecimiento de un giro con potencial de emitir partículas. |
| Llave | `id` (sin duplicados) |
| Filas × columnas | 123 × 13 |
| Tamaño | 0.0 MB |
| SHA-256 del CSV | `75b47920651cd05367119507befea01e8c1d7cf553b7b2d2707bc0f8f82b15ab` |
| Diccionario generado | 2026-12-05 21:14 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `consulta` | texto | — | Giro con el que se seleccionó el establecimiento | 0.0 % | `ladrilleras` (56), `manufactura_251` (36), `concreto` (10), `cemento` (7), `arena_grava` (6), `fundicion` (5), `asfalto` (3) |
| 2 | `id` | código (texto) | — | Identificador del establecimiento en el DENUE | 0.0 % | 123 valores distintos; los más frecuentes: `6188780`, `12334386`, `6514995` |
| 3 | `nombre` | texto | — | Nombre del establecimiento | 0.0 % | 82 valores distintos; los más frecuentes: `LADRILLERA SIN NOMBRE`, `TE CONNECTIVITY`, `CONCRETOS PITIC` |
| 4 | `razon_social` | texto | — | Razón social | 48.8 % | 54 valores distintos; los más frecuentes: `AMP AMERMEX SA DE CV`, `CEMEX S.A.B. DE C.V`, `CONCRETOS PITIC SA` |
| 5 | `codigo_scian` | código (texto) | — | Clase de actividad, SCIAN 2023 (6 dígitos) | 0.0 % | 30 valores distintos; los más frecuentes: `327121`, `327320`, `327310` |
| 6 | `actividad` | texto | — | Nombre de la clase de actividad | 0.0 % | 30 valores distintos; los más frecuentes: `Fabricación de ladrillos no refractarios`, `Fabricación de concreto`, `Fabricación de cemento y productos a base de cemento en plantas integradas` |
| 7 | `personal` | texto | — | Rango de personal ocupado | 0.0 % | `0 a 5 personas` (63), `251 y más personas` (37), `6 a 10 personas` (10), `11 a 30 personas` (7), `101 a 250 personas` (3), `31 a 50 personas` (2), `51 a 100 personas` (1) |
| 8 | `colonia` | texto | — | Nombre del asentamiento (colonia) | 0.0 % | 47 valores distintos; los más frecuentes: `EL BUEY`, `PARQUE INDUSTRIAL DE HERMOSILLO`, `LAS CUEVITAS` |
| 9 | `latitud` | decimal | grados | Latitud (WGS84) | 0.0 % | 28.93 a 29.19 (mediana 29.06) |
| 10 | `longitud` | decimal | grados | Longitud (WGS84) | 0.0 % | -111.09 a -110.72 (mediana -111.01) |
| 11 | `fecha_alta` | texto | AAAA-MM | Mes en que el INEGI incorporó el registro al directorio | 0.0 % | 15 valores distintos; los más frecuentes: `2010-07`, `2014-12`, `2019-11` |
| 12 | `grupo` | texto | — | Tipo de fuente para el análisis espacial | 0.0 % | `Ladrilleras` (56), `Manufactura de 251 o más personas` (36), `Cemento, concreto y agregados` (26), `Fundición` (5) |
| 13 | `anio_alta` | entero | año | Año de `fecha_alta` | 0.0 % | 2010 a 2026 (mediana 2014) |

## Notas de procesamiento

- Giros: ladrilleras (327121), cemento (327310), concreto (327320), arena y grava (212321), asfalto (324120), fundición (3315) y manufactura de 251 o más personas (sectores 31-33).
- Un establecimiento que cae en dos consultas se asigna a su giro (no a `manufactura_251`).
- Estar en esta lista no significa que el establecimiento contamine: es un criterio para ubicar fuentes posibles. El DENUE no registra emisiones.
- Mismo formato que la versión obtenida con el MCP de INEGI (`data/external/denue_mcp/`), que usa `2.04`.
