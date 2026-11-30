# BITÁCORA — session log (newest first)

Add one entry at the **top** at the end of every session. Keep it short and concrete.

```
## YYYY-MM-DD · <who> (owner/collaborator) · <agent: Claude / Gemini / …> · <branch>
- Did: …
- Result: … (files, video link, numbers)
- Broken / not verified: …
- Next: …
```

---

## 2026-11-30 · owner · Claude (driving Gemini on the web) · main
- Did: created `bandeja/`, an inbox of briefs for **Gemini on the web** (Tec account, no usable API) so thinking and writing work runs in parallel and saves Claude tokens. Flow in `bandeja/README.md`.
- Result:
  - **Health** (verify F.A.S.T. and CPR): **rejected twice**. Neon was busy and Hydrogen refused. The Tec account seems to block medical topics.
  - **What if** (hooks for the 5 ideas + Moon research): **Neon froze** after ~12 min. **Hydrogen did it in ~4 min**: useful hooks, myths and a 7-moment structure. **1 of its 3 source links was fake (404)** and backed 3 facts, so every Gemini output needs checking.
- Not verified: the Moon facts still need real sources; none of it has been moved into `IDEAS.md` yet.
- Next: the owner (or Claude) pastes briefs; Claude only writes and reviews them. Health fact-checks are done by Claude. Still waiting for `Para_Ricky.zip`.

## 2026-11-29 · collaborator (SeveralStuds) · Claude (main chat) · main · Hand-over to the owner
- Did:
  - committed the History chat's Spanish-version code (`ee2790b`: Spanish script, cards and narrator);
  - collected a hand-off note from each channel chat;
  - rewrote the top of `ESTADO.md` with a "Hand-over to the owner" section (where each channel stands, what's next, who it waits on, AMD notes);
  - marked Alkemade as paused (v1) and updated the Fun Fact row (4 looks to choose from).
- Result: files git doesn't keep (narrator voices and final takes, final videos, Anton, profile pictures) went into `Para_Ricky.zip` (~214 MB) for the collaborator to share by Drive. The texture pack and the VoxCPM2 model are not in it on purpose.
- Not verified: VoxCPM2 and the Fun Fact 3D build on the owner's AMD GPU; the Spanish voice by a native speaker.

## 2026-11-29 · collaborator (SeveralStuds) · Claude (main chat) · main · Profile picture in each channel folder
- Did: `canales/marca/logo.py` now also writes `canales/<canal>/foto_perfil.svg` + `.png` (1200 px) for History, What if, Health and Fun Fact. Each is the logo in a circle on a square in a slightly darker tone of the same colour, so a wrong crop shows no white ring.
- Result: 4 SVGs in git. The PNGs to upload are local, made by the script. Checked with `revision_perfiles.png`: a good crop, a too-big crop and an off-centre crop all show only the channel colours.
- Not verified: not uploaded to any platform yet.

## 2026-11-29 · collaborator (SeveralStuds) · Claude (main chat) · main · Logo: final cube with no outlines
- Did: showed the collaborator 4 cube versions, locally:
  - outlined;
  - outline-free in the channel colour;
  - white;
  - white on lenses of 5 darkness levels.
- The collaborator chose the outline-free cube in the channel colour. `canales/marca/logo.py` now draws only that design.
- Result: `canales/marca/logos/voxelhow_<canal>.svg` for History, What if, Health and Fun Fact. The PNGs and the review sheet are local; regenerate them with the script. The 8 draft SVGs were removed. Recorded in DECISIONES, ESTADO, SISTEMAS and `canales/README.md`.
- Not verified: the owner hasn't seen the logo yet; the handles weren't checked on each platform.

## 2026-11-28 · collaborator (SeveralStuds) · Claude (main chat) · main · Brand name "Voxel How" and logo generator
- Did: recorded the name the collaborator chose, **Voxel How**, and built `canales/marca/logo.py`. It draws one shared logo, a flat magnifying glass with a plain isometric cube, on a primary colour per channel: History yellow, What if red, Health green, Fun Fact blue.
- Result: 8 SVGs in `canales/marca/logos/` (4 channels × cube `color` / `blanco`). PNGs and the review sheet `revision_logos.png` are local (regenerate with the script). Recorded in DECISIONES, ESTADO, SISTEMAS, `canales/README.md` and the History and Fun Fact bibles §14.
- Checked: everything fits the circular profile crop, and the logo reads at 40 px. A quick web search found no existing YouTube channel called "Voxel How"; the handles weren't checked on each platform.
- Next: the collaborator picks the cube variant; the owner confirms the name and colours.

## 2026-11-28 · collaborator (SeveralStuds) · Claude (main chat) · main · AGENTS.md rules updated to History style v2
- Did: rewrote the project paragraph and the hard creative rules in `AGENTS.md` to match `canales/historia/BIBLIA.md` v2. Rule 2 allows game block textures as surfaces only, with the pack never committed. Rule 3 is now textured blocks at one scale, with look A as the fallback. Rule 4 is now beat-synced shots with zoom-throughs. Rule 1 allows mechanism cutaways. Rule 6 is the comment-question loop. New rule 7: label the AI narrator.
- Also: a repo map row and a "How to run" pointer for the v2 kit; `README.md` and `canales/README.md` say v2. The "AGENTS.md still v1" notes were removed from ESTADO, DECISIONES and the History bible §14.
- Why: the History chat asked for it. The collaborator confirmed in the main chat that the owner agreed to v2.
- Not verified: the owner hasn't read the new AGENTS.md wording himself.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · History channel style v2 (new bible) + rewritten narration
- Did:
  - The collaborator found the narration wrote like captions. The script was rewritten to **narrate**: it talks to the viewer, reacts, uses dramatic irony, and ends with a comment question that loops into the hook. 21 lines in `lineas_narracion.py`; cards updated ("WATER DANCES", "HIS REWARD?").
  - A new hook take was picked with the chosen direction (`gancho_voxcpm.py info_2 elegido`), then all lines were voiced with voice 2 and remixed onto the video (`herramientas/voxcpm/narracion_v2.ps1`).
  - The collaborator asked to make the whole setup the channel's **new style bible**. The owner agreed (relayed by the collaborator).
    - `canales/historia/BIBLIA.md` is now **v2**, covering everything the setup took: look, copycat textures, beat timeline, cards, camera, writing rules, the VoxCPM2 voice and its directions, music and ducking, production commands and install.
    - The old bible is backed up as `BIBLIA_v1_respaldo.md` (not in use), and its overridden rules are listed in v2 §15.
    - Decision recorded in DECISIONES. ESTADO's History row and voice item are updated.
- Not changed (not allowed from this chat): `AGENTS.md` hard rules 2–4 and `canales/README.md` still describe v1. Flagged to the main chat.
- Result: `salida/microondas_tex_narrado_voxcpm_info_2_info2.mp4` (56.00 s), remade at 23:37 with the v2 script. The new hook take measures 3.9 semitones sd (not monotone).
  - One line ("Yep. Egg, meet face.") runs 0.07 s past its limit, which still leaves a gap before the next line.
- Not verified: the new narration by ear. Spanish v2 is untested.
- Next: the collaborator listens to the v2 narrated video.
- Update: the collaborator heard the voice as **gravelly**. Likely cause: the denoise (the reference cleaned at 16 kHz loses its highs, and `afftdn` leaves grain on every line).
  - New switch `VOX_DENOISE=0` in `voz_voxcpm.py` / `gancho_voxcpm.py`: clone from the original 48 kHz reference with no `afftdn`. Output goes to `*_sin_denoise` folders.
  - Sent `sin_denoise_3_frases.mp3` and `comparacion_denoise.mp3` (hook, reward question, "Two dollars."). The video is unchanged until the collaborator decides.
- Update: the collaborator chose **no denoise**. It is now the default (`VOX_DENOISE` defaults to 0; bible §10.2 and §12 updated; denoise listed in §15 as rejected).
  - Full narration redone: `salida/microondas_tex_narrado_voxcpm_info_2_info2_sin_denoise.mp4` (56.00 s), plus a phone copy. All 21 lines fit; only 1 line needed a speed-up (1.1×).
- Update: the collaborator heard echo on some lines (e.g. "Yes, himself"), uneven volume, and a yelled last line.
  - Cause: VoxCPM2 generates a different "room" per take, the script kept the shortest take, and lines weren't level-matched.
  - Fix in `voz_voxcpm.py`:
    - 4 takes per line; keep the one with the shortest echo tail (`cola_ms`: decay after the last word, dry ≤ ~150 ms) that fits;
    - every line level-matched (`NIVEL_DBFS`);
    - guidance back to 2.0 (`VOX_CFG`);
    - the last line now "warm, relaxed, friendly question".
  - Samples of lines 2, 17, 18, 20 (old vs new): `eco_antes_despues.mp3`. Line 2's takes all ring ~220–260 ms, so it is still the weakest.
  - Also discussed: VoxCPM2 "continuation mode" (each line continues the previous line's audio, for one consistent room). Not built yet.
- Update (2026-11-29): the line-2 fix still sounded echoey to the collaborator, so continuation mode was tried.
  - With a direction in parentheses, continuation reads it aloud (lines 2–4× too long), so directions are dropped in this mode.
  - Root cause found: the voice-2 reference clip itself rings ~240 ms. The room is baked into the designed voice, and asking for "close mic, dry studio" didn't change it.
  - The collaborator's "seed phrase" idea: a phrase recorded in the target tone (8 takes, driest kept: `frase_semilla.wav`). Every line continues from it (`voz_voxcpm.py semilla`, then `VOX_CONTINUAR=1 VOX_CONTINUAR_ESTILO=0`), for one consistent tone, room and level.
  - Samples: `semilla_y_4_frases.mp3` and `linea2_antes_despues.mp3`. Line 2 now rings 190 ms (was 220–270); lines 17, 18, 20 ring 60–170 ms.
- Update: 3 seed phrases tested at the collaborator's request (`VOX_SEMILLA_TXT` / `VOX_SEMILLA_NOMBRE`), each continuing lines 2, 17, 18 and 20:
  - "Sam I am Sam." (seed 140 ms): lines 17 and 18 echoey (260–310 ms);
  - "Bomb, bomb, boop." (200 ms): line 18 echoey (350 ms);
  - **"Can you believe it? Isn't that awesome?"** (130 ms): all 4 lines dry (40–170 ms), none sped up. Best by measurement.
  - Files: `semilla_sam.mp3`, `semilla_bomb.mp3`, `semilla_awesome.mp3`.
- Update: the collaborator preferred "awesome" and asked for 5 more seeds to compare. Echo tails (ms) for lines 2 / 17 / 18 / 20:
  - (1) "Wait, you're telling me that actually happened? That's incredible!": seed 10, lines 170 / 130 / 10 / 20 (line 2 sped up 1.18×);
  - (2) "Okay, here's the best part. You're going to love this.": 240 / 180 / 160 / 170, slow (1.2×). Worst;
  - (3) "No way! Really? That's amazing!": 80 / 120 / 270 / 100;
  - (4) **"Guess what? This is one of my favorite stories ever."**: 60 / 150 / 190 / 20, no speed-ups. Best with (1);
  - (5) "Seriously, this is so cool. Let me show you.": 210 / 160 / 200 / 90.
  - Files `0_semilla_awesome.mp3` and `1_…`–`5_….mp3`. Each takes about 1 minute with `cinco_semillas`-style runs (`VOX_SEMILLA_TXT`).
- Update: the collaborator picked **"incredible"**. Full narration continued from it, the hook included (`VOX_SIN_FIJAS=1`).
  - Output: `salida/microondas_tex_narrado_voxcpm_info_2_info2_sin_denoise_incredible.mp4` (56 s).
  - 20 of 21 lines are dry (10–170 ms). "Seven hundred fifty pounds!" rings 340 ms.
  - The seed's slower pace means 12 lines were sped up 1.03–1.2×, and "Naturally… he grabbed popcorn." runs 0.04 s over.
  - `voz_voxcpm.py` now updates the progress pop-up after every line when `VOX_POPUP=<title>` is set.
- Update (2026-11-29): every line started with "…credible". Cause: the chosen "incredible" seed take was cut off mid-word (2.56 s, no tail), so the voice finished that word first.
  - Seed picking now rejects cut-off takes (≥ 85 % of the median length, tail ≥ 40 ms), and each seed's takes are saved in their own folder.
  - At the collaborator's request, the lines were **cropped** instead of re-recorded. New `recorte_semilla.py` takes the fragment from a line where a pause separates it as a template (0.42 s), finds its end in each line with subsequence DTW on MFCCs, and cuts at the nearest energy dip.
  - 20 of 21 cropped automatically (0.29–0.56 s); line 8 by hand at 0.40 s.
  - Video: `salida/microondas_tex_narrado_voxcpm_info_2_info2_sin_denoise_incredible_recortado.mp4`.
- Update: the collaborator heard "Two dollars." and "Would you have taken that deal?" cut off at the end. Same cause as the seed: the model sometimes stops before the last sound ends; such takes have no tail (10–30 ms) and the echo picker chose them.
  - `voz_voxcpm.py` now rejects takes with a tail under 40 ms or shorter than 85 % of the median, then picks the driest.
  - Redone with 6 takes each: lines 7, 12, 18, 20 (tails now 70–130 ms).
  - Re-cropped: `recorte_semilla.py` now takes forced cuts (`08.wav=0.40`) and no longer fails on stretches of pure silence.
  - The video was remixed and not sent, at the collaborator's request. The main chat updates AGENTS.md and `canales/README.md`.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Microwave experiment: calm "info" narrator samples
- Did: the collaborator found the VoxCPM2 voice too aggressive and wanted it more informational.
  - Designed a calm narrator (`DISENOS["info"]`: calm, clear, measured documentary tone) as 3 takes.
  - Added `ESTILO_INFO`: almost all "calm, informative".
  - At the collaborator's request, voiced only 3 sample lines per voice (the hook, "His bonus for the microwave?", "Two dollars.") instead of all 20, and sent them as audio only.
- Result: `salida/voz_voxcpm/voz_tranquila_1..3.mp3`, local. All 9 samples fit their slots with no speed-up.
- Not verified: by ear. No video was made for the calm voice.
- Next: the collaborator picks a calm voice (1, 2 or 3). Then voice all 20 lines with it and remix onto the existing video (~3 min + 16 s).
- Update, same session: the collaborator liked **voice 2** best but wanted a little more energy.
  - New direction set `ESTILO_INFO2` (`VOX_VARIANTE=info2`): "clear and engaged, a little upbeat", with small touches.
  - Samples: `voz_2_mas_energia.mp3` and `voz_2_antes_despues.mp3`. All lines fit with no speed-up.
- Update: the collaborator heard the hook in that version as completely monotone; the bonus line was OK.
  - New `gancho_voxcpm.py` makes 8 hook takes (4 livelier directions × 2 seeds) and measures pitch movement with librosa `pyin`.
  - The monotone take measured sd 1.3 / range 3.6 semitones. The best new takes measure ~3.7 / 12–13 semitones.
  - The 3 liveliest were sent as `gancho_info_2_mejores.mp3` (A, B, C) for the collaborator to choose by ear.
- Update: the collaborator chose **A** ("excited, with emphasis") and asked for 3 levels of happiness.
  - New `gancho_voxcpm.py info_2 felicidad`: "slightly cheerful", "happy and cheerful", "very joyful and delighted". For each level it keeps the livelier of 2 takes.
  - Sent as `gancho_info_2_felicidad.mp3`. All fit, at ~3.9–4.2 semitones sd.
- Update: the collaborator chose **level 3** ("excited, with emphasis, very joyful and delighted") for the hook.
  - That exact take is fixed in `voz_voxcpm.py` (`FIJAS`): it is reused, not regenerated.
  - The rest of the narration uses voice `info_2` with direction set `info2`.
  - The collaborator ran low on tokens, so the full narration is a **one-time Windows scheduled task** at 21:50 today ("InfoChannels - microwave narration 2150", running `herramientas/voxcpm/tarea_narracion_2150.ps1`). It voices the 19 other lines, then `narrado.py voxcpm:info_2_info2`.
  - Output: `salida/microondas_tex_narrado_voxcpm_info_2_info2.mp4`. Log: `salida/voz_voxcpm/tarea_2150.log`.
  - **It ran** at 21:50 and finished at 21:52 (result 0). All 20 lines fit their slots. Video: 56.00 s, plus a phone copy, local only.
  - Not verified: by ear.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Microwave experiment: VoxCPM2 "suave" (denoise, less eccentric)
- Did: the collaborator asked for denoise on and "a smidge less eccentric".
  - Downloaded ZipEnhancer (~19 MB, ModelScope) with their OK. VoxCPM's built-in `denoise` hung for 11 min on this PC (`torchcodec` can't find FFmpeg DLLs), so the reference is now cleaned once with the same network (`referencia_limpia()`).
  - Guidance lowered from 2.0 to 1.8, the strongest directions softened, and a light ffmpeg `afftdn` added on each line.
  - Fitting: up to 6 takes and at most 1.2× speed. One line reworded ("Next: an egg in a kettle.").
  - `narrado.py` now reuses the silent video when only the voice changes: about 16 s, no re-render.
- Result: `salida/microondas_tex_narrado_voxcpm_ref_1_suave.mp4` (56.00 s, −14 LUFS), a phone copy, and `antes_despues_suave.mp3` (3 lines, old then new). All local.
- Not verified: by ear. The 16 kHz clean reference may dull the voice a little. "Nineteen forty-seven…" runs 10 ms into the next slot (inaudible). 2 lines are at 1.2× speed.
- Next: the collaborator compares the old and suave versions.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Microwave experiment: VoxCPM2 narrator with per-line direction
- Did: the collaborator chose **VoxCPM2** (the bible's named voice upgrade) for the narration test.
  - Installed it on the collaborator's PC in git-ignored `herramientas/voxcpm/` (~9 GB: PyTorch cu128 + voxcpm 2.0.3 + the 5 GB model), with the collaborator's OK.
  - Deleted the light voice tools (`herramientas/voz_ligera`: Kokoro, Whisper, Parselmouth; 846 MB) at the collaborator's request.
  - New `voz_voxcpm.py`: designs a narrator from a text description (3 takes), then clones take 1 for every line with a per-line direction in parentheses. It refits overrunning lines (3 tries, at most 1.15×).
  - Six slots in `lineas_narracion.py` now end just before the next line, and one line was shortened.
- Windows problems solved (details in the experiment README):
  - The `huggingface_hub` download hung at 0 bytes. Fix: new `descarga_voxcpm2.py`, 16 parallel connections, SHA-256 checked, 5 GB in 8 min.
  - "The paging file is too small" on load. Fix: build the model in bf16 and turn off `torch.compile`.
- Result: `salida/microondas_tex_narrado_voxcpm_ref_1.mp4` (56.00 s, −14 LUFS) plus a phone copy and `voces_narrador_3_tomas.mp3`. All local. Generation runs at about real time on the RTX 3080.
- Not verified: by ear (the voice choice, and whether the directions come through). 9 lines use the 1.15× speed-up.
- Next: the collaborator listens and picks `ref_1/2/3`. A Spanish version would need fewer words (Spanish runs longer). Whether the History channel switches from Piper stays the owner's decision.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Microwave experiment: intonation editor (tried, not adopted)
- Did: the collaborator said Kokoro's words sound right but are said flatly; the melody doesn't follow the meaning.
  - Built `entonacion.py`, a free, local "voice director": Whisper word times plus Praat (Parselmouth) PSOLA. It raises and stretches key words, adds pauses, widens the line's pitch range, and adds a question rise or a falling end.
  - Tested on the hook line only, at the collaborator's request. Pitch movement went from 4.3 to 6.9 semitones, Whisper still heard every word, and the line still fit its slot.
  - The last narrator line moved half a beat later (`lineas_narracion.py`) to give "Two dollars." room.
- Result: the collaborator prefers to use **ElevenLabs** (cloud) instead. The editor stays in the experiment folder as a documented tool, not adopted.
- Next: ElevenLabs needs an account, a plan and an API key that the collaborator sets themself as an environment variable.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Microwave experiment: Kokoro voice + voice checks
- Did:
  - The collaborator found the Piper narration flat. VoxCPM2 was offered, but its ~9 GB download was declined.
  - Installed a **light voice setup** instead (~0.6 GB, git-ignored `herramientas/voz_ligera/`), with the collaborator's OK:
    - **Kokoro-82M** (Apache-2.0, ONNX, no PyTorch);
    - faster-whisper `base.en` to check that every word is understood;
    - Parselmouth to measure pitch movement.
  - New `voz_kokoro.py` compares 8 Kokoro voices with Piper on the 20 lines, then saves the chosen takes, speeding a line up by at most 1.3× if it overruns its slot.
  - The lines moved to `lineas_narracion.py`. `narrado.py kokoro:<voice>` builds the version with that voice.
- Result: two narrated versions, `am_fenrir` (male, the liveliest by measurement) and `af_heart` (Kokoro's best-rated voice), plus `muestra_8_voces.mp3`. All local. Measurements are in the experiment's `critica.md`.
  - Finding: by pitch range, Piper is not flatter than Kokoro. What sounds flat is its timbre and its same tune on every line, so the choice needs ears.
- Not verified: nobody has listened yet. Heart may blur "in a kettle", and a few lines are sped up to 1.24×.
- Not changed: the History bible and the channel's voice (owner's decision).
- Next: the collaborator picks a voice by ear. If Kokoro is liked, the owner decides whether it joins Piper and VoxCPM2 as a candidate for the channel.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Microwave experiment: narrated test + textures at one scale
- Did:
  - **Narrated test** (`narrado.py`, `textos_narrado.py`): the collaborator asked how a narrator would work over a beat-synced video. The answer, built as a test:
    - the voice leads, and each line starts on its card's beat (local Piper `en_US-ryan-high`);
    - the cards shrink to keywords, but the hook and the number cards stay full;
    - the music ducks 10 dB under speech, and the payoffs land in the gaps.
    - All 20 lines fit their slots after 4 rewordings. Made from the same Blender frames.
  - **Textures at one scale** (the collaborator's note: textures stretched with the piece size, and the door was its bottom texture stretched):
    - `malla()` now maps every face at 16 px per 16-unit block with "copycat" edges: small pieces show the texture's borders, long pieces keep the ends and repeat the middle.
    - The mill, house, tree and bench are rebuilt from whole blocks. The door is two blocks tall with its bottom and top textures, and the windows are framed panes.
- Result: `salida/microondas_tex_narrado.mp4` (56.00 s, −14 LUFS, voice ~9 dB over the ducked music) and the re-rendered silent `microondas_tex_B_sintetizador.mp4`, plus phone copies. All local, not in git. Full Blender re-render: 373 s.
- Not verified: nobody has listened to the mix on speakers or a phone yet. The levels were set by measurement only.
- Next: the collaborator compares the silent and narrated versions. If a narrator is wanted, a Spanish version needs fewer words or more bars (Spanish runs ~25 % longer).

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · History: microwave in the Fun Fact style (experiment)
- Did: the collaborator asked for the Percy Spencer story in "the current style of the what-if channel, with the custom textures".
  - The What-if chat confirmed it has no style yet, and the textures are the Fun Fact channel's.
  - So the collaborator picked Fun Fact's textured 3D style: no narrator, text and music only, as a local experiment.
  - Built `canales/historia/experimentos/microondas_funfact/`:
    - a beat timeline (120 BPM, 28 bars, 56 s loop);
    - a Blender scene with 3 sets (the 1945 lab, the 1906 mill town, inside the egg);
    - Percy, a colleague and young Percy from `gente.py`;
    - Anton text cards and music profile B.
  - Every fact comes from the existing guion's sourced `hechos`. The chocolate story is marked "(or so the story goes)".
  - Retention review (standing rule): three rounds of style frames and fixes, listed in `critica.md`. Highlights: the inverted show/hide helper, the hook reframed, the magnetron redesigned, bigger molecules, blocked cameras moved, and a readable 750 LB count.
- Result: `salida/microondas_tex_B_sintetizador.mp4` (56.00 s, −14 LUFS) and a contact sheet, both local and not in git. Blender render ~5 min on the collaborator's PC.
- Not changed: `canales/historia/BIBLIA.md` (the collaborator asked to only read the bibles). Shared code (`blender/scripts/`, `canales/ciencia/codigo/`) was only read.
- Not verified: the untextured look A version (`MW_SIN_TEXTURAS=1`) was not rendered. The owner hasn't seen it.
- Next: the collaborator and the owner watch it and decide whether anything from it carries over to the History channel.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Fun Fact: game textures allowed
- Did: the collaborator lifted the ban on game assets **for the Fun Fact channel only**: game textures are allowed under the game's usage guidelines (no implied endorsement, a disclaimer in the bio and descriptions). BIBLIA §11, §12, §14, §15 and DECISIONES updated. Characters, fonts and names from games stay banned.
- Not done: the collaborator also asked to upload the texture pack. It was **not pushed**: game EULAs forbid redistributing their files and the repo is public, so it stays git-ignored. Each person copies it from their own copy.
- Not changed: `AGENTS.md` rule 2 (history channel, no Minecraft assets) is the owner's rule.
- Next: the owner may want to review this; the collaborator picks the channel's look.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Fun Fact: local texture test + faster 3D render
- Did:
  - At the collaborator's request, rendered the 3D lightning video once with a **third-party block texture pack** the collaborator keeps on their PC. The code that loads it is now committed: `rayo3d_blender.py` reads PNGs from the folder in the env variable `RAYO_TEXTURAS` (only when it is set) and maps them onto the grass, dirt, house, tree, cloud, ice, graupel and arrows. Without the variable it renders look A as before.
  - **The pack itself is not in git** and must never be: it is a game's own art (AGENTS rule 2, no game assets) and the repo is public. `canales/ciencia/.gitignore` ignores `Textures/`. A video made with it can't be published.
  - Speed-ups in `build3d.py` / `rayo3d_blender.py`: 16 Eevee samples instead of 32, uncompressed temp PNGs, and each Blender process renders only one set (the other collections are excluded). The house is now built from 12-unit cubes; terrain tops get separate top/side materials.
- Result: `rayo_3d_tex_B_sintetizador.mp4` + phone copy + contact sheet, **local only** (`salida/rayo/3d_tex/`, `_tex` file names). Blender render 298 s vs ~345 s before (~14 % faster); scene build still ~70 s.
- Broken / not verified: the per-chunk scene reload eats most of the gain. Not yet tried: fewer, bigger chunks; writing keyframes in bulk to speed up the build.
- Next: the collaborator picks the channel's look (BIBLIA §14). If a textured feel is wanted for real, make our own pixel textures by code.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Fun Fact: 3D voxel remake of the lightning video
- Did: by "a version in the original style", the collaborator meant a **3D rebuild from scratch** in the block world the channel had before the vector switch (the history channel's style), keeping the music and the typeface. So:
  - New `canales/ciencia/codigo/videos/rayo/rayo3d_blender.py` (runs inside Blender 5.3, Eevee on the RTX 3080 via Vulkan) and `build3d.py`. It reads the history kit (`voxel_lib.py`, `gente.py`) without editing it.
  - Contents: night storm in look A, a voxel storm cloud, a house with a lit window, a block person (surprised at the strikes, covers their ears at the thunder), a stepped-leader bolt, ice crystals and graupel colliding inside the cloud, and air molecules heating around the channel.
  - The same beat timeline, Anton text and profile-B music as the vector version.
  - Wrote a bug report for the progress pop-up's author: its heartbeat keeps a hung job looking alive. It's in the shared notes folder, outside the repo.
- Result: `rayo_3d_B_sintetizador.mp4` (48.0 s) plus a phone copy and a contact sheet, **local only** in `canales/ciencia/salida/rayo/`. The full render takes ~6 min (~0.3–0.5 s/frame on the GPU, 3 Blender processes) and building the scene ~1 min.
- Broken / not verified: the bolt reads cream-yellow rather than strong yellow. The 60–64 zoom into the bolt is a bright blur. Only one ground "+" charge is clearly in frame. The 1–2–3 count has no gesture from the person (rigid block arms).
- Next: the collaborator picks vector, 2D blocks or 3D voxel for the channel (BIBLIA §14). Then the palette, or look A if 3D wins.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Fun Fact: synth picked + block-world test
- Did:
  - The collaborator picked music profile **B "sintetizador"** "just for now". It's recorded in BIBLIA §10/§14/§15, PROMPT §5 and DECISIONES.
  - At the collaborator's request, made a **block-world test** of the lightning video: closer to the history channel's original look, with the same timeline, beat-synced motion, text and Anton typeface.
    - New `canales/ciencia/codigo/biblioteca/bloques.py`: cubes with lit top and shaded side faces, one silhouette outline, thin seams, flat colours, terrain, stepped lines. No pixel textures and no game assets.
    - New `videos/rayo/escena_bloques.py`, which swaps only the drawing functions of `escena.py`. Run it with `build.py bloques`.
  - Fixed `biblioteca/video.py`: the parallel render hung for 36 min after a Python multiprocessing crash on Windows (`AssertionError` in `_get_more_data` while sending 8 MB frames through the pool pipe). The workers now write frames to temp files in bounded batches, and a stuck batch fails after 10 min instead of hanging.
- Result: `rayo_bloques_B_sintetizador.mp4` (48.0 s, 86 events on the grid) plus a final contact sheet, **local only** in `canales/ciencia/salida/rayo/`. The render now takes ~1 min.
- Broken / not verified: the camera tilt while zooming into the bolt (bar 16) looks odd with blocks. A thin line from the square thunder waves passes behind "THAT BLAST IS". The vector build wasn't re-run with the new renderer (same function, so it should work).
- Next: the collaborator decides block vs vector (BIBLIA §14). Then the palette, and the next idea.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Fun Fact first video (scheduled run)
- Did: built the Fun Fact channel's code in `canales/ciencia/codigo/` (pycairo + numpy + ffmpeg + Anton) and its first test video, "How does lightning form?" (idea #4).
  - Facts checked against NOAA NSSL and NWS pages (`videos/rayo/hechos.md`). The hook "HOTTER THAN THE SUN" is supported (~50,000 °F, ~5× the Sun's surface); the screen says "~5× ITS SURFACE".
  - Beat sheet, style frames (looked at and fixed twice), full render, caption and a self-critique (`critica.md`).
  - Rendered the picture once and muxed it with 3 synthesised music profiles: A guitarra, B sintetizador, C cristal (mallets and glass).
  - Bible + PROMPT: the channel's own-sound rule, the retention review, and where the code lives; §14 now asks which profile to keep.
- Result: 48.0 s loop, 1080×1920, 30 fps, 120 BPM. 86 timeline events, all on the 8th-note grid. All three mixes are at −14.0 LUFS with peaks at −1.0 dBFS. The MP4s are **only on the collaborator's PC** in `canales/ciencia/salida/rayo/` (user's instruction: not on GitHub).
- Broken / not verified: nobody has listened to the music or watched the video yet. The palette is provisional and the on-screen text is English for the test. A ~1 s loose moment when the camera pulls out of the cloud (~19 s). Global flash-rate fact not checked (NASA page refused), so it's not used.
- Next: the user picks the music profile (A, B or C) and the palette. Then the next idea.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · retention rule
- Did: added the user's standing **retention rule** for every channel: act as a hypercritical creator aiming for maximum retention while keeping it entertaining, check at every step, fix before moving on, and never override fact or look rules.
  - It is in `AGENTS.md`, `docs/DECISIONES.md`, `canales/README.md`, and §12 of the History, What-if and Health bibles.
  - The Fun Fact bible and PROMPT were left untouched on purpose. That channel's scheduled run adds the rule to its own files.
- Next: the owner can confirm or adjust the rule in DECISIONES.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · Fun Fact style + ideas
- Did:
  - The science channel ("Fun Fact") got its style. It is bold flat vector drawn by code, with no voiceover and music and animation on one beat timeline. The style comes from the collaborator's analysis of @bit_wonder, made in another session, with that creator's specifics removed and pixel art switched to vector.
    - `canales/ciencia/BIBLIA.md` was rewritten in the 15-section format. The old starting points are in its §15.
    - New `PROMPT.md` holds the paste-ready prompt.
  - New rule: **each channel has its own style unless stated otherwise.** It is recorded in DECISIONES, AGENTS, `canales/README.md` and the what-if and health bibles.
  - New `IDEAS.md` in every channel, with 21 ideas in total, including the CPR-songs idea for health.
- Not verified: no idea's facts are checked. Nothing for the vector channel is built (no library, no palette).
- Waiting on the owner: confirm both 2026-11-28 decisions in DECISIONES.
- Next: pick the vector channel's signature palette (render 3 options as style frames). Research the first ideas.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · science channel
- Did: added a fourth planned channel, **science and fun facts** (how stars are born, how engines work, how antibiotics were discovered). Its bible is `canales/ciencia/BIBLIA.md`, with the same 15 sections, open questions, and starting points from `referencia/`: Zack D. Films, the "Science in 8bit" direction rules, block-world metaphors, insert shots, the chain of fixes.
- Result: listed in `canales/README.md`, the ESTADO plan, AGENTS and README.
- Open: discovery stories (e.g. Fleming and antibiotics) overlap with the history channel. To decide which channel gets them.
- Next: both decide the open questions.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · channel bibles
- Did: created `canales/` with one style bible per channel, all with the same 15 sections.
  - `historia/BIBLIA.md` gathers every rule established before today, each with its source. The old `referencia/BIBLIA_ANIMACION.md` is merged into its §8 (NEXO notes kept in §8.4).
  - Rejected or overridden ideas (hosts, 45–60 s, look v2, wide lens and handheld camera) are in its §15.
  - `que_pasaria_si/` and `salud/` hold only open questions and starting points from `referencia/`.
  - AGENTS.md, README, ESTADO, SISTEMAS, `blender/README.md` and the docstring of `nexo_anim.py` point to the new files.
- Result: each channel has a place for its decisions. Nothing new was decided for the history channel.
- Not verified: the owner hasn't reviewed whether the history bible matches what they intended. In §8 (rules 4–6), the trailer's gag rules were adapted to the calm camera; that adaptation is my reading, so the owner should check it.
- Next: the owner reviews `canales/historia/BIBLIA.md`. Both decide the open questions of the new channels.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main · channel plan
- Did: wrote the bigger plan into `docs/ESTADO.md` ("The bigger plan"). There will be three channels: history about specific people (this repo), what-if scenarios, and health tips for an older Facebook audience. Later, one app will manage every account (cross-posting and analytics).
- Result: the history channel's style files are listed, and so are the existing what-if analyses. Nothing exists yet for health.
- Not verified: the owner has not confirmed the details. Formats, languages and platforms for the what-if and health channels are not decided.
- Next: the owner reviews the plan section.

## 2026-11-28 · collaborator (SeveralStuds) · Claude · main
- Did: added `docs/SISTEMAS.md`. It catalogs every system (what it does, how to use it, status) and logs additions at its bottom (`## [date] nuevo|cambio|retirado|arreglo | who | system`). Past additions were rebuilt from BITACORA and DECISIONES.
  - AGENTS.md: onboarding reads SISTEMAS.md; end of session updates it when a system changes; a section with raw links for chat AIs that can't open the repo.
  - README and GEMINI.md point to it.
- Result: any agent can see what exists and what was added recently without exploring the code.
- Not verified: not yet read by a Gemini or other non-Claude agent. The counts (22 sets, 36 actions, 56 props, 11 effects) were taken from the code on 2026-11-28.
- Next: merged straight to `main` at the collaborator's request ("co-op operation"); the owner can adjust anything in SISTEMAS.md directly.

## 2026-11-28 · owner · Claude · main
- Did: made the instructions agent-neutral so the project also runs with **Gemini 4 Neon** (Antigravity or Gemini CLI).
  - `CLAUDE.md` → `AGENTS.md`, the single source of truth.
  - `CLAUDE.md` and `GEMINI.md` are thin entry files that import it, plus tool-specific notes.
  - Added a "Work economically" section to AGENTS.md.
- Result: Claude Code, Antigravity and Gemini CLI all load the same instructions.
- Not verified: not yet opened in Antigravity or Gemini CLI. Verify on the first Gemini session that AGENTS.md is loaded.
- Next: unchanged (see docs/ESTADO.md).

## 2026-11-27 · collaborator's Claude (SeveralStuds) · main
- Did: set up the collaborator's PC (Windows 11, NVIDIA GPU). Uses **Blender 5.3.0** (Steam copy) through `BLENDER_EXE`, ffmpeg 9.1 (winget), the 3 Piper voices, and a project `.venv` (see SETUP.md: the Microsoft Store Python hides its packages from `python -I`).
- Result: `producir.py guiones\historia-alkemade.json --chequeo` passes with Blender 5.3: 58/58 shots, scene built in 131 s, voice 99.8 s. QA: 3 framing warnings (shots 5, 6, 38) and **47 serious intersections**, the same known problems as the owner's run (soldier_b near the wreck, gunner's arms in the turret).
- Broken / not verified: no frames rendered yet on this PC, so Eevee 5.3 vs 5.2 look is not compared. The collaborator will not push `.blend` files saved in 5.3.
- Next: pick a task from ESTADO "Open problems" and claim it there first.

## 2026-11-27 · owner's Claude · main
- Did: created this repo and its handoff docs (CLAUDE.md, now AGENTS.md; docs/ESTADO.md, DECISIONES.md, SETUP.md, COMO_SE_HACE_UN_VIDEO.md). Made the Blender and ffmpeg paths configurable (`BLENDER_EXE`, `FFMPEG_EXE`).
- Result: project shareable; renders, models and third-party media stay out of git.
- Next: see docs/ESTADO.md (Alkemade open problems).

## 2026-11-23 · owner's Claude
- Did: Alkemade drafts v1→v3.
  - Engine: unobstructed-angle camera search (`despeje`), head-based framing, calm-camera rule in the generator.
  - Guion: fixed cast positions; actors in the forest only appear in their own shots.
  - Rejected look v2 (owner prefers the current look and only the Craftonomista shot style).
- Result: draft v3, 100.1 s, montage QA OK (no black or frozen frames).
- Broken: cream frame ~0:22.5, cluttered snow shots, ~50 QA intersections.
- Next: fix those and render `prueba`.

## 2026-11-19/20 · owner's Claude (+3 subagents)
- Did:
  - Analysed reference channels: @aquishmc and reels → `referencia/ANALISIS_AQUISH.md`; Craftonomista → `ANALISIS_CRAFTONOMISTA.md`.
  - Built the topic finder (`buscar_temas.py`) with a curated `temas/canales.txt`.
  - Proposed 5 topics; the owner chose Alkemade.
  - Built the Alkemade kit: sets, actions, props, effects, HUD, first-person.
  - English version of the microwave story.
