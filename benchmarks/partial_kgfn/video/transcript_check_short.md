# Transcript check of the short version

`pkgfn_campaigns_short.mp4` (84.9 s), transcribed in one pass by faster-whisper small.en (int8, beam 5,
word times), against the subtitle text of the lines it keeps, normalized as in
[`transcript_check.md`](transcript_check.md). Written by [`short_cut.py`](short_cut.py) `check`.

**207 of 207 script words heard as written (100.0%); 0 difference(s) not explained in the note column.**

The sound at each join. The dip is the 0.4 s the picture takes to pass through white; the
sound there should be silence (the voice sits near −17 dBFS RMS). Line times come from
`timeline.json`, moved to the short; Whisper's word times are rougher, and it tends to start
the first word after a silence early.

| join | dip in the short (s) | sound in the dip, RMS / peak (dBFS) | line before ends | next line starts | Whisper: last word before, first word after |
|---|---|---|---|---|---|
| 1 | 13.56–13.96 | -112 / -84 | 13.22 | 13.96 | “data.” ends 13.06; “A” starts 13.86 |
| 2 | 32.82–33.22 | -139 / -116 | 32.68 | 33.22 | “,051.” ends 32.46; “EIFN” starts 33.24 |
| 3 | 77.67–78.07 | -120 / -92 | 77.53 | 78.07 | “quarters.” ends 77.20; “The” starts 77.94 |

Sound and picture against the main video at the same moment, 1 s into each piece's
voice and 1 s before its end:

| piece | short (s) | main (s) | sound offset (ms) | picture: best-matching main frame | mean difference there (of 255) |
|---|---|---|---|---|---|
| 1 | 1.30 | 4.54 | +0 | same frame | 0.0 |
| 1 | 12.46 | 15.70 | +0 | same frame | 0.0 |
| 2 | 14.76 | 24.12 | +0 | same frame | 0.0 |
| 2 | 31.92 | 41.27 | +0 | same frame | 0.0 |
| 3 | 34.02 | 174.73 | +0 | same frame | 0.0 |
| 3 | 76.77 | 217.48 | +0 | same frame | 0.0 |
| 4 | 78.87 | 338.64 | +0 | same frame | 0.0 |
| 4 | 83.92 | 343.69 | +15 | same frame | 0.0 |

**0 of 8 checks out of step** (more than 25 ms of sound, or more than one
frame of picture: a cut lands on the frame nearest its time, so one frame either way is expected).

| script → heard | note |
|---|---|
| none | |

Heard:

> The question, which experiment should the lab run next, when the steps cost anywhere from $1 to $300? One thing first. Every result here comes from synthetic functions, shaped like our network, not from lab data. A new alloy composition is first screened with CALFAD, a $1 phase calculation. Then it is atomized into powder for $300, printed as single tracks and pads, monitored for heat, and made into density cubes and tensile bars. $1 full pass through every step costs $1,051. EIFN always buys whole passes. PKGFN, the Partial Knowledge Gradient, prices each box separately and buys the one step expected to improve its recommendation, most per dollar. Both start from the same 16 complete passes and get the same budget, 24 more passes worth. Watch the 48 seeds as the money is spent. PKGFN pulls ahead early. Its lead is largest at 16 passes, 1.9 times lower regret. At the full budget, it is still 1.5 times lower and better on 31 of 48 seeds. Whether EIFN closes the gap by the end is unclear, a third on average, anywhere from none of it to three quarters. The data are on Zenodo, and the code and write-ups are in pull, requests 381 and 468.
