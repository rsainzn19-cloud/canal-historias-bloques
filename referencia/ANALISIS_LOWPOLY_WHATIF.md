# Análisis: "I Copied a 32M-View Anime Shorts Channel With Claude" (What If Animator)

Video: https://www.youtube.com/watch?v=U-ATyjYA7eQ · 7:21 · publicado 2026-11-12 · revisado 2026-11-14.

**Ojo con la fuente:** vende un curso con el kit. Las cifras del canal de referencia (13 Shorts, 32.5 M de vistas en 4 semanas) son conteos públicos de un canal ajeno; su propia prueba tuvo 45,600 vistas. Él mismo dice que la pausa es "un patrón, no una prueba". Su método es clonar de cerca el formato de un canal concreto; aquí solo tomamos las lecciones de estructura.

## Su formato (lo que más vale)
| Elemento | Qué hacen |
|---|---|
| Cadena de arreglos | "Si haces X, tienes Y. Pero pasa Z. Entonces haces W…": 4 a 7 arreglos, y el final vuelve a la primera frase |
| Tema | Cosas de tu propia casa (agua potable, calefacción) rinden mucho más que presas o carreteras |
| Reparto | Una sola presentadora que construye todo con sus manos, en un solo lugar que va cambiando |
| Ritmo | Toma nueva cada 2-3 s; primer corte a los 2 s exactos en 3 de sus 4 mayores videos |
| Pausa | A un tercio del video: hasta 14 s de música sin voz y lee un comentario de un espectador. Está en sus 3 videos más grandes |
| Duración | 12 s (prueba) a 78 s (28 tomas) |
| Textos | Subtítulo de una palabra y diagramas de píxeles |

## Su flujo de trabajo
- Sin Blender: three.js renderizado en un navegador sin ventana. Modelo VRoid gratuito; cada movimiento se calcula con código.
- Look PS1: render pequeño (360-400 px), menos colores, tramado, y se agranda con píxeles duros. Dice que así los errores "se leen como estilo".
- Manos de manopla, sin dedos: "sin dedos no hay errores de dedos".
- Revisión de alcance: antes de renderizar comprueba que la mano llegue a lo que toca (su brazo mide 37 cm).
- Música chiptune escrita con código, unos dB bajo la voz. Voz de ElevenLabs con tiempos por palabra.
- Plan antes de construir (cadena, tomas, pausa), fotos fijas antes de gastar voz.
- Kit + skill de Claude: un agente nuevo, solo con el kit, hizo un video de 12 s en 24 min.
- Lección que repite: Claude revisa su trabajo, pero hay que verlo uno mismo; su revisión encontró más de 6 errores que Claude no reportó.

## Comparación con nuestro flujo
| Tema | Ellos | Nosotros |
|---|---|---|
| Costo por video | 1 personaje, 1 lugar, objetos | Microondas: 15 sets y 41 personajes |
| Manos | Manoplas | Bloques: ya no hay dedos |
| Control antes del render | Alcance de manos | Atravesamientos, encuadre; falta alcance |
| Render | Navegador | Blender, ~10 min con caché por toma |
| Música | Chiptune por código | Swing por código |
| Agente barato con kit | Sí, con skill | Piezas listas; falta instructivo actualizado y skill |
| Tiempos por palabra | Reales | Estimados |

## Qué integrar
1. **Formato "cadena de arreglos" con un solo personaje y un solo set.** Es lo más valioso: baja el costo por video de horas a minutos y encaja con ciencia e inventos. No sustituye las biografías; es un segundo formato.
2. **Kit + skill para que un modelo barato haga el video.** Era el plan original; falta actualizar `prompts/escribir_historia.md` y empaquetarlo.
3. **Revisión de alcance** en el control automático: que la mano llegue a lo que toca.
4. **Primer corte a los 2 s** y plan aprobado antes de renderizar (ya tenemos `--chequeo` y `--revision`).
5. **Pausa con comentario:** probarla cuando haya comentarios reales.
6. **Look PS1:** opcional; ya existe `blender/scripts/ps1_post.py` de una prueba anterior. Solo como prueba A/B, porque cambia la identidad visual.

## Qué no integrar
- Cambiar Blender por three.js: nuestro render ya es rápido y el kit de bloques está hecho.
- Modelos VRoid de anime: no van con el mundo de bloques ni con el personaje propio para peluches.
