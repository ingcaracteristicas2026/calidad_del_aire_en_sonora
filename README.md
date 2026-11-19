# Calidad del aire en Hermosillo

<a target="_blank" href="https://cookiecutter-data-science.drivendata.org/">
    <img src="https://img.shields.io/badge/CCDS-Project%20template-328F97?logo=cookiecutter" />
</a>

Análisis del aire que respiran los ciudadanos de la capital Sonorense día a día. Se realiza una comparación con el índice de calidad del aire establecido por la NOM y con la recomendación de la OMS.

> **¿Cómo ha evolucionado la calidad del aire en Hermosillo a lo largo del tiempo y qué factores han sido críticos
> para su desarrollo?**

**Público del análisis:** ciudadanía y tomadores de decisiones.

**Equipo:** Carlos Iván Sotomayor Samaniego · Manuel Crisólogo Monge · Manuel Francisco Valenzuela Maldonado.

---

## Contenido

- [Fuentes de datos](#fuentes-de-datos)
- [Cómo ejecutar el proyecto en otro equipo](#cómo-ejecutar-el-proyecto-en-otro-equipo)
  0. [Instalar make](#0-instalar-make-solo-la-primera-vez)
  1. [Clonar y crear el entorno](#1-clonar-y-crear-el-entorno)
  2. [Copiar el ZIP de REMAH](#2-copiar-el-zip-de-remah)
  3. [Generar los conjuntos tidy: make data](#3-generar-los-conjuntos-tidy-make-data)
  4. [Análisis exploratorio](#4-análisis-exploratorio)
  5. [Figuras, reporte y presentación](#5-figuras-reporte-y-presentación)
  6. [Tablero](#6-tablero)
- [Conjuntos de datos generados](#conjuntos-de-datos-generados)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Notas y problemas conocidos](#notas-y-problemas-conocidos)

---

## Fuentes de datos

| Fuente | Qué aporta | Periodo | Cómo se obtiene |
|---|---|---|---|
| **REMAH**, Red de Monitoreo Ambiental de Hermosillo | PM2.5, PM10, temperatura, humedad y presión, por hora, en 22 sensores fijos | jul-2022 a ago-2026 | ZIP compartido por el equipo; `make data` lo extrae |
| **RUOA**, Red Universitaria de Observatorios Atmosféricos (UNAM), estación Hermosillo «erno» | Viento, lluvia, radiación solar, temperatura, humedad y presión | jul-2022 a sep-2026 | Viene en el mismo ZIP de REMAH |
| **DENUE**, INEGI | Establecimientos por giro, tamaño y ubicación; fuentes fijas de partículas | edición 05/2026 | **Automática**: `make data` (libreta `1.06`) baja la descarga masiva de Sonora |
| INEGI, vehículos de motor registrados (`vmrc_26.xlsx`) | Parque vehicular | — | Descarga manual; se integra en la fase 3 |

**Fuente descartada.** La primera versión del proyecto (fase 1) usó las mediciones móviles de la PROAES del
[Portal de Datos Abiertos de Sonora](https://datos.sonora.gob.mx/dataset/Calidad%20del%20aire) (abril de 2024 a
junio de 2025). Se descartó porque eran recorridos de un equipo móvil, sin una serie continua en un mismo lugar.
Su código sigue disponible (`make data_proaes`) y está documentado en [Notas](#notas-y-problemas-conocidos).

---

## Cómo ejecutar el proyecto en otro equipo

**Requisitos:** Python 3.12, Git y GNU Make. Todos los comandos se ejecutan **desde la raíz del repositorio**. Hace
falta conexión a internet para instalar dependencias, descargar el DENUE y bajar las teselas de los mapas la primera vez.

**Resumen:** con el entorno activado y el ZIP de REMAH en su lugar, todo el procesamiento es un solo comando:

```bash
make data
```


### 1. Clonar y crear el entorno

```bash
git clone https://github.com/ingcaracteristicas2026/calidad_del_aire_en_sonora.git
cd calidad_del_aire_en_sonora
python3.12 -m venv .venv          # en Windows, si no existe "python3.12": py -3.12 -m venv .venv
```

Activar el entorno (hay que hacerlo cada vez que se abre una terminal nueva):

| Sistema | Comando |
|---|---|
| Linux / macOS / WSL | `source .venv/bin/activate` |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (Git Bash) | `source .venv/Scripts/activate` |

Instalar las dependencias:

```bash
make requirements                 # = python -m pip install -U pip && python -m pip install -r requirements.txt
```

> En Ubuntu/WSL, si `python3.12 -m venv` falla con un error de `ensurepip`, instala primero
> `sudo apt install python3.12-venv`. En Windows, si PowerShell no deja activar el entorno, ejecuta una vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### 2. Copiar el ZIP de REMAH

`data/raw/` y `data/processed/` **no se suben a git**. Lo **único** que hace falta conseguir es el ZIP
`REMAH calidad del aire dataset-*.zip` (trae REMAH y RUOA). Pídelo al equipo y cópialo, **sin extraerlo**,
directamente en `data/raw/`:

```
data/raw/
└── REMAH calidad del aire dataset-AAAAMMDDTHHMMSSZ-1-001.zip
```

Todo lo demás lo crea `make data` en el paso 3:

```
data/raw/
├── REMAH calidad del aire dataset-….zip
├── calidad_del_aire/
│   └── REMAH calidad del aire dataset/      # extraído del ZIP
│       ├── remah_2022_2026_clean.csv        # REMAH: lecturas horarias por sensor
│       ├── geo_nodes_all.csv                # catálogo de sensores con coordenadas
│       ├── ruoa_complete_seasons_2022-2025.csv
│       ├── RUOA Meteorología 2026/          # RUOA 2026, un archivo por mes
│       └── metar_data/                      # METAR del aeropuerto (aún sin usar)
└── inegi/
    └── denue/                               # descargado del INEGI
        ├── denue_26_csv.zip
        └── metadata.json                    # edición, fecha de descarga y SHA-256
```

**Si no tienes el ZIP,** `make data` genera de todos modos la parte del INEGI (DENUE), que se descarga de internet, y
te avisa que necesitas conseguir esa fuente. Cuando consigas el ZIP, cópialo en `data/raw/` y vuelve a ejecutar `make data`.

### 3. Generar los conjuntos tidy: `make data`

```bash
make data                         # = python -m src.pipeline
make data FORZAR=1                # = python -m src.pipeline --forzar  (regenera aunque ya existan)
```

`make data` ejecuta [`src/pipeline.py`](src/pipeline.py) en **dos fases**. Si los tidy de una fase **ya existen, avisa y
pasa a la siguiente** sin reprocesar; con `FORZAR=1` los regenera (por ejemplo, después de modificar una libreta).

| Fase | Qué revisa primero | Qué hace | Salida en `data/processed/` |
|---|---|---|---|
| **1. INEGI (DENUE)** | ¿ya existen sus tidy? | Descarga el DENUE en `data/raw/inegi/denue/` (si no está) y ejecuta `1.06-css-procesamiento-denue.ipynb` | `denue_hmo_tidy.csv`, `denue_fuentes_hmo.csv`, `denue_conteos_hmo.csv` |
| **2. REMAH y RUOA** | ¿ya existen sus tidy? ¿está el ZIP en `data/raw/`? | Extrae el ZIP en `data/raw/calidad_del_aire/` (si no está extraído) y ejecuta `1.04-css-procesamiento-remah.ipynb` y `1.05-css-procesamiento-ruoa.ipynb` | `calidad_aire_hmo_tidy.csv` (con el Índice AIRE Y SALUD), `ruoa_meteorologia_hmo_tidy.csv` |

- **Sin el ZIP**, la fase 2 avisa que hay que conseguir esa fuente y se salta; la fase 1 se ejecuta igual.
- **Después de cada libreta** se escribe el diccionario de datos de cada tidy en `references/diccionarios/` (ver
  [Diccionarios de datos](#diccionarios-de-datos)). Si una fase se salta pero le falta algún diccionario, también lo
  escribe. Al final regenera el índice `references/README.md`.
- **Al terminar** muestra un resumen por fase (`generada`, `ya existía` o `falta la fuente`) con las filas de cada tidy.
- Las libretas son la única fuente del procesamiento: el script solo las corre, sin abrirlas.

La primera vez tarda alrededor de un minuto. El resumen se ve así:

```
INEGI (DENUE): generada
    denue_hmo_tidy.csv                    39,059 filas
    denue_fuentes_hmo.csv                    122 filas
    denue_conteos_hmo.csv                     81 filas
REMAH y RUOA: generada
    calidad_aire_hmo_tidy.csv            329,461 filas
    ruoa_meteorologia_hmo_tidy.csv        36,389 filas
Listo.
```

Otras opciones (directo con Python):

```bash
python -m src.pipeline --guardar-salidas      # además guarda las salidas (tablas y gráficas) dentro de cada libreta
python -m src.pipeline --forzar-extraccion    # vuelve a extraer el ZIP aunque la carpeta ya exista
```

> El aviso `Kernel is running over TCP without encryption` es normal: el kernel de Jupyter corre en tu propia
> máquina. Si `make` no está instalado, `python -m src.pipeline` hace exactamente lo mismo
> (`python -m src.pipeline --forzar` equivale a `make data FORZAR=1`).

### 4. Análisis exploratorio

| Libreta | Contenido |
|---|---|
| `2.01-css-auto-EDA.ipynb` | Auto-EDA con ydata-profiling; escribe `reports/auto_eda_calidad_aire.html` |
| `2.02-css-EDA.ipynb` | Distribuciones, relaciones entre variables, series de tiempo, mapa, Spearman y PCA |
| `2.03-css-caso-estudio-incendios.ipynb` | Casos de estudio: incendios en Waldo's (01-nov-2025) y Sam's (12-feb-2026) |
| `2.04-css-datos-denue.ipynb` | Fuentes del DENUE frente a los sensores de REMAH |

Se abren en VS Code (extensión de Jupyter) eligiendo el kernel de `.venv`, después de `make data`. Para usar Jupyter
en el navegador: `python -m pip install jupyterlab` y luego `jupyter lab`.

### 5. Figuras, reporte y presentación

Las figuras se generan con código, nunca a mano, y se guardan en `reports/figures/`:

```bash
make figures            # = python -m src.plots  (incluye las de los casos de estudio)
python -m src.casos     # solo las figuras de los incendios
```

`fig_boxplots_crudos` y `fig_isolation_forest` muestran los datos *antes* de la limpieza, así que también necesitan el
crudo de REMAH. Los mapas descargan teselas públicas de Esri la primera vez y las guardan en `data/interim/tiles/`.

**Reporte y presentación** (`reports/fase-2/`):

| Documento | Compilador | Comando |
|---|---|---|
| `reporte-fase-2/reporte_fase_2.tex` | pdfLaTeX | `pdflatex reporte_fase_2.tex` (dos veces) |
| `presentación-fase-2/presentacion_fase_2.tex` | **XeLaTeX**, dos veces | `xelatex presentacion_fase_2.tex` (dos veces) |

Ambos leen las figuras de `reports/figures/` y también de una carpeta local `figures/`, así que compilan en el
repositorio y en Overleaf. La presentación usa el tema midcentury-olive, con sus fuentes en `fonts/`.

### 6. Tablero

```bash
python -m pip install streamlit-folium    # dependencia del tablero que no está en requirements.txt
streamlit run reports/dash.py
```

El tablero lee `data/processed/calidad_aire_hmo_tidy.csv`, así que primero hay que ejecutar `make data`.

---

## Conjuntos de datos generados

Todos se leen con `encoding="utf-8-sig"`. En los dos tidy horarios, `Time` es la **hora local de inicio**
(`14:00` = de 14:00 a 14:59), así que se pueden unir directamente por `Time`.

| Archivo (`data/processed/`) | Unidad de observación | Filas |
|---|---|---|
| `calidad_aire_hmo_tidy.csv` | un sensor de REMAH en una hora | 329,461 |
| `ruoa_meteorologia_hmo_tidy.csv` | una hora de la estación RUOA | 36,389 |
| `denue_hmo_tidy.csv` | un establecimiento de Hermosillo | 39,059 |
| `denue_fuentes_hmo.csv` | una fuente fija con potencial de emitir partículas | 122 |
| `denue_conteos_hmo.csv` | un conteo por giro o tamaño | 81 |

### Diccionarios de datos

`make data` escribe un diccionario por cada tidy en [`references/diccionarios/`](references/README.md), justo después
de generarlo. Cada uno incluye:

- **Trazabilidad:** libreta que lo genera, fuente, unidad de observación, llave (y si tiene duplicados), filas,
  periodo y la **huella SHA-256 del CSV**, que identifica exactamente a qué versión del tidy corresponde.
- **Columnas:** tipo, unidad, descripción, % de faltantes y valores observados (rango o categorías más frecuentes).
- **Notas de procesamiento:** decisiones de limpieza y reglas de calidad.

Las descripciones viven en `CONJUNTOS`, dentro de [`src/diccionarios.py`](src/diccionarios.py); lo demás se calcula
de los datos. Si una libreta agrega una columna que no está documentada, el diccionario la marca como "sin
descripción". Para regenerarlos sin volver a procesar: `make diccionarios`.
Las consultas del DENUE que se hicieron con el MCP de INEGI (antes de automatizarlo) están en
[`data/external/denue_mcp/`](data/external/denue_mcp/README.md).

---

## Estructura del repositorio

```
├── data/
│   ├── raw/            # crudos (no se versionan, salvo metadata.json y FUENTES.md)
│   ├── interim/        # intermedios y caché de teselas
│   ├── processed/      # conjuntos tidy (no se versionan)
│   └── external/       # datos de terceros que no se pueden regenerar (consultas del MCP)
├── notebooks/          # <fase>.<num>-<iniciales>-<descripcion>.ipynb
├── references/         # consignas del curso y diccionarios de datos (references/diccionarios/, generados)
├── reports/
│   ├── figures/        # figuras generadas por src/plots.py y src/casos.py
│   ├── fase-2/         # reporte y presentación en LaTeX
│   └── dash.py         # tablero en Streamlit
└── src/
    ├── pipeline.py     # make data: extrae el ZIP y ejecuta las libretas 1.04, 1.05 y 1.06
    ├── diccionarios.py # diccionarios de datos de cada tidy (references/diccionarios/)
    ├── plots.py        # figuras del EDA, del reporte y de la presentación
    ├── casos.py        # figuras de los casos de estudio de incendios
    ├── features.py     # Índice AIRE Y SALUD (NOM-172-SEMARNAT-2019)
    ├── dataset.py      # descarga de la PROAES (fase 1)
    ├── procesamiento.py, calidad.py   # tidy y reglas de calidad de la PROAES (fase 1)
    └── config.py       # rutas del proyecto
```

---

## Notas y problemas conocidos

- **Índice AIRE Y SALUD.** La libreta `1.04` calcula el índice oficial mexicano por partículas
  ([NOM-172-SEMARNAT-2019](https://dof.gob.mx/normasOficiales/8009/semarnat11_C/semarnat11_C.html)) y lo agrega
  al tidy de REMAH.
- **Sensores de REMAH.** Los instalados desde dic-2025 (Ley del Río, Mariachi, Panteón Yáñez (R), Zapata) reportan
  enteros y miden más alto que los anteriores. Deportivo Nacameri repite la serie de La Manga desde dic-2025.
- **RUOA.** El sensor de temperatura y humedad falló de nov-2023 a ene-2024 y de sep a oct-2024; esos valores se
  anularon en el tidy. De oct a dic de 2025 no hay ráfaga ni radiación.
- **Fase 1 (PROAES, descartada).** `make data_proaes` (o `make download` y `make process`) baja las mediciones móviles por la API CKAN y genera
  `data/raw/FUENTES.md`; `make process` produce `calidad_aire.csv` y `recorridos.csv`. Los problemas del crudo (hora
  local, BOM en las fechas, presión en Pa, dos unidades simultáneas y el tramo corrupto de Naco) se documentaron en
  `references/calidad_del_aire/diccionario_calidad_aire.md`, que se retiró del repositorio (sigue en el historial
  de git).
- **`make help`** lista todos los objetivos del `Makefile`.
