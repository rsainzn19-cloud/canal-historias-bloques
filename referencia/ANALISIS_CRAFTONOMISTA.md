# Análisis: Craftonomista (referencia de calidad de animación)

Revisado 2026-11-20. Craftonomista explica economía e historia "en Minecraft". En YouTube (@craftonomista) tiene 7.8 K suscriptores y Shorts de 34-194 K; el reel de la Revolución Mexicana tiene 12.6 K likes en Instagram.

Material en `referencia/videos/craftonomista/`:
- 6 Shorts top más el reel.
- `analisis.json`.
- Hojas por toma.
- `reel_4fps_*.jpg` (el reel completo a 4 cuadros por segundo).
- `tira_*.jpg` (12 cuadros seguidos).
- `comparacion.jpg` (ellos contra nuestro v11).

**Ojo:** usan Minecraft real (texturas, mobs, caballo, esmeraldas). El nivel de detalle se puede alcanzar con nuestro estilo propio; los assets no se copian.

## Números (todos los cuadros)
| Video | Duración | Tomas | Mediana por toma | Cámara |
|---|---|---|---|---|
| Reel Revolución Mexicana | 88 s | 87 | 1.0 s | fija o acercamiento suave (zoom ~11 %), leve giro |
| Gastos hormiga (194 K) | 74 s | 32 | 2.4 s | acercamiento suave |
| Deudas (141 K) | 72 s | 30 | 2.2 s | fija |
| Capitalism (122 K) | 74 s | 44 | 1.6 s | fija |
| Otros 3 | 64-72 s | 39-42 | 1.4-1.7 s | fija |

- La cámara es tranquila: casi siempre fija o con un acercamiento suave, sin órbitas ni empujones fuertes.
- La animación va a 30 cuadros por segundo reales, sin doses: solo 1-14 % de los cuadros se repite, y eso pasa en tomas quietas con texto.
- El ritmo lo dan los cortes y los textos, no la cámara.

## Por qué se ve "de calidad" (comparación cuadro a cuadro con nuestro v11)
1. **Textura en todas las superficies.** Cada bloque tiene 16 px con variación: pasto, trigo, tierra, piedra, madera. En el nuestro hay muchas superficies lisas (nieve, cielo de bloques, cubiertas, paredes) y se ven de plástico.
2. **Personajes con skins detalladas:**
   - Ropa con sombreado y pliegues, cinturones y botones.
   - Barba y bigote de píxeles, pelo de dos tonos.
   - Cara con ojos de blanco y pupila, y sombras.
   - Los nuestros son cajas de color casi plano con pocos píxeles.
3. **Luz natural:**
   - Sol cálido con sombras largas y oclusión ambiental (las esquinas se oscurecen).
   - Fondo un poco desenfocado y colores naturales, no sobresaturados.
   - El nuestro es más brillante y saturado (subimos la saturación ×1.25), con menos contraste de sombra.
4. **Mundos amplios con profundidad.** Campos de trigo hasta el horizonte, montañas, pueblos. Los nuestros son cuartos pequeños con un telón detrás.
5. **Composición limpia:**
   - Cámara a la altura de los ojos o un poco arriba, lente normal.
   - Sujeto al centro, título grande en el tercio de arriba, subtítulo en el centro-abajo.
   - El nuestro usa ángulos más raros y gran angular muy cerca, que deforma caras y manos. Además la línea de tiempo arriba amontona la imagen.
6. **Tipografía de píxeles:**
   - Títulos grandes con letra de píxeles y sombra que se escriben letra por letra (~1 letra por cuadro) y salen encogiéndose.
   - Subtítulos de 2-3 palabras en letra de píxeles sobre una caja oscura translúcida, con la palabra clave en amarillo.
   - Contadores con ícono (PAN 6 → 9 esmeraldas y flecha roja).
   - El nuestro usa letra gruesa con contorno, sin animación de escritura.
7. **Letreros dentro del mundo:** "TIENDA DE RAYA", "VOTOS", "GANA DON PORFIRIO" en carteles y cajas del escenario.
8. **Protagonista recurrente, "Crafto"** (el pueblo, el que debe). Aparece en todos los videos y la historia le pasa a él: "Crafto nació debiendo". Confirma la idea de la mascota.
9. **Metáfora del juego.** "En este server manda el mismo admin desde hace 30 años" (Porfirio Díaz); "le pagan con vales" (esmeraldas). Explican lo real con reglas del mundo de bloques.

## Qué integrar (por impacto)
1. **Texturas v2.** Patrón de 16 px con ruido y bordes en TODO material (suelo, nieve, cielo de bloques, metal, telas). Es lo que más cambia la percepción de calidad y no cuesta render.
2. **Skins v2 de personajes.** Atlas tipo 64×64 por persona, con sombreado, pliegues, accesorios y caras más detalladas. Se hace una vez en `gente.persona` y sirve para todo.
3. **Luz y color:**
   - Oclusión ambiental en Eevee.
   - Sol más cálido y bajo, con sombras largas.
   - Quitar el ×1.25 de saturación.
   - Desenfoque leve del fondo.
   - Hay que probarlo comparando contra el look actual.
4. **Cámara más tranquila y lente normal:**
   - 35-50 mm a la altura de los ojos.
   - Acercamientos suaves (~10 %), menos órbitas y empujones.
   - Va con el ritmo del v7 que te gustó.
5. **Tipografía de píxeles propia.** Fuente libre (OFL, p. ej. "Press Start 2P" o "Silkscreen"; no la de Minecraft), con títulos que se escriben letra por letra, subtítulo en caja oscura y palabra clave en amarillo.
6. **Exteriores profundos.** Campos, bosques y pueblos instanciados hasta el horizonte, en lugar de telones cercanos.
7. **Mascota.** Confirmado por segunda referencia; sigue en pausa hasta que la retomes.
8. **Metáforas de nuestro mundo de bloques.** Para explicar conceptos, en el instructivo del guion.

## Qué no copiar
- Texturas, mobs, ítems y fuente de Minecraft, ni la palabra "Minecraft" en títulos.
- Su ritmo de 2.4 s por toma en los Shorts de economía: el reel de historia va a 1.0 s, más cerca de lo nuestro.
