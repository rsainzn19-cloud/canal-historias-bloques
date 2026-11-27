# How a video is made (end to end)

## 1. Pick a topic
```powershell
cd pipeline
python -I buscar_temas.py --subs 10
```
- It writes `temas/temas_<date>.md`: videos that beat their own channel's median by ×3 or more.
- Pick real, timeless stories that can be **shown with people doing things**.
- A topic that worked elsewhere is a hint, never a script: research it with our own sources.
- Discard fiction. Some reference channels mix in made-up stories.

## 2. Research and plan
- Find 2–3 reliable sources. Write down the facts, and where sources disagree, pick the safe version or leave it out.
- Write `pipeline/guiones/historia-<id>_PLAN.md` with:
  - the narration as a table: line → shots (who does what in each shot);
  - the facts left out;
  - what must be built (sets, actions, props).
- **Show the plan to the owner before building.**

## 3. Build what's missing (if needed)
- Write or extend the naming contract (`pipeline/CONTRATO_*.md`) first.
- Then add:
  - sets in `blender/scripts/sets_*.py`;
  - actions in `gente_v7.py`;
  - props in `construir_props.py`, then rebuild `PROPS.blend`;
  - effects in `efectos.py`.
- Test each piece with stills before using it in a guion.

## 4. Write the guion (as a generator script)
Use `pipeline/guiones/gen_alkemade.py` as the template. It produces `historia-<id>.json`:
- **Top-level keys:** `id`, `formato: "historia"`, `idioma` (`es`/`en`), `titulo_youtube` (≤60 chars), `fuentes`, `hechos` (each with a source), `sets`, `reparto`, `lineas`, `paleta: true`, `velocidad_voz`.
- **`reparto`:** one entry per actor per set. An actor lives in one set, so Alkemade is `alk_torreta`, `alk_bosque`, and so on. Each entry has `set`, `look` (clothes, see `gente.persona`), `pos` (a set point name or `[x, z]`), `rot` and `cara`.
- **`lineas`:** each has `tramo`, in this order: gancho → contexto → escalada → explicacion → (consecuencia) → remate. It also has `lugar: "historia"`, `personaje: "narrador"`, `texto` (one spoken phrase) and `tomas`.
- **`tomas`:** each shot starts at a word (`desde`, a word index; the generator lets you write the word) and has:
  - `plano`: a set's named plano (`{"nombre": "torreta_fuera"}`), `actor` (encuadre `cara`/`bolsillo`/`cuerpo`/`pies`), `detalle`, `contrapicado`, `primera_persona` or `sigue`, plus `mov` (acerca/aleja/lateral/sube/baja/quieta) and `cantidad`;
  - `set` and `acciones` (people's actions, effects, object actions; `en` = fraction of the shot, a number or `[from, to]`);
  - on-screen text: `texto` (big text), `etiqueta` (name tag), `hud` (fall counter).
- The full syntax of actions, effects and planos is in the contracts and in the docstrings of `animar_historia.py`, `efectos.py` and `montar.py`.

Validate the guion:
```powershell
python -I validar_guion.py guiones\historia-<id>.json
```
It checks the line count, the tramo order, the word count (~90–110 s) and the sources.

## 5. Check before rendering
```powershell
python -I producir.py guiones\historia-<id>.json --chequeo    # build + QA (qa_escena.json)
python -I producir.py guiones\historia-<id>.json --revision   # salida\<id>\revision.jpg: 1 still per shot
```
**Look at `revision.jpg` shot by shot.** Typical problems:
- the camera inside something;
- the subject hidden behind trees or walls;
- close-ups in tight interiors;
- actors overlapping.

Prefer the set's named planos and full or medium shots. Iterate.

## 6. Draft, test, final
```powershell
python -I producir.py guiones\historia-<id>.json borrador   # full video, low quality (~10 min)
python -I producir.py guiones\historia-<id>.json prueba     # 540x960
python -I producir.py guiones\historia-<id>.json final      # 1080x1920 (never tested yet)
```
- The montage QA reports black or frozen frames, duration and loudness (-14 LUFS).
- Make a frame sheet of the draft and inspect it.
- Share the video with the owner by link.

## 7. English version
Translate the narration (adapt it, not word for word) and remap the `desde` word indices. See `pipeline/traducir_microondas_en.py`. In-world signs are already in English.
