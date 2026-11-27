# Formato: historias atemporales recreadas en bloques (decidido el 2026-11-08)

Reemplaza la idea de noticias del día. Kino y NEKO se mantienen como la marca del canal.

## El formato "pantalla-ventana" (45-60 s)
| Tramo | Tiempo | En pantalla |
|---|---|---|
| Gancho | 0-4 s | Kino en el estudio dice la frase absurda. La cámara empuja hacia su pantalla. |
| Entrada | 4-5 s | La cámara **atraviesa la pantalla** (destello y estática) y aparece el mundo de la historia. |
| Historia | 5-45 s | Recreación **literal** en bloques: lugar, época, gente y lo que pasó. Kino narra en off. La cámara viaja en vez de cortar. |
| Explicación | dentro de la historia | NEKO aparece en una esquina o como holograma con "Procesando..." y una analogía visual. Luz azul. |
| Salida y remate | últimos 5-8 s | La cámara sale de la pantalla y volvemos al estudio: Kino reacciona y remata. Glitch o "Error 404" si es absurdo. |

## Tipos de historia
1. **Historia rara real**: sucesos absurdos pero ciertos (la Guerra del Emú, el hombre que vendió la Torre Eiffel).
2. **Ciencia explicada**: por qué pasa algo, contado como historia (el microondas, por qué el cielo es azul).
3. **Inventos y errores**: accidentes que crearon algo y decisiones absurdas de empresas.
4. **Misterios y récords**: casos sin resolver, extremos y lugares raros.

**Regla editorial:** se pueden contar historias con muertes si son históricas y el foco no es la tragedia. Sin violencia explícita, sin burlas a víctimas, y sin nombres de particulares de casos recientes. Cada dato con fuente. No se repiten historias que ya contaron los canales grandes de referencia (como el puente de Broughton de Mr omi).

## Qué se reutiliza
Voz (Piper), tiempos por línea y boca, subtítulos, montaje, control de calidad, reglas de cámara y luz, librería de bloques (`voxel_lib.py`), catálogo de piezas, Kino, NEKO y el estudio.

## Qué hay que construir
1. **Kit de gente de bloques**: un cuerpo base con variaciones de piel, pelo, ropa, sombreros y época (1800s, 1900s, moderna, uniformes: soldado, científico, policía). Caras por textura, como Kino.
2. **Animaciones base de la gente**: caminar, correr, señalar, asustarse, caerse, celebrar, hablar y mirar. Se aplican por script a cualquier persona.
3. **Kit de mundo**: terreno (pasto, arena, nieve, agua), calles, edificios por época, árboles, vehículos, animales comunes y cielos (día, atardecer, noche).
4. **Escenas en el guion**: cada línea describe lugar, época, actores, qué hacen y el plano. Un script arma el set y la animación desde esa descripción usando los kits, y lo que falte queda en `piezas_faltantes`.
5. **Transición de la pantalla**: entrar y salir del monitor de Kino con estática y destello.
6. **Buscador de temas atemporales**: el buscador actual se adapta a fuentes de curiosidades (r/todayilearned, efemérides y artículos raros de Wikipedia). Propone 5 temas por semana, con fuentes, y verifica que no estén ya contados.

## Ritmo realista
2-3 Shorts por semana al principio. Cada historia nueva suma piezas al kit, así que con el tiempo cada Short cuesta menos.

## Orden de construcción
Primera historia sencilla (pocos personajes y un solo lugar) → kit mínimo para esa historia → transición de la pantalla → render → ajustes → ampliar el kit con la segunda historia.
