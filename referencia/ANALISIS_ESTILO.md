# Análisis de estilo: referencia "Minecraft All Animated Trailers (2019-2026)"

Fuente: youtube.com/watch?v=Ya7-vTXlFzs (McsVC, recopilación de tráilers oficiales de Mojang).
Video: 17:22, 60 fps, 720p. Análisis: 756 cortes de escena detectados, 1042 frames a 1 fps, 31 hojas de contacto y frames de cerca a resolución completa.
Material: `frames/sheets/` (hojas con marca de tiempo), `frames/palette.png`, `frames/stats.json`.

> Objetivo: sacar el *lenguaje visual* (luz, color, cámara, ritmo, actuación) para un estilo **propio**.
> No copiamos personajes, texturas, mobs, logos ni la tipografía de Minecraft.

---

## 1. Geometría y materiales
- **Todo son cubos.** Los personajes son cajas rígidas: cabeza cúbica grande, torso, 2 brazos y 2 piernas. No tienen codos, rodillas ni deformación.
- **Texturas pixel-art de baja resolución** (unos 16×16 px por cara) sobre geometría limpia, con filtrado *nearest* (píxeles nítidos). El contraste entre píxel plano y luz de cine es *el* sello del estilo.
- **La cara es una textura, no un modelo.** Ojos de 2×1 px (blanco + pupila), boca como rectángulo oscuro y rubor rosado en las mejillas. Las expresiones se hacen **cambiando la textura de la cara**: ojos muy abiertos, boca abierta en "O" o cejas, como en el frame 16:24.
- Las nubes son losas planas de bloques y el agua y el follaje tienen textura de bloque. Las partículas (polvo, humo, chispas) son cubitos o sprites cuadrados.
- Los accesorios (bufandas, gafas, armaduras) son cajas un poco más grandes que el cuerpo, como capas de piel.

## 2. Luz (lo que lo hace "de cine")
- **Render path-traced** con iluminación global, rebotes de color y oclusión ambiental en todas las esquinas de los bloques.
- **Esquema base:** sol cálido y duro como luz principal (sombras marcadas) más cielo azul que rellena las sombras. El contraste **naranja/teal** está en casi todos los planos.
- **Fuentes que brillan** (antorchas, lava, linternas, portales) con *bloom* fuerte y luz cálida que se derrama sobre el entorno.
- **Rayos volumétricos** en cuevas, selvas y bajo el agua.
- Las escenas nocturnas son azul profundo (#142642), nunca negro puro, con acentos cálidos.

## 3. Color (medido)
Saturación media **0.61** (muy alta) y brillo medio **0.30** (contraste alto: el ~26 % del área son sombras casi negras).
Paleta dominante (k-means sobre todos los frames):

| Rol | Hex | Uso |
|---|---|---|
| Sombra base | `#100e12` | sombras profundas, fondo nocturno |
| Noche/agua | `#142642` / `#2a4790` | ambientes nocturnos y subacuáticos |
| Cielo | `#4aa7d5` | cielos de día |
| Pasto | `#85c123` / `#364129` | follaje con luz / follaje en sombra |
| Tierra/madera | `#70583c` / `#521d15` | estructuras |
| Luz cálida | `#cf8534` / `#e7cb76` | sol, antorchas, arena |
| Acento rojo | `#ad341b` | peligro, ladrillo, acción |
| Teal | `#1c876b` | contrapunto frío |
| Altas luces | `#c9d4df` | nubes, nieve, metal |

**Regla:** fondos saturados y luminosos con el personaje separado por luz de borde (*rim light*) o por contraste de temperatura.

## 4. Cámara
- **Gran angular cerca del personaje:** la cabeza llena el cuadro con perspectiva exagerada (11:56, 16:24). Así se transmite la emoción.
- **Contrapicados heroicos** y planos rasantes al suelo, a la altura de los pies (15:37).
- **Cámara en mano virtual:** pequeño temblor, *whip pans* y *push-ins* rápidos.
- **Primera persona** con la mano cúbica sosteniendo objetos (11:53, el mapa).
- **Profundidad de campo** corta en primeros planos y **motion blur** fuerte en la acción.
- Panorámicas amplias y lentas para presentar mundos (3-5 s).

## 5. Ritmo y edición (medido)
- 756 cortes en 17 min: **1 corte cada 1.4 s de media**.
- 62 % de los planos dura menos de 1 s (ráfagas de acción) y solo el 12.5 % dura más de 3 s (planos de establecimiento).
- Entre 8 y 128 cortes por minuto: el ritmo **respira**. Hay calma al presentar y una ráfaga en el clímax.
- **Estructura de cada tráiler (unos 60-90 s):** plano general tranquilo, presentación del personaje, problema o gag, montaje que escala, remate cómico y cierre en negro con título.
- **Transiciones:** flash blanco en los golpes, pantalla dividida en paneles verticales que se deslizan (07:42), fundido a negro entre secciones y corte duro en el resto.

## 6. Actuación
- **Pose a pose, muy marcada:** anticipación grande, golpe rápido y pausa congelada (*hold*) para la reacción.
- Comedia física: personajes que corren, tropiezan, se asustan o los persigue algo.
- **Plano de reacción** con la cara de "O" como remate de casi cada gag.
- Como los cuerpos son rígidos, la expresividad sale de **la cara (textura), la inclinación de la cabeza y la cámara**.

---

## 7. Qué tomamos y qué cambiamos para el canal

**Tomamos:** mundo de bloques, texturas pixel-art nítidas, luz cinematográfica cálida/fría, colores saturados, gran angular, caras por cambio de textura, ritmo de ráfagas y gags de reacción.

**Cambiamos para que sea propio:**
- Personaje con silueta y proporciones distintas a Steve/Alex (por ejemplo, otra relación cabeza/cuerpo, un accesorio icónico y una paleta propia).
- Mundo propio: un estudio de noticias de bloques en lugar de biomas de Minecraft.
- Tipografía y gráficos propios (titulares, *lower thirds*).
- Nada de mobs, objetos ni logos reconocibles de Minecraft.

## 8. Por qué este estilo es barato de producir
- **Los cuerpos rígidos no necesitan *skinning*:** se rigean emparentando cajas. Un personaje queda listo en minutos.
- **Las caras por textura** permiten automatizar el lip-sync (Rhubarb produce 9 formas de boca, una textura por forma).
- **Escenarios de bloques reutilizables** que se pueden generar por script (Blender MCP / Geometry Nodes).
- Con **Eevee** el look se acerca a path-tracing en segundos por frame, y Cycles queda solo para planos clave.
