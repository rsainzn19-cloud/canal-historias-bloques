# GEMINI.md

All project instructions live in **AGENTS.md** (shared by every AI agent that works on this repo, including you). Antigravity loads `AGENTS.md` and `GEMINI.md` automatically. In Gemini CLI the import below pulls it in. If you do not see its content, **read `AGENTS.md` now** before doing anything else. It contains:
- the onboarding steps;
- the owner's creative rules;
- the repository map;
- how to run the pipeline;
- how to collaborate and report back.

@AGENTS.md

## Gemini specifics (Gemini 4 Neon in Antigravity or Gemini CLI)
- **Start every session exactly like AGENTS.md says:** read `docs/ESTADO.md`, the top of `docs/BITACORA.md` and the catalog in `docs/SISTEMAS.md`, run `git pull`, then summarise the state to your user in their language and ask what they want.
- **Environment:** Windows 11, PowerShell. Run Python as `python -I` (isolated mode) and call Blender with absolute paths. Blender and ffmpeg can be set with the `BLENDER_EXE` and `FFMPEG_EXE` environment variables (see `docs/SETUP.md`).
- **Long jobs:**
  - `producir.py … borrador` takes ~10 min.
  - `--chequeo` and `--revision` take ~3–5 min.
  - Use a generous terminal timeout, or run them in the background and check the log in `pipeline/salida/<id>/`.
- **Look at the images.** After rendering, open the contact sheet (`pipeline/salida/<id>/revision.jpg` or a frame sheet) and judge it visually. The owner decides by what he sees, not by logs.
- **Same rules as every agent:**
  - do not commit renders or media;
  - work on a branch;
  - update `docs/ESTADO.md` and add a `docs/BITACORA.md` entry (mark the agent as "Gemini") at the end of the session;
  - if you added or changed a system, update `docs/SISTEMAS.md` (catalog row + log entry).
- **Compare honestly.** The owner is testing how Gemini does on this project compared with Claude. Report what you did, what worked, and what you could not verify, without overstating.
