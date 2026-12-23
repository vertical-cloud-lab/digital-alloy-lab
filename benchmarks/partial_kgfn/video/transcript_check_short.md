# Transcript check of the short version

`pkgfn_campaigns_short.mp4` (90.0 s), transcribed in one pass by faster-whisper small.en (int8, beam 5,
word times), against the subtitle text of the lines it keeps, normalized as in
[`transcript_check.md`](transcript_check.md). Written by [`short_cut.py`](short_cut.py) `check`.

**224 of 224 script words heard as written (100.0%); 0 difference(s) not explained in the note column.**

The sound at each join. The dip is the 0.4 s the picture takes to pass through white; the
sound there should be silence (the voice sits near −17 dBFS RMS). Line times come from
`timeline.json`, moved to the short; Whisper's word times are rougher, and it tends to start
the first word after a silence early.

| join | dip in the short (s) | sound in the dip, RMS / peak (dBFS) | line before ends | next line starts | Whisper: last word before, first word after |
|---|---|---|---|---|---|
| 1 | 13.56–13.96 | -112 / -84 | 13.22 | 13.96 | “data.” ends 13.06; “A” starts 13.86 |
| 2 | 32.82–33.22 | -111 / -82 | 32.68 | 33.22 | “$1051.” ends 32.14; “EIFN” starts 33.20 |
| 3 | 82.72–83.12 | -106 / -75 | 82.62 | 83.12 | “hold.” ends 82.44; “The” starts 82.44 |

| script → heard | note |
|---|---|
| none | |

Heard:

> The question, which experiment should the lab run next, when the steps cost anywhere from $1 to $300? One thing first. Every result here comes from synthetic functions, shaped like our network, not from lab data. A new alloy composition is first screened with CALFAD, a $1 phase calculation. Then it is atomized into powder for $300, printed as single tracks and pads, monitored for heat, and made into density cubes and tensile bars. One full pass through every step costs $1051. EIFN always buys whole passes. PKGFN, the partial knowledge gradient, prices each box separately and buys the one step expected to improve its recommendation most per dollar. Both start from the same 16 complete passes and get the same budget. 24 more passes worth. Watch the 48 seeds as the money is spent. PKGFN pulls ahead early. Its lead is largest at 16 passes, 1.9 times lower regret. At the full budget, it is still 1.5 times lower and better on 31 of 48 seeds. EIFN closes about a third of the gap by the end, though the interval runs from none of it to three quarters. The 25 seeds that finished first had suggested 60 percent. On all 48, that did not hold. The data are on Zenodo, and the code and write-ups are in pull, requests 381 and 468.
