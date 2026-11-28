# Beat sheet: How does lightning form? (`rayo`)

- **Tempo / key:** 120 BPM, 4/4, A minor. Chords Am – F – C – G, one per bar, repeating. Bar 24 (G) resolves to Am at bar 1 = the loop point.
- **Length:** 24 bars = 96 beats = **48.0 s** = 1,440 frames at 30 fps (exactly 15 frames per beat, so every event lands on a whole frame).
- **Why 120 BPM:** 1 second = 2 beats, so the flash-to-thunder count ("1… 2… 3…") is on the beat *and* the thunder arrives after a real 3 s gap.
- **Source of truth:** `linea_tiempo.py`. Picture (`escena.py`) and all three soundtracks read the same beats. Every event is on the 8th-note grid (checked by `build.py`: 86 events, 0 off-grid).
- On-screen text is **English for this test** (the channel's text language is still open, `BIBLIA.md` §14).

## Sonification (same in all three profiles; only the instruments change)
| Science | Sound |
|---|---|
| Charge building up | rising pitch (a riser climbing ~2 octaves in bars 11–12, a shorter one in bar 24 into the loop) |
| Light ice crystals / heavy graupel | crystals pop in on notes going **up**, graupel on notes going **down** |
| Each collision | a short bright "tink" |
| + charge / − charge | + = high notes stepping up, − = low notes stepping down |
| Stepped leader (zig-zag steps) | one note per step, stepping **down** the scale on 8th notes |
| The strike (return stroke) | the biggest percussion hit |
| Air heating in an instant | notes climbing fast |
| Thunder = air expanding | a low rolling rumble |
| Distant flash → thunder later | the flash is a high quiet note (light arrives at once); the rumble arrives **exactly 3 s later** on the count of 3 |

## Bars
| Bar (beats) | Time | On screen | On-screen text | Sound event |
|---|---|---|---|---|
| 1 (0–3) | 0.0 s | **Hard cut on the downbeat:** bolt hits the tree, the sky flashes pale, the tree squashes, the cloud's charges vanish. Bolt flickers twice (~0.9 s). | **HOTTER THAN THE SUN** (already on screen from the end of the loop) | STRIKE hit; music at full groove |
| 2 (4–7) | 2.0 s | Sun icon pops next to the sub-line; camera pushes in a little. | **~5× ITS SURFACE** | pop note |
| 3 (8–11) | 4.0 s | Hook leaves; camera starts zooming toward the cloud. | **HOW DOES LIGHTNING FORM?** | pop note |
| 4 (12–15) | 6.0 s | Zoom-through: the white cloud fills the screen. | (title leaves at beat 14) | groove drops a level |
| 5 (16–19) | 8.0 s | Inside the cloud (paper white). Edge puffs fly out (zoom continues), updraft arrows draw on and bob. | **RISING AIR** | lighter groove; note |
| 6 (20–23) | 10.0 s | 4 ice crystals pop in on 8ths (rising), 4 graupel lumps pop in (falling). | **ICE CRYSTALS** / **+ SOFT HAIL (GRAUPEL)** | notes up (ice), notes down (graupel) |
| 7 (24–27) | 12.0 s | Arrows leave. Each pair collides on a beat with a yellow spark burst and bounces apart (overshoot). | **THEY COLLIDE…** | a "tink" on every beat |
| 8 (28–31) | 14.0 s | + badges pop on the crystals (on beats), − badges on the graupel (on the "and"). | **…AND SWAP CHARGE** | + high notes up, − low notes down |
| 9 (32–35) | 16.0 s | Crystals glide to the top row, then graupel sinks to the bottom row (staggered). | **LIGHT ICE + RISES** / **HEAVY HAIL − SINKS** | pop notes |
| 10 (36–39) | 18.0 s | Particles shrink away, leaving only the charges; pull back out of the cloud (zoom-through in reverse). | — | groove |
| 11 (40–43) | 20.0 s | Outside again: + on top of the cloud, − at its base; + badges pop on the ground one by one. | **THE GROUND TURNS +** | 4 notes stepping up; **riser starts** (beat 42) |
| 12 (44–47) | 22.0 s | Full-width number card counts up on 8ths. | **UP TO 1,000,000,000 VOLTS** | ticks on the count; riser climbing |
| 13 (48–51) | 24.0 s | The stepped leader zig-zags down from the cloud, one step per 8th note; a red streamer rises from the tree (beat 51). | **A SPARK ZIGZAGS DOWN** | **drums drop out**; 8 notes stepping down |
| 14 (52–55) | 26.0 s | **Return stroke:** thick yellow bolt, sky flash, tree squash, all charges vanish; flickers at 53 and 53.5. Temperature card counts up. | **~50,000°F** / ABOUT 27,800 °C | **STRIKE hit**, full band back in |
| 15 (56–59) | 28.0 s | Card holds; the bolt stays (a frozen moment to look at). | (card) | groove |
| 16 (60–63) | 30.0 s | Camera zooms and rotates into one segment of the bolt until it fills the screen vertically. | (card leaves at 62) | groove |
| 17 (64–67) | 32.0 s | Close-up: the channel in the middle, air molecules either side turn from blue to red, column by column on 8ths, vibrating faster. | **HEATED IN MILLIONTHS OF A SECOND** | notes climbing fast |
| 18 (68–71) | 34.0 s | The molecules blast outward (overshoot), the first shock ring expands. | **…SO IT EXPLODES OUTWARD** | blast hit |
| 19 (72–75) | 36.0 s | **Twist.** A sound ring leaves the channel on every beat; molecules pulse in waves. | **THAT BLAST IS** → **THUNDER!** (huge, beat 74) | **musical peak**: rumble + hit + peak melody |
| 20 (76–79) | 38.0 s | Rings keep coming; the channel narrows; the scene shrinks away (pull back). | (texts leave at 78) | peak melody resolves upward |
| 21 (80–83) | 40.0 s | **Cut on the downbeat** to the wide shot: a distant bolt flashes on the right. A sound ring starts travelling from it toward the house. "1" pops. | **SEE A FLASH? COUNT!** / **1** | flash = a high note only; **music drops to almost nothing**; tick on each second |
| 22 (84–87) | 42.0 s | The ring keeps travelling; "2", then "3" lands as the ring reaches the house and squashes. | **2**, **3** | ticks; **thunder rumble arrives on "3"** (3.0 s after the flash) |
| 23 (88–91) | 44.0 s | Rule card. | **3 SECONDS ≈ 1 KM** / **5 SECONDS ≈ 1 MILE** | pop notes; groove comes back softly |
| 24 (92–95) | 46.0 s | Card leaves; + and − charges pop back into the cloud on 8ths (it's charging again); the hook pops back (beat 94). | **HOTTER THAN THE SUN** | riser into the loop; G chord → **Am on the strike at 0.0 s** |
