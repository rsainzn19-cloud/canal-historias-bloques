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
| `narrado.py` + `textos_narrado.py` | **Narrated test**, made from the same Blender frames (no new render). It answers "how would a narrator voice work with a beat-synced video?" with three rules. The voice leads, and each line starts on its card's beat. The cards shrink to 1–3 keywords; the hook and the number cards stay full. The music ducks 10 dB under speech, and the big hits (BOOM, $2) land in the gaps. Voice: local Piper `en_US-ryan-high` with the same filter as `pipeline/voz.py`. Run `narrado.py voz` to only check that every line fits its slot. |

| `lineas_narracion.py` | The 20 narrator lines: start beat, text, and the beat by which each must end. Pure data, read by both voice scripts. |
| `voz_kokoro.py` | **Kokoro-82M voice** (light, local, Apache-2.0) plus checks, because I can't hear audio. For each voice it measures pitch movement (Parselmouth), whether Whisper `base.en` hears every word, and whether every line fits its slot. `probar` compares 8 voices against Piper and writes `muestra_voces.wav`. `<voice> [<voice>…]` saves takes to `salida/voz_kokoro/<voice>/`, speeding a line up by at most 1.3× if it overruns. Then `narrado.py kokoro:<voice>` builds that version. |

### Light voice setup (this PC: `herramientas/voz_ligera/`, git-ignored, ~0.6 GB)
```powershell
& '<Python 3.11>' -m venv herramientas\voz_ligera\venv
herramientas\voz_ligera\venv\Scripts\python.exe -m pip install kokoro-onnx==0.6.1 faster-whisper praat-parselmouth soundfile
# models into herramientas\voz_ligera\modelos\ (from github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0):
#   kokoro-v1.0.onnx (310 MB) and voices-v1.0.bin (27 MB). Whisper base.en downloads itself on first use (~150 MB).
cd canales\historia\experimentos\microondas_funfact
..\..\..\..\herramientas\voz_ligera\venv\Scripts\python.exe -I voz_kokoro.py probar
..\..\..\..\herramientas\voz_ligera\venv\Scripts\python.exe -I voz_kokoro.py am_fenrir af_heart
..\..\..\..\.venv\Scripts\python.exe -I narrado.py kokoro:am_fenrir
```
**Removed from this PC on 2026-11-28** at the collaborator's request, after switching to VoxCPM2. `voz_kokoro.py` and `entonacion.py` stay as documented tools; reinstall with the steps above to use them.

### VoxCPM2 narrator (current): `voz_voxcpm.py`
VoxCPM2 (Apache-2.0, `openbmb/VoxCPM2`) reads the whole sentence and takes direction in plain words in parentheses, e.g. `(teasing question, rising at the end)His bonus for the microwave?`.
- `disenar` designs the narrator from a description (`DESCRIPCION`) as 3 takes (`ref_1..3.wav`).
- `narrar <ref> [lines]` voices each line by cloning that take, so the timbre stays the same, plus its own direction (`ESTILO`, one per line).
- A line that overruns its slot is regenerated (up to 3 tries). If it still overruns, it is sped up with `atempo` (at most 1.15×).
- Then `narrado.py voxcpm:ref_1` builds the video.

Setup on this PC: `herramientas/voxcpm/`, git-ignored, ~9 GB.
```powershell
& '<Python 3.11>' -m venv herramientas\voxcpm\venv
herramientas\voxcpm\venv\Scripts\python.exe -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
herramientas\voxcpm\venv\Scripts\python.exe -m pip install voxcpm==2.0.3 soundfile --extra-index-url https://download.pytorch.org/whl/cu128
# small model files: huggingface_hub snapshot_download('openbmb/VoxCPM2', local_dir=herramientas\voxcpm\modelos\VoxCPM2)
# the two big files (4.6 GB + 377 MB): descarga_voxcpm2.py (16 parallel connections, SHA-256 checked)
```
Two Windows problems found and solved (2026-11-28):
1. **The download hung.** `huggingface_hub` downloads stayed at 0 bytes (with and without Xet), and Hugging Face's CDN gave only ~0.5 MB/s per connection. Fix: `descarga_voxcpm2.py`, 16 parallel connections, ~5 GB in 8 min.
2. **"The paging file is too small" when loading.** The package builds the model in float32 (~9 GB) before loading the bf16 weights. Fix: `voz_voxcpm.modelo()` builds it in bfloat16 (peak ~10 GB) and turns off `torch.compile`, which needs Triton.

**Speed:** about real time on an RTX 3080 (~5 s of speech in ~4 s).

**"Suave" version (current, 2026-11-28):** the collaborator asked for "a smidge less eccentric" plus denoise.
- **Toned down:** guidance `CFG` lowered from 2.0 to 1.8, and the strongest directions softened. The first version's directions are kept as `ESTILO_V1`.
- **Denoise:** `referencia_limpia()` cleans the reference once with ZipEnhancer (`herramientas/voxcpm/modelos/zipenhancer`, ~19 MB from ModelScope). VoxCPM's own `denoise=True` hung on this PC, because `torchaudio.load` needs FFmpeg DLLs that `torchcodec` can't find. ZipEnhancer works at 16 kHz, so the cleaned reference loses some treble.
- **Output:** each finished line also gets a light ffmpeg `afftdn` (`FILTRO_SALIDA`).
- **Fitting:** `TEMPO_MAX` is now 1.2 (was 1.15). `VOX_INTENTOS=6` sets the number of takes per line.
- **Location:** takes go to `salida/voz_voxcpm/ref_1_suave/`. The first version stays in `ref_1/`.

**"Info" version (2026-11-28):** the collaborator found the voice too aggressive and asked for something more informational.
- **New narrator design** `info` (`DISENOS`): "calm, clear… friendly but measured documentary narrator, informative and neutral tone, steady medium pace", as takes `info_1..3`.
- **Directions** `ESTILO_INFO`: almost all "calm, informative", with small touches only on the question and the payoff.
- **Variant selection** with `VOX_VARIANTE` (`v1` / `suave` / `info`, default `info`). To design: `voz_voxcpm.py disenar info`. To narrate: `voz_voxcpm.py narrar info_1 [lines]`.
- **Samples** so far: only 3 lines per voice (`voz_tranquila_1..3.mp3`, voice only), at the collaborator's request. All fit their slots with no speed-up.
- **Chosen voice:** `info_2`, with "a little more energy": direction set `ESTILO_INFO2` (`VOX_VARIANTE=info2`), samples in `voz_2_mas_energia.mp3`.

**Changing only the voice re-renders nothing.** `narrado.py` reuses the silent video with the cards (`*_narrado_mudo.mp4`) when it's newer than the frames and the text files. It only remixes the audio and muxes it, in about 16 s.

**Usage terms:** the model card forbids impersonation and asks for AI-generated speech to be labelled.

## Textures at one scale ("copycat" mapping)
Every textured box uses **16 texture pixels per block of 16 units (1 m)**, the game's scale, so blocks match a 28-unit person. `malla()` maps each face with `_tramos_copycat()`:
- **Pieces up to one block:** each half of the face shows the matching edge of the texture. A thin slab, a window frame or a plank shows the texture's borders, never a stretched copy.
- **Longer pieces:** the edges sit at both ends and the middle repeats.

Walls, the mill, the house, the tree and the bench are built from whole 16-unit blocks. The mill door is two blocks tall, with the door's bottom and top textures.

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
..\..\..\..\.venv\Scripts\python.exe -I narrado.py                  # narrated test from the same frames (~1 min)
```
- **Textures:** taken from the `MW_TEXTURAS` folder, or from `canales/ciencia/Textures/block` if that exists. Output files then get the `_tex` suffix.
- **Without textures:** set `$env:MW_SIN_TEXTURAS = '1'` to use the look A materials. That version contains no third-party art.
- **Output:** `salida/` in this folder, which git ignores.
- **Needs:** `BLENDER_EXE`, ffmpeg, and the Anton font in `canales/ciencia/codigo/fuentes/` (see its README).
