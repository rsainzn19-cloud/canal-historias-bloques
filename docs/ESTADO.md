# ESTADO — where the project stands and where to pick up

_Last updated: 2026-11-28 by the collaborator's Claude. Update this file at the end of every session._

## The bigger plan: several channels, one management app
_Told to the collaborator's Claude on 2026-11-28. The owner confirms the details._

| Channel | Topic | Audience / platforms | Style | Status |
|---|---|---|---|---|
| **History (this repo)** | True stories about **specific people** (Percy Spencer, Nicholas Alkemade). | YouTube Shorts, Instagram, Facebook, maybe TikTok | **Style v2 since 2026-11-28** (owner agreed): textured blocks at one scale, ~56 s beat-synced loop with keyword cards and synth music, VoxCPM2 narrator that talks to the viewer. **Bible: `canales/historia/BIBLIA.md` (v2)**; v1 backup `BIBLIA_v1_respaldo.md`. Reference video and kit: `canales/historia/experimentos/microondas_funfact/`. | in production (v2) |
| **What if** | "What if aliens invaded Earth?", "What if everyone got magic powers?" | not decided | Not decided. **Bible: `canales/que_pasaria_si/BIBLIA.md`** (open questions and starting points from `referencia/`). | idea |
| **Health** | Practical tips to stay healthy. | Older audience, mainly **Facebook** | Not decided. **Bible: `canales/salud/BIBLIA.md`** (open questions). | idea |
| **Science and fun facts** | How stars are born, how engines work, how antibiotics were discovered. | not decided | **Bold flat vector art drawn by code, no voiceover, music and animation on one beat timeline, 40–60 s loop** (decided 2026-11-28 by the collaborator; owner confirms). **Bible: `canales/ciencia/BIBLIA.md`**, paste-ready prompt `PROMPT.md`. **Code in `canales/ciencia/codigo/`** (pycairo + numpy + ffmpeg + Anton): shared vector library, audio engine with 3 music profiles. **First test video built (2026-11-28):** "How does lightning form?" (`codigo/videos/rayo/`), 48 s loop, English text, rendered 3 times with music profiles A guitar, B synth, C glass. The MP4s are only on the collaborator's PC (`canales/ciencia/salida/rayo/`, not in git). **Music profile B (synth) picked for now** (2026-11-28). **Style tests waiting for the collaborator's pick:** a 2D block version (`escena_bloques.py`, `rayo_bloques_B_sintetizador.mp4`) and a **3D voxel remake in Blender** in the history channel's block world (`rayo3d_blender.py` + `build3d.py`, `rayo_3d_B_sintetizador.mp4`, Eevee on the GPU, ~5 min Blender render after the 2026-11-28 speed-ups). Both are local only. A local-only test with a third-party block texture pack also exists (`RAYO_TEXTURAS`, `rayo_3d_tex_B_sintetizador.mp4`); the pack is git-ignored and can't be published. The palette is still provisional. Overlaps with history on discovery stories (see its §14). | first test video built |

- **Each channel has its own visual style** unless stated otherwise (DECISIONES 2026-11-28).
- **Brand name: Voxel How** (2026-11-28).
  - One logo for all 4 channels: a flat magnifying glass with a plain isometric cube inside, on a different primary colour per channel (History yellow, What if red, Health green, Fun Fact blue).
  - Generator and details: `canales/marca/logo.py` and the "Brand" section of `canales/README.md`.
  - The cube has no outlines; its shape comes from 3 tones of the channel colour (chosen 2026-11-29). Final files: `canales/marca/logos/voxelhow_<canal>.svg` (PNG via the script).
  - Ready-to-upload profile pictures: `canales/<canal>/foto_perfil.png` (local; the SVG is in git). The square outside the circle is a darker tone, so a slightly wrong crop shows no white ring.
  - Open: the handles on each platform.
- **Video ideas:** each channel has `canales/<channel>/IDEAS.md` (5–6 ideas each, 2026-11-28; facts not checked yet).
- **Management app (later, not started):** one place to manage every account. One upload posts to YouTube, Instagram, Facebook and maybe TikTok, and it shows each video's analytics. Do not start it until both people ask.
- Things to check before the new channels start:
  - **Health:** platforms have rules on medical claims. Every tip needs a reputable medical source, like rule 5 for history.
  - **Older audience:** slower pace and bigger text than the history channel.
  - **Several accounts:** `ANALISIS_WHATIF_ANIMATOR.md` warns that TikTok's originality rules apply per account, and its creator posts different videos on each account.

## Machines
| Who | Blender | Notes |
|---|---|---|
| Owner | 5.2.x LTS | AMD RX 6800M |
| Collaborator (SeveralStuds) | **5.3.0** (Steam) | NVIDIA. `--chequeo` passes. Does not push `.blend` files saved in 5.3. Eevee look vs 5.2 not compared yet. |

## In progress (claim work here: who · what · branch)
- _(nobody right now)_

## Current focus: story #2 "Alkemade" (Spanish, ~100 s)
RAF tail gunner Nicholas Alkemade fell ~5,500 m without a parachute in 1944 and survived. After the war he also survived a falling steel beam, an electric shock with gas, and an acid spray (he dove into a barrel of lime).

**Sources** (in the guion): RAF Museum blog, Bomber Command Museum of Canada, Wikipedia. Plan and narration: `pipeline/guiones/historia-alkemade_PLAN.md`.

**Status: draft v3 done locally (`salida/historia-alkemade/historia-alkemade_borrador.mp4`, not in git).**

Done:
- **Narration:** 27 lines, 58 shots, voice 99.7 s at `velocidad_voz: .77`.
- **Generator:** `pipeline/guiones/gen_alkemade.py` → `historia-alkemade.json`. **Edit the generator, not the JSON.** It also applies the calm-camera rule automatically (`camara_tranquila`).
- **New kit, with its naming contract in `pipeline/CONTRATO_ALKEMADE.md`:**
  - 6 sets in `sets_alk.py`: night sky with bomber and fighter, tail turret, snowy forest with the wreck, hospital, POW camp, chemical plant.
  - 14 new actions in `gente_v7.py`, with anticipation and an optional `clave` parameter.
  - New outfits and 17 props.
  - `efectos.py`: fire, tracers, smoke, snow, gas, acid spray, breaking branches, big explosion, rising clouds, dashed route, arrow.
- **Engine features in `animar_historia.py`:**
  - First-person shot (`primera_persona`) and follow-camera (`sigue`).
  - Fall **HUD** (altitude counter, speed, status ribbon) drawn in `montar.py`.
  - Object actions: `abre`, `cae_objeto`, `vuela`, `muestra_objeto`.
  - **Automatic unobstructed-angle search** (`despeje`).
  - **Head-based framing**, so actors lying or sitting are framed correctly.

### Open problems (fix these next, in this order)
1. **Blank cream frame around 0:22.5 of the draft** (line "…cuando un caza alemán los atacó desde abajo", shot with plano `avion_desde_abajo`).
   - The tracers were removed from that shot but the frame is still cream.
   - Suspects: the fighter (`vuela` caza) passing through the camera, a fire or explosion light, or the `nubes_suben` effect.
   - Inspect that shot alone with `--revision` or render a few frames.
2. **Snow shots (`aterriza_cerca`) are cluttered.** Alkemade half-lying fills the frame with limbs (around 0:55–1:03). Try a wider plano or a new named plano in `bosque_nieve`.
3. **QA still reports ~50 serious intersections** (47 on the collaborator's run, 2026-11-27), mostly the gunner's arms against the turret glass and the soldier near the wreck. See `salida/historia-alkemade/qa_escena.json` (regenerate with `--chequeo`).
4. **Explosion and fire look pale in some lights.** Untested in every night set.

### Then
- Render `prueba` (540×960), show the owner, iterate on his notes.
- **Final 1080p quality has never been tested.** Test `final` on a few shots first.
- English version: same scene, new narration. For the microwave story, see `pipeline/traducir_microondas_en.py` and `historia-microondas-en.json`.

## Finished
- **Story #1 "Percy Spencer / microwave"** (`historia-microondas.json`, version v10): approved pacing ("v7 rhythm with v8 colours"). Spanish 99.7 s and English 84.5 s versions exist locally.
  - **Style experiment (2026-11-28, collaborator):** the same story retold in the Fun Fact channel's textured 3D style. It has no narrator, English Anton text cards, the synth music on one beat timeline, and runs as a 56 s loop.
    - Code: `canales/historia/experimentos/microondas_funfact/`. The retention review is in `critica.md` there.
    - Video: `salida/microondas_tex_B_sintetizador.mp4` in that folder, on the collaborator's PC only.
    - A **narrated test** of the same video also exists (`narrado.py` → `salida/microondas_tex_narrado.mp4`, Piper). Versions with the light Kokoro voice exist too (`voz_kokoro.py`, then `narrado.py kokoro:am_fenrir` / `kokoro:af_heart`). The latest is **VoxCPM2 with per-line direction** (`voz_voxcpm.py`, then `narrado.py voxcpm:ref_1`). A softer, denoised version is also built: `narrado.py voxcpm:ref_1_suave`. **Current v2 video:** `narrado.py voxcpm:info_2_info2_sin_denoise` (voice 2, no denoise, rewritten script). The voice leads, keyword cards pop when each word is spoken, and the music ducks under the voice.
    - Since the same day, textures use **one scale with "copycat" edges** (16 px per block) instead of stretching to each piece.
    - It uses the third-party texture pack, so it **can't be published on the History channel** without the owner's OK (rule 2).
    - The History bible was not changed. It is an experiment, not a decision.

## Backlog (agreed ideas, not started)
- Kit + instructions so a cheaper model can write guiones from a topic. `pipeline/prompts/escribir_historia.md` is outdated: it must include the visual rules, the contracts and the new shot types.
- Real per-word timings with Whisper (subtitles and cuts exactly on words; today they are estimated).
- Hand-reach check in the QA (hand must actually reach what it touches).
- Write the direction rules (key moment per shot, anticipation, loop ending) into the guion instructions.
- More stories from the topic finder (see `pipeline/temas/PROPUESTA_2026-11-19.md`: Le Gentil, "bicycle face", Magellan-Elcano, Cabeza de Vaca). Emu War was prototyped earlier.
- Second, cheaper format: "What if you…" or "chain of fixes", one character and one set (`referencia/ANALISIS_LOWPOLY_WHATIF.md`, `ANALISIS_AQUISH.md`).

## Waiting on the owner (do not decide alone)
- **Mascot:** paused by the owner. Do not start it.
- ~~**Voice:** Piper vs VoxCPM2~~ **Decided 2026-11-28 with style v2:** the narrator is VoxCPM2, designed voice `info_2` (owner agreed; see DECISIONES and `canales/historia/BIBLIA.md` §10).
  - It is installed on the collaborator's PC (`herramientas/voxcpm/`, standalone); on the owner's PC it runs via VoiceStudio.
  - Kokoro-82M was tried and removed (flat intonation).
- Country for the TikTok account (affects monetization).
- Whether to try the cheaper second format. (Related: the planned "What if" channel, see "The bigger plan" above. It may use this format or its own.)
