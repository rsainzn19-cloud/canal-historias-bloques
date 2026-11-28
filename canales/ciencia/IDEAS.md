# Video ideas: Science and fun facts channel ("Fun Fact")

Ideas waiting to be researched. They were written from memory on 2026-11-28. **Their facts are not checked yet,** except idea #4 (lightning), whose facts are checked in `codigo/videos/rayo/hechos.md`.

Each idea follows the channel's style (`BIBLIA.md`, `PROMPT.md`):
- 40–60 s loop, **no voice**, bold vector art made by code, music on one beat timeline;
- the first frame shows a 2–4 word hook;
- the story goes from the everyday thing → zoom in to the mechanism → twist → pull back out → loop.

To make one, fill in the VIDEO BRIEF in `PROMPT.md` and do the research step first.

**Status values:** `idea` → `researched` → `in production` → `published`. Move an idea to "Done or dropped" when it finishes or is rejected, with the reason.

---

## From the channel description
- **How are stars born?**
- **How does an engine work?**
- **How were antibiotics discovered?** It overlaps with the history channel; see `BIBLIA.md` §14.

## 1. How does GPS know where you are?
- **First-frame hook:** "38 MICROSECONDS A DAY"
- **Journey:**
  1. a phone map;
  2. zoom up to the satellites;
  3. their very precise clocks;
  4. twist: relativity makes those clocks drift, and without the correction your position would be off by kilometres within a day;
  5. pull back to the phone.
- **Sonify:** each satellite signal as a pulse, and the clock drift as a slowly detuning note.
- **Facts to check:** the daily clock correction and the size of the position error without it. Possible sources: GPS.gov, NASA, university physics pages.
- **Status:** idea (2026-11-28, collaborator's Claude).

## 2. Your fridge doesn't make cold
- **First-frame hook:** "IT MOVES HEAT"
- **Journey:**
  1. the fridge door;
  2. zoom into the pipes;
  3. the refrigerant evaporates and soaks up heat;
  4. the compressor;
  5. twist: the back of the fridge is warm because that's where the heat goes;
  6. loop.
- **Sonify:** temperature → pitch, falling inside and rising at the back.
- **Facts to check:** the refrigeration cycle steps. Possible sources: US Department of Energy, university pages.
- **Status:** idea.

## 3. Why do cats land on their feet?
- **First-frame hook:** "UNDER 1 SECOND"
- **Journey:**
  1. a cat falls upside down;
  2. slow motion, step by step: the head turns, then the front body, then the back;
  3. twist: how it turns without anything to push against;
  4. it lands;
  5. loop.
- **Sonify:** each body section turning = a rising note.
- **Facts to check:** how fast the flip is, the minimum height it needs, the age kittens learn it. Possible sources: veterinary or university pages, physics papers on the "falling cat problem".
- **Status:** idea.

## 4. How does lightning form?
- **First-frame hook:** "HOTTER THAN THE SUN" (only if the source supports the comparison with the Sun's surface)
- **Journey:**
  1. a storm cloud;
  2. zoom inside: ice pieces collide and separate charge;
  3. the charge builds up;
  4. the bolt;
  5. twist: thunder is the air around the bolt expanding suddenly;
  6. pull back;
  7. loop.
- **Sonify:** the charge building = rising pitch, the strike = percussion. A fun extra: counting the seconds between flash and thunder tells you the distance.
- **Facts to check:** the bolt temperature, how charge separates, the seconds-per-kilometre rule. Possible sources: NOAA National Severe Storms Laboratory, National Weather Service.
- **Facts checked** (2026-11-28) in `codigo/videos/rayo/hechos.md`, from NOAA NSSL and NWS pages. The hook "HOTTER THAN THE SUN" is supported: about 50,000 °F, about 5 times the Sun's *surface* (NWS). The video says "~5× ITS SURFACE".
- **Status:** in production (2026-11-28). First test video built in `codigo/videos/rayo/`, rendered with 3 music profiles; waiting for the user to pick the profile and the palette.

## 5. Velcro was invented on a dog walk
- **First-frame hook:** "ONE DOG WALK"
- **Journey:**
  1. burrs stuck in a dog's fur;
  2. zoom in under a microscope: tiny hooks;
  3. hooks meet loops, and that is how Velcro grips;
  4. twist: where Velcro went next;
  5. pull back;
  6. loop.
- **Note:** this is a discovery story, so it's a test case for the open question of science vs history (`BIBLIA.md` §14).
- **Facts to check:** the year of the walk, the inventor (George de Mestral), the patent date, any space-mission use. Possible sources: the company's history page, Smithsonian.
- **Status:** idea.

---

## Done or dropped
*(none yet)*
