# Experiment: the microwave story in the Fun Fact style

**A local test, not a channel decision.** On 2026-11-28 the collaborator (SeveralStuds) asked to retell story #1 (Percy Spencer and the microwave) with the Fun Fact channel's current style: its textured 3D lightning test.

What that means here:
- textured voxel blocks rendered in Blender with Eevee;
- no narrator;
- big Anton text cards with the key word in an accent colour;
- music profile B (synth), generated from the same beat timeline as the picture;
- a 56 s loop.

The History channel's bible (`canales/historia/BIBLIA.md`) is **not** changed by this.

**The textures stay local.** The texture pack is third-party game art (`canales/ciencia/Textures/`, ignored by git). The History channel's rule 2 (owner's) bans game textures, so this textured version **must not be published on the History channel** unless the owner agrees. Only this code is in git: never the textures, the renders or the video.

## Files
| File | What |
|---|---|
| `linea_tiempo.py` | The one beat timeline (shots, text moments, sound events, music intensity). |
| `escena3d_blender.py` | The 3D scene, run inside Blender. It has 3 sets: the 1945 lab, the 1906 mill town and the inside of the egg. Percy, the colleague and the boy are built with `gente.py`. |
| `textos.py` | The Anton text cards drawn on top of the frames. |
| `build.py` | Builds the scene and renders the style frames, the music, the video and the contact sheet. |
| `hechos.md` | Every on-screen fact with its source. All of them come from the Spanish guion. |
| `beat_sheet.md` | The video bar by bar. |
| `critica.md` | The retention review (hypercritical-creator rule) and what was fixed. |

It only **reads** shared code, and changes none of it:
- the History kit: `blender/scripts/voxel_lib.py` and `gente.py`;
- the Fun Fact library: `canales/ciencia/codigo/biblioteca/` (text, curves, video, audio).

The mesh, texture and baking helpers are an adapted copy from `canales/ciencia/codigo/videos/rayo/rayo3d_blender.py`.

## Run
```powershell
cd canales\historia\experimentos\microondas_funfact
..\..\..\..\.venv\Scripts\python.exe -I build.py construir estilo   # scene + style frames (~3 min)
..\..\..\..\.venv\Scripts\python.exe -I build.py audio              # music (seconds)
..\..\..\..\.venv\Scripts\python.exe -I build.py video              # all 1,680 frames + text + music
```
- **Textures:** taken from the `MW_TEXTURAS` folder, or from `canales/ciencia/Textures/block` if that exists. Output files then get the `_tex` suffix.
- **Without textures:** set `$env:MW_SIN_TEXTURAS = '1'` to use the look A materials. That version contains no third-party art.
- **Output:** `salida/` in this folder, which git ignores.
- **Needs:** `BLENDER_EXE`, ffmpeg, and the Anton font in `canales/ciencia/codigo/fuentes/` (see its README).
