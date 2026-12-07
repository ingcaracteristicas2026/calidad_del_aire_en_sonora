# El incendio que los sensores no vieron

*Dos incendios en menos de cuatro meses, 22 sensores y cuatro años de datos: qué respiró Hermosillo —y qué no alcanzamos a medir.*

> «Ese día, en el Centro de Gobierno nos pidieron usar cubrebocas. Más allá de un kilómetro, la ciudad siguió como si nada.»

En menos de cuatro meses, dos incendios sacudieron Hermosillo. El primero, en Waldo's, en pleno Centro, la tarde del 1 de noviembre de 2025: dejó, según los reportes de prensa, 22 personas fallecidas. El segundo, en Sam's Club, en Paseo del Río y Reforma, a las 3:30 de la madrugada del 12 de febrero de 2026: no hubo víctimas mortales, pero el fuego tardó unas ocho horas en controlarse.

Mientras ardían, había una pregunta que no era fácil de responder: ¿hasta dónde llegó el humo y qué respiró quien estaba en su camino?

Esto es lo que dicen cuatro años de mediciones, dos incendios y una red de sensores que, como todas las redes, tiene huecos. La versión interactiva, con el mapa hora por hora, está en [la historia web del proyecto](https://ingcaracteristicas2026.github.io/calidad_del_aire_en_sonora/).

## Una red con 22 ojos y muchos puntos ciegos

Trabajamos con casi 330 mil lecturas horarias de 22 sensores de la Red de Monitoreo Ambiental de Hermosillo ([REMAH](https://remah.unison.mx/)), entre julio de 2022 y agosto de 2026. Cada lectura trae partículas finas (PM2.5), partículas gruesas (PM10), temperatura, humedad y presión. Las PM2.5 son las que más importan para la salud: miden menos de 2.5 micrómetros —unas treinta veces menos que el grosor de un cabello— y llegan hasta lo más profundo de los pulmones.

La referencia es la guía de la Organización Mundial de la Salud de 2021: **15 microgramos por metro cúbico (µg/m³) como promedio diario** y 5 como promedio anual. Para dimensionarlo: la mediana diaria de la ciudad suele moverse entre 5 y 8 µg/m³, según la temporada.

Los datos alcanzan para ver patrones, no para cubrir la ciudad. Solo cinco sensores tienen datos de más del 85 % del periodo; otros ocho llevan menos de un año funcionando, y varios dejaron de reportar en 2023 o 2024. La red, además, creció entre los dos incendios: cuatro sensores nuevos empezaron a medir a finales de 2025 y principios de 2026. Entre ellos, Ley del Río, el que tres meses después sería testigo del incendio de Sam's. Una red de sensores no es una fotografía de la ciudad: es un mapa que se va llenando y vaciando.

## El peor momento del día

![Gráfica de partículas finas por hora del día en Hermosillo, 2022–2026. En invierno la línea sube de noche y de madrugada, entre 10 y 14 µg/m³, y baja a 4 a media tarde; en verano se mantiene cerca de 5. Una línea roja marca las 3:30 a.m., hora del incendio de Sam's.](figures/fig_web_reloj_aire.png)

*Valor típico (mediana) de partículas finas por hora, todos los sensores, julio de 2022 a agosto de 2026.*

El aire de Hermosillo tiene dos relojes. El del día: en invierno, la mediana sube a casi 14 µg/m³ a las 11 de la noche, baja a 4 a media tarde y vuelve a subir al caer la noche. El del año: en diciembre y enero la mediana mensual va de 9.0 a 10.3 µg/m³, casi el doble que en julio y agosto (5.0).

La explicación más consistente con los datos es la inversión térmica. En las noches frías el suelo se enfría rápido y el aire caliente queda encima, como una tapa: las partículas se acumulan cerca del suelo y no encuentran por dónde escapar. El sol rompe la tapa a mediodía —por eso invierno y verano se tocan a las 2 o 3 de la tarde— y al caer la noche vuelve a cerrarse. En verano, el calor del desierto mezcla la atmósfera hasta muy arriba y la tapa casi no se forma.

Por eso el incendio de Sam's empezó en el peor momento posible. A las 3:30 de la madrugada, el aire ya cargaba el doble de partículas que una madrugada de verano, y estaba tan estable que el humo no subía ni se mezclaba: viajaba pegado al suelo, en una franja angosta.

En cuatro años, la mediana anual de PM2.5 se mantuvo entre 5.5 y 6.8 µg/m³: no hay una tendencia clara a mejorar ni a empeorar. Lo que sí hay es un patrón que se repite: **el 11.8 % de los días-sensor del periodo supera la guía diaria de la OMS**. Y no se reparte igual: en el invierno 2025-26 pasó en el **26 % de los días-sensor** (uno de cada cuatro), frente al 10 % del otoño anterior. Pasar de 15 µg/m³ en invierno es lo normal, no la excepción.

## No todos los rumbos respiran igual

![Mapa de Hermosillo con el exceso porcentual de PM2.5 de cada sensor frente a la mediana de la ciudad a la misma hora. Palma Dorada +38 %, Dunas +33 %, Pueblitos +32 %, Parque Industrial −34 %.](figures/fig_nodos_mapa.png)

*PM2.5 de cada sensor frente a la mediana de la ciudad a la misma hora (2022–2026). Solo se incluyen sensores comparables.*

Cuando se compara cada sensor con la mediana de la ciudad a la misma hora, aparece un gradiente. Palma Dorada, al noroeste, mide 38 % más que la ciudad; Dunas, 33 %; Pueblitos, al norte, 32 %. En el otro extremo, Parque Industrial mide 34 % menos y Panteón Yáñez, 28 % menos.

El gradiente coincide con zonas de actividad. El directorio económico del INEGI (DENUE) ubicó 56 ladrilleras en la ciudad, concentradas en dos grupos: 25 al noroeste y 24 en El Buey, al sur. Los sensores con más ladrilleras cerca tienden a medir más alto (ρ = 0.49), pero con 16 sensores comparables el resultado no alcanza significancia estadística (p = 0.054). Es una pista, no una conclusión.

Ese detalle importa para leer el resto: si un incendio ocurre en una zona que ya mide alto, no basta con ver un número grande. Hay que comparar cada sensor consigo mismo, a la misma hora del día, contra las semanas anteriores. Es lo que hicimos.

## Sam's: cuando sí había un ojo cerca

![Mapa del incendio de Sam's con los sensores de la REMAH y su exceso porcentual de PM2.5 entre las 04:00 y las 14:00 del 12 de febrero de 2026. Ley del Río +249 %, UES +152 %, Panteón Yáñez +94 %.](figures/fig_sams_mapa.png)

*Promedio de 04:00 a 14:00 del 12 de febrero de 2026, como % sobre lo habitual de cada nodo a la misma hora.*

Esa madrugada reportaron 12 de los 22 sensores. Uno de ellos, **Ley del Río, estaba a 0.4 km de la tienda** y justo hacia donde soplaba el viento. Antes del incendio marcaba entre 11 % y 63 % por encima de lo habitual; a las 5:00 saltó a 55 µg/m³, un 279 % más de lo normal para esa hora. Se mantuvo entre 180 % y 319 % por encima hasta las 14:00 y su pico, cerca de 65 µg/m³ a las 11:00, fue mayor que el de cualquiera de los 28 días anteriores.

Para leer esos porcentajes: comparamos cada lectura con lo que ese mismo sensor suele marcar a esa misma hora en las cuatro semanas previas. **+100 % es el doble; +279 %, casi cuatro veces.**

El resto de la ciudad, a la misma hora, estaba por debajo de lo normal (mediana de −9 %). Esa es la firma de un evento local: un sensor se dispara mientras sus vecinos no.

El promedio del día en Ley del Río fue de **31 µg/m³, el doble de la guía diaria de la OMS**. Fue el día más alto de cualquier sensor en todo el invierno 2025-26, y solo 2 de los 12 sensores activos pasaron de 15 µg/m³ ese día. (El 5 de febrero, sin incendio, pasaron 7.) En el semáforo oficial, el Índice AIRE Y SALUD de la NOM-172-SEMARNAT-2019 marcó "Mala" durante dos horas.

La señal no se quedó en la tienda. Entre las 8:00 y las 11:00, el corredor norte tuvo su mayor subida de la semana: Panteón Yáñez (a 4.0 km) +289 %, Cobach Reforma (4.6 km) +275 % y UES (5.9 km) +553 %. Al poniente, Dunas y Palma Dorada (a 8 y 10 km) no pasaron de +31 %. Promediando de 4:00 a 14:00, los nodos del norte quedaron entre +47 % y +152 %, y en ninguno de ellos otro día de esa semana pasó de +47 %.

Pero hay una trampa. A las 8:00 también subieron sensores que la simulación deja **fuera** de la nube, como Cobach Reforma (+117 %) y Panteón Yáñez (+113 %). Parte del aumento de la mañana fue de toda la ciudad, no solo del incendio. Esa distinción es la que separa un dato de una historia bonita.

## Waldo's: el humo que nadie vio

![Gráfica de barras comparando la respuesta del sensor activo más cercano en Waldo's (Cárcamo, a 2.0 km, con huecos) y en Sam's (Ley del Río, a 0.4 km).](figures/fig_comparacion_casos.png)

*Respuesta del nodo activo más cercano a cada incendio en las 6 horas previas y las 12 posteriores. ×: hora sin lectura.*

El 1 de noviembre de 2025 solo reportaron 7 de los 22 sensores. El activo más cercano, Cárcamo, estaba a 2.0 km y **no tenía lecturas de 7:00 a 17:00**: un hueco que se repite casi a diario desde agosto de 2025 y que ya viene así en el archivo de la REMAH. Panteón Yáñez, a 2.7 km, estaba apagado desde el 31 de octubre; Mariachi, a 1 km, todavía no se instalaba. A las 15:03, cuando empezó el incendio, el sensor más cercano que reportaba estaba a 3.5 km.

En las 12 horas posteriores, Cárcamo llegó como máximo a +42 %, y la tarde del incendio quedó dentro del rango de los días vecinos: subidas parecidas o mayores ocurrieron el 30 de octubre y el 5 de noviembre, sin incendio. Ningún sensor registró el humo.

Para los datos, el aire de la ciudad estuvo bien ese día: **ningún sensor llegó a 15 µg/m³ de promedio diario** (el máximo fue 14.0 y la mediana, 9.7) y, en la quincena alrededor del incendio, ninguno pasó a "Mala" en el semáforo.

![GIF del mapa de Waldo's, hora por hora: la mancha de humo sale del centro hacia el oeste y luego al norte, y a las 17:00 pasa sobre el sensor Panteón Yáñez, que estaba apagado.](figures/gif_humo_waldos.gif)

*El humo de Waldo's, hora por hora (15:00 a 20:00 del 1 de noviembre de 2025). A las 17:00 la mancha pasa sobre Panteón Yáñez; el sensor, apagado desde el día anterior, aparece vacío.*

No podemos decir que el aire estuviera limpio. Podemos decir que no lo sabemos.

## Reconstruir el humo sin verlo

Para el segundo incendio teníamos algo que faltaba en el primero: viento medido minuto a minuto en la estación de la Red Universitaria de Observatorios Atmosféricos (RUOA), en la Universidad de Sonora, a 1.6 km de Sam's.

Con ese viento simulamos la nube. Cada 10 minutos sale una "bocanada" de humo que el viento va moviendo; su tamaño depende de qué tan revuelta esté la atmósfera, que de noche es poco y al mediodía mucho. Como una sola estación no representa a toda la ciudad, repetimos la simulación **100 veces** cambiando un poco la dirección y la rapidez del viento. La zona clara del mapa es donde el humo apareció en al menos 5 de cada 100 escenarios; la oscura, donde apareció en la mitad.

![GIF del mapa de Sam's, hora por hora: la mancha de humo avanza hacia el sur de la ciudad y el sensor Ley del Río queda dentro de ella; su lectura sube de 10 a 65 µg/m³.](figures/gif_humo_sams.gif)

*El humo de Sam's, hora por hora (3:00 a 14:00 del 12 de febrero de 2026). Cada círculo es un sensor con su PM2.5 de esa hora; el color, el semáforo oficial; la mancha café, la zona donde pudo estar el humo.*

En Sam's, la nube avanzó primero al oeste y al suroeste y luego se quedó sobre el sur de la ciudad. La zona del 95 % llegó a 41 km² y fue una franja angosta: la noche estable no deja que el humo se abra. **Ley del Río fue el único sensor activo dentro de la nube.** La simulación lo coloca ahí en 66 % de los escenarios a las 5:00 y en 84 % a las 8:00. Y cuando la simulación ponía a Ley del Río dentro de la nube, la mediana del exceso era +296 %; cuando lo dejaba fuera, +5 %.

En Waldo's, la nube se movió primero al oeste y luego al norte, y se disipó hacia las 19:50. A las 17:00 pasó sobre Panteón Yáñez en 52 % de los escenarios, pero el sensor estaba apagado; a las 16:00 rozó Mariachi en 21 %, y Mariachi aún no existía. **Ningún sensor activo quedó en su camino.** La red no podía ver ese incendio, aunque el humo estuviera ahí.

La simulación no dice cuánto humo había: no se conoce cuánto emitió cada incendio. Dice por dónde pasó probablemente el humo, que es distinto y, para el caso, suficiente. El mapa completo, con las dos noches y la hora que quieras, está en [la historia interactiva](https://ingcaracteristicas2026.github.io/calidad_del_aire_en_sonora/mapa_incendios.html).

## ¿Quién estaba debajo del humo?

La simulación no solo dice por dónde fue el humo: también permite cruzarlo con quién estaba ahí. Usando el directorio de establecimientos del INEGI (DENUE), contamos los lugares con población vulnerable dentro de la zona donde al menos la mitad de las simulaciones pusieron humo.

En Waldo's, esa zona (12.6 km²) cubre el Centro: **10 hospitales y clínicas** —entre ellos el IMSS No. 2 y el Hospital San Benito—, **16 asilos y casas de asistencia** y 7 guarderías. Era sábado por la tarde, así que no contamos escuelas. Ninguno de los sensores encendidos estaba ahí.

En Sam's, la zona (11.9 km²) incluía, en horario de clases (de 7 a 14 h), **29 escuelas** y 5 guarderías, y a lo largo del día, **5 hospitales**: el Hospital General del Estado —justo en el borde de la zona, con 53 % de probabilidad—, el Hospital CIMA, el Centro Estatal de Oncología, el Hospital Psiquiátrico Cruz del Norte y Urgencima.

Son estimaciones. El DENUE es la edición vigente, no la del día del incendio, y la zona dice por dónde pudo pasar el humo, no cuánto llegó a cada lugar. Pero le ponen una escala humana a una mancha en un mapa.

## Lo que no podemos afirmar

El incendio de Sam's coincidió con un episodio invernal que ya había empezado. La madrugada del 11 de febrero, un día **antes** del incendio, Ley del Río ya había subido entre +226 % y +348 %, y repitió esos niveles las madrugadas del 13 y del 14.

Por eso el pico de la madrugada no alcanza como prueba. Lo que distingue al 12 de febrero es el mediodía: cuando el aire suele limpiarse, Ley del Río siguió en **3.5 veces lo normal (+250 %)**, y ningún otro día de esa semana pasó de 1.7 veces.

![Barras de Ley del Río a mediodía, del 8 al 16 de febrero de 2026. El jueves 12 llega a 3.5 veces lo normal; ningún otro día pasa de 1.7.](figures/fig_web_dia_sin_limpiar.png)

*Ley del Río, de 11 a.m. a 2 p.m., como veces lo normal, del 8 al 16 de febrero de 2026.*

El semáforo tampoco distingue el incendio: como promedia 12 horas, marcó "Mala" en Ley del Río 3 horas el 11 de febrero, 2 el 12 y 6 el 13. En el índice, el día del incendio no fue el peor de la semana.

Hay más límites, y conviene decirlos:

- **Pocos sensores.** Reportaron 7 sensores el día de Waldo's y 12 el de Sam's. Con eso no hay potencia para pruebas estadísticas; los resultados son exploratorios.
- **Satélites.** El sistema de detección de incendios de la NASA (FIRMS) no detectó ninguno de los dos incendios, así que no hay una segunda medición de su tamaño.
- **Duración.** Usamos el tiempo que, según notas de prensa, tomó controlar cada incendio: 8 horas en Sam's y 3.5 en Waldo's. "Controlado" no significa que haya salido humo todo ese tiempo con la misma fuerza.
- **Calidad de la red.** Dos sensores reportan series idénticas (uno está mal etiquetado), un sensor nuevo mide en enteros y con un nivel habitual más alto, y hay huecos diarios que ya vienen en el archivo fuente.

## Qué haría falta para no volver a perder un incendio

La lección no es que la red de Hermosillo sea mala. Es que una red de bajo costo, joven y desigual puede perder un evento grande por una razón trivial: un sensor apagado unos días, o uno que aún no se instala.

**Lo que puedes hacer tú**

1. **Revisa el aire antes de salir** en el [portal de la REMAH](https://remah.unison.mx/), sobre todo en madrugadas y noches de invierno. Si hay humo cerca, cierra ventanas y evita hacer ejercicio al aire libre.
2. **No quemes basura, hojas ni lotes baldíos.** En las noches frías ese humo se queda atrapado sobre la ciudad.
3. **Reporta incendios y quemas, y pregunta por los sensores apagados de tu zona.** Los huecos se cierran cuando alguien los nota.

**Lo que hay que pedir**

1. **Mantener los sensores encendidos.** En Waldo's, el humo pasó por donde Panteón Yáñez habría estado midiendo, y en Sam's el sensor que lo vio tenía tres meses de instalado. El mantenimiento vale más que el equipo nuevo.
2. **Poner sensores donde hacen falta.** El gradiente noroeste-sureste y las ladrilleras de El Buey sugieren dónde hace falta densidad de medición, no solo cobertura nominal.
3. **Mostrar los huecos.** Un mapa que dice "sin dato" es más honesto —y más útil— que uno que interpola y aparenta que todo está bien.

Y hay que decirlo a quien corresponda: la serie duplicada, el hueco diurno de Cárcamo y la diferencia de nivel entre sensores nuevos y viejos son problemas que la REMAH puede corregir, y que cambian la lectura de cualquier evento.

## Lo que no medimos también importa

Cuatro años de datos dicen que el aire de Hermosillo tiene un ritmo claro —invierno y madrugada— y que sus niveles típicos no son alarmantes, aunque uno de cada cuatro días de invierno rebase la guía de la OMS. Dicen también que la ciudad no respira igual en todos lados, y que la diferencia entre saber y no saber qué pasó un día puede ser un sensor a 400 metros o a 3.5 kilómetros.

El 12 de febrero de 2026 la red vio el humo. El 1 de noviembre de 2025 no. No porque el segundo incendio fuera menos real, sino porque no había con qué mirarlo.

Que no haya datos no significa que nadie haya respirado ese humo. Y, sobre todo, no significa que el aire que respiramos estuviera limpio.

· · ·

**Cómo lo hicimos.** Usamos las lecturas horarias de la REMAH (julio de 2022 a agosto de 2026) y el viento por minuto de la estación RUOA de Hermosillo. Para cada incendio comparamos cada sensor con su propio nivel habitual a la misma hora en los 28 días previos, y luego con los días vecinos. El índice AIRE Y SALUD se calcula según la NOM-172-SEMARNAT-2019, con su promedio móvil de 12 horas. La nube de humo se simuló con dispersión urbana de Briggs, estabilidad de Pasquill-Turner y 100 miembros de Monte Carlo que perturban dirección y rapidez del viento. Los lugares sensibles se cuentan con el DENUE dentro de la zona donde al menos la mitad de las simulaciones pusieron humo. Todo el código, las libretas y el mapa están en el repositorio: [github.com/ingcaracteristicas2026/calidad_del_aire_en_sonora](https://github.com/ingcaracteristicas2026/calidad_del_aire_en_sonora).

**Fuentes.** Red de Monitoreo Ambiental de Hermosillo ([REMAH](https://remah.unison.mx/)); Red Universitaria de Observatorios Atmosféricos (RUOA, UNAM); INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE) y Marco Geoestadístico; NASA FIRMS. Guía de calidad del aire de la OMS (2021) y NOM-172-SEMARNAT-2019.

*Carlos Iván Sotomayor Samaniego, Manuel Crisólogo Monge Tinoco y Manuel Francisco Valenzuela Maldonado. Proyecto de la materia Ingeniería de Características, Maestría en Ciencia de Datos.*

---

# Ficha de publicación (no forma parte del artículo)

- **Título:** El incendio que los sensores no vieron
- **Subtítulo:** Dos incendios en menos de cuatro meses, 22 sensores y cuatro años de datos: qué respiró Hermosillo —y qué no alcanzamos a medir.
- **Tags:** Calidad del aire · Hermosillo · Ciencia de datos · Medio ambiente · Datos
- **Largo:** ~3,470 palabras (13 min de lectura)
- **Imágenes:** 7 (5 figuras y 2 GIF), en `reports/figures/`, en el orden en que aparecen.
- **Enlaces ya publicados:** historia web `https://ingcaracteristicas2026.github.io/calidad_del_aire_en_sonora/` (verificada, responde 200) y portal de la REMAH `https://remah.unison.mx/`.

## Los GIF del mapa (ya están hechos)

- `reports/figures/gif_humo_sams.gif`: 960 × 540, 12 cuadros (3:00 a 14:00), **3.0 MB**, bucle de unos 12 s.
- `reports/figures/gif_humo_waldos.gif`: 960 × 540, 6 cuadros (15:00 a 20:00), **1.5 MB**, bucle de unos 7 s.

Se suben a Medium **como una imagen normal** (arrastrarlos o con el botón de imagen): se reproducen solos, en bucle y sin sonido. No hace falta YouTube ni que el lector salga de la nota.

Cómo se hicieron: una captura de `docs/mapa_incendios.html` por hora con Edge en modo headless (`#caso=sams&hora=HH&historia`), y los PNG se reducen a 960 × 540 y se cuantizan a 256 colores con Pillow. El script `reports/gif/crear_gif.py` lo repite:

```bash
python reports/gif/crear_gif.py --caso sams     # 03:00 a 14:00
python reports/gif/crear_gif.py --caso waldos   # 15:00 a 20:00
```

Necesita Edge o Chrome y conexión, porque las teselas del mapa vienen de Esri. Con 256 colores el verde de los sensores se conserva; con 128 se volvía oliva oscuro.

**Sobre imageio.** Hace exactamente lo mismo: `imageio.v3.imwrite("salida.gif", cuadros, duration=900, loop=0)`. No está instalado en el entorno del proyecto (Pillow sí), así que el script usa Pillow; si prefieres imageio, instálalo y sustituye `armar_gif()` por esa llamada.

Si algún día quieres video (con audio o más de ~15 s), súbelo a YouTube (no listado) o Vimeo y pega la URL sola en una línea del editor: [la ayuda de Medium](https://help.medium.com/hc/en-us/articles/225168768-Writing-and-publishing-your-first-story) explica el embed. El reel vertical de `reports/reel/` (9:16) no sirve aquí: en la columna de Medium se ve como una torre.

**Nota.** La espera de 25 s por captura hace que el reloj caiga en la hora exacta; si la bajas, puede caer en :20 o :30. Si cambia la simulación o el mapa, hay que regenerarlos con el script.

## Alt text

1. Gráfica de partículas finas por hora del día en Hermosillo, 2022–2026; en invierno la línea sube de noche y de madrugada y baja a media tarde; una línea roja marca las 3:30 a.m.
2. Mapa de Hermosillo con el exceso porcentual de PM2.5 de cada sensor frente a la mediana de la ciudad; Palma Dorada +38 %, Parque Industrial −34 %.
3. Mapa del incendio de Sam's con anillos de 2 y 5 km y el exceso de PM2.5 de cada sensor entre las 04:00 y las 14:00.
4. Barras comparando la respuesta del sensor activo más cercano en Waldo's (Cárcamo, 2 km, con huecos) y en Sam's (Ley del Río, 0.4 km, +279 %).
5. GIF del mapa de Waldo's hora por hora: la mancha de humo sale del centro hacia el oeste y luego al norte, y a las 17:00 pasa sobre el sensor Panteón Yáñez, apagado.
6. GIF del mapa de Sam's hora por hora: la mancha de humo avanza hacia el sur de la ciudad, el sensor Ley del Río queda dentro de ella y su lectura sube de 10 a 65 µg/m³.
7. Barras de Ley del Río a mediodía del 8 al 16 de febrero de 2026; el día 12 llega a 3.5 veces lo normal y los demás no pasan de 1.7.

## Notas de verificación

1. **Pico de Sam's: 65 µg/m³ a las 11:00.** Es la cifra que fijó el equipo para que coincidan la historia web, el reel y Medium. La tabla resumen de la libreta 4.01 (sección 6) todavía dice «08 h … su máximo: 64 µg/m³»; conviene corregirla para que no vuelva a circular el dato viejo.
2. **22 personas fallecidas.** Viene de la historia web y de notas de prensa, no de los datos. Falta el enlace a la nota; agrégalo en la introducción antes de publicar.
3. **Lugares sensibles.** Son conteos del DENUE (edición vigente) dentro de la zona con probabilidad ≥ 0.5; no son la situación del día del incendio. La libreta 4.01, sección 4.6, tiene el detalle.
4. **Día más alto del invierno.** 31.0 µg/m³ de Ley del Río es el promedio diario más alto de cualquier sensor en el invierno 2025-26 (878 días-sensor), con días de al menos 18 horas medidas.
5. **Títulos alternativos:** «El recorrido invisible del humo: ¿qué respiró Hermosillo tras dos grandes incendios?» (el de la historia web, si quieres que ambos coincidan) y «¿A dónde se fue el humo? Dos incendios y los huecos del aire en Hermosillo».
6. El artículo evita tablas y notas al pie a propósito: el editor de Medium no las conserva bien al pegar.
