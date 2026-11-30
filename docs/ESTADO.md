# ESTADO — where the project stands and where to pick up

_Last updated: 2026-11-29 by the collaborator's Claude (main chat), for the hand-over to the owner. Update this file at the end of every session._

## Hand-over to the owner (2026-11-29): start here
The collaborator (SeveralStuds) handed the project over on 2026-11-29. **All code is on `main`.** The files git doesn't keep came separately as **`Para_Ricky.zip`** (~214 MB, shared by the collaborator): narrator voices and final takes, the final videos, the Anton font and the profile pictures. Its `LEEME.txt` says where each file goes; its `repo/` folder is copied into the repo root.

| Channel | Where it stands | Next | Waits on |
|---|---|---|---|
| **History (v2)** | The microwave video (Percy Spencer) is done in **English and Spanish**: 56 s loop, textured blocks, keyword cards, synth music, VoxCPM2 narrator. English: voice `info_2`, with every line continued from the seed phrase "…That's incredible!" (the seed's leaked tail is cropped by `recorte_semilla.py`). Spanish: a designed Latin-American voice `es_ref` with its own seed, no opening ¿/¡, metric units. Kit: `canales/historia/experimentos/microondas_funfact/`. | The owner watches both. A native speaker checks the Spanish voice (a few lines are sped up to 1.2×). Then the AI-voice label, the game-texture disclaimer wording, and the first upload. Alkemade: remake it in v2 or finish it in v1 (bible §14). | owner |
| **Fun Fact** | Test video "How does lightning form?" (48 s loop, English text, synth profile B) built in **4 looks**: vector, 2D blocks, plain 3D blocks, 3D with game textures. Palette provisional. All code on `main`. | Pick the look; then the palette and the next idea. If textured 3D wins, switch `rayo3d_blender.py` to copycat mapping (it still stretches textures). Weak spots in 3D: cream-ish bolt, blurry zoom into the bolt (~30 s). | collaborator picks the look |
| **What if** | Idea only. Decided: topic, its own look, retention rule, profile picture. Everything else is open (bible §14), including the story structure: El Mexaverso style, second-person "What if you…", or chain of fixes. 7 ideas in `IDEAS.md`, facts not checked. | Pick the look and the story structure; then a retention pass on the hooks and research for the first idea. | both (owner has the final say) |
| **Health** | Idea only. Decided: topic, older audience, Facebook first, its own look, retention rule with accuracy and safety above retention, profile picture. 6 ideas in `IDEAS.md`, facts not checked. | Decide the format and look; check the CPR or F.A.S.T. facts against AHA, Red Cross and CDC. | both (owner has the final say) |

**Brand:** Voxel How (see "The bigger plan" below). Language versions of the profile picture put the language code on the cube's side; English is the default with no code. Samples: `canales/marca/logo.py --idiomas en es pt de`.

**On the owner's PC (AMD RX 6800M, Blender 5.2):**
- **VoxCPM2** as set up in the kit runs on PyTorch CUDA, which is NVIDIA only. Use VoxCPM2 through VoiceStudio, or run it on the CPU (slow). Remixing the voice takes already in the zip needs no VoxCPM2.
- Blender/Eevee, the cards, the music and the mix work on AMD. The Fun Fact 3D build (`build3d.py`) has only run on NVIDIA with Blender 5.3; its render time on AMD is unknown.
- **Texture pack:** copy it from your own copy of the game into `canales/ciencia/Textures/block` (git-ignored, never committed). Without it, every surface falls back to look A.
- **Anton font:** in the zip, or download it (`canales/ciencia/codigo/fuentes/README.md`).

## The bigger plan: several channels, one management app
_Told to the collaborator's Claude on 2026-11-28. The owner confirms the details._

| Channel | Topic | Audience / platforms | Style | Status |
|---|---|---|---|---|
| **History (this repo)** | True stories about **specific people** (Percy Spencer, Nicholas Alkemade). | YouTube Shorts, Instagram, Facebook, maybe TikTok | **Style v2 since 2026-11-28** (owner agreed): textured blocks at one scale, ~56 s beat-synced loop with keyword cards and synth music, VoxCPM2 narrator that talks to the viewer. **Bible: `canales/historia/BIBLIA.md` (v2)**; v1 backup `BIBLIA_v1_respaldo.md`. Reference video and kit: `canales/historia/experimentos/microondas_funfact/`. | in production (v2): microwave video done in English and Spanish |
| **What if** | "What if aliens invaded Earth?", "What if everyone got magic powers?" | not decided | Not decided. **Bible: `canales/que_pasaria_si/BIBLIA.md`** (open questions and starting points from `referencia/`). | idea |
| **Health** | Practical tips to stay healthy. | Older audience, mainly **Facebook** | Not decided. **Bible: `canales/salud/BIBLIA.md`** (open questions). | idea |
| **Science and fun facts ("Fun Fact")** | How stars are born, how engines work, how antibiotics were discovered. | not decided | No voiceover, music and animation on one beat timeline, 40–60 s loop. **The look is being chosen** from 4 versions of the lightning test video (vector, 2D blocks, plain 3D, 3D with game textures; textures allowed for this channel since 2026-11-28). Synth music profile B for now. **Bible: `canales/ciencia/BIBLIA.md`** + `PROMPT.md`; code in `canales/ciencia/codigo/`. Renders stay local (`canales/ciencia/salida/`). | first test video built |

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

## Paused: story #2 "Alkemade" (v1 pipeline, Spanish, ~100 s)
_Made with the v1 pipeline before style v2. Remaking it in v2 or finishing it in v1 is open (History bible §14). The notes below are for finishing it in v1._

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
  - **Remade in style v2 (2026-11-28/29):** English and Spanish, 56 s loop. It is the History v2 reference video; see the hand-over section at the top.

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
- **History v2 first upload:** watch the English and Spanish microwave videos, approve the Spanish voice, and choose the game-texture disclaimer wording and the AI-voice label (History bible §14).
- Country for the TikTok account (affects monetization).
- Whether to try the cheaper second format. (Related: the planned "What if" channel, see "The bigger plan" above. It may use this format or its own.)
