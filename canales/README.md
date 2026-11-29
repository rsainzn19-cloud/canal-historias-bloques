# Channels

One folder per channel. Every bible has the same 15 sections, so any AI agent can compare channels or start a new one from the same template.

**Rules for every channel** (DECISIONES 2026-11-28):
- **Each channel has its own visual style** unless stated otherwise. Never carry one channel's look into another without a written decision.
- **Retention review:** make every video as a hypercritical creator aiming for maximum retention while keeping it entertaining. The details are in `AGENTS.md` and §12 of each bible. Retention never overrides fact or look rules.

## Brand: Voxel How
_Decided 2026-11-28 by the collaborator (SeveralStuds); the owner can still change it._
- **Name:** Voxel How.
- **Logo:** a simple flat-vector magnifying glass with a plain isometric cube in its lens, seen from a corner so 3 faces show.
  - The cube has no textures and **no outlines**. Its shape comes only from shading: three flat tones of the channel's colour (light top, the plain colour on the left, dark on the right).
  - Chosen 2026-11-29 from 4 versions: outlined, outline-free in colour, white, and white on a tinted lens.
- **One logo for all 4 channels.** Only the primary background colour changes. Proposed colours:
  - History: yellow `#F5B700`
  - What if: red `#E0332B`
  - Health: green `#22A447`
  - Fun Fact: blue `#2563EB`
- **Generator:** `marca/logo.py` writes `logos/voxelhow_<canal>.svg` and a 1024 px `.png` per channel, plus a review sheet. The sheet shows the circular profile crop at full size, 88 px and 40 px.
  - Run it from the repo root: `.venv\Scripts\python.exe -I canales\marca\logo.py`
  - The colours live in `CANALES` in that file.
  - The SVGs are in git; the PNGs are not.
- **Profile picture in each channel folder:** `<canal>/foto_perfil.svg` (in git) and `foto_perfil.png` (1200 px, local; made by the same script).
  - The logo sits in a circle on a square in a slightly darker tone of the same colour.
  - If the crop on upload comes out a bit too big or off-centre, that tone shows at the edge instead of a white ring.
  - `marca/logos/revision_perfiles.png` simulates a good crop and two bad ones.
- **Still open:** the handle on each platform.

| Channel | Folder | Style | Status |
|---|---|---|---|
| History: true stories about specific people | [`historia/`](historia/BIBLIA.md) | Style v2 (2026-11-28): textured voxel blocks, beat-synced loop, VoxCPM2 narrator — see `historia/BIBLIA.md` | in production |
| What if…? scenarios | [`que_pasaria_si/`](que_pasaria_si/BIBLIA.md) | not decided | idea |
| Health tips for an older audience (Facebook) | [`salud/`](salud/BIBLIA.md) | not decided | idea |
| Science and fun facts ("Fun Fact"): how stars are born, how engines work, how antibiotics were discovered | [`ciencia/`](ciencia/BIBLIA.md) | Bold flat vector drawn by code, no voice, beat-synced music | style decided, nothing built |

All channels are planned to be managed from one app that posts to YouTube, Instagram, Facebook and maybe TikTok and shows analytics. It is not started (see `docs/ESTADO.md`, "The bigger plan").

## Files in each channel folder
| File | What it is |
|---|---|
| `BIBLIA.md` | The style bible: the 15 sections below. Every channel has one. |
| `IDEAS.md` | Video ideas waiting to be researched, with their status. Every channel has one. |
| `foto_perfil.svg` / `.png` | The channel's Voxel How profile picture (see "Brand" above). The SVG is in git; the PNG to upload is made by `marca/logo.py`. |
| `PROMPT.md` | Optional. The same rules as a paste-ready prompt for an AI agent. Only `ciencia/` has one so far. When present, change it together with `BIBLIA.md`. |

## The 15 sections of every bible
1. Channel identity
2. Content rules
3. Story structure
4. World and characters
5. Look: materials, light and colour
6. Camera and shots
7. Pacing and editing
8. Acting and animation
9. On-screen text and graphics
10. Voice, music and sound
11. Never do
12. Production
13. References
14. Open questions (not decided)
15. History: overridden or rejected

**Rules:**
- A section holds only decided rules, each with its date and source.
- Anything not decided goes in section 14.
- Never delete a rule. Move it to section 15 with the date and the reason.
- To add a channel, copy a bible, keep the headings, give it its own `IDEAS.md`, and add a row to this table and to `docs/SISTEMAS.md`.
