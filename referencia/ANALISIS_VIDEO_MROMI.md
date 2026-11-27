# Análisis: "How to Make Viral Animated Shorts Using Claude (Full Workflow)"

Mr omi · 2026-11-01 · 11:52 · unas 748 mil vistas · youtube.com/watch?v=OtbLL6OBNE4
Fuentes: transcripción completa (`video2/transcripcion.txt`) y el `SKILL.md` de su repositorio público (github.com/mromidev/claude-animated-shorts, MIT, unas 2.2k estrellas).

## Qué hizo
1. Descargó los últimos 20 Shorts de un canal viral (2D sobre 3D, más de 200 M de vistas en 80 Shorts) y los midió a 30 fps: 32 000 frames y 549 hojas de contacto.
2. Escribió una "biblia de estilo" con **mediciones, no opiniones**: seguimiento de cámara por correlación de fase, cortes, brillo, contraste y saturación.
3. Eligió una historia propia que el canal no había contado (el puente de Broughton, 1831) y **verificó cada dato antes de escribir**. Un dato verificado (el río tenía solo 2 pies de profundidad) terminó siendo el mejor chiste.
4. Empezó en Blender y se pasó a **three.js + Remotion**, porque su estilo es de personajes 2D planos en un mundo 3D.
5. El primer resultado se veía barato. Un equipo de 7 agentes de análisis (color, líneas de tinta, luz, texturas, personajes, profundidad, movimiento) y 4 de reconstrucción, **cada uno dueño de sus propios archivos**, lo comparó con la referencia y lo corrigió en 4 rondas.
6. Le dio a Claude **10 horas** para un solo video de 67 s, con verificaciones de "Opus max" en cada paso.

## Reglas medidas que nos sirven
| Tema | Su regla |
|---|---|
| Guion | Gancho = un hecho absurdo o paradójico en **una sola frase**; luego contexto, 3-4 escalones, quiebre, doble línea seca ("Por suerte... / Por desgracia..."), explicación con una analogía cotidiana, consecuencia y remate que vuelve al inicio |
| Frase firma | 14 de los 20 Shorts pasan a la explicación con las mismas palabras ("You see?") |
| Ritmo de voz | **~3.7 palabras/s**, sin silencios, 55-70 s |
| Cortes | 12 de los 20 tienen 1 corte o ninguno: **la cámara viaja** al siguiente momento |
| Cámara | Desplazamientos de 18-40 frames con aceleración suave; acercamiento lento del 0.15-0.35 % por frame en las pausas; **nunca 4 o más frames totalmente quietos**; sacudida de 7 frames en los impactos |
| Corrección | Su herramienta decía "cámara quieta el 80 % del tiempo"; en realidad se mueve en el 65 % de los frames, con acercamientos lentos que la herramienta no detectaba |
| Luz y guion | Cálida y brillante en el planteamiento, **azul noche justo cuando empieza la explicación** |
| Sincronía | Cada reacción visual cae **0-3 frames antes de su palabra**; todo se sincroniza con los tiempos de cada palabra (`words.json`) |
| Color | Sin negros puros; sombras moradas al atardecer, no marrones |
| Sonido | Efectos sintetizados y música original generada por código (sin derechos), con la música bajando bajo la voz y control de volumen |
| Control de calidad | Script que revisa cada frame del MP4 buscando frames negros, blancos, congelados o saltos, más el volumen; luego un verificador puntúa 8 áreas sobre 10 |
| Render | Unos 4 fps a 2K: ~10 min para 67 s |

## Qué confirma de lo que ya hacemos
- Medir a 30 fps con hojas de contacto en vez de opinar: es lo que hicimos con la referencia de Minecraft.
- Construir con código en tu PC, sin generadores de video con IA.
- Estilo e historia propios, sin copiar personajes ni planos del canal de referencia.

## Qué nos falta y conviene copiar
1. **Medir la cámara de nuestra referencia** (correlación de fase). Solo medimos cortes, no cuánto se mueve la cámara dentro de cada plano.
2. **Una fórmula de guion fija** con frase firma de NEXO, unas 3.7 palabras/s y los datos verificados con sus fuentes al inicio del guion.
3. **Sincronizar por palabra**: transcribir la voz con tiempos por palabra; las reacciones caen 0-3 frames antes.
4. **Sonido**: efectos y música generados por código.
5. **QA automático** del MP4 final.
6. **Luz que sigue al guion**: preajustes de iluminación por tramo (planteamiento, explicación, remate).

## Qué NO conviene copiar
- **10 horas de Claude y Opus max por video.** Es el camino caro: sirve para crear el estilo una vez, no para un Short diario.
- **Pasar a three.js.** Él cambió porque sus personajes son planos (2D). Los nuestros son 3D de bloques, y Blender da luz, sombras, desenfoque y motion blur reales.
- **"Sin subtítulos" y "solo inglés".** Son reglas suyas, no del formato.

## La diferencia de fondo
Su formato no es de noticias: son **historias atemporales** ("por qué se cayó un puente en 1831"). Ese contenido no caduca, se puede verificar con calma y sigue sumando vistas durante meses. Las noticias del día caducan rápido, hay que producirlas al momento y tienen más riesgo de error.
