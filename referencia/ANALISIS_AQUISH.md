# Análisis: @aquishmc + 4 reels de herramientas

Revisado 2026-11-19. Material en `referencia/videos/aquish/` (10 Shorts, transcripciones, hojas de tomas, `ganchos.jpg`, `analisis.json`) y `referencia/reels/r2..r4/hoja.jpg`.

## 1. @aquishmc (Aquish, 160 K suscriptores)

### Lo más importante: cambió de formato y explotó
| Época | Formato | Vistas |
|---|---|---|
| Feb 2026 | "HIDING AS…": gameplay real de Minecraft con un amigo, tomas largas (mediana 2.5–5.9 s) | 20–45 M, pero con meses encima |
| 7–15 nov 2026 | Shorts **animados y narrados**, voz en off, sin gameplay | Paracaídas 19 M, Volcán 9.9 M, Crucero 8.3 M, Banco 6.5 M, Aldea 6.2 M, Océano 5.5 M, **Soldado (Onoda, historia real) 2.9 M en 4 días** |

El formato nuevo hace en una semana lo que el viejo en meses. Usa Minecraft de verdad, con su skin amarilla de mascota.

### Tres plantillas de guion
1. **Cadena de arreglos** ("When trying to X, the first thing you'll do is…"): Volcán, Aldea, Océano. Cada arreglo causa el siguiente problema, y en el final el problema se resuelve solo ("el volcán construye el muro por ti"). Es la misma fórmula del canal low-poly, ya confirmada en dos canales.
2. **Segunda persona, supervivencia** ("What if you fell off a cruise ship?", "If you fell out of a plane…"): tú eres el protagonista y avanza paso a paso hasta "You made it."
3. **Segunda persona, dilema** ("You just robbed a bank"): datos reales (tinte a 400°, GPS en los billetes, 20 años de cárcel). Termina con una elección: "Comment leave or stay." **Banco: 4,200 comentarios; Paracaídas: 4,400.** Los demás tienen 500–1,100.
4. **Historia real narrada** (Onoda): en tercera persona, 263 palabras, 65 s, cerrando con el título como última frase ("And that's the soldier who kept fighting 29 years after the war ended").

### Números (todos los cuadros, mismo método que RicksClips)
| Video | Duración | Tomas | Mediana | % tomas <1 s | Palabras/s |
|---|---|---|---|---|---|
| Volcán | 66 s | 81 | 0.35 s | 67 % | 4.3 |
| Crucero | 60 s | 67 | 0.45 s | 69 % | 4.2 |
| Banco | 93 s | 65 | 1.25 s | 45 % | 3.8 |
| Aldea | 67 s | 101 | 0.22 s | 75 % | 4.0 |
| Océano | 72 s | 53 | 1.12 s | 49 % | 4.2 |
| Soldado | 65 s | 64 | 0.55 s | 62 % | 4.1 |
| **Microondas v11 (nuestro)** | **99.7 s** | ~70 | ~1.4 s | — | **3.1** |

(En Paracaídas el detector cuenta las nubes como cortes y da 233; ese dato no sirve.)

### Recursos visuales que se repiten
- **Gancho:** de 0 a 2 s, toma aérea o de lugar que acerca muy rápido (zoom de +300 a +700 %) y luego corte al personaje. La primera palabra aparece en el cuadro 0.
- **Subtítulo de una palabra**, blanco con contorno, en el centro de la pantalla (no abajo).
- **Primera persona:** brazo de bloque en cuadro con la herramienta (hacha, cubeta, pala), cortes rítmicos en cada golpe (0.12–0.2 s).
- **Diagramas sobre la imagen:** flechas del flujo de lava, líneas punteadas de rutas en un mapa aéreo, alturas numeradas 1-2-3-4 en el muro.
- **HUD de juego:** "❤ 120 BPM · MAN OVERBOARD" sube a "130 · COLD SHOCK". El estado del cuerpo se vuelve un número que cambia.
- **El tiempo se muestra con objetos y gente:** rayas de conteo en la pared de la cueva ("Years later"), cartas cayendo del avión, la foto familiar en las manos.
- **Mascota recurrente:** el personaje amarillo es "tú" en todos los videos. Es su marca.
- **Transiciones:** destello blanco (vapor), polvo, partículas de bloque.

## 2. Reels de herramientas
| Reel | Qué muestra | Qué sirve |
|---|---|---|
| r1 `DfzJXE3gdaH` | Restringido; no se baja sin cuenta | Falta: mandar captura o nombre |
| r2 David Madrazo, "content-os" (54 K likes) | Claude trabaja de madrugada. Busca 3,754 reels de su nicho, calcula **vistas ÷ lo normal del creador** (×548, ×145…) y elige 301 virales. Los baja, transcribe y parte en gancho/pasos/prueba/llamada. Reescribe con 122 reglas de gancho, narra con **su voz clonada** y anima cada plano. Remata con "comenta MÁQUINA" (DM automático) | **Buscador de temas por "×normal"**, muy fácil de hacer con yt-dlp: ya bajamos listas así. Reglas de gancho escritas |
| r3 Science in 8bit (29.9 M vistas en 23 días) | "Dirigido vs descrito", con 7 reglas: el look · **el momento clave y cuándo pega** · **anticipación/descarga** · smear frames animados "en doses" · **a dónde va el ojo y el espacio vacío** · **loop perfecto** · qué evitar | Añadir esas reglas al plan de cada toma: un momento clave por toma, cayendo en la palabra; anticipación antes de cada acción; final que empalme con el inicio |
| r4 Ohneis, HyperFrames | Skill gratis de HeyGen para Claude Code: HTML/SVG → MP4 con FFmpeg. Un SVG, 9 estilos | Opcional: para mapas, contadores y HUD animados. Hoy los hacemos con PIL/ffmpeg |

## 3. Qué integrar (por valor ÷ esfuerzo)
1. **Acortar a 60–70 s y subir el ritmo de la voz** (3.1 → ~3.8 palabras/s; en español rinde menos por palabra). Microondas dura 100 s; los suyos, 60–70.
2. **Cerrar con la frase del título** (Onoda) o con una **pregunta de elección** ("¿Te quedas o te vas? Comenta") para disparar comentarios.
3. **HUD y diagramas en pantalla:** contador de años, dinero, temperatura o pulso; flechas y rutas punteadas en tomas aéreas. Encaja con "mostrar la acción" porque explica sin cortar la escena.
4. **Tomas en primera persona** con brazo de bloque y la herramienta: muy baratas (sin cara ni cuerpo completo, sin atravesamientos).
5. **Gancho aéreo de 0 a 2 s** con acercamiento fuerte, y la primera palabra en el cuadro 0.
6. **Segundo formato en segunda persona** ("¿Qué pasaría si tú…?" y cadena de arreglos) con **mascota propia** que es "tú". Reusa sets y es mucho más barato que una biografía con 41 personajes.
7. **Buscador de temas "×normal"** (r2) sobre canales del nicho, para elegir historias con datos.
8. **Reglas de dirección de r3** en el contrato del guion y en el control automático.
9. **Tiempo mostrado con objetos y gente** (rayas en la pared, calendario, canas): ya va con la regla de mostrar la acción.

## Decisiones del usuario (2026-11-19)
- Formato: **historia real**, al estilo del Onoda de Aquish, pero **con duración de ~90–100 s** (no se acorta).
- **Mascota propia del canal:** diseñarla (voxel, rasgo único, apta para peluches).
- Integrar ya: **HUD y diagramas**, **tomas en primera persona**, **buscador de temas ×normal** y **reglas de dirección** (r3).
- Pendiente: el reel r1 (restringido).

## 4. Qué no copiar
- **Minecraft de verdad, su skin o sus mobs:** seguimos con el estilo voxel propio. El formato y la dirección sí se pueden tomar; el juego, no.
- **"HIDING AS":** es gameplay con otra persona y no encaja con historias animadas.
