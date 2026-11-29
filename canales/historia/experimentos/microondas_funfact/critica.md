# Retention review: microwave experiment (Fun Fact style)

This applies the standing rule for every channel (collaborator, 2026-11-28): act as a hypercritical creator aiming for maximum retention while keeping it entertaining. Retention never overrides facts. The style rules here are Fun Fact's, because this is a style experiment.

## Checklist
| Check | Result |
|---|---|
| Hook in the first 1–2 s | **Pass.** Frame 1 already shows "A MELTED CHOCOLATE BAR..." over Percy's shocked face, with chocolate dripping from his pocket and microwave rings hitting it. The card pops in during the last 3 s of the loop, so there is no blank start. |
| No dead stretches | **Mostly pass.** Something happens on every beat: drips, windows lighting up, magnetrons popping onto the shelves, waves, popcorn, the egg. The weakest stretch is the childhood (4–10 s). It survives because the windows light up on the beat, but it is the first place to cut if the video needs to be shorter. |
| Every text readable in its time | **Pass after fixes.** Each label has ≤ 6 words and stays on screen ≥ 1.75 s. The "750 LB" count was fixed (below). The smallest lines ("(OR SO THE STORY GOES)", "RAYTHEON'S USUAL BONUS PER PATENT") are secondary and can be missed without losing the story. |
| Twist pays off | **Pass.** There are two payoffs: the egg BOOM at the midpoint (musical peak, ~28 s) and the "$2" reveal at 50 s, set up by a music drop on "HIS BONUS FOR THE MICROWAVE?". |
| Ending makes people rewatch | **Pass.** The last 4 s cut back to the pocket. The hook card returns and the chocolate starts melting again, so bar 28 resolves into bar 1 with no seam. |

## What failed in review and was fixed
1. **Things appeared at the wrong times.** The show/hide helper was inverted, so the bowl, kettle, egg, 1947 oven and colleague were missing exactly when needed, and the mill windows lit up in reverse.
2. **The hook didn't read in one second.** It was a close-up of a coat and a dark square. It is now a medium close-up: Percy's shocked face, a chocolate bar with a red wrapper in his pocket, and drips.
3. **The magnetron read as a stack of plates.** It was redesigned with a copper body, red magnets, fins, a cathode and a glowing orange core when running, and blue rings now travel from it to the pocket on every beat.
4. **The molecules were tiny and pale on pale yellow.** They are now 60 % bigger on deep blue, and "heat" turns them orange instead of cheese-yellow.
5. **Blocked shots.** The magnetron hid the BOOM and the egg-on-face shots, and Percy stood between the camera and the popcorn bowl. Those cameras moved.
6. **No background behind the reverse shots.** The lab got a front wall, a right wall and a ceiling (backdrop only, no shadows).
7. **"750 LB" flashed meaningless numbers and held for only 0.4 s.** It now counts 250 → 500 → 750 on 8th notes and holds for over 1 s.
8. **The $2 bill was hidden behind the card.** It is now held lower and the card is smaller.
9. **The boy in the 1906 shot started off-frame.** He now starts inside the frame.
10. **Stretched textures** (the collaborator's note): every box showed the whole texture, whatever its size. The mill door was the door's bottom texture stretched to full height, bricks were half-size, and planks were squashed. Now everything uses one scale (16 px per block) with copycat edges for pieces of other sizes. The mill, house, tree and bench are built from whole blocks, and the door is two blocks tall with its bottom and top textures. Making the windows whole blocks merged four of them into one black hole, so they became framed 10×12 panes set into the brick wall.

## Narrated test (narrado.py)
- **The voice doesn't have to be on the beat; each line starts on one.** Each line starts on its card's beat or the next 8th note. The script measures every line and refuses to mix if one runs past its slot. Four lines were reworded to fit, for example "seven hundred fifty pounds" instead of "and seven hundred and fifty pounds".
- **Text doesn't repeat the voice.** The cards drop to 1–3 keywords. The hook keeps its full text because the first frame is seen without sound, and the number cards (6 FT / 750 LB, $2) stay as they are.
- **Music under speech:** −10 dB ducking with an 80 ms lead and a 300 ms release. The silent gaps are left for the payoffs: the popcorn pops, BOOM, the burst, and the beat of silence before "Two dollars."
- **Hook check:** the voice starts at 0.25 s, so the claim is heard and read in the first 2 s.

## Voice: Piper vs Kokoro (voz_kokoro.py, measured, 2026-11-28)
The collaborator found the Piper narration flat. Measurements over the 20 lines:

| Voice | Pitch sd / range (semitones) | Whisper clarity | Total speech |
|---|---|---|---|
| Piper `en_US-ryan-high` | 4.4 / 14.4 | 0.94 | 34.3 s |
| Kokoro `am_fenrir` (male) | 4.9 / 15.3 | 0.96 | 34.1 s |
| Kokoro `af_heart` (female, Kokoro's top-rated voice) | 4.3 / 12.8 | 0.96 | 35.9 s |

- **Pitch range alone doesn't explain "flat".** Piper moves about as much as Kokoro. The flatness you hear is its robotic timbre and the same tune on every line, which this number doesn't capture. Naturalness needs a human ear.
- **Speed-ups to fit the slots:** Fenrir up to 1.19×, Heart up to 1.24× (the World War Two line). These lines may sound rushed.
- **Possible unclear line:** with Heart, Whisper heard "in a kettle" as "and a cattle".
- **Not verified by ear:** a person has to pick the voice from the two videos and `muestra_8_voces.mp3`.

## Voice: VoxCPM2 with per-line direction (2026-11-28)
- **The collaborator's verdict on Kokoro:** the words were right but the intonation was flat.
  - A free intonation editor (`entonacion.py`) was tried on one line and not adopted.
  - The collaborator then chose **VoxCPM2**: one designed narrator voice (`ref_1`), cloned for every line, plus a direction per line (`ESTILO` in `voz_voxcpm.py`), e.g. "slower, quieter, building suspense", "teasing question, rising at the end", "deadpan punchline, slow".
- **Timing:** VoxCPM2 speaks with real pauses, so it is slower than Piper or Kokoro.
  - On the first pass, 6 of 20 lines overran their slots even after 3 tries and 1.15× speed.
  - Fix: those slots now end just before the next line starts (the voice may overlap the next card by a fraction of a second), and one line was shortened to "Why? Microwaves shake the water in food." All 20 now fit.
  - 9 lines use the maximum 1.15× speed-up. If any sound rushed, cut words or add bars instead of speeding up more.
- **Retention check:**
  - The hook voice starts at 0.25 s.
  - The payoff keeps its beat of silence: "His bonus for the microwave?" … "Two dollars." on the hit.
- **Not verified by ear:** the voice choice (`ref_1` vs `ref_2` / `ref_3`) and whether the directions come through as intended. The model card says direction "may vary between runs".

## Still open (not fixed)
- **The Percy figure is the History kit's**, so it is the History channel's look under Fun Fact textures. It is a blend, not a pure Fun Fact video.
- **The text is in English** (Fun Fact's language). The History channel is Spanish first, so a Spanish version would need new cards.
- **The chocolate story has no primary source.** It is marked "(or so the story goes)", but that line is small.
- **Not published anywhere:** game textures are banned on the History channel (owner's rule 2).
