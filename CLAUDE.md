# CLAUDE.md

All project instructions live in **AGENTS.md** (shared by every AI agent that works on this repo). Claude Code loads it through the import below. If it did not load, read `AGENTS.md` now before anything else.

@AGENTS.md

## Claude Code specifics
- On Windows the app may not have Git and the GitHub CLI on the PATH. They are installed in `C:\Program Files\Git\cmd` and `C:\Program Files\GitHub CLI`.
- Long Blender jobs (`producir.py`): run them in the background and wait for the notification instead of polling.
