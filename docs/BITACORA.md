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
