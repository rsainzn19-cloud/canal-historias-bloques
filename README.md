# Canal de historias en bloques (voxel story Shorts)

An animated YouTube Shorts / TikTok channel that retells true, timeless stories in a textured block world, generated entirely by code. Since 2026-11-28 it uses style v2 (`canales/historia/BIBLIA.md`): a ~56 s beat-synced loop with a VoxCPM2 narrator. The tools are Python, Blender (headless), VoxCPM2 and ffmpeg; the older v1 pipeline used Piper TTS.

**Working with an AI agent?** Open this folder with your agent. The full context and rules are in [`AGENTS.md`](AGENTS.md):
- **Claude Code** loads it through [`CLAUDE.md`](CLAUDE.md).
- **Gemini** (Antigravity or Gemini CLI) loads it through [`GEMINI.md`](GEMINI.md).
- Any other agent: point it to `AGENTS.md`.
- A chat AI without file access (ChatGPT, Gemini or Claude in the browser): give it the raw links in the "Reading this repo from a chat AI" section of `AGENTS.md`.

Then say: *"Ponte al día con el proyecto y dime dónde vamos"* / *"Get up to speed on this project and tell me where we are."*

| Read | For |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Context, rules, repository map, how to collaborate (for every AI agent) |
| [`docs/ESTADO.md`](docs/ESTADO.md) | Current state, open problems, next steps |
| [`docs/BITACORA.md`](docs/BITACORA.md) | Session log: who did what |
| [`docs/SISTEMAS.md`](docs/SISTEMAS.md) | Catalog of every system + log of new additions |
| [`canales/`](canales/README.md) | One style bible per channel: history, what if, health, science |
| [`docs/DECISIONES.md`](docs/DECISIONES.md) | Decisions and why |
| [`docs/SETUP.md`](docs/SETUP.md) | Install on a new machine |
| [`docs/COMO_SE_HACE_UN_VIDEO.md`](docs/COMO_SE_HACE_UN_VIDEO.md) | End-to-end workflow |
| [`pipeline/README.md`](pipeline/README.md) | Pipeline commands |

Renders, voice models and reference media are not versioned; see "What is NOT in the repo" in `AGENTS.md`.
