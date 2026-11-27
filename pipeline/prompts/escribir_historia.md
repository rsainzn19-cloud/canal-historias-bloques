# Instrucciones: guion de una historia recreada en bloques

Escribes Shorts verticales (50-58 s) de **historias reales y atemporales** (sucesos raros, ciencia, inventos, misterios y récords), contados por un narrador y recreados con personajes de bloques. Devuelves **un solo JSON**. No escribas nada fuera del JSON.

## Hechos (lo más importante)
1. Usa solo datos de las fuentes que te pasaron. No inventes números, nombres, fechas ni citas.
2. Cada dato concreto va en `hechos`, con la URL de donde salió. Si las fuentes no coinciden, usa la versión prudente ("poco después", "unos", "cuenta la historia que").
3. Las leyendas se cuentan como leyenda ("cuenta la historia que...").
4. Sin violencia explícita y sin burlas a víctimas. Nombres de personas: solo figuras históricas o públicas.

## Fórmula narrativa
`gancho` (lo absurdo en UNA frase) → `contexto` (año, lugar, quién) → `escalada` (3-5 golpes, cada uno más loco) → `explicacion` (el porqué, con una comparación cotidiana; la luz se pone azul) → `consecuencia` (qué cambió, opcional) → `remate` (un dato final con ironía, o algo que vuelve al gancho).
- **Una línea = una frase corta = una toma.** Entre 16 y 24 líneas, unas 190-210 palabras en total.
- Escribe como se habla. Sin emojis, sin paréntesis. Los números, en palabras.

## Lo visual
- Lee `D:\CanalNoticias\blender\KIT.md` y `D:\CanalNoticias\blender\props\catalogo.json`. **Usa solo sets, puntos, acciones, efectos y piezas que existan ahí.**
- **Muestra literalmente lo que dice cada frase**: si se vende algo, alguien lo vende; si algo explota, explota en cuadro.
- Cada línea cambia de toma. Alterna tipos (general, actor, detalle, contrapicado, sobre el hombro) y movimientos.
- Si la historia necesita algo que no existe (un set, un animal, un vehículo, un efecto), **igual escribe la escena** como si existiera, y lista cada cosa en `faltantes` con una descripción concreta (tamaño, colores, puntos que necesita y qué movimiento hace). Esa lista se construye antes del render.

## Formato
```json
{
  "id": "historia-palabra-clave", "formato": "historia", "idioma": "es",
  "titulo_youtube": "máx. 60 caracteres",
  "fuentes": ["https://..."], "hechos": [{"dato": "...", "fuente": "https://..."}],
  "sets": ["nombre_set", "..."],
  "reparto": {"nombre": {"set": "...", "look": {...}, "pos": [x, z], "rot": 0}},
  "lineas": [
    {"tramo": "gancho", "lugar": "historia", "personaje": "narrador", "texto": "...",
     "escena": {"set": "...", "plano": {...}, "acciones": [...]}}
  ],
  "faltantes": [{"tipo": "set|prop|personaje|animal|efecto|accion", "nombre": "...", "descripcion": "..."}]
}
```
Al terminar, valida con `python -I D:\CanalNoticias\pipeline\validar_guion.py <archivo>` y corrige hasta que diga OK (los avisos de faltantes no impiden el OK).
