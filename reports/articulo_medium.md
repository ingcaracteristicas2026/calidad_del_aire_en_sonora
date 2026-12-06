

1. Creo que sería interesante poner un enlace al mapa.


# El incendio que los sensores no vieron

*Dos incendios en Hermosillo, 22 sensores y cuatro años de datos: lo que la red alcanza a ver del aire que respiramos —y lo que se le escapa.*

A las 3:30 de la madrugada del 12 de febrero de 2026 se incendió la tienda Sam's, junto al río Sonora. A 400 metros, un sensor de la Red de Monitoreo Ambiental de Hermosillo (REMAH) siguió midiendo. Hora y media después, a las 5:00, ese sensor registraba **279 % más partículas finas de lo habitual para esa hora**. La ciudad dormía; el sensor no.

Poco más de tres meses antes, el 1 de noviembre de 2025, se había incendiado una tienda Waldo's en el centro. A las tres de la tarde, el sensor más cercano que estaba reportando quedaba a 3.5 kilómetros. Esa tarde no hubo registro del humo.

Misma ciudad, mismo método, misma red. La diferencia no fue el tamaño del fuego: fue que uno de los dos incendios tenía un ojo cerca.

## Una red con 22 ojos y muchos puntos ciegos

Trabajamos con casi 330 mil lecturas horarias de 22 sensores de la REMAH, entre julio de 2022 y agosto de 2026. Cada lectura trae partículas finas (PM2.5), partículas gruesas (PM10), temperatura, humedad y presión. Las PM2.5 son las que más importan para la salud: miden menos de 2.5 micrómetros —unas treinta veces menos que el grosor de un cabello— y llegan hasta lo más profundo de los pulmones.

La referencia es la guía de la Organización Mundial de la Salud de 2021: **15 microgramos por metro cúbico (µg/m³) como promedio diario** y 5 como promedio anual. Para dimensionarlo: la mediana diaria de la ciudad suele moverse entre 5 y 8 µg/m³, según la temporada.

Los datos alcanzan para ver patrones, no para cubrir la ciudad. Solo cinco sensores tienen datos de más del 85 % del periodo; otros ocho llevan menos de un año funcionando, y varios dejaron de reportar en 2023 o 2024. La red, además, creció entre los dos incendios: cuatro sensores nuevos empezaron a medir a finales de 2025 y principios de 2026. Entre ellos, Ley del Río, el que tres meses después sería testigo del incendio de Sam's. Una red de sensores no es una fotografía de la ciudad: es un mapa que se va llenando y vaciando.

## El reloj de una ciudad en el desierto

![Mapa de calor de la mediana de PM2.5 por mes y hora del día en Hermosillo, 2022–2026. Las concentraciones más altas aparecen en las noches y mañanas de invierno.](figures/fig_hallazgo_principal.png)

*Mediana de PM2.5 por mes y hora del día, todos los sensores, 2022–2026. Las concentraciones más altas se concentran en las noches y mañanas de invierno.*

Hay dos relojes superpuestos. El del día: la mediana sube a unos 8 µg/m³ entre las 6 y las 7 de la mañana, con el arranque del tráfico, y baja a 4.2 entre las 14 y las 15, cuando el sol calienta y el aire se mezcla. El del año: en diciembre y enero la mediana mensual va de 9.0 a 10.3 µg/m³, casi el doble que en julio y agosto (5.0).

La explicación más consistente con los datos es la inversión térmica. En las noches frías de invierno el suelo se enfría rápido y el aire caliente queda encima, como una tapa: las partículas se acumulan cerca del suelo y no encuentran por dónde escapar. En verano, el calor del desierto hace lo contrario y mezcla la atmósfera hasta muy arriba. Por eso la temperatura es la variable meteorológica más asociada a las partículas (ρ ≈ −0.3): a menor temperatura, más contaminación. No es que el frío contamine; es que el frío encierra.

En cuatro años, la mediana anual de PM2.5 se mantuvo entre 5.5 y 6.8 µg/m³: no hay una tendencia clara a mejorar ni a empeorar. Lo que sí hay es un patrón que se repite: **casi el 12 % de los días-sensor** (un día en un sensor con datos suficientes) **supera la guía diaria de la OMS**. Cada invierno, el promedio móvil de 30 días cruza la línea de los 15 µg/m³, y en verano baja a la mitad.

## No todos los rumbos respiran igual

![Mapa de Hermosillo con el exceso porcentual de PM2.5 de cada sensor frente a la mediana de la ciudad a la misma hora. Palma Dorada +38 %, Dunas +33 %, Pueblitos +32 %, Parque Industrial −34 %.](figures/fig_nodos_mapa.png)

*PM2.5 de cada sensor frente a la mediana de la ciudad a la misma hora (2022–2026). Solo se incluyen sensores comparables.*

Cuando se compara cada sensor con la mediana de la ciudad a la misma hora, aparece un gradiente. Palma Dorada, al noroeste, mide 38 % más que la ciudad; Dunas, 33 %; Pueblitos, al norte, 32 %. En el otro extremo, Parque Industrial mide 34 % menos y Panteón Yáñez, 28 % menos.

El gradiente coincide con zonas de actividad. El directorio económico del INEGI (DENUE) ubicó 56 ladrilleras en la ciudad, concentradas en dos grupos: 25 al noroeste y 24 en El Buey, al sur. Los sensores con más ladrilleras cerca tienden a medir más alto (ρ = 0.49), pero con 16 sensores comparables el resultado no alcanza significancia estadística (p = 0.054). Es una pista, no una conclusión.

Ese detalle importa para leer el resto: si un incendio ocurre en una zona que ya mide alto, no basta con ver un número grande. Hay que comparar cada sensor consigo mismo, a la misma hora del día, contra las semanas anteriores. Es lo que hicimos.

## Sam's: cuando sí había un ojo cerca

![Mapa del incendio de Sam's con los sensores de la REMAH y su exceso porcentual de PM2.5 entre las 04:00 y las 14:00 del 12 de febrero de 2026. Ley del Río +249 %, UES +152 %, Panteón Yáñez +94 %.](figures/fig_sams_mapa.png)

*Promedio de 04:00 a 14:00 del 12 de febrero de 2026, como % sobre lo habitual de cada nodo a la misma hora.*

Esa madrugada reportaron 12 de los 22 sensores. Uno de ellos, **Ley del Río, estaba a 0.4 km de la tienda** y justo hacia donde soplaba el viento. Antes del incendio marcaba entre 11 % y 63 % por encima de lo habitual; a las 5:00 saltó a +279 %, y se mantuvo entre +180 % y +319 % hasta las 14:00.

El resto de la ciudad, a la misma hora, estaba por debajo de lo normal (mediana de −9 %). Esa es la firma de un evento local: un sensor se dispara mientras sus vecinos no.

El promedio del día en Ley del Río fue de **31 µg/m³, el doble de la guía diaria de la OMS**, con 17 horas por encima de 15 µg/m³. Su pico, cerca de 65 µg/m³ hacia el mediodía, superó en 86 % su nivel alto habitual (el percentil 95 de las cuatro semanas previas) y fue mayor que el de cualquiera de los 28 días anteriores. En el semáforo oficial, el Índice AIRE Y SALUD de la NOM-172-SEMARNAT-2019 marcó "Mala" durante dos horas.

La señal no se quedó en la tienda. Entre las 8:00 y las 11:00, el corredor norte tuvo su mayor subida de la semana: Panteón Yáñez (a 4.0 km) +289 %, Cobach Reforma (4.6 km) +275 % y UES (5.9 km) +553 %. Al poniente, Dunas y Palma Dorada (a 8 y 10 km) no pasaron de +31 %. Promediando de 4:00 a 14:00, los nodos del norte quedaron entre +47 % y +152 %, y en ninguno de ellos otro día de esa semana pasó de +47 %.

Pero hay una trampa. A las 8:00 también subieron sensores que la simulación deja **fuera** de la nube, como Cobach Reforma (+117 %) y Panteón Yáñez (+113 %). Parte del aumento de la mañana fue de toda la ciudad, no solo del incendio. Esa distinción es la que separa un dato de una historia bonita.

## Waldo's: el humo que nadie vio

![Gráfica de barras comparando la respuesta del sensor activo más cercano en Waldo's (Cárcamo, a 2.0 km, con huecos) y en Sam's (Ley del Río, a 0.4 km).](figures/fig_comparacion_casos.png)

*Respuesta del nodo activo más cercano a cada incendio en las 6 horas previas y las 12 posteriores. ×: hora sin lectura.*

El 1 de noviembre de 2025 solo reportaron 7 de los 22 sensores. El activo más cercano, Cárcamo, estaba a 2.0 km y **no tenía lecturas de 7:00 a 17:00**: un hueco que se repite casi a diario desde agosto de 2025 y que ya viene así en el archivo de la REMAH. Panteón Yáñez, a 2.7 km, estaba apagado desde el 31 de octubre; Mariachi, a 1 km, todavía no se instalaba. A las 15:03, cuando empezó el incendio, el sensor más cercano que reportaba estaba a 3.5 km.

En las 12 horas posteriores, Cárcamo llegó como máximo a +42 %, y la tarde del incendio quedó dentro del rango de los días vecinos: subidas parecidas o mayores ocurrieron el 30 de octubre y el 5 de noviembre, sin incendio. Ningún sensor registró el humo.

No podemos decir que el aire estuviera limpio. Podemos decir que no lo sabemos.

## Reconstruir el humo sin verlo

Para el segundo incendio teníamos algo que faltaba en el primero: viento medido minuto a minuto en la estación de la Red Universitaria de Observatorios Atmosféricos (RUOA), en la Universidad de Sonora, a 1.6 km de Sam's.

Con ese viento simulamos la nube. Cada 10 minutos sale una "bocanada" de humo que el viento va moviendo; su tamaño depende de qué tan revuelta esté la atmósfera, que de noche es poco y al mediodía mucho. Como una sola estación no representa a toda la ciudad, repetimos la simulación **100 veces** cambiando un poco la dirección y la rapidez del viento. La zona clara del mapa es donde el humo apareció en al menos 5 de cada 100 escenarios; la oscura, donde apareció en la mitad.

En Sam's, la nube avanzó primero al oeste y al suroeste y luego se quedó sobre el sur de la ciudad. La zona del 95 % llegó a 41 km² y fue una franja angosta: la noche estable no deja que el humo se abra. **Ley del Río fue el único sensor activo dentro de la nube.** La simulación lo coloca ahí en 66 % de los escenarios a las 5:00 y en 84 % a las 8:00. Y cuando la simulación ponía a Ley del Río dentro de la nube, la mediana del exceso era +296 %; cuando lo dejaba fuera, +5 %.

En Waldo's, la nube se movió primero al oeste y luego al norte, y se disipó hacia las 19:50. A las 17:00 pasó sobre Panteón Yáñez en 52 % de los escenarios, pero el sensor estaba apagado; a las 16:00 rozó Mariachi en 21 %, y Mariachi aún no existía. **Ningún sensor activo quedó en su camino.** La red no podía ver ese incendio, aunque el humo estuviera ahí.

La simulación no dice cuánto humo había: no se conoce cuánto emitió cada incendio. Dice por dónde pasó probablemente el humo, que es distinto y, para el caso, suficiente.

## Lo que no podemos afirmar

![Mapa de calor de Ley del Río del 8 al 16 de febrero de 2026, con el 12 de febrero recuadrado. Las madrugadas del 11, 13 y 14 también aparecen elevadas.](figures/fig_sams_dias_vecinos.png)

*Ley del Río, % sobre lo habitual por día y hora, del 8 al 16 de febrero de 2026. Recuadro: día del incendio; línea punteada: 03:30.*

El incendio de Sam's coincidió con un episodio invernal que ya había empezado. La madrugada del 11 de febrero, un día **antes** del incendio, Ley del Río ya había subido entre +226 % y +348 %, y repitió esos niveles las madrugadas del 13 y del 14. En el índice oficial, el 12 de febrero no fue el peor día de la semana: 3 horas "Mala" el 11, 2 el 12 y 6 el 13.

Por eso los días siguientes no se le pueden atribuir al incendio. Lo que sí distingue al 12 de febrero es lo que ocurrió de día: al mediodía (11 a 14 h) Ley del Río promedió +250 %, cuando ningún otro día del 8 al 16 de febrero pasó de +69 %. Esa persistencia diurna es la huella más difícil de explicar sin el incendio.

Hay más límites, y conviene decirlos:

- **Pocos sensores.** Reportaron 7 sensores el día de Waldo's y 12 el de Sam's. Con eso no hay potencia para pruebas estadísticas; los resultados son exploratorios.
- **Satélites.** El sistema de detección de incendios de la NASA (FIRMS) no detectó ninguno de los dos incendios, así que no hay una segunda medición de su tamaño.
- **Duración.** Usamos el tiempo que, según notas de prensa, tomó controlar cada incendio: 8 horas en Sam's y 3.5 en Waldo's. "Controlado" no significa que haya salido humo todo ese tiempo con la misma fuerza.
- **Calidad de la red.** Dos sensores reportan series idénticas (uno está mal etiquetado), un sensor nuevo mide en enteros y con un nivel habitual más alto, y hay huecos diarios que ya vienen en el archivo fuente.

## Qué haría falta para no volver a perder un incendio

La lección no es que la red de Hermosillo sea mala. Es que una red de bajo costo, joven y desigual puede perder un evento grande por una razón trivial: un sensor apagado unos días, o uno que aún no se instala.

Tres cosas harían la diferencia:

1. **Mantener los sensores encendidos.** En Waldo's, el humo pasó por donde Panteón Yáñez habría estado midiendo. Un mantenimiento preventivo vale más que un sensor nuevo.
2. **Cubrir las zonas de actividad.** El gradiente noroeste-sureste y las ladrilleras de El Buey sugieren dónde hace falta densidad de medición, no solo cobertura nominal.
3. **Publicar los datos con sus huecos a la vista.** Un tablero que muestre "sin dato" es más honesto —y más útil— que uno que interpola y aparenta continuidad.

También hay que decirlo a quien corresponda: la serie duplicada, el hueco diurno de Cárcamo y la diferencia de nivel entre sensores nuevos y viejos son problemas que la REMAH puede corregir, y que cambian la lectura de cualquier evento.

## Una red joven, desigual y con huecos

Cuatro años de datos dicen que el aire de Hermosillo tiene un ritmo claro —invierno y madrugada— y que sus niveles típicos no son alarmantes, aunque casi uno de cada ocho días-sensor rebasa la guía de la OMS. Dicen también que la ciudad no respira igual en todos lados, y que la diferencia entre saber y no saber qué pasó un día puede ser un sensor a 400 metros o a 3.5 kilómetros.

El 12 de febrero de 2026 la red vio el humo. El 1 de noviembre de 2025 no. No porque el segundo incendio fuera menos real, sino porque no había con qué mirarlo.

Que no haya datos no significa que el aire esté limpio.

· · ·

**Cómo lo hicimos.** Usamos las lecturas horarias de la REMAH (julio de 2022 a agosto de 2026) y el viento por minuto de la estación RUOA de Hermosillo. Para cada incendio comparamos cada sensor con su propio nivel habitual a la misma hora en los 28 días previos, y luego con los días vecinos. El índice AIRE Y SALUD se calcula según la NOM-172-SEMARNAT-2019. La nube de humo se simuló con dispersión urbana de Briggs, estabilidad de Pasquill-Turner y 100 miembros de Monte Carlo que perturban dirección y rapidez del viento. Todo el código, las libretas y el mapa animado hora por hora están en el repositorio: [github.com/ingcaracteristicas2026/calidad_del_aire_en_sonora](https://github.com/ingcaracteristicas2026/calidad_del_aire_en_sonora).

**Fuentes.** Red de Monitoreo Ambiental de Hermosillo (REMAH); Red Universitaria de Observatorios Atmosféricos (RUOA, UNAM); INEGI, Directorio Estadístico Nacional de Unidades Económicas (DENUE); NASA FIRMS. Guía de calidad del aire de la OMS (2021) y NOM-172-SEMARNAT-2019.

*Carlos Iván Sotomayor Samaniego, Manuel Crisólogo Monge Tinoco y Manuel Francisco Valenzuela Maldonado. Proyecto de la materia Ingeniería de Características, Maestría en Ciencia de Datos.*

---

# Ficha de publicación (no forma parte del artículo)

- **Título:** El incendio que los sensores no vieron
- **Subtítulo:** Dos incendios en Hermosillo, 22 sensores y cuatro años de datos: lo que la red alcanza a ver del aire que respiramos —y lo que se le escapa.
- **Tags:** Calidad del aire · Hermosillo · Ciencia de datos · Medio ambiente · Datos
- **Largo:** ~2,730 palabras (10–11 min de lectura)
- **Imágenes:** 5, en `reports/figures/`, en el orden en que aparecen en el texto.

**Alt text**

1. Mapa de calor de la mediana de PM2.5 por mes y hora del día en Hermosillo, 2022–2026; los valores más altos están en las noches y mañanas de invierno.
2. Mapa de Hermosillo con el exceso porcentual de PM2.5 de cada sensor frente a la mediana de la ciudad; Palma Dorada +38 %, Parque Industrial −34 %.
3. Mapa del incendio de Sam's con anillos de 2 y 5 km y el exceso de PM2.5 de cada sensor entre las 04:00 y las 14:00.
4. Barras comparando la respuesta del sensor activo más cercano en Waldo's (Cárcamo, 2 km, con huecos) y en Sam's (Ley del Río, 0.4 km, +279 %).
5. Mapa de calor de Ley del Río del 8 al 16 de febrero de 2026; las madrugadas del 11, 13 y 14 también están elevadas.

**Títulos alternativos**

- ¿A dónde se fue el humo? Dos incendios y los huecos del aire en Hermosillo.
- Lo que dos incendios enseñaron sobre la red que vigila el aire de Hermosillo.

**Notas de verificación**

1. **Pico de Ley del Río: 65 vs. 64 µg/m³.** Usé 65 µg/m³ "hacia el mediodía" (libreta 2.03: 65.0 a las 11:00, coherente con el +319 % de las 11:00 en `fig_sams_exceso.png`). La tabla resumen de la libreta 4.01 dice 64 µg/m³ a las 08:00, y `docs/index.html` también llama "máximo" al de las 08:00. Conviene fijar una sola cifra en los tres lugares.
2. **REMAH no tiene URL pública en el repositorio** (el `\bibitem` sigue con el marcador `[Institución y enlace]`). Por eso no la enlacé.
3. **El mapa publicado aún no tiene URL:** según `CLAUDE.md`, falta activar GitHub Pages. Solo enlacé el repositorio; cuando lo actives, agrega el enlace a `docs/index.html` en la sección de Sam's o en la nota final.
4. **Cifras de la red:** 329,461 lecturas y 22 nodos (los 24 crudos menos CIF Altares y San Pedro). El 11.8 % de días-sensor sobre la guía es el dato vigente del tidy actual.
5. El artículo evita tablas y notas al pie a propósito: el editor de Medium no las conserva bien al pegar.
