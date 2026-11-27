# BITÁCORA — session log (newest first)

Add one entry at the **top** at the end of every session. Keep it short and concrete.

```
## YYYY-MM-DD · <who> (owner/collaborator) · <branch>
- Did: …
- Result: … (files, video link, numbers)
- Broken / not verified: …
- Next: …
```

---

## 2026-11-27 · owner's Claude · main
- Did: created this repo and its handoff docs (CLAUDE.md, docs/ESTADO.md, DECISIONES.md, SETUP.md, COMO_SE_HACE_UN_VIDEO.md). Made the Blender and ffmpeg paths configurable (`BLENDER_EXE`, `FFMPEG_EXE`).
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
