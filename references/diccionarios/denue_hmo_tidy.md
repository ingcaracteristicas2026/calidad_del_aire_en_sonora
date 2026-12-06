# Diccionario de datos: `denue_hmo_tidy.csv`

**Establecimientos del DENUE en Hermosillo**

> Generado automáticamente por `src/diccionarios.py` (lo ejecuta `make data`). No editar a mano: los cambios se hacen en `CONJUNTOS` dentro de ese archivo.

## Trazabilidad

| Campo | Valor |
|---|---|
| Archivo | `data/processed/denue_hmo_tidy.csv` (se lee con `encoding="utf-8-sig"`) |
| Generado por | `notebooks/1.06-css-procesamiento-denue.ipynb` |
| Fuente | INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE), descarga masiva de Sonora (<https://www.inegi.org.mx/contenidos/masiva/denue/denue_26_csv.zip>). La edición, la fecha de descarga y la huella del ZIP están en `data/raw/inegi/denue/metadata.json`. |
| Unidad de observación | Un establecimiento (unidad económica) del municipio de Hermosillo (entidad 26, municipio 030). |
| Llave | `id` (sin duplicados) |
| Filas × columnas | 39,145 × 21 |
| Tamaño | 9.8 MB |
| SHA-256 del CSV | `005f1de18f8120541278f0744146bdc1ea9ee2d276b94d66946c8721b35dc3fd` |
| Diccionario generado | 2026-12-05 21:14 |

## Columnas

| # | Columna | Tipo | Unidad | Descripción | Faltantes | Valores observados |
|---|---|---|---|---|---|---|
| 1 | `id` | código (texto) | — | Identificador del establecimiento en el DENUE | 0.0 % | 39,145 valores distintos; los más frecuentes: `6179534`, `6179278`, `11845652` |
| 2 | `clee` | código (texto) | — | Clave Estadística Empresarial del INEGI | 0.0 % | 39,145 valores distintos; los más frecuentes: `26030112511000245111000000U9`, `26018112511000707111000000U3`, `26030112513000044000000000U2` |
| 3 | `nombre` | texto | — | Nombre del establecimiento | 0.0 % | 32,413 valores distintos; los más frecuentes: `TALLER MECANICO SIN NOMBRE`, `TORTILLAS DE HARINA SIN NOMBRE`, `ABARROTES SIN NOMBRE` |
| 4 | `razon_social` | texto | — | Razón social | 71.3 % | 7,014 valores distintos; los más frecuentes: `SECRETARIA DE EDUCACION Y CULTURA`, `CADENA COMERCIAL OXXO SA DE CV`, `CONTROLADORA DE NEGOCIOS COMERCIALES SA DE CV` |
| 5 | `codigo_scian` | código (texto) | — | Clase de actividad, SCIAN 2023 (6 dígitos) | 0.0 % | 765 valores distintos; los más frecuentes: `461110`, `812110`, `811111` |
| 6 | `actividad` | texto | — | Nombre de la clase de actividad | 0.0 % | 765 valores distintos; los más frecuentes: `Comercio al por menor en tiendas de abarrotes, ultramarinos y misceláneas`, `Salones y clínicas de belleza y peluquerías`, `Reparación mecánica en general de automóviles y camiones` |
| 7 | `sector` | texto | — | Sector SCIAN (2 dígitos; 31-33 y 48-49 agrupados) | 0.0 % | 20 valores distintos; los más frecuentes: `46`, `81`, `31-33` |
| 8 | `subsector` | código (texto) | — | Subsector SCIAN (3 dígitos) | 0.0 % | 87 valores distintos; los más frecuentes: `461`, `722`, `811` |
| 9 | `personal` | texto | — | Rango de personal ocupado | 0.0 % | `0 a 5 personas` (30,208), `6 a 10 personas` (4,201), `11 a 30 personas` (3,122), `31 a 50 personas` (680), `51 a 100 personas` (464), `101 a 250 personas` (308), `251 y más personas` (162) |
| 10 | `estrato` | entero | — | Orden del rango de personal: 1 = 0 a 5 personas … 7 = 251 y más | 0.0 % | 1 a 7 (mediana 1) |
| 11 | `tipo_unidad` | texto | — | Fijo o semifijo | 0.0 % | `Fijo` (38,372), `Semifijo` (773) |
| 12 | `colonia` | texto | — | Nombre del asentamiento (colonia) | 0.0 % | 1,047 valores distintos; los más frecuentes: `CENTRO`, `SAN BENITO`, `OLIVARES` |
| 13 | `codigo_postal` | código (texto) | — | Código postal | 0.0 % | 243 valores distintos; los más frecuentes: `83000`, `83190`, `83280` |
| 14 | `localidad` | texto | — | Localidad del municipio | 0.0 % | 76 valores distintos; los más frecuentes: `Hermosillo`, `Miguel Alemán (La Doce)`, `Bahía de Kino` |
| 15 | `ageb` | código (texto) | — | Área geoestadística básica | 0.0 % | 633 valores distintos; los más frecuentes: `3051`, `3352`, `2458` |
| 16 | `manzana` | código (texto) | — | Manzana dentro del AGEB | 0.0 % | 162 valores distintos; los más frecuentes: `001`, `002`, `003` |
| 17 | `latitud` | decimal | grados | Latitud (WGS84) | 0.0 % | 28.29 a 29.37 (mediana 29.09) |
| 18 | `longitud` | decimal | grados | Longitud (WGS84) | 0.0 % | -112.16 a -110.56 (mediana -110.97) |
| 19 | `fecha_alta` | texto | AAAA-MM | Mes en que el INEGI incorporó el registro al directorio | 0.0 % | 26 valores distintos; los más frecuentes: `2024-11`, `2010-07`, `2019-11` |
| 20 | `anio_alta` | entero | año | Año de `fecha_alta` | 0.0 % | 2010 a 2026 (mediana 2019) |
| 21 | `coord_valida` | booleano | — | `False` si las coordenadas caen fuera del municipio | 0.0 % | `True` (39,145) |

## Notas de procesamiento

- Se descartaron teléfono, correo y sitio web, que no hacen falta para el análisis.
- Se normalizaron fechas con formato `2013 07` a `2013-07` y se recortaron espacios de relleno.
- `coord_valida` marca los registros con coordenadas fuera del recuadro aproximado del municipio (latitud 27.9 a 30.0, longitud −112.8 a −110.3); se conservan, no se borran.
- `fecha_alta` es cuándo el INEGI incorporó el registro al directorio, no la fecha de apertura del negocio.
