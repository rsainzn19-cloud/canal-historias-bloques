# Style bible: History channel (v2)

**Channel:** true stories about specific people, told as short, looping, beat-synced videos in a textured block world, with a narrator who talks to the viewer.
**Status:** **v2, in force since 2026-11-28.** The owner agreed to replace v1 (relayed by the collaborator; see `docs/DECISIONES.md`). v1 is kept, not in use, in [`BIBLIA_v1_respaldo.md`](BIBLIA_v1_respaldo.md).
**Reference implementation:** the microwave video (Percy Spencer) in [`experimentos/microondas_funfact/`](experimentos/microondas_funfact/README.md). Every rule below was built and checked there.
**Last updated:** 2026-11-28.

**How to edit:**
- Add only rules that were decided, each with its date and source.
- Anything undecided goes in section 14.
- Never delete a rule: move it to section 15 with the date and the reason.
- The owner has the final say on creative direction.

---

## 1. Channel identity
| Item | Rule | Source |
|---|---|---|
| Topic | Timeless true stories about specific people: inventions, survival, history oddities. | v1 (unchanged) |
| Platforms | YouTube Shorts and TikTok first; Instagram and Facebook planned. | v1 (unchanged) |
| Format | Vertical 1080×1920, 30 fps, rendered at full resolution with Eevee on the GPU. | v2, 2026-11-28 |
| Length | **~56 s loop (40–60 s).** One beat timeline: 120 BPM, 4/4, 28 bars = 112 beats. | v2, 2026-11-28 |
| Language | Spanish first, then English, as in v1. The reference video is English; Spanish v2 is not tested yet (section 14). | v1 / v2 |
| Presenter | No hosts. One narrator: the VoxCPM2 voice in section 10. | v2, 2026-11-28 |

## 2. Content rules
1. **True facts only.** Every story has `fuentes` (URLs) and `hechos` (facts, each with its source) in a `hechos.md`. If sources disagree, use the safe version or leave it out. *(v1, unchanged)*
2. **Legends are flagged.** Widely told but unsourced moments are said as legend in the narration ("At least, that's the legend.") and on screen ("(OR SO THE STORY GOES)"). *(v2, 2026-11-28)*
3. **Choosing topics:** use the ×normal topic finder (`buscar_temas.py`). A topic that worked elsewhere is a hint, never a script; discard fiction. *(v1, unchanged)*
4. **Deaths and violence:** allowed when historical and not the focus; no explicit violence; never mock victims; no names of private people in recent cases. *(v1, unchanged)*
5. Don't retell stories the big reference channels already told. *(v1, unchanged)*
6. **War stories:** no Nazi or extremist symbols; plain grey uniforms without insignia. *(v1, unchanged)*

## 3. Story structure
One continuous journey on the beat timeline (reference: [`beat_sheet.md`](experimentos/microondas_funfact/beat_sheet.md)):
1. **Hook (bars 1–2):** the surprising claim, written on the first frame and spoken within 0.25 s.
2. **Who (bars 3–5):** the person, fast, with one human detail.
3. **Setup (bars 6–8):** what they did, and the "one day…".
4. **The accident and the experiments (bars 9–14):** escalating, with gaps left for the gags.
5. **The gag peak at the midpoint (bars 15–16):** the musical peak, e.g. the BOOM.
6. **Why (bars 17–20):** zoom *through* into the mechanism, e.g. down to molecules, then pull out.
7. **Consequence (bars 21–24):** big numbers on their own cards.
8. **Payoff (bars 25–26):** the twist, with a beat of silence before it.
9. **Loop (bars 27–28):** a question for the comments, then the hook card returns and the video loops seamlessly.

Hook, payoff and loop rule, adapted from v1 rule 6: the first line is the hook, and the ending loops back to it. *(v2, 2026-11-28)*

## 4. World and characters
- **Block people** from `blender/scripts/gente.py`: rigid boxes, cubic head about 1/4 of the height, 28 units tall (1 unit = 1/16 m), faces painted as textures, our own silhouette (never Steve or Alex). *(v1, unchanged)*
- **Blocks at one scale.** One block = 16 units = 1 m = one 16×16 texture. Buildings, terrain and furniture are built from whole blocks. Pieces smaller or larger than a block use **"copycat" mapping** (`_tramos_copycat` in `escena3d_blender.py`): the texture's edges at the piece's edges, never stretched. Doors are two blocks, with the door's bottom and top textures. *(v2, collaborator, 2026-11-28)*
- **Sets** are built in code, one Blender collection each (e.g. lab, mill town, inside the egg); only the visible set is rendered per stretch. *(v2, 2026-11-28)*
- **Props are our own designs**: magnetron, chocolate bar with wrapper, kettle, 1947 oven, molecules. No game items or mobs. *(v2, 2026-11-28)*
- **Mascot: paused.** Do not start it unless the owner asks. *(v1, unchanged)*

## 5. Look: materials, light and colour
- **Textured blocks.** Block surfaces use a 16×16 block texture pack from the collaborator's own licensed copy of a game. *(v2, owner agreed, 2026-11-28)*
  - The pack lives on each PC in `canales/ciencia/Textures/block`, or the folder in `MW_TEXTURAS`.
  - Git ignores it. It is **never committed** to this public repo.
  - Follow that game's usage guidelines (section 11).
- **Without the pack**, every surface falls back to look A materials (`MW_SIN_TEXTURAS=1`). That version contains no third-party art. *(v2, 2026-11-28)*
- **Our own small textures** (faces, chocolate, wrapper, bill) are pixel canvases drawn in code. *(v2, 2026-11-28)*
- **Light** (kept from v1's trailer analysis):
  - a warm key, a cool fill and a rim light;
  - glowing sources spill warm light;
  - night is deep blue, never black.
  - View transform: Khronos PBR Neutral. *(v1 / v2)*
- **Science cutaways** use a deep blue background (`#22305f`) with bright, glowing elements, so the mechanism reads at a glance. *(v2, 2026-11-28)*
- **Look v2** (pixel textures everywhere, AgX, pixel font) stays rejected. *(v1, unchanged)*

## 6. Camera and shots
- **Cuts land on a bar's downbeat.** Within a shot, a gentle push-in of about 10–12 %, eased, with a 35 mm lens. *(v2, 2026-11-28)*
- **Zoom-throughs** link the story to its mechanism: e.g. into the egg yolk, then a cut to the molecules, then a pull back out on the burst. *(v2, from the Fun Fact bible)*
- **Shot types used:**
  - close-up on an object on the person (the pocket);
  - a medium shot of the person with the object;
  - a wide set shot;
  - a reverse shot from behind the action;
  - a face close-up for the gag.
  - Each named shot is defined in code (`plano()`), with the camera placed so nothing blocks the subject. Check it in style frames. *(v2, 2026-11-28)*
- **People in the story shots.** Every story shot shows people doing what is narrated. Mechanism cutaways (molecules, waves) may show no people; numbers go on cards over a shot with people. *(v2, 2026-11-28; replaces v1 rule 1, see section 15)*

## 7. Pacing and editing
- **Everything follows one beat timeline** in `linea_tiempo.py`: picture, text, sound events and music read the same beats. Every scene change sits on a downbeat. Every pop, impact and particle sits on the beat or the 8th-note grid. *(v2, from the Fun Fact bible)*
- **Shots run about 2–4 s.** One card or one spoken line per shot or half-shot. *(v2, 2026-11-28)*
- **Gaps without voice** are left for the gags: popcorn pops, the BOOM, the burst, and the beat before the payoff. *(v2, 2026-11-28)*

## 8. Acting and animation
- **The v1 acting rules still apply:**
  - pose to pose;
  - a moving hold (never total stillness);
  - the eyes lead;
  - gag structure: action, a close-up in neutral, a short wait, then shock;
  - rigid bodies, with exaggeration from head turns, jumps and arms;
  - rigid arms reach the face from the front.
  - Full text in the backup, section 8. *(v1)*
- **Faces change in one frame.** Expression keys are CONSTANT and never pass through other faces. *(v2, 2026-11-28)*
- **Objects pop in with an overshoot** (0 → 110 % → 100 %). Small things pulse 1–3 % on every beat. *(v2, from the Fun Fact bible)*
- **Show the action on the beat:** drips one per 8th note, windows lighting one per 8th note, popcorn popping in arcs. *(v2, 2026-11-28)*

## 9. On-screen text and graphics
Drawn over the frames in Python, so changing text needs no Blender render. Reference: `textos_narrado.py`.
- **Font:** Anton (OFL), with a thick dark outline and shadow, in the top third. *(v2, from the Fun Fact bible)*
- **Keyword cards:** 1–3 words that pop when the narrator says them, with the key word in an accent colour: yellow = key, red = heat or danger, sky blue = water or radar, green = money. *(v2, 2026-11-28)*
- **The hook is a full card** on the very first frame, because many people watch muted. It returns for the last 3 s of the loop. *(v2, 2026-11-28)*
- **Big numbers** get their own card and count up on the 8th notes (250 → 500 → 750). The final value holds for at least 1 s. *(v2, 2026-11-28)*
- **Readability:** at most ~6 words per card, and on screen for at least 1.75 s. *(v2, 2026-11-28)*
- Never the Minecraft font, and never the word "Minecraft" in titles. *(v1, unchanged)*

## 10. Voice, writing, music and sound
### 10.1 Narration writing (it narrates, it doesn't caption)
*(v2, collaborator, 2026-11-28; reference: `lineas_narracion.py`)*
- **Talk to the viewer:** "Your microwave? Thank a melted chocolate bar.", "Meet Percy…".
- **React and set up:** "So he taught himself electricity. Yes, himself.", "Naturally… he grabbed popcorn.", "Yep. Egg, meet face."
- **Dramatic irony:** "the first one. Tiny, right?", just before the six-feet card.
- **End with a choice question for the comments** that flows into the hook when the video loops: "Would you have taken that deal?"
- **Each line fits its slot:** it starts on its card's beat and ends before the next line. This voice says about 2.5 words per second.
- **Facts only from `hechos.md`.** Legends are flagged.

### 10.2 Narrator voice
*(v2, collaborator, 2026-11-28; replaces Piper)*
- **VoxCPM2** (Apache-2.0), running locally on the GPU.
- **Voice:** the narrator designed from the description `DISENOS["info"]` ("calm, clear… friendly but measured documentary narrator…"), **take 2** (`info_2.wav`, kept in `salida/voz_voxcpm/`, not in git). It is cloned for every line, so the timbre never changes.
- **Delivery:** direction set `ESTILO_INFO2`, mostly "clear and engaged, a little upbeat", with small touches per line.
  - **Hook:** "excited, with emphasis, very joyful and delighted", chosen by ear from 3 levels.
- **Hook take:** pick the liveliest of 4 by measured pitch movement (`gancho_voxcpm.py … elegido`), then keep it fixed (`FIJAS`) instead of regenerating it.
- **Avoid monotone takes:** the flat take measured about 1.3 semitones sd; good takes measure about 3.5 or more.
- **Fitting:** regenerate a line up to 6 times. If it still overruns, speed it up with `atempo`, at most 1.2×, without changing pitch.
- **No denoise.** Clone from the original 48 kHz reference, and give each line only a high-pass and light compression. Denoise is off by default (`VOX_DENOISE=0`). *(Collaborator, 2026-11-28: denoise made the voice gravelly; see section 15.)*
- **AI voice:** the model card forbids impersonation and asks for AI speech to be labelled. Label it when publishing (section 11).

### 10.3 Music and sound
- **Music profile B** (synth), synthesised in numpy from the same beat timeline, with Am F C G chords and the loop resolving into bar 1. *(v2, from the Fun Fact bible)*
- **Sonify the events:** a count becomes the number of notes (6 ft = 6 notes, $2 = 2 notes); heat makes the pitch rise; impacts are percussion. *(v2, 2026-11-28)*
- **Ducking:** the music drops −10 dB under the voice (80 ms lead, 300 ms release). Payoff hits land in the gaps. *(v2, 2026-11-28)*
- **Mix and master:** the voice sits about 8–9 dB over the ducked music, and the mix is mastered to −14 LUFS with peaks at −1 dBFS. *(v1 / v2)*

## 11. Never do
- **No game content except block textures:** no mobs, items, skins, characters, font or name from any game, and no copying an existing game or character. Block *textures* are allowed only as surfaces (section 5), under that game's usage guidelines: no implied endorsement, and a disclaimer in the bio and descriptions. *(v1, amended in v2, 2026-11-28)*
- Never commit the texture pack, renders, voice models or videos to git.
- Never stretch a texture; use whole blocks or copycat mapping.
- No Nazi or extremist symbols.
- No unsourced facts or numbers.
- Never re-upload reference videos.
- Never publish the AI narrator without the label section 10.2 requires.
- Don't start the mascot without the owner.

## 12. Production
**Reference kit:** [`experimentos/microondas_funfact/`](experimentos/microondas_funfact/README.md). Its README has every command and the install steps.
- **Picture:**
  - `build.py construir estilo`: build the scene and render ~24 style frames (~25 s). **Look at them before rendering.**
  - `build.py video`: all 1,680 frames (~6 min on an RTX 3080), then the text and the music.
- **Narration:**
  1. Write the lines in `lineas_narracion.py`.
  2. Design the voice: `voz_voxcpm.py disenar info`.
  3. Pick the hook take: `gancho_voxcpm.py info_2 elegido`.
  4. Voice the lines: `VOX_VARIANTE=info2 voz_voxcpm.py narrar info_2`.
  5. Mix onto the video: `narrado.py voxcpm:info_2_info2_sin_denoise mezcla video`.
  - A voice-only change reuses the silent video (~16 s).
- **Setup on a new PC:**
  - VoxCPM2: ~9 GB in git-ignored `herramientas/voxcpm/`, with PyTorch cu128 and voxcpm 2.0.3.
    - Download the model with `descarga_voxcpm2.py`, because `huggingface_hub` can hang on Windows.
    - The model is built in bf16 to avoid Windows' "paging file too small" error.
  - Blender (`BLENDER_EXE`), ffmpeg, and the Anton font.
- **Test small first:** before voicing all lines, make 3-line samples per voice or direction and get them approved by ear. *(Collaborator's working preference, 2026-11-28)*
- **Retention review** (standing rule for every channel, collaborator, 2026-11-28):
  - Act as a hypercritical creator aiming for the most viewer retention possible while keeping it entertaining.
  - At every step, check that:
    - the hook lands in 1–2 s;
    - there are no dead stretches;
    - every text is readable in its time;
    - the payoff pays off;
    - the ending makes people rewatch.
  - Fix what fails before moving on. Retention never overrides the fact rules.
  - The review for the reference video is in [`critica.md`](experimentos/microondas_funfact/critica.md).
- **Old pipeline:** `pipeline/producir.py` and `animar_historia.py` make v1-style videos (story #2, Alkemade). They are not used for v2.

## 13. References
- `canales/ciencia/BIBLIA.md`: the Fun Fact style that v2 borrows from (beat timeline, cards, sonification, zoom-throughs).
- The reference video's files: `critica.md`, `beat_sheet.md`, `hechos.md`.
- Analyses in `referencia/`: `ANALISIS_ESTILO.md` (light), `ANALISIS_SHORTS_FAMOSOS.md` (hooks), `ANALISIS_MEXAVERSO.md` (cards, colour by period), `ANALISIS_AQUISH.md` (comment question).
- v1 bible: [`BIBLIA_v1_respaldo.md`](BIBLIA_v1_respaldo.md) (backup, not in use).

## 14. Open questions (not decided)
- **Spanish v2:**
  - Does VoxCPM2 sound right in Spanish with this voice?
  - Spanish runs ~25 % longer, so lines need fewer words or the timeline needs more bars.
- **Story #2 (Alkemade):** remake it in v2, or finish it in v1?
- **Publishing with game textures:** the exact disclaimer wording, and a check of that game's current usage guidelines before the first upload.
- **AI-voice label wording** for each platform.
- From v1, still open: the handle on each platform, the target audience, and the country for the TikTok account. (The name is decided: **Voxel How**, 2026-11-28; see `canales/README.md`, "Brand".)

## 15. History: overridden or rejected
- **2026-11-28: v1 replaced by v2.** The owner agreed (relayed by the collaborator). Full v1 text: [`BIBLIA_v1_respaldo.md`](BIBLIA_v1_respaldo.md). Overridden:
  - **Look A only, no game textures** → textured blocks at one scale (copycat), look A as fallback.
  - **Calm Craftonomista camera** (eye level, few orbits, title in the top third) → beat-synced cuts with gentle push-ins and zoom-throughs. Text stays in the top third.
  - **90–100 s** → a ~56 s loop.
  - **Piper narrator** (`es_MX-claude-high` / `en_US-ryan-high`) → VoxCPM2, designed voice `info_2`.
  - **"Never a shot of only an object or a number"** → mechanism cutaways allowed; story shots still show people.
  - **"The last line repeats the title idea"** → a comment question that loops into the hook.
  - **Light 1940s swing music** → music profile B (synth) on the beat timeline.
  - **Big yellow text per shot and a one-word subtitle** → keyword cards per spoken line, a full hook card, number cards.
- **2026-11-28, voice trials during the reference video, not adopted:**
  - **Piper:** robotic.
  - **Kokoro-82M:** natural words, flat intonation.
  - **A Praat intonation editor:** not adopted; the collaborator preferred a model that understands the line.
  - **VoxCPM2 "energetic" and "suave" directions:** too aggressive.
  - **ElevenLabs:** considered, not used.
  - **Denoise** (ZipEnhancer on the reference plus ffmpeg `afftdn` on each line): rejected. The 16 kHz cleaned reference and the spectral denoise made the voice gravelly; the collaborator preferred the version without it.
- v1's own history (hosts Kino and NEKO dropped, look v2 rejected, wide lenses and handheld shake dropped) is kept in the v1 backup, section 15.
