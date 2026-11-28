# DECISIONES — what was decided, when, and why

Append new decisions at the top. The owner has the final word on creative direction.

| Date | Decision | Why |
|---|---|---|
| 2026-11-28 | **Retention review on every channel:** make every video as a hypercritical creator aiming for maximum viewer retention while keeping it entertaining. Check the hook (first 1–2 s), dead stretches, text readability, the twist's payoff and the rewatch loop at every workflow step, and fix before moving on. Retention never overrides fact or look rules. In `AGENTS.md` and §12 of each channel bible. *Decided by the collaborator (SeveralStuds); the owner can still change it.* | The user's words: "always pretend you're a hypercritical video creator that aims to make a video with the intent of having the maximum amount of viewer retention possible while keeping it entertaining." |
| 2026-11-28 | **Science and fun facts channel ("Fun Fact") style:**<br>• bold flat vector art drawn entirely by code (pycairo/skia, numpy, ffmpeg);<br>• **no voiceover**;<br>• music and animation on one beat timeline;<br>• 40–60 s seamless loop.<br>Full rules: `canales/ciencia/BIBLIA.md` and `PROMPT.md`. It replaces the earlier starting points for that channel. *Decided by the collaborator (SeveralStuds); the owner can still change it.* | It comes from an analysis of @bit_wonder (pixel-art science Shorts made in code) with everything specific to that creator removed and pixel art switched to vector, so the channel doesn't copy it or its many pixel-art imitators. |
| 2026-11-28 | **Each channel has its own visual style** unless stated otherwise. The history channel's voxel look is for history only. *Decided by the collaborator; the owner can still change it.* | Viewers should be able to tell the channels apart. |
| 2026-11-23 | **Keep "look A"** (current materials and colours). The look v2 test is rejected. | Owner: "A se ve mejor". From Craftonomista he only wants the **shot style**: eye level, centred subject, calm camera, normal lens. |
| 2026-11-20 | Rejected TRELLIS.2 / ComfyUI for characters. Maybe later for complex props (generate → voxelize). | Needs an NVIDIA GPU with ~24 GB (the owner has an AMD RX 6800M). Our box characters are simpler and more stable. |
| 2026-11-19 | Story #2 = **Nicholas Alkemade**. Real-story format of **~90–100 s** (do not shorten). | Strongest signal from the topic finder (Yarnhub ×7.9, Aquish skydiving ×16.5). |
| 2026-11-19 | Integrate:<br>• fall **HUD** and diagrams (dashed routes, arrows), sourced numbers only;<br>• **first-person** shots;<br>• the **×normal topic finder**;<br>• **direction rules**: anticipation, key moment per shot, loop ending;<br>• an ending **comment question**. | Patterns from @aquishmc and reels (`referencia/ANALISIS_AQUISH.md`). |
| 2026-11-19 | **Mascot approved but paused**: do not start until the owner says so. Options: revive NEXO (LED-visor robot, `blender/NEXO.blend`) or design a new one. | Owner wants to focus on Alkemade first. |
| 2026-11-19 | Topic-finder channel list is **hand-curated** (16 real-story channels, EN and ES). | Generic YouTube searches return kids' Minecraft channels. |
| 2026-11-19 | **English versions** of each story (same scene, new narration; in-world signs in English). | Owner asked to test English; the microwave story worked (84.5 s). |
| 2026-11-10 | Rigid-arm rules plus a self-collision QA. | The owner saw arms clipping through heads and a baby clipping through arms. |
| 2026-11-09 | Approved pacing = **v7 rhythm with v8 colours** (no wide-lens close-ups, no auto roll). | Owner preferred the v7 pacing. |
| 2026-11-08 | **Every shot shows people doing the narrated action**; never object-only or number-only shots. | Object shots don't teach; target the level of Zack D. Films and El Mexaverso. |
| 2026-11-08 | Visual standard: one shot per key phrase (~1.2–1.7 s), big on-screen numbers and labels, a timeline with the year, block people with Minecraft-like proportions (own design). | Reference: El Mexaverso (`referencia/ANALISIS_MEXAVERSO.md`). |
| 2026-11-08 | **Hosts removed for now** (Kino the TV-head showman and NEKO the robot cat). A generic narrator voice instead. | Focus on animation quality. Hosts may come back later. |
| 2026-11-08 | **Change of direction: timeless true stories** recreated literally in blocks, instead of daily news. | A news test with hosts plus objects on a pedestal was not engaging enough. |
| 2026-11-08 | Voice for the channel: Piper now. If upgrading, use **VoxCPM2** (Apache-2.0). **Not OmniVoice** (non-commercial licence). | Licences: the channel will be monetized. |
| 2026-11-07 | **Own voxel style inspired by** Minecraft trailers; **no Minecraft assets**. | IP safety; the style must be ours (plush merchandise is a long-term goal). |
| 2026-11-07 | Guiones are written by Claude (subscription), with no separate API. Architecture: an expensive model designs once; a cheap model fills a validated `guion.json`; voice, render and montage are scripts. | Cost. |

## Licences to respect
- Piper voices: check each voice's model card before monetizing.
- Fonts in on-screen text: only fonts we are allowed to use; never the Minecraft font.
- Reference videos are for analysis only: never re-upload them or put them in this repo.
