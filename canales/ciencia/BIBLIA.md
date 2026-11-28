# Style bible: Science and fun facts channel

**Channel:** science explained through facts and fun facts, for example how stars are born, how engines work, or how antibiotics were discovered.
**Status:** idea. Nothing is decided or built yet.
**Last updated:** 2026-11-28.

Same format as `canales/historia/BIBLIA.md`. Sections marked **Not decided** are still open. "Starting points" are ideas from the repo's existing research, **not decisions**.

**How to edit:**
- When something is decided, replace "Not decided" with the rule, the date and who decided it.
- Never delete a rule. Move it to section 15 with the date and the reason.

---

## 1. Channel identity
| Item | Rule | Source |
|---|---|---|
| Topic | Science facts and fun facts: how things work (engines), how nature works (how stars are born), how discoveries happened (antibiotics). | Collaborator, 2026-11-28 |
| Audience | Not decided. | — |
| Platforms | Managed from the planned all-in-one app (YouTube, Instagram, Facebook, maybe TikTok). Which ones for this channel: **not decided**. | ESTADO plan |
| Format | Not decided (probably vertical Shorts like the other channels). | — |
| Length | Not decided. | — |
| Language | Not decided. | — |
| Presenter | Not decided. | — |

## 2. Content rules
**Not decided.** Questions to settle:
- **Sources:** facts and numbers will likely need sources, like the history channel's rule 5. Which sources count? Textbooks, NASA or ESA, universities, science museums?
- **Simplifying without getting it wrong:** analogies are needed to explain science, but must not teach something false. Who checks that?
- **Overlap with the history channel:** discovery stories ("how antibiotics were discovered" is Alexander Fleming's story) are also stories about a specific person. Which channel gets them? See section 14.

## 3. Story structure
**Not decided.** Starting points:
- **Science explained as a story:** why something happens, told like a story, for example the microwave or why the sky is blue. This was one of the history channel's story types on 2026-11-08, and the microwave video already works this way. *(`FORMATO_HISTORIAS.md`)*
- **Zack D. Films** (inventions and facts, median 10 M views; `referencia/ANALISIS_SHORTS_FAMOSOS.md`):
  - starts in the middle of the action, with no introduction;
  - every sentence is a visible physical action;
  - ends on the result, with no moral;
  - 28–41 s.
- **"Chain of fixes"** (`referencia/ANALISIS_LOWPOLY_WHATIF.md`): "If you do X, you get Y. But Z happens. So you do W…". The analysis says it fits science and inventions, for example how an engine was improved step by step.

## 4. World and characters
**Not decided.** Starting points:
- **Explain with the rules of our block world.** Craftonomista explains real things through game metaphors (`referencia/ANALISIS_CRAFTONOMISTA.md` §9). The analysis suggests the same for explaining concepts.
- Reuse the history channel's block people and kit, which is cheaper. Or give the channel its own look so the channels are told apart.

## 5. Look: materials, light and colour
**Not decided.** Starting point: Zack D. Films uses a clean single-colour background (cyan) for invention stories (`ANALISIS_SHORTS_FAMOSOS.md`).

## 6. Camera and shots
**Not decided.** Starting points:
- **Cheap insert shots,** about 1 s each: an object or number on a coloured background, a map, a globe, an icon. They need no full set. *(`ANALISIS_MEXAVERSO.md`)*
- **First-person shots** with a block arm holding the tool are cheap: no face and no full body. *(`ANALISIS_AQUISH.md`)*

## 7. Pacing and editing
**Not decided.**

## 8. Acting and animation
**Not decided.** Starting point: the direction rules of the "Science in 8bit" reel (29.9 M views in 23 days; `ANALISIS_AQUISH.md` §2):
- one key moment per shot, landing on the word;
- anticipation before the action;
- know where the eye goes;
- a perfect loop.

The history channel already adopted these rules (DECISIONES 2026-11-19). If the block people are reused, the acting rules in `canales/historia/BIBLIA.md` §8 apply too.

## 9. On-screen text and graphics
**Not decided.** Starting points:
- Zack D. Films' explaining tricks: a glowing yellow outline on the object being discussed, a red ✗ when something fails, a thought bubble, a calendar that flips pages for passing time. *(`ANALISIS_SHORTS_FAMOSOS.md`)*
- **Diagrams and counters already exist:**
  - arrows and dashed routes (`efectos.py`);
  - a HUD counter (`montar.py`), which could show temperature, speed or pressure;
  - big yellow text for numbers.

## 10. Voice, music and sound
**Not decided.** The pipeline already has Piper voices and music by code.

## 11. Never do
Shared with every channel until decided otherwise:
- No assets, characters, fonts or names from existing games or franchises.
- No extremist symbols.
- Never re-upload reference videos.

## 12. Production
**Not decided.** The history pipeline (`pipeline/producir.py`) could probably make these videos. Science may need new kinds of shots (diagrams, cutaways of machines, space scenes); none exist yet.

## 13. References (our analyses, in `referencia/`)
- `ANALISIS_SHORTS_FAMOSOS.md`: Zack D. Films, the leading Shorts channel for inventions and facts.
- `ANALISIS_AQUISH.md`: the "Science in 8bit" reel and its direction rules; HUD and diagrams.
- `ANALISIS_CRAFTONOMISTA.md`: explaining real concepts with block-world metaphors.
- `ANALISIS_MEXAVERSO.md`: cheap insert shots, one shot per keyword.
- `ANALISIS_LOWPOLY_WHATIF.md`: the "chain of fixes" format, which fits science and inventions.

## 14. Open questions (not decided)
- Name, audience, language, platforms, length.
- **Where discovery stories go:** this channel or the history channel? One possible split: history covers the person's story, and this channel covers how the thing works.
- Same block style as the history channel, or a different look?
- Story structure: a story (Zack D.), a chain of fixes, a straight explanation, or a mix?
- Which sources are trusted, and who checks simplified explanations?
- Recurring character or presenter?

## 15. History: overridden or rejected
*(none yet)*
