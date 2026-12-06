# Contexto del proyecto para Claude: Calidad del aire en Hermosillo

> Este archivo es para el asistente (Claude Code). Resume el proyecto, las decisiones ya tomadas
> y el punto exacto en el que quedó el trabajo. Léelo completo antes de actuar.
> Última actualización: 2026-11-08.

## Qué es

Proyecto en equipo de la materia **Ingeniería de Características** (Maestría en Ciencia de Datos,
1er semestre). Usa la plantilla cookiecutter-data-science. Todo el trabajo y la comunicación
son **en español**.

- **Pregunta de investigación:** ¿Cómo ha evolucionado la calidad del aire en Hermosillo a lo largo
  del tiempo y qué factores han sido críticos para su desarrollo?
- **Público del tablero final:** ciudadanía y tomadores de decisiones.
- **Producto final:** storytelling (reporte, presentación) y un tablero (`reports/dash.py`, todavía en esbozo).
- **Repositorio:** `github.com/ingcaracteristicas2026/calidad_del_aire_en_sonora`.
- **Integrantes:** Carlos Iván Sotomayor (usuario principal, iniciales `css` en las libretas), Manuel
  Monge (`mcmt`) y otro integrante (`mfvm`). Faltan sus correos y LinkedIn.

## Consignas del curso

Las instrucciones oficiales de cada fase están en `references/fase_1.md`, `references/fase_2.md` y
`references/fase_3.md`; este último está vacío por ahora. La convención de nombres de las libretas
está en `references/Notebook notations.md` (`<fase>.<num>-<iniciales>-<descripcion>.ipynb`).

## Datos

| Fuente | Ubicación local | Estado |
|---|---|---|
| **REMAH** (Red de Monitoreo Ambiental de Hermosillo): lecturas horarias de 24 nodos, 2022-07 a 2026-08 | `data/raw/calidad_del_aire/REMAH calidad del aire dataset/` (`remah_2022_2026_clean.csv`, `geo_nodes_all.csv`) | **Fuente principal del EDA.** Llegó como zip, descargado a mano; *no* lo baja `make download` |
| **RUOA** (Red Universitaria de Observatorios Atmosféricos, estación Hermosillo «erno»): meteorología, 2022-07 a 2026-09 | misma carpeta de REMAH: `ruoa_complete_seasons_2022-2025.csv` y `RUOA Meteorología 2026/RUOA_erno_2026_MM.csv` | `notebooks/1.05-css-procesamiento-ruoa.ipynb` genera `data/processed/ruoa_meteorologia_hmo_tidy.csv` |
| Portal de Datos Abiertos de Sonora (PROAES), mediciones móviles 2024-2025 | `data/raw/calidad_del_aire/Mediciones 2024 - 2025.xlsx` | Fase 1; se descarga con `make download` (API CKAN) |
| Hermosillo ¿Cómo vamos?, encuestas de percepción 2024 y 2025 | `data/raw/hmo_como_vamos/` | Descargado; aún sin integrar |
| INEGI (`vmrc_26.xlsx`, vehículos de motor registrados) | `data/raw/inegi/` | Descargado; aún sin integrar |

**`data/raw/*` y `data/processed/*` están en `.gitignore`.** En un dispositivo nuevo hay que conseguir
de nuevo los crudos (el zip de REMAH lo comparte el equipo) y regenerar el tidy corriendo
`notebooks/1.04-css-procesamiento-remah.ipynb`.

**Canalización (2026-11-18): `make data` (= `python -m src.pipeline`).**
- **Qué necesita:** un usuario nuevo solo tiene que poner el ZIP de REMAH **en `data/raw/`**. Por compatibilidad
  también se acepta en `data/raw/calidad_del_aire/`.
- **Qué hace:**
  1. Crea `data/raw/calidad_del_aire/` y `data/raw/inegi/`.
  2. Extrae el ZIP en `calidad_del_aire/` (si la carpeta extraída ya existe, no lo repite).
  3. Ejecuta con `nbclient` las libretas 1.04, 1.05 y 1.06, que escriben los cinco tidy.

  Tarda unos 65 s y los resultados son idénticos byte a byte a los de VS Code; se probó en una copia limpia con solo el
  ZIP. Por omisión no guarda salidas en las libretas; con `--guardar-salidas` sí.
- **Sin ZIP** (y sin la carpeta ya extraída): avisa que hay que conseguir la fuente y ejecuta solo la 1.06 (DENUE).
- **Fases (versión vigente):**
  1. **INEGI (DENUE)**, con la 1.06.
  2. **REMAH y RUOA**, con la 1.04 y la 1.05; necesita el ZIP.

  Si los tidy de una fase ya existen, avisa y **pasa a la siguiente** (no aborta todo). `make data FORZAR=1` (=
  `--forzar`) regenera. Si a una fase saltada le falta su diccionario, lo escribe. Se probaron cinco escenarios en
  copias limpias: usuario nuevo con ZIP, todo ya generado, diccionario borrado, `--forzar` y usuario sin ZIP.
- **Diccionarios de datos:** tras cada libreta, `src/diccionarios.py` escribe `references/diccionarios/<tidy>.md` y el
  índice `references/README.md`. Cada diccionario lleva:
  - trazabilidad: libreta, fuente, llave, periodo y SHA-256 del CSV;
  - columnas: tipo, unidad, faltantes y rangos;
  - notas de procesamiento.

  Las descripciones están en `CONJUNTOS` dentro de ese archivo; si una libreta agrega columnas, hay que documentarlas
  ahí (si no, salen como "sin descripción"). Para regenerarlos: `make diccionarios`. El usuario borró los diccionarios
  viejos de la PROAES (`references/calidad_del_aire/`).
- **Temporadas (2026-11-18):** REMAH usa `01-Winter` (dic-feb), `02-Spring`, `03-Summer` y `04-Fall`, y diciembre cuenta
  para el año siguiente. El crudo de la RUOA numeraba distinto (`01-Spring` … `04-Winter`); la 1.05 ahora usa los
  códigos de REMAH, así que `year_season` coincide en el 100 % de las horas comunes.
- **Makefile:** la ruta de la PROAES quedó como `make data_proaes`.
- **requirements.txt:** se pasó de UTF-16 a UTF-8 y se le agregó `nbclient==0.11.0`.
- **make en Windows:** `winget install ezwinports.make`.

**Tidy de la RUOA (2026-11-18):** `data/processed/ruoa_meteorologia_hmo_tidy.csv`, con 36,388 horas (2022-07-01 a
2026-09-25). Columnas: `Time, temperature, humidity, wind_speed, wind_speed_max, wind_dir, rain, pressure, radiation,
origen, n_minutos, season, year_for_season, year_season`. Se lee con `utf-8-sig`. Decisiones:
- **`Time` es el inicio de la hora, como en REMAH**, así que se une directo por `Time`. La parte horaria cruda viene
  etiquetada al final de la hora y se recorrió −1 h.
- **Resolución:** el crudo es horario hasta 2025-09 y por minuto desde 2025-10. Los minutos se agregan a horas
  (dirección del viento con promedio vectorial; mínimo 45 minutos válidos por hora).
- **Calidad:**
  - Se anularon la temperatura y la humedad en las fallas del sensor, detectadas contra la mediana de REMAH. Los
    periodos largos son 2023-11-04 a 2024-01-17 y 2024-09-10 a 2024-10-07.
  - La humedad se acotó a 100 y la radiación menor que −20 se anuló.
  - De octubre a diciembre de 2025 no hay ráfaga ni radiación.

**Conjunto tidy del EDA:** `data/processed/calidad_aire_hmo_tidy.csv`, con 329,461 filas y 22 nodos.
Columnas: `Time, node, latitude, longitude, temperature, humidity, pressure, pm2_5, pm10, season,
year_for_season, year_season`. Se lee con `encoding="utf-8-sig"` porque el archivo trae BOM.

## Entorno

Python 3.12 con un `.venv` en la raíz. Se instala con `make create_environment && make requirements`
y usa `requirements.txt` (incluye `ydata-profiling==4.18.4`). En este equipo `jupyter nbconvert` y
`nbclient` **no** estaban instalados, así que las libretas se ejecutan desde VS Code. Las
compilaciones de prueba de LaTeX se hicieron con pdfLaTeX local (MiKTeX); el usuario compila en Overleaf.

## Estado por fase

### Fase 1 (obtención y limpieza): terminada y entregada
`src/dataset.py` (descarga), `src/procesamiento.py`, `src/calidad.py` (reglas de calidad), los
diccionarios en `references/` y la presentación en `reports/Calidad del aire en Hermosillo V2.pdf`.
Elegimos solo Hermosillo porque concentra el 91 % de los datos del portal estatal.

### Fase 2 (EDA): prácticamente terminada, faltan detalles del usuario

Hecho:
- `notebooks/1.04-css-procesamiento-remah.ipynb`: limpieza de REMAH. Contiene las **secciones 1
  (datos faltantes) y 2 (outliers)** del EDA y es la que genera el tidy.
- `notebooks/2.01-css-auto-EDA.ipynb`: auto-EDA con ydata-profiling. Escribe
  `reports/auto_eda_calidad_aire.html`. Al momento de escribir esto la libreta no tenía salidas guardadas.
- `notebooks/2.02-css-EDA.ipynb`: relaciones entre variables, series de tiempo, mapa en Folium,
  Spearman y PCA. Antes se llamaba `2.01-css-EDA.ipynb`.
- `src/plots.py`: `python -m src.plots` genera las 8 figuras del reporte en `reports/figures/`. Las
  figuras de faltantes y outliers repiten los pasos de 1.04 sobre el CSV crudo, así que necesitan
  los crudos de REMAH.
- `reports/fase-2/reporte-fase-2/reporte_fase_2.tex`: reporte en LaTeX para Overleaf (hay que subir el `.tex` y la carpeta
  `figures/`). Compila en **4 páginas**: la 1 con título, equipo, resumen y gráfica principal, y las
  2 a 4 con el detalle y la bibliografía. La consigna permite **máximo 3 páginas de detalle**; no te
  pases de ese límite. Si falta una figura, el macro `\figura{archivo}{ancho}` dibuja un recuadro en su lugar.

Pendiente (está marcado entre `[corchetes]` en el `.tex`):
1. Nombre del equipo, contactos de los integrantes y URL real del repo.
2. Sección **"Consulta con usuarios"**, que la consigna exige. La redacta el usuario: con quién se
   consultó, cómo y qué cambió en el análisis.
3. Cita de la fuente REMAH en la bibliografía (institución y enlace).
4. Ajustar la descripción espacial con la lectura real del mapa de Folium.
5. Confirmar con REMAH si los máximos de 69 y 76 µg/m³ de PM2.5/PM10 son saturación del sensor.
   Esos máximos ya vienen en el archivo fuente.
6. **Presentación** de menos de 5 minutos y menos de 5 diapositivas con los hallazgos. No se ha empezado.
7. Hacer commit de todo lo nuevo; al momento de escribir esto no estaba en git.

Discrepancia conocida: el tidy en disco no coincide exactamente con las salidas guardadas en la
libreta 1.04 (temperatura mínima de 0.54 en el CSV frente a −7.4 en la libreta). Probablemente el
CSV salió de otra corrida. Si se vuelve a ejecutar 1.04, también hay que volver a correr
`python -m src.plots` y revisar las cifras del `.tex`.

Estructura de entregables de la fase 2 (desde 2026-11-10):
- `reports/fase-2/reporte-fase-2/`: `reporte_fase_2.tex` (versión actual, narrativa centrada en el incendio
  de Sam's) y `reporte_fase_2_v1_general.tex` (versión anterior, EDA general). Leen las figuras de
  `reports/figures/` (`\graphicspath{{figures/}{../../figures/}}`), así que funcionan en el repo y en Overleaf.
- `reports/fase-2/presentación-fase-2/`: presentación en Beamer con el tema midcentury-olive. Se compila con
  XeLaTeX, dos veces. Archivos:
  - `presentacion_fase_2.tex` (2026-11-16): **fases 1 y 2 juntas**. La consigna se actualizó: unos 20 minutos y
    alrededor de 12 diapositivas. Tiene 13 de contenido más 4 separadores, con narrativa de lo general a lo
    específico:
    - la pregunta y el público;
    - la **guía de la OMS 2021** (PM2.5: 15 µg/m³ en 24 h y 5 anual; PM10: 45 y 15);
    - fase 1: fuentes, descarga y calidad, y el cambio de PROAES a REMAH;
    - la limpieza;
    - fase 2: la ciudad (promedio anual de PM2.5 de 1.6 a 1.9 veces la guía en 2023-2025, todos los años), la
      serie, cuándo, temperatura, PCA y dónde.
  - `presentacion_fase_2_v1_sams.tex`: la versión anterior, centrada en el incendio de Sam's.
  - En `figures/` hay copias de las figuras, para usarlas en Overleaf.
- `src/plots.py` agrega dos figuras para la presentación: `fig_temperatura_pm25` y `fig_nodos_mapa`. Esta
  última muestra el exceso de cada nodo frente a la mediana de la ciudad a la misma hora, con 16 sensores
  comparables (Palma Dorada +38 %, Dunas +33 %, Pueblitos +32 %, Parque Industrial −34 %).
- Las figuras que llegaron con el commit a36898d se habían generado con un tidy anterior (PCA de 45.4 %).
  El 2026-11-16 se regeneraron con el tidy vigente, que da un PCA de 47.0 + 28.0 % y 11.8 % de días-nodo sobre
  la guía de la OMS. Las cifras del EDA en `reporte_fase_2_v1_general.tex` y en la sección "Hallazgos clave" de
  este archivo siguen siendo las anteriores.
- Figuras de los casos de incendios: `src/casos.py` (mapa estático con teselas de Esri cacheadas en
  `data/interim/tiles`). `src/features.py` calcula el Índice AIRE Y SALUD si el tidy no lo trae.

### Fase 3: sin empezar
`references/fase_3.md` está vacío. Lo esperado es integrar INEGI y ¿Cómo vamos? para responder los
"factores" de la pregunta, y terminar el tablero (`reports/dash.py`).

**Google Earth Engine (2026-11-20):** `notebooks/1.07-mcmt-procesamiento-gee.ipynb` es la tercera fase de `make data`
(`--solo gee`; `make data_gee` actualiza la caché).
- **Fuentes:** AOD MAIAC (`MODIS/061/MCD19A2_GRANULES`, desde 2000), Sentinel-5P (NO2, CO e índice de aerosoles, desde
  2018-07), FIRMS (focos a 50 y 150 km) y ERA5-Land horario (desde 2022-07). Los IDs, bandas y bits se verificaron contra
  el catálogo STAC.
- **Salidas:** `gee_satelite_hmo_diario.csv` (zona urbana), `gee_satelite_nodos_diario.csv` (pixel de cada sensor) y
  `gee_era5_hmo_horario.csv` (hora local de inicio, como REMAH).
- **Caché versionada** en `data/external/gee/<producto>/<producto>_<año>.csv.gz`: sin credenciales, la libreta arma los
  tidy desde ahí. Sin caché ni credenciales, `make data` salta la fase con un aviso.
- **Acceso:** el ID del proyecto está en `.env` (`GEE_PROJECT`, no versionado). Las credenciales están **dentro del
  contenedor** (`/root/.config/earthengine`), así que la descarga se corre con `podman exec ... make data_gee`.
- **Descarga (2026-11-20):** completa en ~15 min; caché de 4.7 MB. AOD 2000-02-24 a 2026-11-18, S5P hasta 2026-11-10/17,
  ERA5 hasta 2026-11-15. La zona urbana (207 km²) excluye Bahía Kino (98 km del centro).
- **Validación:** ERA5 vs RUOA: temperatura r = 0.98, viento r = 0.67, dirección 31° de diferencia mediana. El AOD
  **no sirve como sustituto directo de la PM2.5**: ρ = −0.32 crudo y +0.02 dentro de cada mes (el AOD es máximo en
  verano y la PM2.5 en invierno, por la inversión). El NO2 sí acompaña a la PM2.5 (ρ = +0.28; +0.21 dentro del mes).
  `aod_frac_polvo` es siempre 0 y `aod_frac_humo` casi siempre (se verificó que los bits funcionan sobre el Sahara).

**Exploración espacial de GEE (2026-11-20):** `notebooks/2.05-mcmt-exploracion-gee.ipynb` filtra cada dato de GEE con
perímetros del INEGI (`src/perimetro.py`, Marco Geoestadístico 2024 de Sonora en `data/raw/inegi/marco_geo/`, ~80 MB):
localidad urbana (CVEGEO 260300001, 204.3 km²), anillo de 10 km y municipio (16,908 km²). La 1.07 ahora también baja
`gee_firms_focos_hmo.csv` (79,468 focos con ubicación, ±1.5°) y `gee_mallas_hmo.csv` (promedios por año y temporada en
pixeles; las temporadas de varios años se piden año por año porque juntas exceden la memoria de GEE).
- NO₂: la ciudad tiene de 1.4 a 1.6 veces el del anillo; el domingo baja 19 %. CO sin diferencia urbana.
- Focos: ~11/año en la ciudad, 60 en el anillo y 367 en el resto del municipio (2001-2025), máximo en mayo-junio.
- Viento: en invierno, el 21.4 % de las horas viene del noroeste (7.4 % en verano).

**Historia de los incendios (2026-12-05):** `notebooks/4.01-css-historia-incendios-hmo.ipynb` cruza la 2.03 (vía
`src/casos.py`), el DENUE, la RUOA, FIRMS y los perímetros del INEGI. Genera
`docs/mapa_incendios.html`: una sola página con pestañas Waldo's y Sam's
(cada mapa en un `<iframe srcdoc>` del mismo archivo, coordinados con `postMessage`; dirección
`#caso=sams&hora=08&tema=oscuro`). Cada mapa abre centrado en el incendio, con zoom para ver todos los sensores urbanos.
- **Animación:** propia, en JavaScript dentro de un `MacroElement` de folium (no `TimestampedGeoJson`). Un cuadro por
  hora, 2 s cada uno (`PASO_MS`).
- **Decisiones del usuario:**
  - el viento sale **solo de la RUOA** (estación en la Universidad de Sonora, coordenadas exactas desconocidas); ERA5
    no se usa;
  - las direcciones van solo con **8 puntos cardinales** (N, NE, E, SE, S, SO, O, NO);
  - los "perímetros" son los **anillos de 2 y 5 km** alrededor del incendio; no hay radio por sensor;
  - "a favor del viento" = dentro del cono de ±22.5° y a 5 km o menos.
- **Contenido del mapa:** sensores con su PM2.5 escrito y el color del Índice AIRE Y SALUD, brújula en el panel, cono
  y flecha del viento, y los sensores aún no instalados casi transparentes.
- **Enlace:** `#caso=…&hora=HH`; `&tema=oscuro` abre en modo oscuro (por omisión, claro).
- **Interfaz (2026-12-05):** leyenda cerrada por omisión (botón ⓘ Leyenda), panel semitransparente y plegable,
  botones de humo y de modo oscuro en la barra de controles; el modo oscuro usa Esri World_Dark_Gray_Base.
  Transiciones suaves: fundido de la nube entre cuadros, flecha del viento (azul) interpolada en JS, texto atenuado.
- **Simulación de la nube de humo (`src/humo.py`, sección 4 de la 4.01):**
  - bocanadas lagrangianas cada 10 min, movidas con el viento **por minuto** de la RUOA (2026: `RUOA_erno_2026_MM.csv`;
    2025: `ruoa_complete_seasons` corregido +1 h);
  - dispersión urbana de Briggs con estabilidad Pasquill-Turner (viento y elevación solar, cielo despejado);
  - 100 miembros Monte Carlo (dirección AR(1) con la σθ de Yamartino, rapidez lognormal); contornos de P ≥ 5 % (zona
    del 95 %) y P ≥ 50 %;
  - no da concentraciones; **duración según notas de prensa** (tiempo hasta controlarlo): Sam's 8 h, Waldo's 3.5 h
    (`DURACION_H`; la 4.5 compara 2, 3, 5 y 8 h). Con 8 h la nube explica el máximo de Ley del Río a las 08 h (P = 0.84).
  - El mapa animado empieza `PREAMBULO_H` = 2 h antes del incendio y llega a las 23 h.
  - 100 miembros tardan ~21 s (8 h, Sam's); 1000 tardan ~280 s y ~2 GB, con áreas casi iguales (41.4 vs 42.3 km²).
  - Estación RUOA: 29.0814, −110.9706 (del encabezado del archivo 2026).
- **Reloj de la RUOA (2026-12-05):** los minutos de oct-dic 2025 venían 1 h atrasados (constante, no horario de verano);
  la 1.05 los recorre +1 h (`DESFASE_MINUTOS_2025`). El tidy quedó con 36,388 horas. En Waldo's el viento a las 15 h es
  del E, ya no del S. Los archivos 2026 y REMAH tienen el reloj correcto.
- **GitHub Pages (2026-12-05):** se publica desde `main` → `/docs` (`docs/.nojekyll`).
  - `docs/index.html` (2026-12-06, **pensada primero para celular**): historia para ciudadanía, escrita a mano. En
    celular el mapa ocupa toda la pantalla (sin capturar gestos: `pointer-events: none`), siempre visible.
    - **Carrusel horizontal en celular (2026-12-06):** la sección del mapa mide una pantalla (`.historia`, 100svh) y
      `.texto` se oculta. El script copia cada `.paso` a una tarjeta de `#pista` (scroll horizontal con
      `scroll-snap-type: x mandatory` y `scroll-snap-stop: always`).
      - Deslizar de lado avanza una tarjeta; deslizar hacia arriba o abajo sale de la sección (pidió el usuario: poder
        saltarse la animación).
      - Botones ‹ › y puntos (`#navegacion`) van debajo de la tarjeta activa; las vecinas solo asoman (150 px, atenuadas).
      - La tarjeta activa es la más cercana al centro de la pista.
      - Deslizar de lado **sobre el mapa** también cambia de tarjeta (`touchstart`/`touchend` en `.historia .mapa`,
        |dx| > 45 px y 1.5 veces |dy|); sobre la tarjeta lo resuelve el scroll nativo de la pista.
    - En escritorio (≥ 900 px) el texto va a la izquierda y el mapa a la derecha.
    - Cada paso (`data-caso`, `data-hora`, `data-vista` = `anillo` | `ciudad`) manda `postMessage({hx: "ir", arriba,
      abajo})`. `arriba` es el borde inferior medido del carrusel, así que el mapa se encuadra debajo de la tarjeta
      (antes, la tarjeta alta del giro tapaba el anillo).
    - En modo historia, la hora va abajo a la izquierda y se oculta la escala.
    - **Desplazamiento en celular (2026-12-06):**
      - El snap vertical por paso se quitó: aun con `scroll-snap-stop` se saltaba pasos con un deslizamiento fuerte.
        Solo queda `scroll-snap-align: start` en `.historia`, con `proximity`.
      - El mapa se mueve con `fitBounds` animado, no con `flyToBounds`, cuyo arco se veía como rebote.
      - Mientras el mapa se mueve (`movestart` a `moveend`) no se redibujan el humo ni la flecha; antes quedaban
        desfasados del incendio.
      - `arriba` va en escalones de 40 px.
    - El giro está en dos tarjetas: las madrugadas vecinas (05 h) y la gráfica del mediodía (12 h).
    - El fondo `#efefef` es provisional, mientras el usuario elige una paleta.
    - **Reloj del aire animado (2026-12-06):** con JavaScript, la gráfica es un SVG que se queda fija y dibuja las dos
      líneas hora por hora al bajar. Cada párrafo `.reloj-paso` (`data-hora`) marca una hora y entre párrafos la hora se
      interpola. Los datos salen de `docs/figuras/reloj_aire.json`, que escribe `fig_web_reloj_aire` en `src/plots.py`.
      Sin JavaScript, con `prefers-reduced-motion` o si falla `fetch` (p. ej., al abrir el archivo localmente) se ve el
      PNG.
  - **Modo historia del mapa** (`#historia` en la dirección de `mapa_incendios.html`): sin pestañas, paneles ni botones,
    solo hora y viento; acercado al anillo de 5 km (`flyToBounds`) y con el humo de la hora en bucle. El botón
    "Explorar ↗" abre el mapa completo en la hora visible.
  - Las libretas ya no tienen generador externo: el script `crear_4_01.py` se perdió con el scratchpad; se edita la 4.01
    directamente. **Sus cifras salen de la 4.01: si cambian los datos, hay que revisarlas.**
  - `docs/mapa_incendios.html`: lo escribe la 4.01 (sección 5.1).
  - **Guion de la historia web (2026-12-06, según `references/Taller_Storytelling_Datos.pptx.pdf`):**
    - Título provisional: «El recorrido invisible del humo: ¿Qué respiró Hermosillo tras dos grandes incendios?». La
      conclusión «Lo que no medimos también importa» (texto del usuario, 2026-12-06) va después de «Dos incendios, dos
      finales» y cierra con el lema: «Que no haya datos no significa que nadie haya respirado ese humo. Y, sobre todo,
      no significa que el aire estuviera limpio.» En la introducción, Sam's va «en Paseo del Río y Reforma, junto al
      río»: el guion decía «al norte», pero está ~2 km al SO de Waldo's.
    - «¿Qué haría la diferencia?» (2026-12-06) tiene dos listas: «Lo que puedes hacer tú» (revisar el aire en
      https://remah.unison.mx/, no quemar, reportar quemas y sensores apagados) y «Lo que hay que pedir» (sensores
      encendidos, más sensores, mostrar huecos). Se descartó «plantar árboles»: los datos no lo sostienen.
    - Orden: gancho (Waldo's y Sam's, en orden cronológico) → contexto con el **reloj del aire** → semáforo del aire → mapa: cómo leerlo → **Waldo's (caso 1)**
      → **Sam's (caso 2)** → giro → «dos finales» (Waldo's primero) → tres acciones y secciones plegables (método,
      «veces lo normal», límites, fuentes). Waldo's va primero por decisión del usuario (2026-12-06), en orden
      cronológico.
    - **Copy del usuario (2026-12-06):** `references/guion_web.md` (sin versionar todavía) es el texto que el usuario
      escribe para la historia; los corchetes indican la sección del HTML. Ya están aplicados la portada (Waldo's y
      luego Sam's, con su recuerdo del cubrebocas en el Centro de Gobierno), «Lo que no se ve», las cinco tarjetas del
      reloj y la sección nueva «El semáforo del aire» (cinco niveles de la NOM-172 y la guía de la OMS de 15 µg/m³ en 24
      h), antes del mapa. La redacción del mapa y del cierre está pendiente de su guion.
    - **Introducción (2026-12-06):** recuerdo del usuario (cubrebocas en el Centro de Gobierno) + dos fichas
      (Waldo's: 22 fallecidos; Sam's: 8 horas de fuego) + «¿A dónde se fue el humo?». El contexto de cada incendio
      pasó a su tarjeta de inicio. Se quitó el botón «Seguir el humo». Las 22 muertes y la «negligencia reportada»
      vienen del usuario (prensa) y no están verificadas con datos.
    - **Guía de la OMS (promedio diario de PM2.5 por sensor, días con ≥ 18 h, sin Bahía Kino; calculado el
      2026-12-06):**
      - Waldo's, 1 de noviembre: ningún sensor pasó de 15 (máximo 14.0; mediana 9.7); 0 horas en «Mala» del 25 de
        octubre al 8 de noviembre.
      - Sam's, 12 de febrero: Ley del Río 31.0, **el promedio diario más alto de cualquier sensor en el invierno
        2025-26** (878 días-sensor). Solo 2 de 12 sensores pasaron de 15 (Mariachi, 15.8).
      - Contexto: el 5 de febrero, sin incendio, 7 de 12 sensores pasaron de 15 (mediana 19.0). En el invierno 2025-26,
        el 26.1 % de los días-sensor pasa de 15 (otoño 2025: 10.4 %).
      - Horas en «Mala» en Ley del Río: 3 el 11, 2 el 12 y 6 el 13. El semáforo (NowCast de 12 h) casi no distingue
        el incendio. `ias_nivel` va de 0 (Buena) a 4.
    - Las tarjetas de inicio de cada caso en el mapa (`.capitulo`) son naranjas (`--capitulo: #c2410c`) con letras
      blancas; las demás anteponen el caso a la hora («Waldo's · 5:00 p.m.»). Las **fichas de la portada** son color
      carbón (`--carbon: #211c19`, el siniestro) con letras blancas y fecha y borde color brasa (`--brasa: #ff8a4c`).
    - **Lugares sensibles bajo el humo (sección 4.6 de la 4.01, 2026-12-06):** DENUE dentro de la zona más probable
      (probabilidad máxima del día ≥ 0.5).
      - Waldo's: 10 hospitales y clínicas (IMSS No. 2, Hospital San Benito…), 16 asilos y casas de asistencia y 7
        guarderías; las escuelas no se cuentan (sábado por la tarde).
      - Sam's: 29 escuelas y 5 guarderías en horario de clases (7 a 14 h) y 5 hospitales en el día; el Hospital
        General del Estado está en el límite (0.53).
      - Las frases van en la última tarjeta de Waldo's y en «Sam's · el día completo».
      - Decisión: el análisis industria–calidad del aire del DENUE **no** entra en la historia, porque no es
        concluyente y una capa de industrias sugeriría causalidad.
    - Tres visualizaciones: `fig_web_reloj_aire` (mediana horaria de invierno frente a verano), el mapa animado y
      `fig_web_dia_sin_limpiar` (Ley del Río de 11 a 14 h, del 8 al 16 de febrero). Se generan con
      `python -m src.plots --solo-web`, que las copia a `docs/figuras/`.
    - Lenguaje llano: «veces lo normal» en lugar de %, «semáforo oficial», «tapa de aire frío» y «2 de cada 3
      simulaciones». Los términos técnicos van solo en las secciones plegables.
    - **El giro:** la madrugada del 12 (+279 %) no es prueba suficiente, porque las del 11, 13 y 14 subieron igual o más
      (+348, +337 y +276 %). Lo distintivo es el mediodía: 3.5 veces lo normal, y ningún otro día de la semana pasa de
      1.69.
    - Cifras comunes con Medium: el máximo de Sam's es de 65 µg/m³ a las 11 h (no 64 a las 08 h); 12 sensores el día de
      Sam's y 7 el de Waldo's.
    - El aumento de las 08 h también aparece fuera de la nube (Cobach Reforma +117 %, Panteón Yáñez +113 %).
  - Falta: activar Pages en Settings, enlaces a las notas de prensa y frase central.

**DENUE automático (2026-11-18):** `notebooks/1.06-css-procesamiento-denue.ipynb` reemplaza al MCP.
- **Descarga:** baja la descarga masiva de Sonora (`denue_26_csv.zip`, sin token) a `data/raw/inegi/denue/` y
  registra la edición y el SHA-256 en `metadata.json`. El CSV viene en cp1252.
- **Salidas:** `data/processed/denue_hmo_tidy.csv` (39,059 establecimientos), `denue_fuentes_hmo.csv` (mismo formato
  que la versión del MCP, 122 fuentes con las **56 ladrilleras completas**) y `denue_conteos_hmo.csv`.
- **Validación contra el MCP:** 80 de 81 conteos iguales; solo el sector 56 difiere por 1. Los 117 establecimientos
  del MCP están en la descarga masiva.
- **Calidad:** se normalizaron 5 fechas con formato `2013 07`. Un registro está geocodificado en Ciudad Juárez y
  queda marcado con `coord_valida = False`.
- **Pendiente:** la 2.04 todavía lee `data/external/denue_mcp/` y sobrescribe `denue_fuentes_hmo.csv` con la versión
  del MCP.

**DENUE (2026-11-16):** `notebooks/2.04-css-datos-denue.ipynb` usa los datos de `data/external/denue_mcp/`, que se
obtuvieron con el MCP de INEGI y se versionan porque la libreta no puede repetir las consultas. Las consultas
están documentadas en el `README.md` de esa carpeta. Se consultó la edición vigente del DENUE (el registro más
reciente es de 2026-04; no hay versión 2025 separada). La libreta escribe `data/processed/denue_fuentes_hmo.csv`
y `denue_exposicion_nodos.csv`.
- **Distribución:** 39,060 establecimientos en total; los industriales son el 12.9 % y el 82.5 % de la
  manufactura es micro. Hay 56 ladrilleras en dos grupos: noroeste (25) y El Buey, al sur (24).
- **Relación con PM2.5** (16 nodos con sensor anterior, exceso frente a la mediana de la ciudad a la misma hora):
  con las ladrilleras, ρ = +0.49 (p = 0.054, no significativa); con cemento y concreto, ρ = −0.62 (negativa). Domina
  un gradiente noroeste-sureste.
- **Hipótesis:** las ladrilleras del noroeste explicarían el nivel alto de Palma Dorada, pero faltan datos de
  viento y de emisiones para confirmarlo.

## Hallazgos clave del EDA (cifras verificadas)

- **Estacionalidad:** la mediana de PM2.5 en diciembre-enero (9.0 a 10.3 µg/m³) es casi el doble que
  en julio-agosto (5.0). Por estación: invierno 8.7, otoño 6.2, primavera 6.0 y verano 5.3.
- **Ciclo diario:** máximo a las 6-7 h (8.0) y mínimo a las 14-15 h (4.2).
- **Sin tendencia anual clara:** la mediana anual de PM2.5 va de 5.5 a 6.8.
- **El 10.8 % de los días-nodo supera la guía diaria de la OMS** (15 µg/m³ de PM2.5).
- **Spearman:** PM2.5 y PM10 dan ρ = 0.97 (casi redundantes; razón mediana 0.75). Temperatura con
  PM da −0.31; temperatura con humedad, −0.42; la presión da ≈ 0.
- **PCA:** dos componentes explican el 71 %. PC1 (45.4 %) es un eje de contaminación y PC2 (25.6 %)
  uno meteorológico (humedad y presión). No hay clústeres, solo un gradiente continuo.
- **Faltantes:** se completaron las coordenadas de 2 nodos con el catálogo y se eliminaron CIF
  Altares y San Pedro. La presión con valor 0 se marcó como faltante y quedan 15,908 (4.83 %), todos
  de 4 nodos nuevos (Ley del Río, Panteón Yáñez (R), Mariachi, Zapata) que nunca miden presión; no
  se imputó. La cobertura es muy desigual: solo 5 nodos tienen datos de más del 85 % del periodo.
- **Outliers:** había valores imposibles en los crudos (−296 °C en Milla Unison, presión de 46,124
  hPa, humedad del 247 %). IQR marca el 9.4 % de PM2.5 y el 22 % de la presión con límites globales,
  por eso la presión se trató por nodo. Isolation Forest (contamination de 0.02) marca 6,272 de
  313,553. Se imputó con la mediana por (nodo, temporada) y los picos de partículas se conservaron.

## Preferencias del usuario

- Respuestas y documentos en español.
- Pide contenido listo para copiar en Overleaf, así que el LaTeX debe compilar con pdfLaTeX sin cambios.
- Las figuras van a `reports/figures/` y se generan con `src/plots.py`, no a mano.
- Nunca inventes cifras: calcúlalas sobre los datos y avisa cuando algo no se pudo verificar.
