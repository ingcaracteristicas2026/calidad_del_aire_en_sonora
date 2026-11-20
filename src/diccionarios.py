"""Diccionarios de datos de los conjuntos tidy, generados a partir de los propios archivos.

    python -m src.diccionarios                 # regenera todos los diccionarios de los tidy que existan
    python -m src.diccionarios denue_hmo_tidy  # solo uno

``make data`` (``src/pipeline.py``) lo llama después de cada libreta de procesamiento.

Cada diccionario (``references/diccionarios/<tidy>.md``) combina:

- **lo que no se puede inferir de los datos** (escrito aquí, en ``CONJUNTOS``): descripción y unidad de cada columna,
  fuente, libreta que lo genera, unidad de observación y decisiones de procesamiento;
- **lo que se calcula del archivo**: número de filas, periodo, tipo, % de faltantes, rango o categorías de cada
  columna y la huella SHA-256 del CSV. La huella dice exactamente a qué versión del tidy corresponde el diccionario.

También regenera el índice ``references/README.md``. Si un tidy tiene una columna que no está documentada aquí, el
diccionario la marca como "sin descripción" para que no pase desapercibida.
"""

from datetime import datetime
import hashlib
from pathlib import Path

from loguru import logger
import pandas as pd
import typer

from src.config import PROCESSED_DATA_DIR, PROJ_ROOT

app = typer.Typer()

REFERENCES_DIR = PROJ_ROOT / "references"
DICCIONARIOS_DIR = REFERENCES_DIR / "diccionarios"

# --------------------------------------------------------------------------------------------------------------------
# Metadatos escritos a mano: (columna, unidad, descripción)
# --------------------------------------------------------------------------------------------------------------------
TEMPORADA = [
    ("season", "—", "Temporada: `01-Winter` (dic-feb), `02-Spring` (mar-may), `03-Summer` (jun-ago), `04-Fall` (sep-nov). "
                    "Mismos códigos en los tidy de REMAH y RUOA"),
    ("year_for_season", "año", "Año de la temporada; diciembre cuenta para el invierno del año siguiente"),
    ("year_season", "—", "Año y temporada juntos (p. ej. `2026-01-Winter`), útil para agrupar"),
]

FUENTE_GEE = ("Google Earth Engine (<https://earthengine.google.com/>). Caché versionada en `data/external/gee/` "
              "(un `csv.gz` por producto y año); la libreta solo se conecta a GEE para bajar lo que falte.")

CONJUNTOS = {
    "calidad_aire_hmo_tidy": {
        "titulo": "Calidad del aire de la REMAH (horaria por sensor)",
        "libreta": "notebooks/1.04-css-procesamiento-remah.ipynb",
        "fuente": "Red de Monitoreo Ambiental de Hermosillo (REMAH). Crudo: "
                  "`data/raw/calidad_del_aire/REMAH calidad del aire dataset/remah_2022_2026_clean.csv` y el catálogo "
                  "`geo_nodes_all.csv` (vienen en el ZIP de REMAH).",
        "unidad": "Una lectura horaria de un sensor (`node`) de la REMAH.",
        "llave": ["Time", "node"],
        "tiempo": "Time",
        "notas": [
            "`Time` es la hora local (UTC−7) de **inicio** del intervalo: `14:00` resume de 14:00 a 14:59.",
            "Se completaron las coordenadas faltantes con el catálogo de sensores y se eliminaron los nodos sin "
            "referencia (CIF Altares y San Pedro).",
            "La presión menor o igual a 0 se marcó en `pressure_invalida` y se dejó como faltante; los sensores nuevos "
            "no miden presión y no se imputó.",
            "Los valores físicamente imposibles y los atípicos de temperatura y presión se reemplazaron por la mediana "
            "del sensor en esa temporada. Los picos de partículas **se conservaron**.",
            "Los sensores instalados desde dic-2025 (Ley del Río, Mariachi, Panteón Yáñez (R), Zapata) reportan enteros "
            "y miden más alto que los anteriores. Deportivo Nacameri repite la serie de La Manga desde dic-2025.",
            "El Índice AIRE Y SALUD sigue la NOM-172-SEMARNAT-2019 "
            "(<https://dof.gob.mx/normasOficiales/8009/semarnat11_C/semarnat11_C.html>): promedio móvil ponderado de "
            "12 h, mínimo 2 de las 3 horas más recientes, cortes de las Tablas 4 (PM10) y 5 (PM2.5).",
        ],
        "columnas": [
            ("Time", "hora local", "Inicio de la hora de la lectura"),
            ("node", "—", "Nombre del sensor (nodo) de la REMAH"),
            ("latitude", "grados", "Latitud del sensor (WGS84)"),
            ("longitude", "grados", "Longitud del sensor (WGS84)"),
            ("temperature", "°C", "Temperatura del aire, promedio horario"),
            ("humidity", "%", "Humedad relativa, promedio horario"),
            ("pressure", "hPa", "Presión atmosférica, promedio horario"),
            ("pm2_5", "µg/m³", "Partículas finas (diámetro ≤ 2.5 µm), promedio horario"),
            ("pm10", "µg/m³", "Partículas (diámetro ≤ 10 µm), promedio horario"),
            *TEMPORADA,
            ("pressure_invalida", "—", "`True` si la presión cruda era ≤ 0 (lectura inválida del sensor)"),
            ("nowcast_pm2_5", "µg/m³", "PM2.5: promedio móvil ponderado de 12 h de la NOM-172 (sin redondear)"),
            ("nowcast_pm10", "µg/m³", "PM10: promedio móvil ponderado de 12 h de la NOM-172 (sin redondear)"),
            ("ias_nivel", "—", "Índice AIRE Y SALUD: 0 Buena, 1 Aceptable, 2 Mala, 3 Muy mala, 4 Extremadamente mala"),
            ("ias_categoria", "—", "Nombre de la categoría del Índice AIRE Y SALUD"),
            ("ias_riesgo", "—", "Nivel de riesgo para la salud asociado a la categoría"),
            ("ias_contaminante", "—", "Partícula que define el índice en esa hora (`pm2_5` si empatan)"),
        ],
    },
    "ruoa_meteorologia_hmo_tidy": {
        "titulo": "Meteorología de la RUOA, estación Hermosillo «erno» (horaria)",
        "libreta": "notebooks/1.05-css-procesamiento-ruoa.ipynb",
        "fuente": "Red Universitaria de Observatorios Atmosféricos (RUOA, UNAM), estación Hermosillo «erno» "
                  "(29.0814 N, 110.9706 W, 154 m s. n. m.). Crudo: `ruoa_complete_seasons_2022-2025.csv` y "
                  "`RUOA Meteorología 2026/RUOA_erno_2026_MM.csv` (vienen en el ZIP de REMAH).",
        "unidad": "Una hora de la estación RUOA.",
        "llave": ["Time"],
        "tiempo": "Time",
        "notas": [
            "`Time` es la hora local (UTC−7) de **inicio** del intervalo, igual que en el tidy de REMAH: los dos se "
            "unen directamente por `Time`. La parte horaria cruda viene etiquetada al final de la hora y se recorrió "
            "−1 h.",
            "El crudo es horario hasta 2025-09 y por minuto desde 2025-10. Los minutos se agregan a horas: promedio "
            "(temperatura, humedad, presión, radiación, viento), máximo (ráfaga), suma (lluvia) y promedio vectorial "
            "ponderado por la velocidad (dirección). Una hora requiere al menos 45 minutos válidos.",
            "La temperatura y la humedad se anularon en los días de falla del sensor, detectados porque se apartaban "
            "más de 5 °C o 25 puntos de la mediana de REMAH (periodos largos: 2023-11-04 a 2024-01-17 y "
            "2024-09-10 a 2024-10-07).",
            "Humedad mayor que 100 % acotada a 100; radiación fuera de −20 a 1,500 W/m² anulada.",
            "De octubre a diciembre de 2025 el crudo no trae ráfaga ni radiación.",
        ],
        "columnas": [
            ("Time", "hora local", "Inicio de la hora"),
            ("temperature", "°C", "Temperatura del aire, promedio horario"),
            ("humidity", "%", "Humedad relativa, promedio horario"),
            ("wind_speed", "m/s", "Velocidad del viento, promedio horario"),
            ("wind_speed_max", "m/s", "Ráfaga máxima de la hora"),
            ("wind_dir", "grados", "Dirección de donde viene el viento (0 = norte, 90 = este), promedio vectorial"),
            ("rain", "mm", "Lluvia acumulada en la hora"),
            ("pressure", "hPa", "Presión atmosférica, promedio horario"),
            ("radiation", "W/m²", "Radiación solar, promedio horario"),
            ("origen", "—", "`horario` (dato horario original) o `minuto` (calculado a partir de minutos)"),
            ("n_minutos", "minutos", "Minutos registrados en la hora (solo cuando `origen = minuto`)"),
            *TEMPORADA,
        ],
    },
    "denue_hmo_tidy": {
        "titulo": "Establecimientos del DENUE en Hermosillo",
        "libreta": "notebooks/1.06-css-procesamiento-denue.ipynb",
        "fuente": "INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE), descarga masiva de Sonora "
                  "(<https://www.inegi.org.mx/contenidos/masiva/denue/denue_26_csv.zip>). La edición, la fecha de "
                  "descarga y la huella del ZIP están en `data/raw/inegi/denue/metadata.json`.",
        "unidad": "Un establecimiento (unidad económica) del municipio de Hermosillo (entidad 26, municipio 030).",
        "llave": ["id"],
        "tiempo": None,
        "codigos": ["id", "clee", "codigo_scian", "subsector", "codigo_postal", "ageb", "manzana"],
        "notas": [
            "Se descartaron teléfono, correo y sitio web, que no hacen falta para el análisis.",
            "Se normalizaron fechas con formato `2013 07` a `2013-07` y se recortaron espacios de relleno.",
            "`coord_valida` marca los registros con coordenadas fuera del recuadro aproximado del municipio "
            "(latitud 27.9 a 30.0, longitud −112.8 a −110.3); se conservan, no se borran.",
            "`fecha_alta` es cuándo el INEGI incorporó el registro al directorio, no la fecha de apertura del negocio.",
        ],
        "columnas": [
            ("id", "—", "Identificador del establecimiento en el DENUE"),
            ("clee", "—", "Clave Estadística Empresarial del INEGI"),
            ("nombre", "—", "Nombre del establecimiento"),
            ("razon_social", "—", "Razón social"),
            ("codigo_scian", "—", "Clase de actividad, SCIAN 2023 (6 dígitos)"),
            ("actividad", "—", "Nombre de la clase de actividad"),
            ("sector", "—", "Sector SCIAN (2 dígitos; 31-33 y 48-49 agrupados)"),
            ("subsector", "—", "Subsector SCIAN (3 dígitos)"),
            ("personal", "—", "Rango de personal ocupado"),
            ("estrato", "—", "Orden del rango de personal: 1 = 0 a 5 personas … 7 = 251 y más"),
            ("tipo_unidad", "—", "Fijo o semifijo"),
            ("colonia", "—", "Nombre del asentamiento (colonia)"),
            ("codigo_postal", "—", "Código postal"),
            ("localidad", "—", "Localidad del municipio"),
            ("ageb", "—", "Área geoestadística básica"),
            ("manzana", "—", "Manzana dentro del AGEB"),
            ("latitud", "grados", "Latitud (WGS84)"),
            ("longitud", "grados", "Longitud (WGS84)"),
            ("fecha_alta", "AAAA-MM", "Mes en que el INEGI incorporó el registro al directorio"),
            ("anio_alta", "año", "Año de `fecha_alta`"),
            ("coord_valida", "—", "`False` si las coordenadas caen fuera del municipio"),
        ],
    },
    "denue_fuentes_hmo": {
        "titulo": "Fuentes fijas con potencial de emitir partículas (DENUE)",
        "libreta": "notebooks/1.06-css-procesamiento-denue.ipynb",
        "fuente": "Subconjunto de `denue_hmo_tidy.csv` (INEGI, DENUE).",
        "unidad": "Un establecimiento de un giro con potencial de emitir partículas.",
        "llave": ["id"],
        "tiempo": None,
        "codigos": ["id", "codigo_scian"],
        "notas": [
            "Giros: ladrilleras (327121), cemento (327310), concreto (327320), arena y grava (212321), asfalto "
            "(324120), fundición (3315) y manufactura de 251 o más personas (sectores 31-33).",
            "Un establecimiento que cae en dos consultas se asigna a su giro (no a `manufactura_251`).",
            "Estar en esta lista no significa que el establecimiento contamine: es un criterio para ubicar fuentes "
            "posibles. El DENUE no registra emisiones.",
            "Mismo formato que la versión obtenida con el MCP de INEGI (`data/external/denue_mcp/`), que usa `2.04`.",
        ],
        "columnas": [
            ("consulta", "—", "Giro con el que se seleccionó el establecimiento"),
            ("id", "—", "Identificador del establecimiento en el DENUE"),
            ("nombre", "—", "Nombre del establecimiento"),
            ("razon_social", "—", "Razón social"),
            ("codigo_scian", "—", "Clase de actividad, SCIAN 2023 (6 dígitos)"),
            ("actividad", "—", "Nombre de la clase de actividad"),
            ("personal", "—", "Rango de personal ocupado"),
            ("colonia", "—", "Nombre del asentamiento (colonia)"),
            ("latitud", "grados", "Latitud (WGS84)"),
            ("longitud", "grados", "Longitud (WGS84)"),
            ("fecha_alta", "AAAA-MM", "Mes en que el INEGI incorporó el registro al directorio"),
            ("grupo", "—", "Tipo de fuente para el análisis espacial"),
            ("anio_alta", "año", "Año de `fecha_alta`"),
        ],
    },
    "denue_conteos_hmo": {
        "titulo": "Conteos de establecimientos del DENUE en Hermosillo",
        "libreta": "notebooks/1.06-css-procesamiento-denue.ipynb",
        "fuente": "Calculado a partir de `denue_hmo_tidy.csv` (INEGI, DENUE).",
        "unidad": "Un conteo de establecimientos para un código SCIAN (y, en `manufactura_tamano`, un rango de personal).",
        "llave": ["tabla", "codigo_scian", "personal"],
        "tiempo": None,
        "codigos": ["codigo_scian"],
        "notas": [
            "Reproduce las consultas que se hicieron con el MCP de INEGI (`data/external/denue_mcp/conteos.csv`); la "
            "libreta `1.06` compara ambos conteos uno a uno.",
            "Los totales por código suman todos los establecimientos cuyo código SCIAN empieza con ese prefijo.",
        ],
        "columnas": [
            ("tabla", "—", "`sector`, `subsector_manufactura`, `clase_interes` o `manufactura_tamano`"),
            ("codigo_scian", "—", "Código SCIAN (2, 3 o 6 dígitos)"),
            ("nivel", "—", "Nivel del código: sector, subsector o clase"),
            ("nombre", "—", "Nombre del código SCIAN"),
            ("personal", "—", "Rango de personal ocupado, o `todos`"),
            ("total", "establecimientos", "Número de establecimientos"),
        ],
    },
    "gee_satelite_hmo_diario": {
        "titulo": "Satélite sobre la zona urbana de Hermosillo (diario): AOD, Sentinel-5P y focos de incendio",
        "libreta": "notebooks/1.07-mcmt-procesamiento-gee.ipynb",
        "fuente": FUENTE_GEE + " Colecciones: `MODIS/061/MCD19A2_GRANULES` (MAIAC), `COPERNICUS/S5P/OFFL/L3_NO2`, "
                  "`L3_CO`, `L3_AER_AI` y `FIRMS`.",
        "unidad": "Un día (UTC) sobre la zona urbana: envolvente convexa de los sensores de REMAH más 2 km.",
        "llave": ["fecha"],
        "tiempo": "fecha",
        "notas": [
            "Compuesto diario: promedio de todas las imágenes del día (pasadas de Terra y Aqua; órbitas de "
            "Sentinel-5P). Las pasadas son de 10:30 a 13:30 hora local, así que el día UTC coincide con el día local.",
            "AOD: solo pixeles despejados (bits 0-2 de `AOD_QA` = 1) y sin nubes adyacentes (bits 5-7 = 0); "
            "`Optical_Depth_055` × 0.001. El tipo de aerosol sale de los bits 13-14 (1 = humo, 2 = polvo).",
            "Sentinel-5P: los L3 de GEE ya vienen filtrados por `qa_value` (≥ 75 % NO₂ troposférico, ≥ 80 % índice "
            "de aerosoles, ≥ 50 % CO). Hay datos desde 2018-07; antes, las columnas quedan vacías.",
            "FIRMS es un producto casi en tiempo real que el catálogo describe como «no de calidad científica»: sirve "
            "para contar eventos, no para medir emisiones. Las detecciones nocturnas cerca de medianoche pueden caer "
            "en el día UTC siguiente.",
            "`aod_frac_humo` y `aod_frac_polvo` son casi siempre 0: MAIAC solo cambia al modelo de humo o polvo en eventos "
            "intensos (se verificó que los bits sí marcan polvo sobre el Sahara). En Hermosillo, el humo aparece en el "
            "0.1 % de los días y el polvo nunca (2000-2026).",
            "Los focos se cuentan en una malla EPSG:4326 de 1 km; el pixel nativo de FIRMS es de ~0.93 km (sinusoidal), "
            "así que el conteo es aproximado.",
            "El AOD y el NO₂ son columnas de toda la atmósfera, no concentraciones a nivel del suelo: se relacionan con "
            "la PM2.5 y el tráfico, pero no son equivalentes.",
        ],
        "columnas": [
            ("fecha", "día UTC", "Día del compuesto"),
            ("aod_055", "adimensional", "Espesor óptico de aerosoles a 550 nm (MAIAC), promedio de la zona"),
            ("aod_cobertura", "fracción", "Fracción de la zona con AOD válido ese día (promedio de las pasadas)"),
            ("aod_frac_humo", "fracción", "De los pixeles válidos, fracción calculada con el modelo de humo"),
            ("aod_frac_polvo", "fracción", "De los pixeles válidos, fracción calculada con el modelo de polvo"),
            ("no2_trop", "µmol/m²", "Columna troposférica de NO₂ (Sentinel-5P), promedio de la zona"),
            ("co", "mmol/m²", "Columna total de CO (Sentinel-5P), promedio de la zona"),
            ("aer_ai", "adimensional", "Índice de aerosoles absorbentes UV (Sentinel-5P); positivo indica humo o polvo"),
            ("focos_50km", "pixeles", "Pixeles de 1 km con foco de incendio (confianza ≥ 30) a menos de 50 km"),
            ("focos_150km", "pixeles", "Pixeles de 1 km con foco de incendio (confianza ≥ 30) a menos de 150 km"),
            *TEMPORADA,
        ],
    },
    "gee_satelite_nodos_diario": {
        "titulo": "Satélite en la ubicación de cada sensor de REMAH (diario): AOD y Sentinel-5P",
        "libreta": "notebooks/1.07-mcmt-procesamiento-gee.ipynb",
        "fuente": FUENTE_GEE + " Colecciones: `MODIS/061/MCD19A2_GRANULES` y `COPERNICUS/S5P/OFFL/L3_NO2`, `L3_CO`, "
                  "`L3_AER_AI`. Coordenadas: mediana de cada nodo en el tidy de REMAH.",
        "unidad": "Un día (UTC) en el pixel que contiene a un sensor (`node`) de REMAH.",
        "llave": ["fecha", "node"],
        "tiempo": "fecha",
        "notas": [
            "Los valores existen aunque el sensor no estuviera instalado: describen el lugar, no la medición de REMAH.",
            "Mismos filtros de calidad que `gee_satelite_hmo_diario`. El pixel del AOD es de 1 km; el de "
            "Sentinel-5P es de ~1.1 km en la malla L3, pero la medición nativa es de unos 5 km, así que sensores "
            "cercanos comparten valores parecidos.",
        ],
        "columnas": [
            ("fecha", "día UTC", "Día del compuesto"),
            ("node", "—", "Nombre del sensor (nodo) de REMAH"),
            ("latitude", "grados", "Latitud del sensor (WGS84), mediana del tidy de REMAH"),
            ("longitude", "grados", "Longitud del sensor (WGS84), mediana del tidy de REMAH"),
            ("aod_055", "adimensional", "Espesor óptico de aerosoles a 550 nm (MAIAC)"),
            ("no2_trop", "µmol/m²", "Columna troposférica de NO₂ (Sentinel-5P)"),
            ("co", "mmol/m²", "Columna total de CO (Sentinel-5P)"),
            ("aer_ai", "adimensional", "Índice de aerosoles absorbentes UV (Sentinel-5P)"),
        ],
    },
    "gee_era5_hmo_horario": {
        "titulo": "Reanálisis ERA5-Land en el centro de Hermosillo (horario)",
        "libreta": "notebooks/1.07-mcmt-procesamiento-gee.ipynb",
        "fuente": FUENTE_GEE + " Colección `ECMWF/ERA5_LAND/HOURLY` (Copernicus C3S), pixel de ~11 km que contiene "
                  "el centro de la red de REMAH.",
        "unidad": "Una hora de ERA5-Land en el centro de la red.",
        "llave": ["Time"],
        "tiempo": "Time",
        "notas": [
            "`Time` es la hora local (UTC−7, Sonora no cambia de horario) de **inicio** del intervalo, como en REMAH "
            "y la RUOA: se une directamente por `Time`.",
            "Las variables instantáneas (viento, temperatura, punto de rocío, presión) son el valor de ERA5 a esa "
            "hora. La lluvia de ERA5 en la hora t es la acumulada de t−1 a t, así que se recorrió −1 h.",
            "Humedad relativa calculada con la fórmula de Magnus (Alduchov y Eskridge, 1996) a partir de la "
            "temperatura y el punto de rocío, acotada a 100 %.",
            "Es un reanálisis (modelo con asimilación de observaciones) a ~11 km: representa la región, no un punto "
            "de la ciudad. Para el detalle local, la RUOA.",
        ],
        "columnas": [
            ("Time", "hora local", "Inicio de la hora"),
            ("temperature", "°C", "Temperatura del aire a 2 m"),
            ("dewpoint", "°C", "Temperatura de punto de rocío a 2 m"),
            ("humidity", "%", "Humedad relativa calculada"),
            ("wind_speed", "m/s", "Velocidad del viento a 10 m"),
            ("wind_dir", "grados", "Dirección de donde viene el viento (0 = norte, 90 = este)"),
            ("u10", "m/s", "Componente este-oeste del viento a 10 m (positivo hacia el este)"),
            ("v10", "m/s", "Componente norte-sur del viento a 10 m (positivo hacia el norte)"),
            ("rain", "mm", "Lluvia acumulada en la hora"),
            ("pressure", "hPa", "Presión en superficie"),
            *TEMPORADA,
        ],
    },
    "gee_firms_focos_hmo": {
        "titulo": "Focos de incendio de FIRMS con ubicación, alrededor de Hermosillo",
        "libreta": "notebooks/1.07-mcmt-procesamiento-gee.ipynb",
        "fuente": FUENTE_GEE + " Colección `FIRMS` (MODIS MOD14/MYD14 rasterizado por NASA LANCE).",
        "unidad": "Un pixel de ~1 km con un foco de incendio de confianza ≥ 30 en un día (UTC), en una caja de ±1.5° "
                  "alrededor del centro de la red de REMAH.",
        "llave": ["fecha", "longitude", "latitude"],
        "tiempo": "fecha",
        "notas": [
            "Las coordenadas son el centro del pixel en la proyección nativa de FIRMS (sinusoidal, ~0.93 km), no la "
            "ubicación exacta del fuego.",
            "FIRMS es un producto casi en tiempo real que el catálogo describe como «no de calidad científica»: sirve "
            "para contar y ubicar eventos, no para medir emisiones.",
            "`km_centro` es una distancia aproximada (equirrectangular) al centro de la red (mediana de los sensores: "
            "29.0834 N, 110.9703 W). Para recortar con perímetros oficiales, usar `src/perimetro.py`.",
        ],
        "columnas": [
            ("fecha", "día UTC", "Día de la detección"),
            ("longitude", "grados", "Longitud del centro del pixel (WGS84)"),
            ("latitude", "grados", "Latitud del centro del pixel (WGS84)"),
            ("t21", "K", "Temperatura de brillo del pixel (canales 21/22 de MODIS)"),
            ("confianza", "%", "Confianza de la detección (30-80 nominal, > 80 alta)"),
            ("km_centro", "km", "Distancia aproximada al centro de la red de REMAH"),
            *TEMPORADA,
        ],
    },
    "gee_mallas_hmo": {
        "titulo": "Mallas de satélite y viento alrededor de Hermosillo (promedios por año y por temporada)",
        "libreta": "notebooks/1.07-mcmt-procesamiento-gee.ipynb",
        "fuente": FUENTE_GEE + " Colecciones: `MODIS/061/MCD19A2_GRANULES`, `COPERNICUS/S5P/OFFL/L3_NO2`, `L3_CO`, "
                  "`L3_AER_AI` y `ECMWF/ERA5_LAND/MONTHLY_AGGR`.",
        "unidad": "Un pixel de una malla EPSG:4326 con el promedio de una variable en un año o una temporada.",
        "llave": ["variable", "tipo", "periodo", "longitude", "latitude"],
        "tiempo": None,
        "notas": [
            "Satélite (AOD, NO₂, CO, índice de aerosoles): caja de ±0.4° alrededor del centro de la red, pixeles de "
            "~1 km (AOD) y ~1.1 km (Sentinel-5P, cuya medición nativa es de ~5 km). Viento: caja de ±1.5°, pixeles de "
            "~11 km.",
            "`tipo = anual`: promedio del año (AOD 2001-2025; Sentinel-5P 2019-2025). `tipo = temporada`: promedio de "
            "los promedios de esa temporada en cada año (cada año pesa igual): 2019-2025 para el satélite (el invierno, "
            "2020-2025, porque el de 2019 empezaría en dic-2018) y del invierno de 2023 al verano de 2026 para el viento. "
            "El detalle por año y temporada está en la caché (`data/external/gee/mallas/`).",
            "El viento es el promedio de las componentes `u10` y `v10` (viento resultante): su magnitud es menor que la "
            "velocidad media si la dirección cambia mucho.",
            "Un pixel faltante es un pixel sin ninguna observación válida en el periodo. En el viento, el ~18 % de "
            "faltantes es el Golfo de California: ERA5-Land solo cubre tierra.",
        ],
        "columnas": [
            ("variable", "—", "`aod_055`, `no2_trop` (µmol/m²), `co` (mmol/m²), `aer_ai`, `u10` o `v10` (m/s)"),
            ("tipo", "—", "`anual` o `temporada`"),
            ("periodo", "—", "Año (`2019`) o temporada (`01-Winter`, `02-Spring`, `03-Summer`, `04-Fall`)"),
            ("longitude", "grados", "Longitud del centro del pixel (WGS84)"),
            ("latitude", "grados", "Latitud del centro del pixel (WGS84)"),
            ("valor", "según `variable`", "Promedio de la variable en el pixel y el periodo"),
        ],
    },
}


# --------------------------------------------------------------------------------------------------------------------
# Perfil calculado del archivo
# --------------------------------------------------------------------------------------------------------------------
def _sha256(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def _fmt(v) -> str:
    """Número legible: separador de miles solo desde 10,000 (así los años quedan como 2024, no 2,024)."""
    if pd.isna(v):
        return ""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        sep = "," if abs(v) >= 10_000 else ""
        if float(v).is_integer():
            return f"{int(v):{sep}d}"
        return f"{v:{sep}.2f}".rstrip("0").rstrip(".")
    return str(v)


def _tipo(s: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(s) or set(s.dropna().astype(str).unique()) <= {"True", "False"}:
        return "booleano"
    if pd.api.types.is_datetime64_any_dtype(s):
        return "fecha-hora"
    if pd.api.types.is_integer_dtype(s):
        return "entero"
    if pd.api.types.is_float_dtype(s):
        return "entero" if s.dropna().eq(s.dropna().round()).all() and s.notna().any() else "decimal"
    return "texto"


def _valores(s: pd.Series, tipo: str) -> str:
    v = s.dropna()
    if v.empty:
        return "sin datos"
    if tipo in ("decimal", "entero") or tipo == "fecha-hora":
        return f"{_fmt(v.min())} a {_fmt(v.max())} (mediana {_fmt(v.median())})" if tipo != "fecha-hora" \
            else f"{v.min():%Y-%m-%d %H:%M} a {v.max():%Y-%m-%d %H:%M}"
    unicos = v.astype(str).value_counts()
    if len(unicos) <= 8:
        return ", ".join(f"`{k}` ({n:,})" for k, n in unicos.items())
    ejemplos = ", ".join(f"`{k}`" for k in unicos.index[:3])
    return f"{len(unicos):,} valores distintos; los más frecuentes: {ejemplos}"


def generar_diccionario(nombre: str) -> Path:
    """Escribe references/diccionarios/<nombre>.md a partir de data/processed/<nombre>.csv."""
    meta = CONJUNTOS[nombre]
    ruta_csv = PROCESSED_DATA_DIR / f"{nombre}.csv"
    if not ruta_csv.exists():
        raise FileNotFoundError(f"No existe {ruta_csv}; ejecuta primero {meta['libreta']}.")
    tiempo = [meta["tiempo"]] if meta["tiempo"] else []
    codigos = meta.get("codigos", [])  # identificadores y claves: se leen como texto (conservan ceros a la izquierda)
    df = pd.read_csv(ruta_csv, encoding="utf-8-sig", parse_dates=tiempo, low_memory=False,
                     dtype={c: str for c in codigos})

    documentadas = {c: (u, d) for c, u, d in meta["columnas"]}
    sin_doc = [c for c in df.columns if c not in documentadas]
    faltan_en_csv = [c for c in documentadas if c not in df.columns]
    duplicados = int(df.duplicated(subset=meta["llave"]).sum())

    filas = [
        f"# Diccionario de datos: `{nombre}.csv`",
        "",
        f"**{meta['titulo']}**",
        "",
        "> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los "
        "cambios se hacen en `CONJUNTOS` dentro de ese archivo.",
        "",
        "## Trazabilidad",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Archivo | `data/processed/{nombre}.csv` (se lee con `encoding=\"utf-8-sig\"`) |",
        f"| Generado por | `{meta['libreta']}` |",
        f"| Fuente | {meta['fuente']} |",
        f"| Unidad de observación | {meta['unidad']} |",
        f"| Llave | `{', '.join(meta['llave'])}` ({'sin duplicados' if duplicados == 0 else f'{duplicados:,} duplicados'}) |",
        f"| Filas × columnas | {len(df):,} × {df.shape[1]} |",
    ]
    if meta["tiempo"]:
        t = df[meta["tiempo"]]
        filas.append(f"| Periodo | {t.min():%Y-%m-%d %H:%M} a {t.max():%Y-%m-%d %H:%M} |")
    filas += [
        f"| Tamaño | {ruta_csv.stat().st_size / 1e6:,.1f} MB |",
        f"| SHA-256 del CSV | `{_sha256(ruta_csv)}` |",
        f"| Diccionario generado | {datetime.now():%Y-%m-%d %H:%M} |",
        "",
        "## Columnas",
        "",
        "| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, col in enumerate(df.columns, 1):
        s = df[col]
        tipo = "código (texto)" if col in codigos else _tipo(s)
        unidad, desc = documentadas.get(col, ("—", "**sin descripción: documentar en `src/diccionarios.py`**"))
        faltantes = s.isna().mean() * 100
        filas.append(f"| {i} | `{col}` | {tipo} | {unidad} | {desc} | "
                     f"{faltantes:.1f} % | {_valores(s, tipo).replace('|', '/')} |")

    filas += ["", "## Notas de procesamiento", ""] + [f"- {n}" for n in meta["notas"]]
    if sin_doc or faltan_en_csv:
        filas += ["", "## Avisos", ""]
        if sin_doc:
            filas.append(f"- Columnas del CSV sin descripción: {', '.join(f'`{c}`' for c in sin_doc)}.")
        if faltan_en_csv:
            filas.append(f"- Columnas documentadas que ya no están en el CSV: {', '.join(f'`{c}`' for c in faltan_en_csv)}.")

    DICCIONARIOS_DIR.mkdir(parents=True, exist_ok=True)
    salida = DICCIONARIOS_DIR / f"{nombre}.md"
    salida.write_text("\n".join(filas) + "\n", encoding="utf-8")
    if sin_doc or faltan_en_csv:
        logger.warning(f"{salida.name}: columnas sin documentar {sin_doc}; documentadas que faltan {faltan_en_csv}")
    logger.info(f"Diccionario escrito: {salida.relative_to(PROJ_ROOT).as_posix()}")
    return salida


def generar_indice() -> Path:
    """Regenera references/README.md con la lista de diccionarios existentes."""
    filas = [
        "# Referencias",
        "",
        "> El índice de diccionarios se genera automáticamente con `src/diccionarios.py` (lo ejecuta `make data`).",
        "",
        "## Diccionarios de datos",
        "",
        "| Conjunto tidy | Contenido | Filas | Generado por | Diccionario |",
        "|---|---|---|---|---|",
    ]
    for nombre, meta in CONJUNTOS.items():
        csv = PROCESSED_DATA_DIR / f"{nombre}.csv"
        md = DICCIONARIOS_DIR / f"{nombre}.md"
        if not md.exists():
            continue
        n = sum(1 for _ in open(csv, encoding="utf-8-sig")) - 1 if csv.exists() else None
        filas.append(f"| `data/processed/{nombre}.csv` | {meta['titulo']} | {_fmt(n) if n is not None else '—'} | "
                     f"`{meta['libreta']}` | [diccionarios/{nombre}.md](diccionarios/{nombre}.md) |")
    filas += [
        "",
        "Los datos de terceros que no se pueden regenerar (consultas del MCP de INEGI) están documentados en "
        "[`data/external/denue_mcp/README.md`](../data/external/denue_mcp/README.md).",
        "",
        "## Otros documentos",
        "",
        "| Archivo | Contenido |",
        "|---|---|",
        "| [`fase_1.md`](fase_1.md), [`fase_2.md`](fase_2.md), [`fase_3.md`](fase_3.md) | Consignas de cada fase del curso |",
        "| [`Notebook notations.md`](Notebook%20notations.md) | Convención de nombres de las libretas |",
        "| [`preguntas_investigacion.md`](preguntas_investigacion.md) | Preguntas de investigación |",
    ]
    salida = REFERENCES_DIR / "README.md"
    salida.write_text("\n".join(filas) + "\n", encoding="utf-8")
    logger.info(f"Índice escrito: {salida.relative_to(PROJ_ROOT).as_posix()}")
    return salida


@app.command()
def main(conjuntos: list[str] = typer.Argument(None, help="Nombres de los tidy (sin .csv). Por omisión, todos.")) -> None:
    """Genera los diccionarios de datos de los tidy en references/diccionarios/ y el índice references/README.md."""
    nombres = conjuntos or [n for n in CONJUNTOS if (PROCESSED_DATA_DIR / f"{n}.csv").exists()]
    desconocidos = [n for n in nombres if n not in CONJUNTOS]
    if desconocidos:
        raise typer.BadParameter(f"Conjuntos sin metadatos: {desconocidos}. Disponibles: {list(CONJUNTOS)}")
    for nombre in nombres:
        generar_diccionario(nombre)
    generar_indice()


if __name__ == "__main__":
    app()
