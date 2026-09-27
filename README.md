# Calidad del aire en Sonora

<a target="_blank" href="https://cookiecutter-data-science.drivendata.org/">
    <img src="https://img.shields.io/badge/CCDS-Project%20template-328F97?logo=cookiecutter" />
</a>

Proyecto de obtención de datos, análisis exploratorio y presentación de descubrimientos sobre un tema de interés social: la evolución de la calidad del aire en el estado.

### Tema del proyecto

Pregunta de investigación:
¿Cómo ha evolucionado la calidad del aire en Hermosillo a lo largo del tiempo y qué factores han sido críticos para su desarrollo?

--------

### Público objetivo del tablero
Ciudadanía y tomadores de decisiones.

### Fuentes primarias de datos

| # | Fuente | Datos | Obtención |
|---|---|---|---|
| 1 | [Portal de Datos Abiertos de Sonora](https://datos.sonora.gob.mx/dataset/Calidad%20del%20aire), Procuraduría Ambiental del Estado de Sonora (PROAES) | Mediciones de calidad del aire 2024–2025 y diccionario | Automática, vía API CKAN (`make download`) |
| 2 | [Hermosillo ¿Cómo vamos?](https://hermosillocomovamos.org/) | Encuesta de Percepción Ciudadana 2025 | Pendiente para una siguiente iteración |
| 3 | INEGI | Por definir | Pendiente para una siguiente iteración |

Para los detalles de cada fuente (licencia, fechas de descarga, huellas SHA-256 y explicación de los datos) se mantiene un registro automático en [`data/raw/FUENTES.md`](data/raw/FUENTES.md).

--------

## Cómo reproducir

Requisitos: Python 3.12 y `make`. Todos los comandos se ejecutan desde la raíz del repositorio.

### 1. Crear y activar el entorno virtual

```bash
make create_environment          # crea .venv/ (o usa virtualenvwrapper si está instalado)
source .venv/bin/activate        # Windows: .venv\Scripts\activate
make requirements                # instala requirements.txt
```

Sin `make`, esto equivale a:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements.txt
```

> En Ubuntu/WSL, si `python3.12 -m venv` falla con un error de `ensurepip`, instala
> primero `sudo apt install python3.12-venv`.

### 2. Descargar los datos crudos

```bash
make download                    # = python -m src.dataset descargar
```

- Consulta la API del portal de datos abiertos y descarga las mediciones (~83 MB) y el diccionario oficial a `data/raw/calidad_del_aire/`, junto con los metadatos (`metadata.json`).
- Genera `data/raw/FUENTES.md`.
- Si un archivo ya existe no lo vuelve a descargar. Para forzar la descarga: `python -m src.dataset descargar --forzar`.

### 3. Procesar a tablas tidy

```bash
make process                     # calidad del aire (~1-2 min)
make data                        # download + process
```

| Salida | Contenido |
|---|---|
| `data/processed/calidad_aire.csv` | Una fila por lectura del sensor (767,039 filas) |
| `data/processed/recorridos.csv` | Una fila por recorrido con promedios y máximos (73 filas) |
| `data/interim/calidad_aire_limpio.parquet` | Todas las lecturas limpias, incluidas las descartadas, con la bandera `fecha_corrupta` |
| `reports/calidad_calidad_aire.csv` | Resultado de las reglas de calidad |

### Diccionarios de datos

Están en [`references/`](references/README.md); hay un diccionario por cada conjunto de datos.

### Calidad de los datos

`src/calidad.py` aplica reglas sencillas a las mediciones y guarda el resultado en `reports/`:

- **Críticas** (si alguna falla, el proceso se detiene): fecha válida y dentro del periodo, coordenadas dentro de Sonora y municipio en el catálogo.
- **Avisos:** contaminantes no negativos, humedad entre 0 y 100, temperatura plausible, `pm1_0 ≤ pm2_5 ≤ pm10` y marcas de tiempo sin repetir dentro de un recorrido.

Los problemas que se encontraron en los datos crudos y cómo se corrigieron (hora local, BOM en las fechas, presión en Pa, dos unidades móviles simultáneas y el tramo corrupto de Naco) están documentados en el [diccionario de calidad del aire](references/calidad_del_aire/diccionario_calidad_aire.md).
