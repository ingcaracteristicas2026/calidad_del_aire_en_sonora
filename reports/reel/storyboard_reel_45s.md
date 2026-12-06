# Storyboard del reel · El recorrido invisible del humo

**Formato:** video vertical 9:16 (1080 × 1920), **45 s**, **sin voz en off**: solo tomas, texto en pantalla y música.
**Objetivo:** despertar la curiosidad y llevar a la historia web. No cuenta todo: deja el «hora por hora» para la página.
**Lo que el espectador debe recordar:** *que no haya datos no significa que el aire esté limpio.*
**Enlace:** https://ingcaracteristicas2026.github.io/calidad_del_aire_en_sonora/

Se recortó de 60 a 45 s para mejorar la retención (con autorización del curso). Sin voz, todo se cuenta con textos
muy breves: **una idea por toma, máximo 8 palabras y al menos 2.5 s en pantalla**.

---

## Resumen por tramos (estructura del taller)

| Tramo | Tiempo | Escenas | Idea |
|---|---|---|---|
| Gancho | 0–4 s | 1 | El cubrebocas |
| Contexto | 4–11 s | 2 y 3 | Dos incendios; el peor momento para el aire |
| Hallazgo | 11–28 s | 4, 5 y 6 | Sam's sí se midió; Waldo's no |
| ¿Por qué importa? | 28–38 s | 7 y 8 | Quién estaba bajo el humo; el lema |
| Invitación | 38–45 s | 9 | «Sigue el humo» y el enlace |

---

## Escenas

| # | Tiempo | Toma | Texto en pantalla |
|---|---|---|---|
| 1 | 0–4 s | `escena_1`: Sam's de noche, modo oscuro | «Ese día nos pidieron usar cubrebocas.» |
| 2 | 4–7 s | Las dos fichas color carbón de la portada | «2 incendios. Menos de 4 meses.» |
| 3 | 7–11 s | La gráfica del ciclo diario dibujándose | «De madrugada, en invierno: el doble de partículas.» |
| 4 | 11–18 s | `escena_4`: Sam's de las 3:00 a las 11:00 | «Un sensor a 400 m lo registró.» |
| 5 | 18–22 s | Texto animado sobre fondo liso | «31 µg/m³: el doble de lo que recomienda la OMS.» |
| 6 | 22–28 s | `escena_6`: Waldo's, el humo va al norte | «En Waldo's, el sensor estaba apagado.» |
| 7 | 28–33 s | `escena_7`: Waldo's a las 17 h + íconos | «Bajo el humo: 10 hospitales y 16 asilos.» |
| 8 | 33–38 s | Fundido a negro | «No tener datos no significa aire limpio.» |
| 9 | 38–45 s | Teléfono recorriendo la historia web; cierre con título | «Sigue el humo, hora por hora. Enlace en la descripción.» |

Detalles por escena:
- **1 · Gancho.** El mapa aparece desde negro con el punto del incendio encendiéndose. Música: silencio y un crepitar
  suave de fuego.
- **2 · Contexto.** Las fichas entran una tras otra (Waldo's, luego Sam's Club). Entra la música (pulso lento, sin letra).
- **3 · Contexto.** La gráfica se detiene en la línea roja de las 3:30 a.m.
- **4 · Sam's.** La mancha de humo avanza hacia Ley del Río y su número sube (55 → 65). Hora en pantalla: «3:00 a.m.» →
  «11:00 a.m.».
- **5 · La cifra.** «31 µg/m³» crece en grande; debajo, una barra que duplica la marca de 15. Si cabe, segunda línea más
  pequeña: «el día más alto del invierno».
- **6 · Waldo's.** La nube pasa sobre el círculo punteado (sensor apagado) de Panteón Yáñez, que parpadea.
- **7 · ¿Por qué importa?** La zona de humo queda fija; aparecen íconos de hospital y de casa hogar dentro de ella.
- **8 · El lema.** Aparece palabra por palabra; la música baja.
- **9 · Invitación.** Créditos pequeños en los últimos 2 s: «Datos: REMAH, RUOA (UNAM), INEGI · Mapa base: Esri, HERE,
  Garmin, © OpenStreetMap · Ingeniería de Características (2026-2)».

---

## Cómo grabar el material

Todo sale de la página publicada; no hay que dibujar nada a mano.

**Tomas del mapa (escenas 1, 4, 6 y 7): `docs/reel/tomas.html`.** La página reproduce cada toma sola, con el mapa
encuadrado dentro de la zona segura del reel (13 % libre arriba y 18 % abajo, marcados con rayas rojas antes de grabar).

1. Abrir en el teléfono `https://ingcaracteristicas2026.github.io/calidad_del_aire_en_sonora/reel/tomas.html`.
2. Elegir la toma, iniciar la grabadora de pantalla del teléfono y pulsar «● Grabar».
3. Los controles se ocultan, el mapa espera 2 s y reproduce la secuencia; al terminar vuelve el panel.
4. Detener la grabación y recortar en el editor el inicio y el final.

**Tomas ya grabadas y recortadas (2026-12-06):** `reports/reel/tomas/escena_{1,4,6,7}.mp4`, en 1080 × 1920 a 30 fps y
sin audio. Se quitaron las barras del teléfono y del navegador y el panel de controles. Los videos no se versionan
(`*.mp4` está en `.gitignore`): se comparten aparte.

Los clips son más largos que su escena; cómo ajustarlos a 45 s:

| Clip | Dura | Escena | Qué parte usar | Hora en pantalla (segundo del clip original) |
|---|---|---|---|---|
| `escena_1` | 9.0 s | 1 (4 s) | cualquier tramo de 4 s | 3:00 a.m. todo el clip |
| `escena_4` | 13.3 s | 4 (7 s) | del 2.6 al 12.4 a velocidad 1.4× | 3:00 (0) · 4:00 (3.3) · 5:00 (4.2) · 6:00 (5.1) · 7:00 (6.0) · 8:00 (6.9) · 9:00 (7.8) · 10:00 (8.7) · 11:00 (9.6) |
| `escena_6` | 10.8 s | 6 (6 s) | del 1.5 al 7.5 | 3:00 p.m. (0) · 4:00 p.m. (3.3) · 5:00 p.m. (4.6) |
| `escena_7` | 13.0 s | 7 (5 s) | cualquier tramo de 5 s | 5:00 p.m. todo el clip |

Los segundos de cambio de hora salen de la secuencia programada en `tomas.html`; pueden variar unas décimas.

Al recortar a 9:16 se quitó la franja de abajo, con el recuadro de la hora y la atribución del mapa base. Por eso la
hora va como texto en el editor y la atribución va en los créditos.

**Ciclo diario (escena 3): `docs/reel/ciclo.html`.** Funciona igual que `tomas.html`: abrir
`https://ingcaracteristicas2026.github.io/calidad_del_aire_en_sonora/reel/ciclo.html`, elegir la toma, iniciar la
grabadora y pulsar «● Grabar». La gráfica es la de la historia web (mismos datos, `docs/figuras/reloj_aire.json`), en
formato vertical. Deja libre la franja azul de arriba para el texto del editor.

| Toma | Secuencia | Duración |
|---|---|---|
| Escena 3 | de las 12 a las 3:30 a.m. en 3 s; se queda 3 s en la línea del incendio de Sam's | ≈ 6 s (usar 4) |
| Alternativa | las 24 horas en 6 s; se queda 2 s | ≈ 8 s |

Para revisar un cuadro sin grabar: `ciclo.html#fijo=3.5` (cualquier hora de 0 a 23).

**Ya grabada y recortada (2026-12-06):** `reports/reel/tomas/escena_3.mp4` (8.0 s; llega a las 3:30 a.m. hacia el
segundo 3.7 y se queda ahí) y `escena_3_alternativa.mp4` (10.0 s; el día completo, termina a las 11:00 p.m. hacia el
segundo 6.5). Para la escena 3 (4 s), usar `escena_3` del segundo 0.5 al 4.5 o acelerarla. La hora va dentro de la
gráfica, así que no hace falta ponerla en el editor.

Otras tomas:

| Escena | Material | Cómo |
|---|---|---|
| 2 | Fichas | Grabar la portada de `index.html` en vista de celular. |
| 5 | Cifra | Texto animado en el editor (CapCut, Canva o similar). |
| 9 | Historia completa | Grabar la pantalla del teléfono navegando la página publicada. |

## Reglas de edición

- **Texto en pantalla:** letra grande y gruesa, máximo dos líneas y 8 palabras, dentro de la zona segura (deja libres
  ~250 px arriba y ~350 px abajo, donde Instagram y TikTok ponen sus botones). Como no hay voz, cada texto debe poder
  leerse completo: al menos 2.5 s en pantalla.
- **Una idea por escena:** un solo texto a la vez; la hora del mapa (escenas 4 y 6) va aparte, más pequeña.
- **Música:** libre de derechos (biblioteca de la plataforma o similar). Es el único sonido.
- **Colores:** los de la historia web (naranja de capítulo, carbón, azul del viento), para que se reconozca al llegar
  a la página.

## Cifras (deben coincidir con la historia web y el artículo de Medium)

| Cifra | Valor | Fuente |
|---|---|---|
| Distancia del sensor Ley del Río a Sam's | 400 m | libreta 4.01 |
| Ley del Río a las 5:00 / máximo a las 11:00 | 55 / 65 µg/m³ | libreta 4.01 |
| Promedio diario de Ley del Río el 12 de febrero | 31 µg/m³ (guía OMS: 15) | historia web, tarjeta «Sam's · el día completo» |
| Día más alto del invierno 2025-26 | sí, de cualquier sensor | idem |
| Waldo's: sensores sobre 15 ese día | ninguno | historia web |
| Lugares en la zona más probable de Waldo's | 10 hospitales y clínicas, 16 asilos y casas hogar | libreta 4.01, sección 4.6 |
| Madrugada de invierno frente a verano | el doble | `src/plots.py` (`fig_web_reloj_aire`) |
