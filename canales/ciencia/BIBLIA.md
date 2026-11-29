# Style bible: Science and fun facts channel ("Fun Fact")

**Channel:** short science explainers and fun facts, for example how stars are born, how engines work, how antibiotics were discovered.
**Status:** style decided. First test video built on 2026-11-28 ("How does lightning form?", `codigo/videos/rayo/`), in 3 music profiles; waiting for the user to pick the profile and the palette.
**Decided:** 2026-11-28 by the collaborator (SeveralStuds). The owner can still change it.
**Last updated:** 2026-11-28 (first test video, music profiles).

**This channel has its own style.**
- It does **not** use the history channel's Blender voxel pipeline.
- Everything is **bold flat vector art drawn by code**.
- There is **no voiceover**: on-screen text and music carry the story.
- The music and the animation follow **one beat timeline**.

**Two files, one set of rules:**
- This file is the bible, in the shared 15-section format.
- [`PROMPT.md`](PROMPT.md) is the same rules as a paste-ready prompt to give an AI agent for each video.
- **Change both together.**

**How to edit:**
- Only decided rules go here, with the date and who decided.
- Open items go in section 14.
- Never delete a rule. Move it to section 15 with the date and the reason.

---

## 1. Channel identity
| Item | Rule | Source |
|---|---|---|
| Topic | Science facts and fun facts: how things work, how nature works, how discoveries happened. | Collaborator, 2026-11-28 |
| Working name | "Fun Fact". The final name is not decided. | Collaborator, 2026-11-28 |
| Format | Vertical 1080×1920, 30 fps (60 fps allowed for very smooth motion). | PROMPT §1 |
| Length | 40–60 s, a **seamless loop**: the last frame flows into the first. | PROMPT §1 |
| Voice | **None.** On-screen text and music tell the story. | PROMPT §3 |
| Platforms | Through the planned all-in-one app. Which platforms: not decided. | ESTADO plan |

## 2. Content rules
- **Every on-screen claim must be true and sourced.** Research first.
- **Source order:** NASA, NIST, NOAA, peer-reviewed papers, university pages, then Wikipedia.
- If sources disagree, use the conservative figure or cut the claim.
- **Round numbers honestly:** "about", "~", "up to".
*(PROMPT §6)*

## 3. Story structure
- **One continuous journey:**
  1. hook: the everyday thing;
  2. zoom in to the mechanism (down to molecule, cell or atom level when relevant);
  3. the mechanism step by step;
  4. the twist or surprising fact;
  5. pull back out;
  6. loop to the start.
- **First frame:** the hook number or claim, 2–4 words, big in the top third (e.g. "15,000 VOLTS"). Then the full question as the title.
- **Music shape:** build to a musical peak at the twist, then resolve to the home chord at the loop point.
*(PROMPT §3, §4, §5)*

## 4. World and characters
- **One clear setting per topic,** built from 3 layers (background, subject, foreground) with gentle parallax.
- **Ambient motion:** drifting particles, bobbing objects, slow rotation.
- **No recurring mascot or character** is defined.
*(PROMPT §2)*

## 5. Look: materials, light and colour
Bold flat vector in a "sticker / cut-paper" style:
- **Fills:** flat colour, no gradients except at most one subtle background gradient.
- **Outlines:** thick, uniform and dark on **every** object (about 6–8 px at 1080 wide), with rounded joins and caps.
- **One fixed signature palette in every video:** 1 dark outline colour, 1 off-white paper colour and 5–6 bold accent colours. The hex codes are written once into the shared library and never improvised. The palette is not picked yet (section 14).
- **Paper grain:** a light paper-grain or noise texture over the whole frame (2–4 % opacity), so it feels printed, not digital.
- **Shapes:** simple geometry (circles, rounded rectangles, clean curves) with slightly chunky, friendly proportions.
- **Shadows** are flat offset shapes in the outline colour, never blurred.
- **Composition:** the subject centred, strong contrast, lots of breathing room.
- **Never:** glows, lens flares, soft blur.
*(PROMPT §2)*

## 6. Camera and shots
- **Transitions are morphs, match-cuts or zoom-throughs,** not hard cuts. The exception is a hard cut that lands on a downbeat.
- The subject stays centred. The camera journey is a zoom in to the mechanism and a pull back out.
*(PROMPT §2, §4)*

## 7. Pacing and editing
- **Everything follows one event timeline measured in beats.**
- Choose a tempo that fits the mood (70–120 BPM) and a key.
- Every scene change starts on a bar's downbeat.
- Every visual event (text pop, morph, impact, particle burst, colour change, line draw-on) is placed on the beat or the 8th-note grid.
*(PROMPT §5)*

## 8. Acting and animation
- **Use what vector does best:**
  - shapes morph into each other;
  - lines draw themselves on;
  - objects squash and stretch on impacts;
  - things split apart to reveal what's inside.
- **Eased motion only:** ease-in-out, with a slight overshoot on arrivals. Never linear, never shaky.
- **The scene breathes with the music:** small objects pulse slightly (2–4 % scale) on every beat.
*(PROMPT §4, §5)*

## 9. On-screen text and graphics
- **Font:** bold, thick, heavy sans-serif with a free licence (e.g. Anton, Bebas Neue Bold, Archivo Black). It is large and has the same thick dark outline as the artwork, so text and drawings feel like one style.
- **Fact labels:** at most ~6 words, with the key word in the accent colour that matches the thing it names.
- **Big numbers** get their own full-width card and count up on the beat.
- **Text entry and exit:** text pops in on a beat (scale 0 → 110 % → 100 %) and leaves cleanly.
*(PROMPT §3)*

## 10. Voice, music and sound
- **No voiceover.**
- **The soundtrack is generated from the same beat timeline,** so picture and sound can never drift apart. It has a soft pad and a bass carrying the chords, a light beat, and a synth note for each visual event.
- **Sonify the science:** map the topic's key quantity to pitch, rhythm or timbre, and state the mapping chosen. For example:
  - wavelength → pitch;
  - temperature → tempo;
  - a count → the number of notes;
  - an impact → percussion.
*(PROMPT §5)*
- **The channel's sound is its own, synthesised by our code.** Don't use the generic sound palette that other fun-fact channels share. *(Collaborator, 2026-11-28)*
  - Every instrument is built in numpy by the audio engine (`codigo/biblioteca/audio/`); there are no samples.
  - The engine has 3 **music profiles** with the same tempo, key, chords and events, so only the sound differs:
    - **A "guitarra":** plucked guitar (Karplus-Strong), plucked bass, hand percussion (shaker, cajón, rim);
    - **B "sintetizador":** analog-style synth (detuned saws through a sweeping filter), sub bass, pluck arpeggio, synth kick, clap, hi-hats;
    - **C "cristal":** mallets and glass (FM marimba, kalimba, bells, glass-harmonica pad), wood blocks, timpani.
  - **Profile B "sintetizador" is the channel's sound for now.** The collaborator picked it on 2026-11-28 after comparing the three versions of the lightning video, "just for now", so it can still change (section 14). *(Collaborator, 2026-11-28)*
  - Each mix is mastered to about −14 LUFS with peaks at −1 dBFS, and the audio loop is seamless.

## 11. Never do
- No stock footage, no AI-generated images or video, no audio samples we didn't synthesise. *(PROMPT §1)*
- No glows, lens flares, soft blur, extra gradients, linear motion or shaky motion. *(PROMPT §2, §4)*
- **Don't copy the reference channel @bit_wonder.** That means no mascot, username sign, headphone icon, pixel font or caption wording from it. *(Collaborator, 2026-11-28)*
- **No pixel art,** so the channel doesn't look like @bit_wonder or its many imitators. *(Collaborator, 2026-11-28)*
- No characters, fonts or names from existing games or franchises, and no extremist symbols. *(shared with every channel)*
- **Game textures are allowed on this channel** (collaborator, 2026-11-28), e.g. block textures from the collaborator's own copy of a game. Follow that game's usage guidelines:
  - never suggest the game's maker endorses or runs the channel;
  - put a disclaimer in the channel bio and in every video description that uses them;
  - keep it lawful.
  - The texture files themselves stay out of this public repo (see section 12).

## 12. Production
- **Third-party texture packs** go in `canales/ciencia/Textures/` on each PC, which git ignores. Each person copies them from their own licensed copy of the game; they are never pushed to the public repo. *(Collaborator, 2026-11-28)*
- **Retention review (standing rule for every channel, collaborator, 2026-11-28).** Make every video as a hypercritical creator aiming for the most viewer retention possible while keeping it entertaining. The cross-channel rule is in `AGENTS.md` ("Rule for every channel: make it for maximum retention") and `docs/DECISIONES.md`.
  - At every workflow step below, check that:
    - the hook lands in the first 1–2 s;
    - there are no dead stretches;
    - every text is readable in the time it's on screen;
    - the twist or payoff pays off;
    - the ending or loop makes people rewatch.
  - Fix what fails before moving on.
  - Write a short, honest self-critique (`critica.md`) next to each video: what was changed for retention and what still feels weak.
  - Retention never overrides this channel's true-facts rules (section 2) or its look and motion rules (sections 5–8).
- **Stack:** Python with **pycairo** for smooth vector drawing, **numpy** for all audio, **ffmpeg** to encode and put picture and sound together, and the **Anton** font (SIL Open Font Licence) for text. *(PROMPT §1; pycairo + Anton decided by the collaborator, 2026-11-28)*
- **Where the code lives:** `canales/ciencia/codigo/` in this repo. *(Collaborator, 2026-11-28)*
  - `biblioteca/`: the one small shared library, so every video shares one style. It holds the palette (provisional), shapes with outlines and flat shadows, easing with overshoot, the text pop, Anton text helpers, paper grain, the beat timeline, the frame renderer and the audio engine with the 3 music profiles.
  - `videos/<id>/`: **one project folder per video** with a single `build.py` that renders everything from scratch, plus `hechos.md`, `beat_sheet.md`, `critica.md` and `caption.md`.
  - `fuentes/`: fonts. The `.ttf` files stay out of git; the README there says where to get them.
  - Renders, audio and contact sheets go to `canales/ciencia/salida/<id>/`, which is **not** in git.
  - How to run it: `codigo/README.md`.
- **Workflow, stopping for review after each step:**
  1. Research: 6–10 facts, each with its source URL. Flag anything uncertain.
  2. Beat sheet: a table of bars → what's on screen → on-screen text → sound event.
  3. Style frames: a contact sheet of 9–12 stills.
  4. Full render: MP4 and WAV, then a contact sheet of the final for QA.
  5. Caption.
- **Caption:**
  - line 1 is the title as a question;
  - then a short paragraph that answers the question in its first sentence and tells the story in 3–5 sentences;
  - then "Sources:" (publisher, "page title");
  - a one-line note in our own words that AI tools helped make the video;
  - 5 hashtags: 2 topic tags, the field (#physics, #biology…) and 2 style tags (e.g. #motiondesign #animation).
  *(PROMPT §7, §8)*
- **What exists (2026-11-28):** the shared library, the audio engine with 3 music profiles, and the first test video, "How does lightning form?" (`codigo/videos/rayo/`). Its on-screen text is in English for the test.

## 13. References
- **@bit_wonder (Instagram):** pixel-art science Shorts made in code, where the music and the animation follow one beat timeline. The collaborator's "Video creator prompt analysis" session studied it on 2026-11-28, removed everything specific to that creator, and switched to bold vector art. The analysis itself is not in the repo.
- **Free fonts:** Anton, Bebas Neue, Archivo Black. Check each licence before use.

## 14. Open questions (not decided)
- **The signature palette.** Suggested by the analysis: on the first run, render 3 palettes as style frames, let the user pick one, and keep it for every video.
- **Whether profile B "sintetizador" stays the channel's sound for good.** It was picked "just for now" on 2026-11-28 (section 10). A and C still exist in the engine.
- **Textured 3D (test, 2026-11-28).** The 3D video can load an external block texture pack (env `RAYO_TEXTURAS`). Game textures are allowed on this channel since 2026-11-28 (section 11). If adopted, decide how it fits the "no pixel art" rule (section 11), since 16×16 textures read as pixel art up close.
- **A block-world look (test, 2026-11-28).** The collaborator asked for a version closer to the original style bible (the history channel's block world, "the Minecrafty look"), keeping the rhythm, everything that moves on the beat, and the typeface.
  - The test redraws the same lightning video with cubes: lit top faces, shaded side faces, thick outline, flat colours with a slight per-block variation. There are no pixel textures (rejected "look v2") and no game assets, textures or fonts.
  - Code: `codigo/biblioteca/bloques.py` and `codigo/videos/rayo/escena_bloques.py` (`build.py bloques`). Output (local only): `salida/rayo/rayo_bloques_B_sintetizador.mp4`.
  - **3D version (same day, what the collaborator actually meant):** the video rebuilt from scratch in Blender in the 3D voxel style the channel had before the vector switch, i.e. the history channel's block world. It uses look A materials and light, a block person, Eevee on the GPU, and the history kit (`blender/scripts/voxel_lib.py`, `gente.py`) read-only. The music (profile B), the beat timeline and the Anton text are unchanged.
    - Code: `codigo/videos/rayo/rayo3d_blender.py` (the scene, runs inside Blender) and `build3d.py` (renders, adds the text, adds the music).
    - Output (local only): `salida/rayo/rayo_3d_B_sintetizador.mp4`.
  - Not decided. If the block look is adopted, section 5 changes, the vector rules move to section 15, and DECISIONES needs a note that this channel shares the block world with history (it is an exception to "each channel has its own style").
- **The palette is still open.** A provisional palette is in use, marked PROVISIONAL in `codigo/biblioteca/paleta.py`.
- Platforms and handles. (The name is decided: **Voxel How**, with one shared logo and blue as this channel's colour, 2026-11-28; see `canales/README.md`, "Brand".)
- **The language of the on-screen text.** The first test video uses English.
- 30 or 60 fps (the first test uses 30).
- **Discovery stories** (e.g. Fleming and antibiotics) overlap with the history channel. Which channel gets them?

## 15. History: overridden or rejected
- **2026-11-28, texture test:** the rule "No assets, characters, fonts or names from existing games or franchises" (section 11) now allows **game textures** on this channel, under that game's usage guidelines (decided by the collaborator). Characters, fonts and names from games stay banned. The history channel's rule 2 in `AGENTS.md` (no Minecraft assets) is the owner's and is unchanged.
- **2026-11-28, after the first test video:** the open question "which music profile becomes the channel's sound (A, B or C)" was answered for now with **B "sintetizador"** (section 10).
- **2026-11-28, first test video:**
  - The stack rule said "pycairo (or skia-python)". It is now **pycairo** (decided by the collaborator; it installed cleanly into the project venv).
  - "Where the code lives" moved from section 14 (open) to section 12 (decided: `canales/ciencia/codigo/`).
- **2026-11-28,** when the vector style was decided: the earlier starting points for this channel are no longer the plan. They were:
  - reuse the history channel's Blender voxel people;
  - Zack D. Films storytelling with a voice;
  - block-world metaphors;
  - one-second insert shots;
  - the "chain of fixes" format;
  - Zack D.'s single-colour backgrounds.

  They remain in `referencia/` (`ANALISIS_SHORTS_FAMOSOS.md`, `ANALISIS_CRAFTONOMISTA.md`, `ANALISIS_MEXAVERSO.md`, `ANALISIS_LOWPOLY_WHATIF.md`). The direction rules of the "Science in 8bit" reel (`ANALISIS_AQUISH.md`) mostly live on in the beat-synced key moments of section 7.
