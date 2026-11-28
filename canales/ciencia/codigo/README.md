# Fun Fact channel code (`canales/ciencia/codigo/`)

Stack: **pycairo** (vector drawing) + **numpy** (all sound, synthesised) + **ffmpeg** (encode and mux) + the **Anton** font (OFL). Rules: `../BIBLIA.md` and `../PROMPT.md`.

## Setup (once)
```powershell
.venv\Scripts\python.exe -I -m pip install pycairo
```
Then download the font (see `fuentes/README.md`). ffmpeg must be on the PATH (or set `FFMPEG_EXE`).

## Layout
| Path | What |
|---|---|
| `biblioteca/paleta.py` | The palette. **PROVISIONAL** until the signature palette is chosen. |
| `biblioteca/curvas.py` | Easing with overshoot, text pop 0 → 110 % → 100 %, beat pulse. |
| `biblioteca/formas.py` | Shapes with thick dark outlines and flat offset shadows (cloud, polygons, bolt, arrows…). |
| `biblioteca/texto.py` | Anton text with outline and shadow; key word in an accent colour: `"THE [AMARILLO:SUN]"`. |
| `biblioteca/grano.py` | Paper grain (3 %). |
| `biblioteca/tiempo.py` | The one beat timeline (`Ritmo`, `Evento`), checked against the 8th-note grid. |
| `biblioteca/video.py` | Parallel frame render piped to ffmpeg, mux, contact sheets, duration and LUFS checks. |
| `biblioteca/audio/motor.py` | Audio engine: Karplus-Strong, filtered additive saws, FM, filtered noise, buses, reverb, seamless loop wrap, master to −14 LUFS / −1 dBFS. |
| `biblioteca/audio/perfiles.py` | The 3 music profiles (A guitarra, B sintetizador, C cristal) and `componer()`, which turns the timeline into music. **B is the channel's sound for now.** |
| `biblioteca/bloques.py` | **Test** block-world style: groups of cubes (lit top, shaded side, one silhouette outline), blocky cards, stepped lines, grass-and-dirt terrain. |
| `videos/<id>/` | One folder per video: `build.py`, `linea_tiempo.py`, `escena.py`, `hechos.md`, `beat_sheet.md`, `critica.md`, `caption.md`. |

## Make a video
```powershell
cd canales\ciencia\codigo\videos\rayo
..\..\..\..\..\.venv\Scripts\python.exe -I build.py          # everything (~2 min on this PC)
..\..\..\..\..\.venv\Scripts\python.exe -I build.py estilo   # style frames only
..\..\..\..\..\.venv\Scripts\python.exe -I build.py bloques  # block-world test (escena_bloques.py), profile B only
..\..\..\..\..\.venv\Scripts\python.exe -I build3d.py        # 3D voxel version in Blender (needs BLENDER_EXE), profile B
..\..\..\..\..\.venv\Scripts\python.exe -I build3d.py construir estilo rapido   # quick 3D style frames only
# Local texture test only (folder of 16x16 PNGs, never in git): $env:RAYO_TEXTURAS = '<folder>'; then build3d.py as above -> *_tex* files
```
The 3D version (`rayo3d_blender.py`) runs inside Blender and reads the history channel's kit in `blender/scripts/` without changing it. Eevee renders on the GPU (about 0.3–0.5 s per frame at 1080×1920 on an RTX 3080). The text and timing come from `escena.py` and `linea_tiempo.py`, so they match the vector version exactly.
Outputs go to `canales/ciencia/salida/<id>/`, which is not in git.
