# Frame check

Written by [`frame_check.py`](frame_check.py). Every text the renderer draws, in a frame every 0.2 s of every scene (outside the white dips at scene changes), checked against the 1920x1080 frame and against every other text drawn in the same frame. Line boxes include the font's full ascent and descent, so lines stacked at body spacing can touch by a few pixels with their letters apart: those (at most 8 px, one line above the other) are listed as "line boxes touch" and were looked at on stills. Two texts side by side on one line with less than 20 px between them count as "too close", and as a problem.

**0 overlap(s) or text(s) off the frame.**

| scene | length (s) | frames checked | texts off the frame | overlaps or too close | line boxes touch |
|---|---|---|---|---|---|
| s0 | 16.1 | 79 | 0 | 0 | 0 |
| s1 | 44.8 | 223 | 0 | 0 | 0 |
| s2 | 65.3 | 325 | 0 | 0 | 1 |
| s3 | 50.2 | 250 | 0 | 0 | 0 |
| s4 | 106.4 | 531 | 0 | 0 | 23 |
| s5 | 54.9 | 273 | 0 | 0 | 4 |
| s6 | 34.3 | 170 | 0 | 0 | 0 |
| s7 | 9.1 | 44 | 0 | 0 | 0 |

Every pair flagged, with the time range in the scene (s) and the largest vertical overlap (px; for "too close", the smallest gap between them):

| scene | time in scene (s) | kind | px | text | text |
|---|---|---|---|---|---|
| s2 | 41.2–65.0 | line boxes touch | 4 | (d) median | MAP GP, / current priors |
| s4 | 18.8–106.2 | line boxes touch | 3 | 8 | Budget spent, in full passes |
| s4 | 18.8–106.2 | line boxes touch | 3 | 16 | Budget spent, in full passes |
| s4 | 18.8–106.2 | line boxes touch | 6 | EIFN, new powder | pKGFN (a) |
| s4 | 33.6–37.6 | line boxes touch | 3 | At 16 passes: 1.9× lower | than EIFN, new powder |
| s4 | 33.6–37.6 | line boxes touch | 5 | p < 0.001 · better on 31 of 48 | −0.28 [−0.43, −0.13] log10 |
| s4 | 34.8–58.0 | line boxes touch | 4 | First 5 passes: by a simpler pick of the best guess, EIFN leads | With pKGFN's 16-candidate search; a fuller search is untested |
| s4 | 38.0–58.0 | line boxes touch | 3 | At 24 passes: 1.54× lower | than EIFN, new powder |
| s4 | 38.0–58.0 | line boxes touch | 5 | p = 0.015 · better on 31 of 48 | −0.19 [−0.34, −0.05] log10 |
| s4 | 43.6–58.0 | line boxes touch | 4 | Issue 343's own EIFN runs, on its score: 1.3× at 24, p = 0.21 | With pKGFN's 16-candidate search; a fuller search is untested |
| s4 | 49.8–58.0 | line boxes touch | 4 | Issue 343's own EIFN runs, on its score: 1.3× at 24, p = 0.21 | Melt-pool measurements by 24 passes (median): pKGFN 172, EIFN 40 |
| s4 | 52.8–58.0 | line boxes touch | 4 | Melt-pool measurements by 24 passes (median): pKGFN 172, EIFN 40 | One full pass (\1,051) costs about as much as 10 single tracks (\100) |
| s4 | 61.4–106.2 | line boxes touch | 6 | EIFN, new powder | EIFN, reuse |
| s4 | 67.4–70.4 | line boxes touch | 3 | At 16 passes: level | with EIFN, reuse |
| s4 | 67.4–70.4 | line boxes touch | 5 | p = 0.27 · better on 25 of 48 | −0.09 [−0.26, +0.05] log10 |
| s4 | 70.8–74.4 | line boxes touch | 3 | At 24 passes: 1.55× lower | than EIFN, reuse |
| s4 | 70.8–74.4 | line boxes touch | 5 | p = 0.02 · better on 30 of 48 | −0.19 [−0.36, −0.03] log10 |
| s4 | 75.0–106.2 | line boxes touch | 3 | Passes 12–24: 1.35× lower | than EIFN, reuse (main test) |
| s4 | 75.0–106.2 | line boxes touch | 5 | p = 0.04 · better on 28 of 48 | −0.13 [−0.26, −0.01] log10 |
| s4 | 86.8–106.2 | line boxes touch | 4 | EIFN that may also make new powder: 1.36×, p = 0.06, borderline | Simpler pick of the best guess: 1.25×, p = 0.13, not significant |
| s4 | 91.4–106.2 | line boxes touch | 4 | EIFN that may also make new powder: 1.36×, p = 0.06, borderline | Much of the lead came from not remaking powder (12–24: 1.73× → 1.35×) |
| s4 | 97.8–106.2 | line boxes touch | 4 | Much of the lead came from not remaking powder (12–24: 1.73× → 1.35×) | Partial evaluations add a smaller gain, late in the budget |
| s4 | 102.0–106.2 | line boxes touch | 6 | EIFN, reuse | pKGFN (d), 47 seeds at 24 |
| s4 | 102.0–106.2 | line boxes touch | 4 | Partial evaluations add a smaller gain, late in the budget | pKGFN (d), ¼ of (a)'s time on ½ its cores: level with EIFN, reuse |
| s5 | 0.2–54.6 | line boxes touch | 3 | 0 | Regret by budget spent, in passes |
| s5 | 0.2–54.6 | line boxes touch | 3 | 8 | Regret by budget spent, in passes |
| s5 | 0.2–54.6 | line boxes touch | 3 | 16 | Regret by budget spent, in passes |
| s5 | 0.2–54.6 | line boxes touch | 3 | 24 | Regret by budget spent, in passes |

## Visual check, from the finished files

Frames were cut from the finished `pkgfn_campaigns.mp4` with ffmpeg: one every 4 s from 1 s
(96 frames), one 0.6 s either side of each of the 7 scene changes, and the last frame, 111 in all,
looked at as 3x3 contact sheets and, where anything looked close, at full size. After each fix
below, the frames of the scenes it touched were cut again from the new file and looked at. The
short version was checked the same way: one frame every 4 s from 1 s, one 0.3 s either side of each
of its 2 joins, and two in its closing fade (34 frames).

- No text overlaps another text, a curve or a box, and no text is cut off at the frame's edges.
- Problems found and fixed (December 29):
  - Scene 5: the gray line under the 99% ("97–99% with a full search (rough estimate)") ran into
    the regret panel's 10⁻³ tick label and was on screen for only about a second. It now reads
    "Roughly 97–99% with a full search", ends well left of the panel, and comes in 1.2 s after the
    99% (about 7 s on screen). The composition grid now fades out before the 48-run summary fades
    in, instead of crossfading in place.
  - Scene 4: the card's outline stayed about 0.35 s after its text had faded, an empty box that
    showed in the short just after its second join. The box now fades with its text.
  - Scene 5: the label "best starting powder, re-tuned" ended 1 px from its value "≤ 0.4". The
    automated check above missed it (it counted only overlaps of more than 2 px), so it now also
    flags two texts side by side with less than 20 px between them. The label now reads "best
    starting powder, tuned".
  - The short's second join: the notes and card of the first part of scene 4 (issue 343's runs,
    the melt-pool counts) were still fading out for about 0.7 s after the dip, though the short
    leaves those lines out. In the main video they now fade as the line before ends, and the short's
    piece starts 0.1 s later in the main video, after they are gone.
- After the second claims review, scenes 4 to 6 were rendered again (scenes 0 to 3 and 7 are the
  same files) and their frames, and every frame of the new short, were cut and looked at: the new
  texts (scene 4's 1.54× and "borderline", scene 5's "All 48 runs" block and "scored at 24", scene
  6's "(LPBF network)") fit, touch nothing, and the short's new ending fades out on the takeaway.
