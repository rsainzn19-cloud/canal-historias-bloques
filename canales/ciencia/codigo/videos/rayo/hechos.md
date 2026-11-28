# Facts: How does lightning form? (`rayo`)

Researched 2026-11-28 by the collaborator's Claude (scheduled run). Every on-screen claim comes from this list.
Pages read on 2026-11-28 (all loaded):
- **[NSSL-B]** NOAA National Severe Storms Laboratory, "Severe Weather 101: Lightning Basics": https://www.nssl.noaa.gov/education/svrwx101/lightning/
- **[NSSL-F]** NOAA NSSL, "Severe Weather 101: Lightning FAQ": https://www.nssl.noaa.gov/education/svrwx101/lightning/faq/
- **[NSSL-T]** NOAA NSSL, "Severe Weather 101: Lightning Types": https://www.nssl.noaa.gov/education/svrwx101/lightning/types/
- **[NWS-O]** National Weather Service, "Understanding Lightning Science": https://www.weather.gov/safety/lightning-science-overview
- **[NWS-H]** National Weather Service, "How Hot Is Lightning?": https://www.weather.gov/safety/lightning-temperature

| # | Fact (as used on screen) | What the source says (summary) | Source | Confidence |
|---|---|---|---|---|
| 1 | **Hook: "HOTTER THAN THE SUN"**, sub-line "~5× ITS SURFACE" | Lightning can heat the air it passes through to about 50,000 °F, about 5 times hotter than the surface of the Sun. NSSL: "much hotter than the surface of the sun". | NWS-H, NSSL-B | **Supported.** Only the Sun's *surface* (the core is far hotter), so the video says "ITS SURFACE" on screen and in the caption. |
| 2 | "~50,000°F" (~27,800 °C) | Air heated briefly to around 50,000 °F. NSSL-F gives a range of about 18,000–60,000 °F. | NSSL-B, NSSL-F, NWS-H | Supported. The °C figure is our own conversion (50,000 °F ≈ 27,760 °C, rounded to ~27,800). |
| 3 | "IN MILLIONTHS OF A SECOND" | The channel heats the air "in only a few millionths of a second". | NSSL-F | Supported. |
| 4 | Rising air + ice crystals + graupel (soft hail) collide | In the updraft, small ice crystals and graupel (soft hail, about ¼ mm to a few mm) collide; in rebounding collisions one gains positive charge, the other negative. | NSSL-B, NSSL-F, NWS-O | Supported. Simplified: the real sign depends on temperature and other conditions; the standard picture is the one shown. |
| 5 | "+ ICE RISES" / "− GRAUPEL SINKS" | Lighter, positively charged ice crystals are carried to the top of the storm; heavier, negatively charged graupel/hail stays in the middle or falls toward the lower part. | NWS-O, NSSL-B | Supported. "Sinks" is a simplification of "stays in the middle or falls lower". |
| 6 | Ground under the storm becomes positive (+ badges on the hill) | The ground beneath the storm becomes positively charged; tall objects send positive streamers upward. | NWS-O, NSSL-T | Supported. |
| 7 | "UP TO 1 BILLION VOLTS" | "Lightning can have 100 million to 1 billion volts". | NSSL-F | Supported; uses the top of the range, so the screen says "UP TO". |
| 8 | Zig-zag stepped leader down, streamer up from the tree, bright return stroke | A negative stepped leader zig-zags down in ~50-yard steps (invisible to the eye); positive streamers reach up from tall objects such as a tree; "It is the return stroke that produces the visible flash." | NSSL-T, NSSL-F | Supported. The video draws the invisible leader so you can see it (a teaching drawing, not literal). |
| 9 | "THE AIR EXPLODES OUTWARD" → "THAT BLAST IS THUNDER" | Heated air has no time to expand, so it is at very high pressure; it expands outward as a shock wave that becomes the sound wave we hear as thunder. NSSL: "the air to explode outward". | NSSL-B, NSSL-F, NWS (thunder page via NWS-O) | Supported. |
| 10 | "3 SECONDS ≈ 1 KM" / "5 SECONDS ≈ 1 MILE" | Count seconds between flash and thunder: divide by 5 for miles, by 3 for kilometres. | NSSL-B, NWS-O | Supported (rule of thumb; sound speed is ~343 m/s, so 3 s ≈ 1.03 km). |

## Flagged / left out
- **Global flash rate (~44–50 flashes per second):** not checked. The NASA page (ghrc.nsstc.nasa.gov) refused the connection. **Not used.**
- **How far thunder is heard:** NWS-O says about 10 miles, NSSL-B says up to 25 miles. Sources disagree → **not used.**
- **Return-stroke speed** (about 60,000 miles per second, NSSL-T) is true but not used: too many numbers already.
- The visual flash in bar 21 is followed by thunder exactly 3 s later on the beat. That models a strike ~1 km away; we say so in the caption, not on screen.
