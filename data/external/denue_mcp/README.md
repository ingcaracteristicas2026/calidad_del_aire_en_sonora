# DENUE de Hermosillo (consultas por MCP de INEGI)

Datos del **Directorio Estadístico Nacional de Unidades Económicas (DENUE)** del INEGI para el municipio de
Hermosillo, Sonora (clave geoestadística **26030**), obtenidos el **2026-11-16** con el servidor MCP de INEGI
(herramientas `contar_negocios` y `buscar_negocios`). Los usa `notebooks/2.04-css-datos-denue.ipynb`.

Estos archivos se guardan en `data/external/` (versionado) porque la libreta no puede volver a ejecutar las
consultas del MCP.

## Edición

El DENUE es un directorio vivo: el MCP consulta la **edición vigente** y no permite elegir un año. La fecha de
incorporación más reciente entre los registros descargados es **2026-04**, así que los datos corresponden a la
actualización de 2026. Para distinguir los establecimientos incorporados en 2025-2026 se usa la columna
`fecha_alta`, que indica cuándo se incorporó el registro al directorio, no cuándo abrió el negocio.

## Archivos

| Archivo | Contenido | Consulta |
|---|---|---|
| `conteos.csv`, `tabla = sector` | establecimientos por sector SCIAN (23 sectores) | `contar_negocios(actividad="11,21,...,93", area="26030")` |
| `conteos.csv`, `tabla = subsector_manufactura` | manufactura por subsector (21) | `contar_negocios(actividad="311,...,339", area="26030")` |
| `conteos.csv`, `tabla = clase_interes` | 16 giros con potencial de emitir partículas | `contar_negocios(actividad="327121,327310,...", area="26030")` |
| `conteos.csv`, `tabla = manufactura_tamano` | manufactura (31, 32, 33) por tamaño de personal | `contar_negocios(actividad="31,32,33", area="26030", personal=1..7)` |
| `establecimientos.csv` | establecimientos con coordenadas y `fecha_alta` | `buscar_negocios(area="26030", actividad=..., limite=50)` |

Consultas de `establecimientos.csv` (columna `consulta`):

| consulta | Actividad SCIAN | Registros / total en DENUE |
|---|---|---|
| `ladrilleras` | 327121 Fabricación de ladrillos no refractarios | 51 / 56 (la consulta devuelve máximo 50; se agregó la de 6-10 personas) |
| `cemento` | 327310 Cemento en plantas integradas | 7 / 7 |
| `concreto` | 327320 Fabricación de concreto | 10 / 10 |
| `asfalto` | 324120 Productos de asfalto | 3 / 3 |
| `arena_grava` | 212321 Minería de arena y grava | 6 / 6 |
| `fundicion` | 3315 Moldeo por fundición de piezas metálicas | 5 / 5 |
| `manufactura_251` | sectores 31, 32 y 33 con 251 y más personas | 36 / 36 |

CEMEX Planta Yaqui (id 6237660) aparece en `cemento` y en `manufactura_251`.

## Limitaciones

- Faltan 5 ladrilleras de 56: `buscar_negocios` devuelve como máximo 50 registros y no tiene paginación.
- No se descargaron coordenadas de gasolineras (167) ni de talleres de hojalatería y pintura (344), porque
  superan el límite; solo están sus conteos.
- El DENUE registra establecimientos, no emisiones: no dice cuánto contamina cada uno ni si está operando.
- Se omitieron teléfonos y correos, que no hacen falta para el análisis.
