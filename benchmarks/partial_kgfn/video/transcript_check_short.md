# Transcript check of the short version

`pkgfn_campaigns_short.mp4` (108.1 s), transcribed one piece at a time by faster-whisper small.en (int8,
beam 5, word times), against the subtitle text of the lines it keeps, normalized as in
[`transcript_check.md`](transcript_check.md). Written by [`short_cut.py`](short_cut.py) `check`.

**270 of 271 script words heard as written (99.6%); 0 difference(s) not explained in the note column.**

The sound at each join. The dip is the 0.4 s the picture takes to pass through white; the
sound there should be silence (the voice sits near −17 dBFS RMS). Line times come from
`timeline.json`, moved to the short; Whisper's word times are rougher, and it tends to start
the first word after a silence early.

| join | dip in the short (s) | sound in the dip, RMS / peak (dBFS) | line before ends | next line starts | Whisper: last word before, first word after |
|---|---|---|---|---|---|
| 1 | 14.83–15.23 | -240 / -240 | 14.30 | 15.42 | “data.” ends 14.10; “EIFN” starts 15.03 |
| 2 | 58.00–58.40 | -240 / -240 | 57.69 | 58.60 | “seeds.” ends 57.39; “But” starts 58.20 |
| 3 | 100.63–101.03 | -240 / -240 | 100.32 | 101.23 | “budget.” ends 100.10; “The” starts 100.83 |

Sound and picture against the main video at the same moment, 1 s into each piece's
voice and 1 s before its end:

| piece | short (s) | main (s) | sound offset (ms) | picture: best-matching main frame | mean difference there (of 255) |
|---|---|---|---|---|---|
| 1 | 1.30 | 1.30 | +0 | same frame | 0.0 |
| 1 | 13.53 | 13.53 | +0 | same frame | 0.0 |
| 2 | 16.23 | 177.73 | +0 | same frame | 0.1 |
| 2 | 56.90 | 218.40 | +0 | same frame | 0.2 |
| 3 | 59.40 | 235.63 | +0 | same frame | 0.2 |
| 3 | 99.53 | 275.77 | +0 | same frame | 0.2 |
| 4 | 102.03 | 372.33 | +0 | same frame | 0.0 |
| 4 | 107.07 | 377.37 | +0 | same frame | 0.1 |

**0 of 8 checks out of step** (more than 25 ms of sound, or more than one
frame of picture: a cut lands on the frame nearest its time, so one frame either way is expected).

| script → heard | note |
|---|---|
| a → ∅ | the voice says the short “a” of “for a new powder” (it is in the line's phonemes, and Whisper medium.en hears it at 1.52–1.60 s into the line); small.en leaves it out |

Heard:

> The question, which experiment should the lab run next, when the steps cost anywhere from $1 to $300? One thing first, every result here comes from synthetic test functions, most of them shaped like our network, not from lab data. EIFN buys whole passes, each with a new powder. PKGFN, the partial knowledge gradient, prices each box and buys the one step expected to improve its best guess most per dollar. Both start from the same 16 complete passes and get the same budget, 24 more passes worth. Watch the 48 seeds as the money is spent, each scored by its current best guess. Random search, dotted barely improves. Against this EIFN, PKGFN's lead is clear from about 12 passes on and near its peak 16 passes in, 1.9 times lower regret. At the full budget it is 1.5 times, better on 31 of 48 seeds. But EIFN paid for new powder every pass. Let it reuse its 16 starting powders at $750 a pass, and the two are level at 16 passes. Then it stops improving, and by 24, PKGFN is about 1.5 times lower. Over 12 to 24 passes, the test fixed in advance gives 1.35 times, P equals 0.04. With a simpler way of picking the best guess, or against an EIFN that may also make new powder, it is not significant. So, on this network, where powder barely matters, much of PKGFN's lead came from not remaking it. Partial evaluations add a smaller gain, late in the budget. The data are on Zenodo, and the code and write-ups are in pull, requests 381 and 468.
