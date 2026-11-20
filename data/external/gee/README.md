# Caché de Google Earth Engine

Extracciones de Google Earth Engine (GEE) para Hermosillo que hace `notebooks/1.07-mcmt-procesamiento-gee.ipynb`.
Se versionan aquí (como `denue_mcp/`) porque bajarlas requiere una cuenta de GEE y tarda de 20 a 40 minutos: con esta
caché, cualquiera arma los tidy con `make data` **sin credenciales**.

| Carpeta | Colección de GEE | Contenido por fila | Desde |
|---|---|---|---|
| `aod/` | `MODIS/061/MCD19A2_GRANULES` | día × (sensor o `__zona__`): `aod_055`, `aod_valido`, `aod_humo`, `aod_polvo` | 2000-02-24 |
| `s5p/` | `COPERNICUS/S5P/OFFL/L3_NO2`, `L3_CO`, `L3_AER_AI` | día × (sensor o `__zona__`): `no2_trop`, `co` (mol/m²), `aer_ai` | 2018-07-01 |
| `firms/` | `FIRMS` | día × radio (`__r50__`, `__r150__`): `foco` (pixeles con confianza ≥ 30) | 2000-11-01 |
| `era5/` | `ECMWF/ERA5_LAND/HOURLY` | hora UTC en el centro de la red: `u10`, `v10`, `t2m`, `d2m` (K), `tp` (m), `sp` (Pa) | 2022-06-30 |
| `firms_puntos/` | `FIRMS` | foco × día en una caja de ±1.5°: `longitude`, `latitude`, `T21`, `confidence` | 2000-11-01 |
| `mallas/` | AOD, Sentinel-5P y `ECMWF/ERA5_LAND/MONTHLY_AGGR` | un archivo por variable: pixel × columnas `anual_<año>` y `temporada_<año>_<temporada>` | 2001 (AOD), 2019 (S5P), 2023 (viento) |
| `nodos.csv` | — | coordenadas de los sensores usadas en la extracción (mediana por nodo del tidy de REMAH) | — |

Cada producto se guarda en un `<producto>_<año>.csv.gz`. Los días son UTC; la conversión a hora local y a unidades
de trabajo se hace en la libreta.

## Actualizar

1. `.env` en la raíz: `GEE_PROJECT=<id del proyecto de Google Cloud registrado en GEE>`.
2. Autenticarse una vez por máquina: `python -c "import ee; ee.Authenticate()"` (o `earthengine authenticate`).
3. `make data_gee`: vuelve a bajar los años incompletos (el año en curso) y rearma los tidy. Un año completo nunca se
   vuelve a bajar; para forzarlo, borra su archivo.
