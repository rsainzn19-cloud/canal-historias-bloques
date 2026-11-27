# Pipeline de noticias: Kino y NEKO

## Flujo diario
| # | Paso | Quién | Comando o archivo |
|---|---|---|---|
| 1 | Buscar noticias y puntuarlas | script (sin IA) | `python -I buscar_noticias.py` → `noticias/candidatas_<fecha>.json` |
| 2 | Elegir la noticia | tú (1 min) | a partir de las candidatas |
| 3 | Escribir el guion | subagente barato de Claude Code (Haiku) | instrucciones en `prompts/escribir_guion.md` → `guiones/<id>.json` |
| 4 | **Revisar los hechos** | tú (2 min) | `hechos` y `fuentes` del guion |
| 5 | Producir el Short | script | `python -I producir.py guiones/<id>.json prueba` (o `final`) |
| 6 | Subir el video | tú | `salida/<id>/<id>.mp4` + título de `titulo_youtube` |

## Qué hace `producir.py`
1. **validar_guion.py**: formato, tramos en orden, "Procesando..." al inicio de la explicación, 45-58 s, sin emojis ni hashtags.
2. **voz.py**: Piper (local y gratis). Kino suena con filtro de parlante de tele y NEKO más aguda. Una síntesis por línea da los tiempos exactos de cada línea, y de ahí sale la intensidad de la voz por frame para la boca.
3. **animar_short.py** (en Blender): expresiones con la reacción 0-3 frames antes de la palabra, toma de cabeza, boca que sigue la voz, quien escucha mira al que habla y parpadea, micrófono arriba cuando Kino habla, cámara que se desliza entre planos (`general`, `medio`, `cerrado`, `neko`) con acercamiento lento, luz azul en la explicación y micro-movimiento constante.
4. **montar.py**: subtítulos de 3 palabras con la palabra actual en rojo, audio a -14 LUFS (el nivel de YouTube), MP4 1080×1920 y QA (frames negros o congelados, duración, volumen) en `qa.json`.

## Historias: producción con caché
```
python -I producir.py guiones/<id>.json --chequeo     # arma la escena y corre el control, sin renderizar
python -I producir.py guiones/<id>.json borrador      # video completo en baja calidad: <id>_borrador.mp4
python -I producir.py guiones/<id>.json prueba        # 540x960, solo lo que cambió
python -I producir.py guiones/<id>.json final         # 1080x1920 (todavía sin probar)
```
Medido con el microondas (2990 cuadros, 68 tomas): borrador completo 4.2 min; render en prueba 9.6 min (antes 49); corregir una toma 3.8 min.

- **Caché por toma** (`salida/<id>/cache/<calidad>/`): `plan_render.py` calcula una huella con el plano, las acciones, el reparto y lo que ya pasó en ese set. Si no cambió, reutiliza los cuadros. Los textos de montaje no cuentan como cambio. Editar el motor o el kit invalida todo.
- **Voz**: `voz.py` guarda cada línea en `voz/<id>/cache/`, porque Piper varía la duración en cada corrida y eso movería todas las tomas.
- **Escena reutilizable** (`escena.blend`): se arma una vez. Cada proceso de `render_escena.py` borra lo que no usa y deja visible solo el set de cada tramo.
- **Procesos**: se calculan con la memoria libre (hasta 3, ~0.8 GB cada uno). Se pueden fijar con la variable `PARALELO`.
- **Control automático** (`salida/<id>/qa_escena.json`): por toma revisa atravesamientos (cajas de cada pieza) y encuadre (rayos desde la cámara): cámara pegada a algo, objeto que tapa el cuadro, sujeto que no se ve. Corre antes de renderizar.
- **Sombra del sol**: `render_escena.py` pone un cubito muy lejos en +X. Sin él, al cargar un solo set, Eevee deja las sombras blandas y con grano.

## Voces (Piper)
`voz/modelos/`: `es_MX-claude-high` (Kino), `es_MX-ald-medium` (NEKO), `en_US-ryan-high` (inglés). Antes de monetizar hay que revisar la licencia de cada voz en su tarjeta de modelo.

## Pendiente
- Recrear la escena de la noticia en bloques (por ahora solo aparecen Kino y NEKO en el set).
- Música y efectos de sonido generados por código.
- Versión en inglés (adaptar el guion, no traducirlo literal).
- Tiempos por palabra reales con Whisper (hoy se reparten por largo de palabra).
- Ejecución diaria programada.

## Buscar temas ("×normal")
`python -I buscar_temas.py [--descubrir "búsqueda1;búsqueda2"] [--agregar] [--subs N]`
- Lee `temas/canales.txt` y calcula, para cada video, **vistas ÷ mediana del mismo canal**, con Shorts y videos largos por separado. Muestra los de ×3 o más con al menos 100 K vistas, y solo de canales cuya mediana pasa de 10 K.
- `--descubrir` busca canales nuevos en YouTube; solo cuenta los que salen 2 o más veces. Con `--agregar` se guardan en `canales.txt`.
- `--subs N` baja la transcripción de los N mejores a `temas/subs/<id>.txt`.
- Salida: `temas/temas_<fecha>.md` (para leer) y `.json` (para el modelo que escribe guiones). Guarda las listas de cada canal en caché 24 h (`--refrescar` lo ignora).
- Un tema que funcionó en otro canal es una pista, no un guion: se investiga con fuentes propias y se cuenta a nuestra manera.
