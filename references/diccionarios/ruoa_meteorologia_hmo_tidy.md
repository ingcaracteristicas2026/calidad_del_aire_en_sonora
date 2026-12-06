# Diccionario de datos: `ruoa_meteorologia_hmo_tidy.csv`

**Meteorología de la RUOA, estación Hermosillo «erno» (horaria)**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/ruoa_meteorologia_hmo_tidy.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.05-css-procesamiento-ruoa.ipynb` |
| Fuente | Red Universitaria de Observatorios Atmosféricos (RUOA, UNAM), estación Hermosillo «erno» (29.0814 N, 110.9706 W, 154 m s. n. m.). Crudo: `ruoa_complete_seasons_2022-2025.csv` y `RUOA Meteorología 2026/RUOA_erno_2026_MM.csv` (vienen en el ZIP de REMAH). |
| Unidad de observación | Una hora de la estación RUOA. |
| Llave | `Time` (sin duplicados) |
| Filas × columnas | 36,388 × 14 |
| Periodo | 2022-07-01 00:00 a 2026-09-25 02:00 |
| Tamaño | 3.7 MB |
| SHA-256 del CSV | `f5a4f174fd73757352ba09b500c22c47615339ef91d7620aa84984c2f73f9aa1` |
| Diccionario generado | 2026-12-05 21:14 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `Time` | fecha-hora | hora local | Inicio de la hora | 0.0 % | 2022-07-01 00:00 a 2026-09-25 02:00 |
| 2 | `temperature` | decimal | °C | Temperatura del aire, promedio horario | 6.8 % | 2.69 a 45.94 (mediana 26.98) |
| 3 | `humidity` | decimal | % | Humedad relativa, promedio horario | 6.5 % | 0.38 a 99.99 (mediana 36.58) |
| 4 | `wind_speed` | decimal | m/s | Velocidad del viento, promedio horario | 1.4 % | 0.25 a 10.65 (mediana 2.02) |
| 5 | `wind_speed_max` | decimal | m/s | Ráfaga máxima de la hora | 7.4 % | 0.69 a 31.73 (mediana 4.42) |
| 6 | `wind_dir` | decimal | grados | Dirección de donde viene el viento (0 = norte, 90 = este), promedio vectorial | 0.1 % | 0 a 359.9 (mediana 198.7) |
| 7 | `rain` | decimal | mm | Lluvia acumulada en la hora | 0.2 % | 0 a 40.66 (mediana 0) |
| 8 | `pressure` | decimal | hPa | Presión atmosférica, promedio horario | 0.0 % | 975.68 a 1001.76 (mediana 988.82) |
| 9 | `radiation` | decimal | W/m² | Radiación solar, promedio horario | 7.5 % | -17.5 a 1101.5 (mediana 18.96) |
| 10 | `origen` | texto | — | `horario` (dato horario original) o `minuto` (calculado a partir de minutos) | 0.0 % | `horario` (27,793), `minuto` (8,595) |
| 11 | `n_minutos` | entero | minutos | Minutos registrados en la hora (solo cuando `origen = minuto`) | 76.4 % | 45 a 60 (mediana 60) |
| 12 | `season` | texto | — | Temporada: `01-Winter` (dic-feb), `02-Spring` (mar-may), `03-Summer` (jun-ago), `04-Fall` (sep-nov). Mismos códigos en los tidy de REMAH y RUOA | 0.0 % | `03-Summer` (10,308), `04-Fall` (9,138), `02-Spring` (8,801), `01-Winter` (8,141) |
| 13 | `year_for_season` | entero | año | Año de la temporada; diciembre cuenta para el invierno del año siguiente | 0.0 % | 2022 a 2026 (mediana 2024) |
| 14 | `year_season` | texto | — | Año y temporada juntos (p. ej. `2026-01-Winter`), útil para agrupar | 0.0 % | 18 valores distintos; los más frecuentes: `2026-03-Summer`, `2023-02-Spring`, `2025-02-Spring` |

## Notas de procesamiento

- `Time` es la hora local (UTC−7) de **inicio** del intervalo, igual que en el tidy de REMAH: los dos se unen directamente por `Time`. La parte horaria cruda viene etiquetada al final de la hora y se recorrió −1 h.
- El crudo es horario hasta 2025-09 y por minuto desde 2025-10. Los minutos se agregan a horas: promedio (temperatura, humedad, presión, radiación, viento), máximo (ráfaga), suma (lluvia) y promedio vectorial ponderado por la velocidad (dirección). Una hora requiere al menos 45 minutos válidos.
- La temperatura y la humedad se anularon en los días de falla del sensor, detectados porque se apartaban más de 5 °C o 25 puntos de la mediana de REMAH (periodos largos: 2023-11-04 a 2024-01-17 y 2024-09-10 a 2024-10-07).
- Humedad mayor que 100 % acotada a 100; radiación fuera de −20 a 1,500 W/m² anulada.
- De octubre a diciembre de 2025 el crudo no trae ráfaga ni radiación.
