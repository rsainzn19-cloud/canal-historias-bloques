# Style bible: History channel (v1, backup, not in use)

> **BACKUP, NOT IN USE.** This is the History channel's style bible as it stood until 2026-11-28 (look A, calm
> Craftonomista shots, Piper narrator, no game textures). It was replaced by `BIBLIA.md` (v2) on 2026-11-28,
> with the owner's agreement as relayed by the collaborator (see `docs/DECISIONES.md`). Kept only for reference.


**Channel:** true stories about specific people, recreated in our own voxel/block style. Made with this repo's pipeline.
**Status:** in production. Story #1 (Percy Spencer, the microwave) is finished; story #2 (Nicholas Alkemade) is in drafts.
**Last updated:** 2026-11-28.

This file gathers every style and design rule that was **already established** for this channel before 2026-11-28. It merges:
- the creator's rules in `AGENTS.md`;
- `docs/DECISIONES.md`;
- the animation bible (formerly `referencia/BIBLIA_ANIMACION.md`, merged into section 8 below);
- what the reference analyses in `referencia/` decided to take.

Each rule says where it comes from. When two sources disagree, the newer owner decision wins. Overridden ideas are in section 15.

**How to edit:**
- Add only rules that were decided, with the date and the source.
- Ideas still being tested go in section 14 (open questions).
- Never delete a rule. Move it to section 15 with the date and the reason.
- The owner has the final say on creative direction.

---

## 1. Channel identity
| Item | Rule | Source |
|---|---|---|
| Topic | Timeless true stories about specific people: inventions, survival, history oddities. | AGENTS.md; channel plan 2026-11-28 |
| Platforms | YouTube Shorts and TikTok first. Instagram and Facebook are planned. | AGENTS.md; ESTADO plan |
| Format | Vertical 1080×1920, 30 fps. | `montar.py`; animation bible |
| Length | **~90–100 s. Do not shorten.** | DECISIONES 2026-11-19 |
| Language | Spanish first, an English version second. The English version keeps the same scene with new narration, and signs in the world are in English. | DECISIONES 2026-11-19 |
| Presenter | No hosts. A generic narrator voice. | DECISIONES 2026-11-08 |

## 2. Content rules
1. **True facts only.** Every story has `fuentes` (URLs) and `hechos` (facts, each with its source). If sources disagree, use the safe version or leave it out. Mark dubious claims. *(AGENTS rule 5)*
2. **Choosing topics:**
   - Use the ×normal topic finder (`buscar_temas.py`).
   - A topic that worked elsewhere is a hint, never a script. Research it with our own sources.
   - Discard fiction. Some reference channels mix in made-up stories.
   *(COMO_SE_HACE_UN_VIDEO.md)*
3. **Story types:** strange-but-true events, science explained as a story, inventions and accidents, mysteries and records. *(FORMATO_HISTORIAS 2026-11-08)*
4. **Deaths and violence:**
   - Deaths are allowed when they are historical and the story does not focus on the tragedy.
   - No explicit violence.
   - Never mock victims.
   - No names of private people in recent cases.
   *(FORMATO_HISTORIAS 2026-11-08)*
5. Don't retell stories the big reference channels already told. *(FORMATO_HISTORIAS 2026-11-08)*
6. **War stories:** no Nazi or extremist symbols. Uniforms are plain grey with no insignia. British planes may carry the RAF roundel. *(AGENTS rule 2; `sets_alk.py`)*

## 3. Story structure
- **Sections (`tramo`), in this order:** gancho (hook) → contexto → escalada → explicacion → (consecuencia) → remate (payoff). *(COMO_SE_HACE_UN_VIDEO.md, `validar_guion.py`)*
- **Hook:** the first line is the hook. It shows the key moment of the story, not a summary. *(AGENTS rule 6; ANALISIS_SHORTS_FAMOSOS "what we apply")*
- **Ending:**
  - The last line repeats the title idea ("And that's the man who…").
  - Optionally, it is followed by a choice question for the comments ("¿Tú habrías saltado?").
  - The ending loops back to the start.
  *(AGENTS rule 6; DECISIONES 2026-11-19)*
- **Direction rules:** anticipation before actions, one key moment per shot, a loop ending. *(DECISIONES 2026-11-19)*

## 4. World and characters
- **Our own voxel style, inspired by** Minecraft's official trailers. No Minecraft assets. *(DECISIONES 2026-11-07)*
- **Block people:**
  - Rigid boxes: a cubic head, torso, two arms and two legs. No elbows, knees or deformation.
  - Minecraft-like proportions in our own design: the head is about 1/4 of the height.
  - A person is 28 units tall (1 unit = 1/16 m).
  *(DECISIONES 2026-11-08; ANALISIS_MEXAVERSO; `sets_v7.py`)*
- **Faces are painted textures,** not modelled. Eyes are white with a pupil, eyebrows are one row of dark pixels, the mouth is a dark rectangle, and blush is two pink pixels. There are 16 face states in `gente.py`. *(ANALISIS_ESTILO; animation bible)*
- **Our own silhouette:** our people must not read as Steve or Alex. *(ANALISIS_ESTILO §7)*
- **Accessories** (scarves, goggles, uniforms) are boxes slightly bigger than the body. *(ANALISIS_ESTILO §1)*
- **Sets:**
  - Each story builds its places with code (`sets_*.py`).
  - Each actor lives in one set, so the same person in two places is two cast entries (`alk_torreta`, `alk_bosque`).
  *(COMO_SE_HACE_UN_VIDEO.md)*
- **Mascot: paused.** Do not start it unless the owner asks. One option is to revive NEXO, an LED-visor robot (`blender/NEXO.blend`). The design notes for it are kept in section 8.4. *(DECISIONES 2026-11-19; AGENTS rule 7)*

## 5. Look: materials, light and colour
- **Look A:** keep the current materials and colours, the "v8 colours". *(AGENTS rule 3; DECISIONES 2026-11-09, 2026-11-23)*
- The **look v2** test was rejected: pixel textures at a fixed density, AgX, a pixel font (`look_v2.py`). Don't apply it. *(DECISIONES 2026-11-23)*
- **Render:** Eevee. *(AGENTS)*
- **Lighting language taken from the trailers:**
  - warm sun plus cool sky fill, an orange/teal contrast;
  - glowing light sources spill warm light;
  - night is deep blue (`#142642`), never pure black, with warm accents;
  - the subject is separated from the background by a rim light or a temperature contrast.
  *(ANALISIS_ESTILO §2, §3, §7 "what we take")*
- **Colour by time period:** sepia for "back then" shots (`escena["grado"] = "sepia"`). *(ANALISIS_MEXAVERSO; `montar.py`)*

## 6. Camera and shots
- **Calm, readable shots, Craftonomista style:**
  - eye-level camera, subject centred, medium or full shots with the environment visible;
  - gentle push-ins (~10–15 %), few orbits, no strong punch-ins;
  - a normal lens (35–50 mm);
  - the title in the upper third.
  *(AGENTS rule 4; DECISIONES 2026-11-23)*
- No wide-lens close-ups and no automatic roll. *(DECISIONES 2026-11-09)*
- **Limits applied automatically by `camara_tranquila` in the guion generator:**
  - push-in or pull-out ≤ 15 %;
  - orbits become a 12 % push-in;
  - sideways moves ≤ 8, rises and drops ≤ 6;
  - no opening punch-in.
  *(`gen_alkemade.py`)*
- **Allowed special shots:** first person (`primera_persona`) and a camera that follows someone falling (`sigue`). *(DECISIONES 2026-11-19)*
- **Show the action:** every shot shows people doing what is narrated. Never a shot of only an object or a number. *(AGENTS rule 1; DECISIONES 2026-11-08)*
- Named `planos` from the set are the most reliable. Tight interiors (turret, fuselage) break close-ups. *(AGENTS "working method")*

## 7. Pacing and editing
- **One shot per key phrase,** ~1.2–1.7 s per shot. *(AGENTS; DECISIONES 2026-11-08)*
- Approved rhythm: **"v7 rhythm with v8 colours"** (microwave story v10). *(DECISIONES 2026-11-09; ESTADO)*
- **Animate at 30 fps,** one new drawing per frame. *(animation bible §1)*

## 8. Acting and animation
*(Merged from `referencia/BIBLIA_ANIMACION.md`, measured on the trailer reference: 756 shots, 11 moments analysed frame by frame.)*

### 8.1 Measured timing
| Item | Value | Rule for us |
|---|---|---|
| Holds | median 0.45 s; 10 % last over 2 s | After each reaction, hold 0.3–0.6 s |
| Blinks | 2–3 frames | Every 2–5 s, at random intervals |
| Mouth while talking | changes every 2–4 frames, 3–4 shapes | 4 mouth shapes are enough |
| Expression change | 1 frame, no in-betweens | The face snaps; the body does the transition |

### 8.2 Acting rules
1. **Pose to pose.** The face changes in 1 frame. The body anticipates (2–3 frames the opposite way), then does the big move.
2. **Moving hold.** An expression holds for 0.5–1 s while the head keeps drifting slightly. Never total stillness.
3. **Eyes lead.** The pupil jumps first; the head follows 3–5 frames later.
4. **Gag structure:** action → cut to a close-up in neutral → 0.3–0.4 s wait → switch to shock → wide shot.
5. **Rigid bodies.** Nothing deforms. The exaggeration comes from head rotation (up to ~30°), jumps, raised arms and effects.
6. **Supporting effects:** a 1–2 frame white flash on hits, small cube particles.
7. **Rigid block arms:** hands reach the face from the front, never crossing the chest (`gente_v7._apunta`). Check self-collisions with the QA. *(DECISIONES 2026-11-10; AGENTS)*

Rules 4 to 6 come from the trailer analysis. With the calm camera of section 6, shock reactions use a cut instead of a fast camera push.

### 8.3 Expression catalogue
| Expression | Eyes | Brows | Mouth | Head and body |
|---|---|---|---|---|
| Neutral | normal | still | line or none | slight sway |
| Talking | normal, gaze shifts | still | small rectangle, 3 alternating shapes | head turns slowly |
| Surprise / shock | more white, small pupil | up | open, with tongue | head goes back |
| Scream / panic | very wide | up and together | huge | backs off, covers up, shakes |
| Side glance | pupil jumps 1 px and back | — | — | head follows a few frames later |
| Tenderness | normal | — | small | blush, head tilted |
| Determination | fixed | low | small, closed | still shot, low angle |

### 8.4 Mascot NEXO (paused, kept for reference)
- **Never changes:** cubic head, orange headphones, ON AIR antenna and LED visor.
- **Visor colour by emotion:** cyan neutral, orange angry, blue sad, pink love, red alert, green money.
- **15 expressions:** neutral, talking, surprise, panic, happy, laugh, sceptical, angry, sad, love, alert, money, glitch, power-on, and the side glance.
- **Costume changes with the topic:**
  - suit and tie: politics, economy;
  - raincoat and rain hat: weather;
  - chef hat and apron: food;
  - lab coat and goggles: science, health;
  - cap and T-shirt: sports;
  - hat and trench coat: crime, mystery;
  - astronaut helmet and backpack: space.
- Costume accessories could become plush merchandise.
- **Supporting cast of that era:** Don Octavio, Rufo, Capi and Pingo, used as guests, witnesses or experts.
- **Pipeline notes:**
  - expressions are visor images (26×16 px), swapped by one material from an expression number;
  - lip-sync maps Rhubarb intensity to 4 wave shapes;
  - 1–3 reaction shots per Short;
  - a "power-on" at the start as the channel's signature.
  - The code is `blender/scripts/nexo_anim.py`.

These notes come from the news-channel era. Do not use them unless the owner restarts the mascot.

## 9. On-screen text and graphics
Drawn in the montage (`montar.py`), so changing them needs no re-render.
- A fixed title at the top (`titulo_pantalla`), in the upper third.
- A timeline with the year of each shot (`escena["año"]`).
- Big yellow text per shot (`escena["texto"]`) that pops in. Numbers and years go here, **over a scene with people**.
- A tape-style label (`escena["etiqueta"]`).
- A one-word subtitle in the centre. Keywords (numbers and words from the texts) are yellow.
- A fall HUD (altitude counter, speed, status ribbon) and diagrams (dashed routes, arrows), with **sourced numbers only**.
*(ANALISIS_MEXAVERSO; DECISIONES 2026-11-08, 2026-11-19)*
- **Fonts:** only fonts we are allowed to use. Never the Minecraft font, and never the word "Minecraft" in titles. *(DECISIONES "licences"; ANALISIS_CRAFTONOMISTA "what not to copy")*

## 10. Voice, music and sound
- **Voice:**
  - Piper, local.
  - Narrator `es_MX-claude-high` (Spanish), `en_US-ryan-high` (English).
  - The speed is set per guion with `velocidad_voz` (Alkemade: .77).
  *(`voz.py`; ESTADO)*
- **Voice upgrade:** if we upgrade, use VoxCPM2 (Apache-2.0). **Not OmniVoice,** which has a non-commercial licence. Whether to switch is up to the owner. *(DECISIONES 2026-11-08; ESTADO)*
- Check each Piper voice's licence before monetizing. *(DECISIONES "licences")*
- **Music and effects are made by code,** with no copyright. The current music is light 1940s swing (stride piano, double bass, brushes), softer during the explanation. *(`audio.py`)*
- **Loudness:** -14 LUFS. *(`montar.py`)*

## 11. Never do
- Minecraft assets, mobs, items, skins, textures, font or name. Don't copy a specific existing game or character.
- Nazi or extremist symbols.
- Look v2.
- Starting the mascot without the owner.
- Shots of only an object or a number.
- Re-uploading or committing reference videos (analysis only).
- Unsourced facts or numbers.

## 12. Production
- End-to-end workflow: `docs/COMO_SE_HACE_UN_VIDEO.md`.
- Commands: `pipeline/README.md`.
- Every system: `docs/SISTEMAS.md`.
- Before rendering: `--chequeo`, then `--revision`, and **look at the stills**.
- New sets, actions and props follow the naming contracts (`pipeline/CONTRATO_*.md`).
- **Retention review (standing rule for every channel, collaborator, 2026-11-28).** When making a video, act as a hypercritical creator aiming for the most viewer retention possible while keeping it entertaining (the user's words: "always pretend you're a hypercritical video creator that aims to make a video with the intent of having the maximum amount of viewer retention possible while keeping it entertaining").
  - At every workflow step, check that:
    - the hook lands in the first 1–2 s;
    - there are no dead stretches;
    - every text is readable in the time it's on screen;
    - the twist or payoff pays off;
    - the ending or loop makes people rewatch.
  - Fix what fails before moving on.
  - Retention never overrides this channel's true-facts and look rules, including the owner's calm-camera rule (§6) and look A (§5).

## 13. References (our analyses, in `referencia/`)
- `ANALISIS_ESTILO.md`: visual language of the Minecraft trailers (light, colour, camera, pacing).
- `ANALISIS_CRAFTONOMISTA.md`: the shot style the owner chose.
- `ANALISIS_SHORTS_FAMOSOS.md`: Zack D. Films, the leading true-story Shorts format.
- `ANALISIS_MEXAVERSO.md`: shot per keyword, on-screen text layer, colour by period.
- `ANALISIS_AQUISH.md`: HUD, first person, comment question.
- `ANALISIS_RICKSCLIPS.md`: cinematography of very high-view Shorts.

## 14. Open questions (not decided)
- Channel name and handle.
- Target audience (age, country).
- The voice: Piper or VoxCPM2 (owner).
- Mascot: restart or not, and NEXO or a new design (owner).
- Country for the TikTok account (affects monetization).
- Final 1080p quality has never been tested.

## 15. History: overridden or rejected
- **2026-11-08:** daily news with the hosts Kino (TV-head showman) and NEKO (robot cat) was dropped. So was the "screen-window" format, where the camera flew into the host's TV (`FORMATO_HISTORIAS.md`). It was replaced by true stories with a narrator.
- **2026-11-08 → 2026-11-19:** a length of 45–60 s (`FORMATO_HISTORIAS.md`) was replaced by ~90–100 s.
- **2026-11-09:** wide-lens close-ups and automatic camera roll were dropped.
- **2026-11-20 → 2026-11-23:** the Craftonomista analysis suggested 16 px textures everywhere, detailed skins, a pixel font and less saturation. That became the look v2 test, which **the owner rejected**. From Craftonomista only the shot style was kept.
- **Superseded by the calm-camera rule:** the trailer analysis also suggested wide lenses close to the face, handheld shake, whip pans and fast push-ins (ANALISIS_ESTILO §4). Zack D. Films suggested more orbits and wider push-ins (ANALISIS_SHORTS_FAMOSOS).
