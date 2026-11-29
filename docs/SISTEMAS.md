# SISTEMAS — catalog of every system in the repo, plus a log of additions

**What this file is for:** any AI agent (Claude, Gemini, Codex, a chat AI reading the repo) can see here **what exists, where it lives, how to use it, and what was added recently**, without exploring the code.
- `docs/BITACORA.md` logs **sessions** (who worked, what happened).
- This file logs **the toolkit**: systems, kit pieces and tools that were added, changed or retired.

## Rules (every agent, every session)
1. **Before building something,** check the catalog below. It may already exist, or a retired version may explain why not.
2. **When you add, change or retire a system** (a script, an engine feature, a set file, a new kind of action or effect, a tool or workflow):
   - update its row in the catalog, or add a new row;
   - add one entry to the **log at the bottom** (newest at the bottom), in the fixed format below;
   - mention it in your `docs/BITACORA.md` session entry.
3. **Small additions inside an existing system** (one more set, action, prop or effect) only need a log entry. The contract `.md` files keep the individual names.
4. Facts only. Write "not verified" when it is true, and date anything that changes, e.g. "36 actions (2026-11-28)".

### Log entry format
```
## [YYYY-MM-DD] <nuevo|cambio|retirado|arreglo> | <who> (<agent>) | <system>
- What changed, and the file or command to use it
- How to use it, or what it replaces
- Not verified: …
```
The fixed prefix makes it searchable: `grep "^## \[" docs/SISTEMAS.md | tail -10` shows the last 10 additions.

---

## Catalog (status as of 2026-11-28)

### Production pipeline (`pipeline/`)
| System | What it does | Entry point / how to use | Status |
|---|---|---|---|
| **Producer** | One command: validate → voice → build scene + QA → render what changed → audio → montage → measure. | `python -I producir.py guiones/<id>.json [borrador\|prueba\|final] [--chequeo] [--revision] [--sin-cache] [--adoptar]` | active |
| **Story engine** | Runs inside Blender. Builds sets, cast, actions, effects, cameras, lights; runs the scene QA. Shot types: named plano, `actor` framing (`cara`/`bolsillo`/`cuerpo`/`pies`), `detalle`, `contrapicado`, `primera_persona`, `sigue`. Automatic unobstructed-angle search (`despeje`) and head-based framing. | `animar_historia.py` (called by `producir.py`). Syntax in its docstring. | active |
| **Scene QA** | Per shot: intersections between pieces (rotated boxes) and framing rays (camera inside something, object covering the frame, subject not visible). | Runs with `--chequeo`. Output: `salida/<id>/qa_escena.json`. Uses `blender/scripts/colision.py`. | active |
| **Per-shot render cache** | A hash per shot (plano, actions, cast, earlier actions in that set, kit, quality). Unchanged shots reuse their frames. Editing the engine or kit invalidates everything. | `plan_render.py` (automatic). Cache in `salida/<id>/cache/<calidad>/`. | active |
| **Parallel render** | Renders stretches of `escena.blend`, keeping only the visible set. Up to 3 Blender processes depending on free RAM. | `render_escena.py` (automatic). Env `PARALELO` forces the count. | active |
| **Voice** | Piper TTS, one synthesis per line, cached per line. Writes `voz.wav` and `tiempos.json` (line timings, estimated word timings, loudness per frame). | `voz.py` (automatic). Models in `pipeline/voz/modelos/` (not in git, see SETUP.md). | active |
| **Music and SFX** | Music (light 1940s swing) and sound effects made by code, mixed with the voice. | `audio.py` (automatic). | active |
| **Montage** | ffmpeg: top title, year timeline, big text per shot, tape-style labels, one-word subtitles, fall HUD, -14 LUFS, montage QA (black or frozen frames, duration, loudness). | `montar.py` (automatic). Output `salida/<id>/<id>.mp4`. | active |
| **Guion validator** | Checks line count, tramo order, word count (~90–110 s), sources. | `python -I validar_guion.py guiones/<id>.json` | active |
| **Guion generators** | A Python script per story generates its JSON and applies the calm-camera rule (`camara_tranquila`). **Edit the generator, not the JSON.** | `guiones/gen_alkemade.py` (template for new stories). | active |
| **English versions** | Same scene, new narration; remaps the `desde` word indices. | `traducir_microondas_en.py` (microwave example). | active |
| **Topic finder (×normal)** | Finds videos that did ×3+ better than their own channel's median, from a hand-curated channel list. | `python -I buscar_temas.py [--subs N] [--descubrir "…"] [--agregar]` · list in `temas/canales.txt` · output `temas/temas_<date>.md` | active |
| **Motion QA** | Finds jumps and frozen stretches in a frame sequence. | `python -I medir_movimiento.py <frames> <from> <to>` | tool |
| **Curve audit** | Finds drift, overshoot and pops in animation curves. | `blender --background <escena.blend> --python auditar_curvas.py -- <out.json>` | tool |
| **Voice comparison** | Blind test of a VoiceStudio engine (e.g. VoxCPM2) against Piper. Needs VoiceStudio running on the owner's PC. | `python -I probar_voces.py guiones/<id>.json 0,12,25 [voxcpm2]` | tool |
| **Quick review (old)** | One frame per line. Replaced by `producir.py --revision`. | `revisar_rapido.ps1` | retired |
| **News format** | Daily news Shorts with the hosts Kino and NEKO. Dropped on 2026-11-08. | `buscar_noticias.py`, `animar_short.py`, `pipeline/README.md` (top part), `blender/PRESENTADOR_*.blend`, `NEKO_*.blend` | retired |

### Blender kit (`blender/`)
| System | What it does | Entry point / how to use | Status |
|---|---|---|---|
| **Voxel library** | Shared primitives, materials, rig helper. Units: 1 = 1/16 m, Y up, Z toward the camera. | `blender/scripts/voxel_lib.py` | active |
| **Block people** | Configurable person (skin, hair, clothes), 16 painted face states, base animations. | `gente.persona(...)` in `gente.py` | active |
| **Actions** | 36 actions (2026-11-28), `fn(rig, f0, f1, **params)`, with anticipation and an optional `clave`. Rigid-arm rule: hands reach the face from the front (`_apunta`). | `gente_v7.ACCIONES` · names in `pipeline/CONTRATO_V7.md`, `CONTRATO_ALKEMADE.md` | active |
| **Sets** | 22 sets (2026-11-28). Each `fn(col)` returns `puntos`, `planos`, `objetos`, `limites`. 3 in `sets.py` (microwave originals), 13 in `sets_v7.py` (microwave v7), 6 in `sets_alk.py` (Alkemade: night sky, tail turret, snowy forest, hospital, POW camp, chemical plant). | `sets.SETS[name](col)` · contracts above | active |
| **Effects** | 11 effects: fire, tracers, smoke, falling snow, gas, acid spray (`chorro`), breaking branches, big explosion, rising clouds, dashed route, arrow. | `efectos.py`, called from guion actions `{"efecto": …}` | active |
| **Props library** | 56 props (2026-11-28), each a `prop_<name>` collection. Rebuild PROPS.blend after editing. | `construir_props.py` → `PROPS.blend` + `props/catalogo.json` | active |
| **Look v2** | Pixel textures at fixed density, AgX, pixel font. **Rejected by the owner (2026-11-23). Do not apply.** | `blender/scripts/look_v2.py` | retired |
| **Mascot NEXO** | LED-visor robot. **Paused by the owner.** Do not start without the owner. | `blender/NEXO.blend`, `construir_nexo.py`, `nexo_anim.py` | paused |

### Collaboration and docs
| System | What it does | Entry point | Status |
|---|---|---|---|
| **Agent instructions** | One source of truth for every AI agent; thin entry files per tool. | `AGENTS.md` (all) · `CLAUDE.md` (Claude Code) · `GEMINI.md` (Antigravity, Gemini CLI) | active |
| **State, sessions, decisions** | Where to pick up · who did what · what was decided and why. | `docs/ESTADO.md` · `docs/BITACORA.md` · `docs/DECISIONES.md` | active |
| **This catalog** | What exists and what was added. | `docs/SISTEMAS.md` | active |
| **Fun Fact vector library** | Shared drawing kit for the science channel: provisional palette, outlined shapes with flat offset shadows, easing with overshoot, text pop, Anton text with outline, paper grain, the beat timeline (`Ritmo`, 8th-note grid check), parallel frame render to ffmpeg, contact sheets. | `canales/ciencia/codigo/biblioteca/` · how to run: `canales/ciencia/codigo/README.md` | active |
| **Fun Fact audio engine + 3 music profiles** | All sound synthesised in numpy (Karplus-Strong, filtered additive saws, FM, filtered noise, reverb, seamless loop wrap, master to −14 LUFS / −1 dBFS). Profiles: A `guitarra`, B `sintetizador`, C `cristal` (mallets and glass). `componer()` turns a video's timeline into music. | `canales/ciencia/codigo/biblioteca/audio/` (`motor.py`, `perfiles.py`) | active (B chosen for now) |
| **Fun Fact video build** | One folder per video; `build.py` renders style frames, the silent video once, the 3 soundtracks, the 3 MP4s, a final contact sheet and checks (length, grid, loop seam, loudness). First video: lightning (`rayo`). | `python -I build.py [estilo\|audio\|video]` in `canales/ciencia/codigo/videos/rayo/` · output `canales/ciencia/salida/rayo/` (not in git) | active |
| **Fun Fact 3D voxel video (test)** | The lightning video rebuilt in Blender in the history channel's 3D block world (look A materials and light, a block person from `gente.py`, Eevee on the GPU). Every motion is baked frame by frame from the same beat timeline as the music. `build3d.py` builds the `.blend`, renders with 3 Blender processes, draws the Anton text from `escena.textos` over each frame, and adds music profile B. Reads `blender/scripts/` and never edits it. | `canales/ciencia/codigo/videos/rayo/rayo3d_blender.py` · `python -I build3d.py [construir\|estilo [rapido]\|video]` (needs `BLENDER_EXE`) · output `salida/rayo/3d/` and `rayo_3d_B_sintetizador.mp4` (not in git) · optional local texture test: env `RAYO_TEXTURAS=<folder of 16×16 PNGs>` → `3d_tex/`, `_tex` files (the pack never goes into git) | test (not decided) |
| **Fun Fact block style (test)** | Draws objects as groups of cubes (lit top, shaded side, thick outline, flat colours, slight per-block variation; no pixel textures, no game assets), plus blocky terrain and stepped lines. `escena_bloques.py` swaps only the drawing functions of a video's `escena.py`, so the timeline, cameras, text and music stay identical. | `canales/ciencia/codigo/biblioteca/bloques.py` · `videos/rayo/escena_bloques.py` · `python -I build.py bloques [estilo\|video]` (profile B only, files `*_bloques*`) | test (not decided) |
| **History: microwave story in the Fun Fact style (experiment)** | Story #1 (Percy Spencer) retold with the Fun Fact textured 3D style: no narrator, Anton text cards, music profile B, all on one beat timeline (120 BPM, 56 s loop). 3 Blender sets (1945 lab, 1906 mill town, inside the egg), people from `gente.py`. Reads `blender/scripts/` and `canales/ciencia/codigo/biblioteca/` without changing them; the mesh/texture/baking helpers are an adapted copy from `rayo3d_blender.py`, but textures map at one scale (16 px per block) with copycat edges. `narrado.py` makes a narrated version from the same frames (keyword cards, voice on the card beats, music ducked), with Piper, Kokoro (`voz_kokoro.py`, its environment removed from this PC) or **VoxCPM2 with per-line direction** (`voz_voxcpm.py`, the current one). | `canales/historia/experimentos/microondas_funfact/` · `python -I build.py [construir\|estilo [rapido]\|audio\|video]` (needs `BLENDER_EXE`) · textures from env `MW_TEXTURAS` or `canales/ciencia/Textures/block` (files `*_tex*`), `MW_SIN_TEXTURAS=1` for look A · output `salida/` there (not in git) | experiment (local only; not for publishing on History) |
| **Brand logo (Voxel How)** | One shared logo for every channel: a flat magnifying glass with an isometric cube, on a primary colour per channel. Writes SVG + 1024 px PNG per channel and a review sheet with the circular crop and the 40/88 px sizes. | `canales/marca/logo.py` (colours in `CANALES`) · profile pictures in `canales/<canal>/foto_perfil.*` · see `canales/README.md` "Brand" | active |
| **Channel style bibles** | One `BIBLIA.md` per channel with the same 15 sections, plus an `IDEAS.md` (video ideas) per channel and an optional paste-ready `PROMPT.md` (identity, content, structure, world, look, camera, pacing, acting, text, sound, never do, production, references, open questions, history). | `canales/README.md` · `canales/historia/` · `canales/que_pasaria_si/` · `canales/salud/` · `canales/ciencia/` | active |

---

## Log of additions (newest at the bottom)

Entries before 2026-11-27 were rebuilt from `docs/BITACORA.md` and `docs/DECISIONES.md`. Older systems (producer, cache, voice, montage, microwave kit) existed before this log and have no recorded date.

## [2026-11-08] retirado | owner | News format with hosts Kino and NEKO
- Replaced by timeless true stories recreated in blocks. Files kept for reference (see catalog).

## [2026-11-10] nuevo | owner's Claude | Rigid-arm rules and self-collision QA
- The QA checks self-intersections; hands reach the face from the front (`gente_v7._apunta`).

## [2026-11-19] nuevo | owner's Claude | Topic finder (×normal)
- `buscar_temas.py` with the hand-curated `temas/canales.txt` (16 channels, EN and ES).

## [2026-11-20] nuevo | owner's Claude | Alkemade kit
- 6 sets in `sets_alk.py`, 14 new actions in `gente_v7.py`, new outfits, 17 props, the effects in `efectos.py`.
- Engine: first-person shot (`primera_persona`), follow camera (`sigue`), object actions (`abre`, `cae_objeto`, `vuela`, `muestra_objeto`), fall HUD in `montar.py`.
- Contract: `pipeline/CONTRATO_ALKEMADE.md`.

## [2026-11-23] nuevo | owner's Claude | Camera search and head-based framing
- Engine: automatic unobstructed-angle search (`despeje`) and framing by the actor's real head position.
- Generator: calm-camera rule (`camara_tranquila`) in `gen_alkemade.py`.

## [2026-11-23] retirado | owner | Look v2
- Rejected by the owner; keep look A. `look_v2.py` stays only as a record.

## [2026-11-27] cambio | owner's Claude | Configurable tool paths
- `BLENDER_EXE` and `FFMPEG_EXE` environment variables (see `docs/SETUP.md`).

## [2026-11-28] nuevo | owner (Claude) | Agent-neutral instructions
- `AGENTS.md` is the single source of truth; `CLAUDE.md` and `GEMINI.md` import it.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Systems catalog and additions log
- This file. `AGENTS.md` now asks every agent to read it at the start and update it when a system changes.
- Not verified: not yet read by a Gemini or other non-Claude agent.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Channel style bibles (`canales/`)
- `canales/historia/BIBLIA.md` gathers every style rule already established for the history channel, each with its source: AGENTS rules, DECISIONES, what the reference analyses decided to take, and the animation bible.
- `canales/que_pasaria_si/BIBLIA.md` and `canales/salud/BIBLIA.md` use the same 15 sections. They hold open questions and starting points only; nothing is decided.
- Retired: `referencia/BIBLIA_ANIMACION.md`, merged into §8 of the history bible (still in git history).

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Science channel bible (`canales/ciencia/`)
- Fourth channel bible, same 15 sections. Open questions and starting points only.

## [2026-11-28] cambio | collaborator SeveralStuds (Claude) | Science channel style: vector, no voice, beat-synced
- `canales/ciencia/BIBLIA.md` was rewritten with the decided style: bold flat vector drawn by code (pycairo/skia, numpy, ffmpeg), no voiceover, one beat timeline for music and animation, 40–60 s loop. The earlier starting points moved to its §15.
- New `canales/ciencia/PROMPT.md`: the same rules as a paste-ready prompt to hand an AI agent per video.
- Not built yet: no vector library or `build.py` in the repo.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Video ideas file per channel (`IDEAS.md`)
- `canales/<channel>/IDEAS.md` in every channel folder, with status values (idea → researched → in production → published) and a "Done or dropped" section.
- 21 starting ideas (history 5, what if 5, health 6, science 5). Their facts are not checked yet.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Fun Fact vector library (`canales/ciencia/codigo/biblioteca/`)
- pycairo shapes with thick outlines and flat offset shadows, easing with overshoot, text pop 0 → 110 % → 100 %, Anton text helpers (rasterised with Pillow because pycairo on Windows can't load a loose .ttf), paper grain, the beat timeline, frame render piped to ffmpeg, contact sheets.
- The palette in `paleta.py` is **PROVISIONAL** (the signature palette is not chosen).

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Fun Fact audio engine with 3 music profiles
- `biblioteca/audio/motor.py` (synthesis, buses, reverb, seamless loop, master) and `perfiles.py` (A guitarra, B sintetizador, C cristal + `componer()`).
- Same tempo, key, chords and events in all three, so only the sound differs. No samples, no chiptune.
- Not verified: nobody has listened to it yet; only loudness, peaks and seams were measured.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Fun Fact video build: first video "How does lightning form?" (`videos/rayo/`)
- `build.py`, `linea_tiempo.py` (the one beat timeline), `escena.py` (drawing), plus `hechos.md`, `beat_sheet.md`, `critica.md`, `caption.md`.
- Output (local only): `canales/ciencia/salida/rayo/` with `rayo_A_guitarra.mp4`, `rayo_B_sintetizador.mp4`, `rayo_C_cristal.mp4`, their WAVs, style frames and the final contact sheet.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Fun Fact block style test (`biblioteca/bloques.py`, `videos/rayo/escena_bloques.py`)
- Asked by the collaborator: the lightning video in a block-world look closer to the history channel's original style, with the same rhythm, beat-synced motion and typeface.
- `bloques.py`: `cubos()` (groups of cubes in an oblique projection with one silhouette outline and thin seams), `cubo()`, `losa()` (blocky cards), `celdas_de_linea()` (stepped lines such as the bolt), `terreno()` (grass and dirt columns).
- `escena_bloques.py` replaces only the drawing functions of `escena.py`; `build.py bloques` renders it with music profile B into `*_bloques*` files.
- Not decided: it is a style test (BIBLIA §14).

## [2026-11-28] cambio | collaborator SeveralStuds (Claude) | Fun Fact frame renderer (`biblioteca/video.py` `render_mp4`)
- The workers now write each frame to a temp file (inside the output folder, deleted afterwards) and return only its path, in bounded batches: ffmpeg gets one batch while the next one is drawn.
- Why: sending 8 MB frames back through the multiprocessing pipe crashed Python on Windows (`AssertionError` in `_get_more_data`) and the render hung for 36 minutes. A stuck batch now fails after 10 min (`espera_max`) instead of hanging.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Fun Fact 3D voxel video (`videos/rayo/rayo3d_blender.py`, `build3d.py`)
- The lightning video rebuilt from scratch in Blender in the history channel's 3D block world: look A materials (8×8 noise textures), night-storm light, a block person who reacts to the strikes and covers their ears at the thunder, a voxel storm cloud, a stepped-leader bolt, ice crystals and graupel inside the cloud, and heated air molecules around the channel.
- Same beat timeline, same Anton text (drawn from `escena.textos`) and the same profile-B music as the vector version.
- `build3d.py construir` builds `salida/rayo/3d/rayo3d.blend` (~1 min). `estilo rapido` renders 21 style frames (~10 s). `video` renders 1,440 frames with 3 Blender processes, then adds text and music.
- Reads `blender/scripts/voxel_lib.py` and `gente.py` without changing them. No `.blend` goes into git.

## [2026-11-28] cambio | collaborator SeveralStuds (Claude) | Fun Fact 3D video: local texture test and faster render (`rayo3d_blender.py`, `build3d.py`)
- Optional texture test: when env `RAYO_TEXTURAS` points to a folder of 16×16 block PNGs, `MAPA_TEX` maps them (Closest filtering, optional tint, emission, alpha) onto the terrain (top/side/bottom by face normal), house, tree, cloud, ice, graupel and arrows. Outputs go to `salida/rayo/3d_tex/` and `*_tex*` files. Without the variable, nothing changes.
- The texture pack is third-party game art: git-ignored (`canales/ciencia/.gitignore`: `Textures/`), never committed, never in a published video.
- Faster render: 16 Eevee samples (8 in `rapido`), PNG compression 0, and each Blender process renders a chunk of one part (`PARTES`) with the other sets' collections excluded. Measured 298 s vs ~345 s (~14 %).

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | History experiment: microwave story in the Fun Fact style (`canales/historia/experimentos/microondas_funfact/`)
- The Percy Spencer story is retold as a 56 s, no-narrator loop in the Fun Fact textured 3D style.
  - Files: `linea_tiempo.py` (beats, shots, sound events), `escena3d_blender.py` (scene, run inside Blender), `textos.py` (Anton cards), `build.py` (scene, style frames, music, video, contact sheet).
  - Notes: `hechos.md` (facts with sources, all from the Spanish guion), `beat_sheet.md`, `critica.md` (retention review).
- New pieces, all our own designs: a block magnetron with a glowing core and travelling wave rings, a chocolate bar with a wrapper that drips from the coat pocket on the beat, popcorn that pops in arcs, an exploding kettle, egg on a face (3D pieces plus the `cara_huevo` face), the 1947 oven with a 1-foot block ruler, H2O molecules that shake and heat up, and an egg shell that bursts.
- Its `ventanas()` hides objects **inside** the given ranges. That is the opposite of the rayo script's `ventanas()`.
- Parts added to a rig after `gente.persona` must go through `piezas()`, which puts the rig at the origin while the parts are attached.
- Not verified: the untextured look A version was not rendered.

## [2026-11-28] cambio | collaborator SeveralStuds (Claude) | History microwave experiment: narrated test and textures at one scale
- `narrado.py` + `textos_narrado.py` make a narrated version from the same Blender frames, with no new render:
  - English Piper voice (`en_US-ryan-high`, the same filter as `pipeline/voz.py`). Each line starts on its card's beat.
  - The script measures every line and refuses to mix if one runs past its slot. `narrado.py voz` only checks the fit.
  - Keyword cards; the music ducks −10 dB under speech (80 ms lead, 300 ms release); the mix is mastered to −14 LUFS.
- `escena3d_blender.py` `malla()` now maps textures at a fixed scale: 16 px per 16-unit block, with "copycat" edges (`_tramos_copycat`).
  - A piece up to one block shows the texture's matching borders; a longer piece keeps the ends and repeats the middle. Nothing stretches.
  - Doors use their bottom and top textures, as two blocks.
  - This could be reused for the Fun Fact 3D textured test (`rayo3d_blender.py`), which still stretches textures per face.
- Not verified: the mix has not been checked by ear.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Light voice + voice checks (Kokoro-82M, Whisper, Parselmouth) in the microwave experiment
- `canales/historia/experimentos/microondas_funfact/voz_kokoro.py` runs with its own Python in `herramientas/voz_ligera/venv` (git-ignored, ~0.6 GB). That folder holds:
  - Kokoro-82M ONNX (Apache-2.0, no PyTorch);
  - faster-whisper `base.en`;
  - Parselmouth.
- `probar` voices every narrator line with 8 voices and measures each against Piper:
  - pitch movement in semitones;
  - Whisper clarity;
  - fit in each line's slot.
  - It also writes a listening sample.
- `voz_kokoro.py <voice>` saves fitted takes (at most 1.3× speed-up). `narrado.py kokoro:<voice>` builds the narrated video with them.
- Lines are shared in `lineas_narracion.py`. Install steps are in the experiment's README.
- Not verified: voice quality by ear. Whisper `base.en` is small, so its "clarity" scores are rough.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Intonation editor `entonacion.py` (microwave experiment) — tried, not adopted
- What it does: edits the melody of a synthetic voice line, using Whisper word times and Praat (Parselmouth) PSOLA resynthesis.
  - Per line: `rango` (widen pitch movement), `acentos` (raise and stretch a key word), `pausas` (silence after a word), `final` (`pregunta` rise, `caida` / `caida_fuerte` fall).
- How to run: `entonacion.py <voice> [lines]` with the `herramientas/voz_ligera` Python. Default: `am_fenrir`, line 0 only. It writes a before/after MP3.
- Tested on the hook: pitch sd went from 4.3 to 6.9 semitones and Whisper still heard every word. The collaborator chose ElevenLabs instead, so this isn't used in any video.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | VoxCPM2 standalone narrator with per-line direction (`voz_voxcpm.py`, `descarga_voxcpm2.py`)
- VoxCPM2 now runs on the collaborator's PC without VoiceStudio: `herramientas/voxcpm/` (git-ignored, ~9 GB), torch 2.11 cu128 + `voxcpm` 2.0.3. Install steps are in the experiment README.
- `voz_voxcpm.py disenar` makes 3 takes of a narrator voice designed from a text description.
- `voz_voxcpm.py narrar <ref> [lines]` clones that take for every line and adds a direction per line as `(style)text`. It refits overrunning lines (3 tries, `atempo` at most 1.15×). `narrado.py voxcpm:<ref>` builds the video.
- Windows fixes:
  - `descarga_voxcpm2.py`: parallel, resumable, SHA-256-checked download. `huggingface_hub` hung at 0 bytes and the CDN gave ~0.5 MB/s per connection.
  - The model is built in bf16 to avoid "paging file too small", and `torch.compile` is off (no Triton on Windows).
- `pipeline/probar_voces.py` (VoxCPM2 through the owner's VoiceStudio API) is unchanged. This is a separate, local path.
- Not verified: quality by ear. Spanish is not tried yet.

## [2026-11-28] cambio | collaborator SeveralStuds (Claude) | VoxCPM2 narrator: denoise, softer direction, faster voice swaps (`voz_voxcpm.py`, `narrado.py`)
- Denoise: `referencia_limpia()` cleans the reference once with ZipEnhancer (`herramientas/voxcpm/modelos/zipenhancer`, ModelScope `iic/speech_zipenhancer_ans_multiloss_16k_base`). VoxCPM's own `denoise=True` hangs on Windows when `torchcodec` can't find FFmpeg DLLs.
- New settings:
  - `CFG` (now 1.8), `TEMPO_MAX` (now 1.2), `VARIANTE` (output folder suffix, now `suave`), `FILTRO_SALIDA` (adds ffmpeg `afftdn`);
  - env `VOX_INTENTOS` (takes per line);
  - `ESTILO_V1` keeps the first, more marked directions.
- `narrado.py` reuses `*_narrado_mudo.mp4` when it is newer than the frames and the text files, so swapping only the voice is a ~16 s remix and mux.
- Not verified: by ear.

## [2026-11-28] cambio | collaborator SeveralStuds (Claude) | VoxCPM2 narrator: calm "info" design and direction set (`voz_voxcpm.py`)
- `DISENOS` holds several narrator descriptions (`ref` energetic, `info` calm and informative): `disenar <name>` writes `<name>_1..3.wav`.
- `ESTILOS` = `v1` / `suave` / `info`, chosen with env `VOX_VARIANTE` (default `info`). `narrar info_<k> [lines]` writes to `salida/voz_voxcpm/info_<k>/`.
- Not verified: by ear.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude) | Hook take picker `gancho_voxcpm.py` (microwave experiment)
- Makes several takes of the hook line with VoxCPM2 (directions × seeds) and measures each one's pitch movement in semitones with librosa `pyin` (installed with voxcpm). It keeps the liveliest that fit the slot.
- Why: VoxCPM2 varies between runs, a take can come out monotone, and the agent can't hear.
- Run: `gancho_voxcpm.py [ref] [n]` with the `herramientas/voxcpm` Python and `VOX_VARIANTE=info2`. Output: `salida/voz_voxcpm/gancho_<ref>/` and `gancho_<ref>_mejores.mp3`.
- Not verified: the pitch measure is a proxy for "not monotone", not a quality judgment.

## [2026-11-28] cambio | collaborator SeveralStuds (Claude) | History style v2: the microwave kit becomes the channel's production reference
- `canales/historia/BIBLIA.md` is v2. Its §12 points to `canales/historia/experimentos/microondas_funfact/` as the reference kit:
  - `build.py` (scene, style frames, video);
  - `linea_tiempo.py` (beats);
  - `textos_narrado.py` (cards);
  - `lineas_narracion.py` (script);
  - `voz_voxcpm.py` and `gancho_voxcpm.py` (voice);
  - `narrado.py` (mix and video).
- The v1 pipeline (`pipeline/producir.py`, `animar_historia.py`) stays for v1-style videos such as Alkemade. It is not used for v2.
- New in this change: script v2 (21 lines, ending with a comment question in the loop), `ESTILO_*` lists of 21 entries, and `gancho_voxcpm.py <ref> elegido` (liveliest of 4 hook takes with the chosen direction, fixed via `FIJAS`).

## [2026-11-28] cambio | collaborator SeveralStuds (Claude, main chat) | `AGENTS.md` hard creative rules updated to History style v2
- The project paragraph, the retention line and the 8 hard rules now describe History v2:
  - game block textures allowed as surfaces only, with the pack never committed;
  - copycat mapping, with look A as the fallback;
  - beat-synced cuts, push-ins and zoom-throughs;
  - mechanism cutaways allowed;
  - the comment-question loop;
  - a new rule 7 to label the AI narrator.
- The repo map gains the v2 kit row, and "How to run" points to it. `README.md` and the History row in `canales/README.md` say v2.
- Asked for by the History chat; the collaborator confirmed in the main chat that the owner agreed.

## [2026-11-28] nuevo | collaborator SeveralStuds (Claude, main chat) | Brand logo generator `canales/marca/logo.py` (Voxel How)
- Draws the shared logo in pycairo:
  - a flat magnifying glass (dark rim and handle, cream lens, one white glare);
  - an isometric cube seen from a corner (3 flat faces, dark outline);
  - a primary background colour per channel.
- Two cube variants for now: `color` (shades of the channel's colour) and `blanco` (neutral white and greys).
- Output in `canales/marca/logos/`:
  - `voxelhow_<canal>_<variante>.svg` (in git) and `.png` (1024 px, git-ignored);
  - `revision_logos.png`: the circular crop the platforms use, at full size and at 40 and 88 px.
- Everything fits inside the circular crop.

## [2026-11-29] cambio | collaborator SeveralStuds (Claude, main chat) | Logo generator: final design only (cube with no outlines)
- `canales/marca/logo.py` now draws only the chosen design. The cube has no outline, and its shape comes from three flat tones of the channel colour:
  - top face: the colour mixed with 50 % white;
  - left face: the plain colour;
  - right face: the colour mixed with 34 % black.
- The cube is 150 units, slightly bigger than the outlined one. The whole hexagon is filled first so no thin line of the lens shows between faces.
- The `color` / `blanco` variants are gone. Output: `logos/voxelhow_<canal>.svg` (in git), `.png` (local), and `revision_logos.png` (each channel at full size, 88 px and 40 px).

## [2026-11-29] nuevo | collaborator SeveralStuds (Claude, main chat) | Profile picture per channel (`foto_perfil`, made by `canales/marca/logo.py`)
- The logo generator also writes `canales/<canal>/foto_perfil.svg` (in git) and `.png` (1200 px, git-ignored).
- The logo sits in a circle (radius 44 % of the side, ~1056 px). The square outside it is the channel colour mixed with 15 % black.
- Why: if a platform's crop comes out a bit too big or off-centre, the edge shows that darker tone instead of a white ring.
- `canales/marca/logos/revision_perfiles.png` checks it: each picture as it is, then a good crop, a crop that's too big, and one that's off-centre, on white.
