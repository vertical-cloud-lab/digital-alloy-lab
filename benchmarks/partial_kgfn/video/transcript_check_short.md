# Transcript check of the short version

`pkgfn_campaigns_short.mp4` (88.7 s), transcribed one piece at a time by faster-whisper small.en (int8,
beam 5, word times), against the subtitle text of the lines it keeps, normalized as in
[`transcript_check.md`](transcript_check.md). Written by [`short_cut.py`](short_cut.py) `check`.

**216 of 216 script words heard as written (100.0%); 0 difference(s) not explained in the note column.**

The sound at each join. The dip is the 0.4 s the picture takes to pass through white; the
sound there should be silence (the voice sits near −17 dBFS RMS). Line times come from
`timeline.json`, moved to the short; Whisper's word times are rougher, and it tends to start
the first word after a silence early.

| join | dip in the short (s) | sound in the dip, RMS / peak (dBFS) | line before ends | next line starts | Whisper: last word before, first word after |
|---|---|---|---|---|---|
| 1 | 13.70–14.10 | -240 / -240 | 13.19 | 14.28 | “data.” ends 13.00; “A” starts 13.90 |
| 2 | 33.33–33.73 | -240 / -240 | 33.00 | 33.93 | “,051.” ends 32.50; “EIFN” starts 33.53 |
| 3 | 81.27–81.67 | -240 / -240 | 80.94 | 81.85 | “quarters.” ends 80.61; “The” starts 81.47 |

Sound and picture against the main video at the same moment, 1 s into each piece's
voice and 1 s before its end:

| piece | short (s) | main (s) | sound offset (ms) | picture: best-matching main frame | mean difference there (of 255) |
|---|---|---|---|---|---|
| 1 | 1.30 | 4.57 | +0 | same frame | 0.0 |
| 1 | 12.40 | 15.67 | +0 | same frame | 0.1 |
| 2 | 15.10 | 24.13 | +0 | same frame | 0.1 |
| 2 | 32.23 | 41.27 | +0 | same frame | 0.1 |
| 3 | 34.73 | 174.73 | +0 | same frame | 0.2 |
| 3 | 80.17 | 220.17 | +0 | same frame | 0.2 |
| 4 | 82.67 | 344.77 | +0 | same frame | 0.0 |
| 4 | 87.70 | 349.80 | +0 | same frame | 0.1 |

**0 of 8 checks out of step** (more than 25 ms of sound, or more than one
frame of picture: a cut lands on the frame nearest its time, so one frame either way is expected).

| script → heard | note |
|---|---|
| none | |

Heard:

> The question, which experiment should the lab run next, when the steps cost anywhere from $1 to $300? One thing first. Every result here comes from synthetic functions, shaped like our network, not from lab data. A new alloy composition is first screened with CALFAD, a $1 phase calculation. Then it is atomized into powder for $300, printed as single tracks and pads, monitored for heat, and made into density cubes and tensile bars. One full pass through every step costs $1,051. EIFN always buys whole passes. PKGFN, the partial knowledge gradient, prices each box separately and buys the one step expected to improve its recommendation, most per dollar. Both start from the same 16 complete passes and get the same budget, 24 more passes worth. Watch the 48 seeds as the money is spent, each scored by its current best guess. PKGFN pulls ahead early. Its lead is largest 16 passes into the budget, 1.9 times lower regret. At the full budget, it is still 1.5 times lower, and better on 31 of 48 seeds. Whether EIFN closes the gap by the end is unclear, a third on average, anywhere from none of it to three quarters. The data are on Zenodo, and the code and write-ups are in pull, requests 381 and 468.
