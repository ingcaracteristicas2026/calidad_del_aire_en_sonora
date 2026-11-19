# Diccionario de datos: `calidad_aire_hmo_tidy.csv`

**Calidad del aire de la REMAH (horaria por sensor)**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/calidad_aire_hmo_tidy.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.04-css-procesamiento-remah.ipynb` |
| Fuente | Red de Monitoreo Ambiental de Hermosillo (REMAH). Crudo: `data/raw/calidad_del_aire/REMAH calidad del aire dataset/remah_2022_2026_clean.csv` y el catálogo `geo_nodes_all.csv` (vienen en el ZIP de REMAH). |
| Unidad de observación | Una lectura horaria de un sensor (`node`) de la REMAH. |
| Llave | `Time, node` (sin duplicados) |
| Filas × columnas | 329,461 × 19 |
| Periodo | 2022-07-01 00:00 a 2026-08-18 15:00 |
| Tamaño | 67.8 MB |
| SHA-256 del CSV | `2850fca05ae75ea9f341a120b9ed3df7161b32b66b1128572939c69a35c6a14d` |
| Diccionario generado | 2026-11-18 22:29 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `Time` | fecha-hora | hora local | Inicio de la hora de la lectura | 0.0 % | 2022-07-01 00:00 a 2026-08-18 15:00 |
| 2 | `node` | texto | — | Nombre del sensor (nodo) de la REMAH | 0.0 % | 22 valores distintos; los más frecuentes: `Pueblitos`, `UES`, `Palma Dorada` |
| 3 | `latitude` | decimal | grados | Latitud del sensor (WGS84) | 0.0 % | 28.83 a 29.16 (mediana 29.11) |
| 4 | `longitude` | decimal | grados | Longitud del sensor (WGS84) | 0.0 % | -111.94 a -110.91 (mediana -111) |
| 5 | `temperature` | decimal | °C | Temperatura del aire, promedio horario | 0.0 % | -7.4 a 63 (mediana 28.3) |
| 6 | `humidity` | decimal | % | Humedad relativa, promedio horario | 0.0 % | 0 a 100 (mediana 37) |
| 7 | `pressure` | decimal | hPa | Presión atmosférica, promedio horario | 4.8 % | 875.83 a 1057.75 (mediana 980) |
| 8 | `pm2_5` | decimal | µg/m³ | Partículas finas (diámetro ≤ 2.5 µm), promedio horario | 0.0 % | 0 a 69 (mediana 6) |
| 9 | `pm10` | decimal | µg/m³ | Partículas (diámetro ≤ 10 µm), promedio horario | 0.0 % | 0 a 76 (mediana 8) |
| 10 | `season` | texto | — | Temporada: `01-Winter` (dic-feb), `02-Spring` (mar-may), `03-Summer` (jun-ago), `04-Fall` (sep-nov). Mismos códigos en los tidy de REMAH y RUOA | 0.0 % | `03-Summer` (99,527), `02-Spring` (84,908), `01-Winter` (79,184), `04-Fall` (65,842) |
| 11 | `year_for_season` | entero | año | Año de la temporada; diciembre cuenta para el invierno del año siguiente | 0.0 % | 2022 a 2026 (mediana 2024) |
| 12 | `year_season` | texto | — | Año y temporada juntos (p. ej. `2026-01-Winter`), útil para agrupar | 0.0 % | 17 valores distintos; los más frecuentes: `2026-02-Spring`, `2026-03-Summer`, `2026-01-Winter` |
| 13 | `pressure_invalida` | booleano | — | `True` si la presión cruda era ≤ 0 (lectura inválida del sensor) | 0.0 % | `False` (313,553), `True` (15,908) |
| 14 | `nowcast_pm2_5` | decimal | µg/m³ | PM2.5: promedio móvil ponderado de 12 h de la NOM-172 (sin redondear) | 0.6 % | 0 a 59.5 (mediana 6.39) |
| 15 | `nowcast_pm10` | decimal | µg/m³ | PM10: promedio móvil ponderado de 12 h de la NOM-172 (sin redondear) | 0.6 % | 0 a 73.87 (mediana 8.53) |
| 16 | `ias_nivel` | entero | — | Índice AIRE Y SALUD: 0 Buena, 1 Aceptable, 2 Mala, 3 Muy mala, 4 Extremadamente mala | 0.6 % | 0 a 2 (mediana 0) |
| 17 | `ias_categoria` | texto | — | Nombre de la categoría del Índice AIRE Y SALUD | 0.6 % | `Buena` (313,278), `Aceptable` (13,288), `Mala` (889) |
| 18 | `ias_riesgo` | texto | — | Nivel de riesgo para la salud asociado a la categoría | 0.6 % | `Bajo` (313,278), `Moderado` (13,288), `Alto` (889) |
| 19 | `ias_contaminante` | texto | — | Partícula que define el índice en esa hora (`pm2_5` si empatan) | 0.6 % | `pm2_5` (327,454), `pm10` (1) |

## Notas de procesamiento

- `Time` es la hora local (UTC−7) de **inicio** del intervalo: `14:00` resume de 14:00 a 14:59.
- Se completaron las coordenadas faltantes con el catálogo de sensores y se eliminaron los nodos sin referencia (CIF Altares y San Pedro).
- La presión menor o igual a 0 se marcó en `pressure_invalida` y se dejó como faltante; los sensores nuevos no miden presión y no se imputó.
- Los valores físicamente imposibles y los atípicos de temperatura y presión se reemplazaron por la mediana del sensor en esa temporada. Los picos de partículas **se conservaron**.
- Los sensores instalados desde dic-2025 (Ley del Río, Mariachi, Panteón Yáñez (R), Zapata) reportan enteros y miden más alto que los anteriores. Deportivo Nacameri repite la serie de La Manga desde dic-2025.
- El Índice AIRE Y SALUD sigue la NOM-172-SEMARNAT-2019 (<https://dof.gob.mx/normasOficiales/8009/semarnat11_C/semarnat11_C.html>): promedio móvil ponderado de 12 h, mínimo 2 de las 3 horas más recientes, cortes de las Tablas 4 (PM10) y 5 (PM2.5).
