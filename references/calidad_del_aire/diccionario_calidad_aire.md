# Diccionario de datos — Calidad del aire (PROAES)

Diccionarios de los conjuntos tidy generados por `make process`
(`python -m src.procesamiento calidad-aire`) a partir de
`data/raw/calidad_del_aire/Mediciones 2024 - 2025.xlsx`.

- Fuente: Procuraduría Ambiental del Estado de Sonora (PROAES), portal de datos abiertos
  de Sonora. Ver `data/raw/FUENTES.md`.
- El diccionario oficial es `Diccionario.csv` (en esta carpeta y en `data/raw/`). Sus
  descripciones están **desfasadas una fila** respecto a las columnas (por ejemplo,
  "Latitud" aparece descrita como temperatura), así que este documento lo sustituye.

---

## 1. `data/processed/calidad_aire.csv`

**Unidad de observación:** una lectura del sensor móvil, aproximadamente una por segundo.
**Llave:** (`id_recorrido`, `lectura`). **Filas:** 767,039. **Periodo:** 2024-04-04 a 2025-06-27.

| Variable | Tipo | Unidad | Rango válido (regla de calidad) | Descripción | Columna original |
|---|---|---|---|---|---|
| `id_recorrido` | texto | — | no nulo | Identificador del recorrido: `<municipio>_<fecha>_<n>` | *derivada* |
| `municipio` | texto (categórica) | — | 11 municipios del catálogo | Municipio donde se hizo el recorrido | Municipio |
| `fecha` | fecha `AAAA-MM-DD` | — | — | Día del recorrido | *derivada* |
| `recorrido_del_dia` | entero | — | ≥ 1 | Número de recorrido en ese municipio y día. Algunos días de Hermosillo tienen 2 unidades midiendo al mismo tiempo | *derivada* |
| `lectura` | entero | — | ≥ 1 | Orden de la lectura dentro del recorrido | *derivada* |
| `fecha_hora` | fecha-hora con zona | hora local UTC-7 (`America/Hermosillo`) | 2024-01-01 a 2025-12-31 (crítica) | Momento de la lectura | Fecha y Hora |
| `altitud_m` | decimal | m | — | Altitud reportada por el equipo. Toma valores de −74 a 134 m, así que parece relativa al punto de arranque y no sobre el nivel del mar | Altitud Absoluta en metros |
| `longitud` | decimal | grados | −116 a −108 (crítica) | Longitud WGS84 | Longitud |
| `latitud` | decimal | grados | 26 a 33 (crítica) | Latitud WGS84 | Latitud |
| `temperatura_c` | decimal | °C | −10 a 60 | Temperatura del aire | Temperatura |
| `humedad_pct` | decimal | % | 0 a 100 | Humedad relativa | Humedad |
| `presion_hpa` | decimal | hPa | — | Presión atmosférica. En los recorridos de 2025 venía en Pa y se dividió entre 100 | Hectopascal |
| `cov_ppm` | decimal | ppm | ≥ 0 | Compuestos orgánicos volátiles | Compuestos Orgánicos Volátiles |
| `so2_ppm` | decimal | ppm | ≥ 0 | Dióxido de azufre | Dióxido de Azufre |
| `co_ppm` | decimal | ppm | ≥ 0 | Monóxido de carbono | Monóxido de Carbono |
| `o3_no2_ppm` | decimal | ppm | ≥ 0 | Ozono + dióxido de nitrógeno (el sensor no los separa) | Ozono y Dióxido de nitrógeno |
| `pm1_0` | entero | µg/m³ (*) | ≥ 0 | Partículas de diámetro ≤ 1.0 µm | Partículas Atmosférica 1.0 Micrómetros |
| `pm2_5` | entero | µg/m³ (*) | ≥ 0; `pm1_0` ≤ `pm2_5` ≤ `pm10` | Partículas de diámetro ≤ 2.5 µm | Partículas Atmosféricas de 2.5 Micrómetros |
| `pm10` | entero | µg/m³ (*) | ≥ 0 | Partículas de diámetro ≤ 10 µm | Partículas Atmosféricas de 10 Micrómetros |
| `hidrocarburos_inflamables_pct` | decimal | % | ≥ 0 | Hidrocarburos inflamables | Hidrocarburos Inflamables |
| `co2_ppm` | decimal | ppm | ≥ 0 | Dióxido de carbono. **81% de las lecturas valen 0**, así que el sensor parece apagado o sin calibrar buena parte del tiempo; usar con cautela | Dióxido de Carbono |
| `presion_corregida_de_pa` | booleano | — | — | `True` si `presion_hpa` se convirtió de Pa a hPa | *derivada* |

(*) El diccionario oficial pone "Micrómetros" como unidad, pero eso es el tamaño de la
partícula. Los sensores de partículas de este tipo reportan concentración en µg/m³; falta
que PROAES lo confirme.

**Transformaciones aplicadas al archivo crudo**
1. Se quitan los espacios de los nombres de columnas y de `municipio`.
2. Se elimina el carácter invisible U+FEFF (BOM) de 240,170 fechas.
3. La fecha se interpreta como **hora local** (`America/Hermosillo`). Las lecturas van de
   las 08:00 a las 15:00, así que no están en UTC; el notebook 1.01 las trataba como UTC
   y las recorría 7 horas.
4. Se descartan 4,631 filas de Naco (2024-12-11) cuyas marcas de tiempo están corruptas:
   segundos de 60 a 460 y el mismo rango de minutos repetido varias veces.
5. Se separan los recorridos: empieza uno nuevo cuando cambia el municipio o el día, o
   cuando el reloj retrocede más de 60 s (la segunda unidad del día).
6. La presión en Pa se convierte a hPa.

**Advertencias de calidad conocidas** (ver `reports/calidad_calidad_aire.csv`): hay unas
2,100 lecturas con la misma `fecha_hora` dentro de un recorrido, por lecturas de menos de
un segundo o ajustes del reloj. Se conservan, y se distinguen por `lectura`.

---

## 2. `data/processed/recorridos.csv`

**Unidad de observación:** un recorrido (un día, un municipio, una unidad móvil).
**Llave:** `id_recorrido`. **Filas:** 73.

| Variable | Tipo | Unidad | Descripción |
|---|---|---|---|
| `id_recorrido` | texto | — | Igual que en `calidad_aire.csv` |
| `municipio` | texto | — | Municipio |
| `fecha` | fecha | — | Día del recorrido |
| `recorrido_del_dia` | entero | — | Número de recorrido en ese municipio y día |
| `inicio`, `fin` | fecha-hora con zona | UTC-7 | Primera y última lectura |
| `lecturas` | entero | — | Número de lecturas |
| `latitud_centro`, `longitud_centro` | decimal | grados | Mediana de la posición (sirve para ubicarlo en un mapa) |
| `duracion_min` | decimal | min | `fin − inicio` |
| `<variable>_promedio` | decimal | la de la variable | Promedio en el recorrido de temperatura, humedad, COV, SO₂, CO, O₃+NO₂, PM1.0, PM2.5, PM10 y CO₂ |
| `pm2_5_max`, `pm10_max`, `co_ppm_max` | decimal | la de la variable | Máximo en el recorrido |
