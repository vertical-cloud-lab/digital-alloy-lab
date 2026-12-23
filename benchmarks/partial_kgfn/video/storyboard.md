# Storyboard: "Which experiment next?" (issues 343 and 464)

A narrated tour, 5 minutes 54 seconds, of the two benchmark campaigns on the lab's LPBF network: issue 343
([PR 381](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/381)) and issue 464
([PR 468](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/468)). It is for the lab
and for collaborators who know Bayesian optimization but not this work. Every result in it comes
from synthetic functions shaped like the network, not from lab data. Scene 0 says so, and a label
stays in the lower right corner from then on.

The finished videos are on the lab's YouTube channel, unlisted: the
[main video](https://www.youtube.com/watch?v=Jq9rzjOhwKQ) and the
[short version](https://www.youtube.com/watch?v=Nnsntk9Onf4). The uploaded files are
[`pkgfn_campaigns.mp4`](pkgfn_campaigns.mp4) (18.7 MB) and
[`pkgfn_campaigns_short.mp4`](pkgfn_campaigns_short.mp4) (4.9 MB), and their titles and
descriptions are in [`youtube.md`](youtube.md).

The narration is [`narration.json`](narration.json): the subtitle text, plus the spelling the
voice reads where it differs. Its times are in [`timeline.json`](timeline.json), and the
subtitles are [`subtitles.srt`](subtitles.srt): cues of at most two lines of 42 characters, broken
after punctuation where they can be, and not between a number and what it counts or inside a term
where any other break fits. Each cue starts with its first word, as Whisper hears it in the
narration ([`subtitle_align.py`](subtitle_align.py)). The pictures come from
[`render.py`](render.py), and the data from [`data/video_data.json`](data/video_data.json), which
[`data_prep.py`](data_prep.py) extracts from the committed runs with the analyses' own functions.
The checks are [`number_check.md`](number_check.md) and [`transcript_check.md`](transcript_check.md).
[`build.sh`](build.sh) rebuilds it all.

## Colors (the same for each method in every scene)

| what | color | where |
|---|---|---|
| pKGFN (a), aligned draws | blue `#257de0` | scenes 4 and 5, and pKGFN's single steps |
| pKGFN (d), median model | aqua `#00b894`, dashed | scene 4 |
| EIFN (a), aligned draws | orange `#f47230` | scenes 2, 4 and 5 (in scenes 4 and 5, EIFN is EIFN (a) with `sample_around_best`) |
| EIFN (d), median model | violet `#6a4ce2` | scene 2 |
| MAP GP (a standard fit, no SAAS prior) | gray `#8c8c8c` | scene 2 |
| MC pending points / fantasy models | green `#008a17` / magenta `#ee7fac` | scene 3 (dots by which arm the seed favors) |

The dataviz skill's validator checked each set that shares a chart for colorblind separation:
{orange, violet}, {blue, aqua, orange}, {green, magenta}, {blue, orange}. Every method is also
named in text next to its line, or in a legend, so color is never the only cue.

## Scenes

| # | time | chapter | what is shown | data |
|---|---|---|---|---|
| 0 | 0:00–0:18 | Title | The title, then the seven steps with their costs. A notice in the center says the results are synthetic functions, not lab data, then shrinks into the corner label. | costs: `pkgfn_lpbf.group_costs()` (the run files' `group_costs`) |
| 1 | 0:18–1:03 | 1. The problem | The network appears faint, and each box is outlined as it is named (CALPHAD $1, powder $300, tracks $100, pads $100, thermal $50, density $200, tensile $300). A brace marks "One full pass: $1,051". A model glyph appears in each box (schematic), and a dot runs downstream along the arrows. Then the goal (yield strength inside the process window) and a regret diagram. | costs, as above |
| 2 | 1:03–2:01 | 2. Carrying the uncertainty | A schematic labeled "Schematic, not data": one model per box, then 8 MCMC draws per box. The narration says issue 343 compared five ways to carry the draws, (a) to (e), and that two are shown. Option (a) is an orange thread that cycles through draw *i* in every box; option (d) keeps the violet median. Then section C's EIFN runs on the LPBF network (q = 1, 48 seeds): one thin line per seed, and thick geometric means for (a), (d) and the MAP GP, named at their ends. Result lines with intervals. The four-node result (no clear difference, with its interval) is in gray. The narration says these runs are scored by the best point tried, as the chart's title does. | `orc/results_followup` C (`c_lpbf`): `regret_best_observed`, paired at cost 42,040 (24 full evaluations) |
| 3 | 2:01–2:51 | 3. Batches | A schematic of experiments in three lanes, some still running at "now", and a "next pick?" slot. Two cards: MC pending points and fantasy models. Then the paired per-seed differences, pending minus fantasy (four-node Manu, EIFN, cost 2240): one dot per seed, with the 95% interval and the mean. The rows are q = 8 on seeds 0–47 (the first look), q = 8 on seeds 48–95 (the confirmation test, fixed before the results: not confirmed), q = 12 and q = 24. A bold line gives the LPBF result for q = 2, 4 and 8. | `followup_analyze`: `OLD`/`OLD2` (q = 8, seeds 0–47), `a_q8`, `b_qlarge`; LPBF numbers from `results_followup/summary.json` `C.batch` |
| 4 | 2:51–4:11 | 4. pKGFN against EIFN | The chain again. EIFN lights every box at once ($1,051 a pass). pKGFN lights one box at a time, and these are seed 21's real first choices. Then all 48 seeds over the full budget, each scored by its current best guess (the refined recommendation, so a line can rise as well as fall): thin per-seed lines, with the geometric means drawn left to right as the budget is spent. Markers at 16 (1.9×) and 24 (1.5×). Cards hold each budget's dot strip, interval, p and seed count. Bottom lines: how much of the lead EIFN closes (32% on average, interval from none to ¾, so whether it closes any is unclear); the 60% that the first 25 seeds suggested (the easier seeds, which overstated it); issue 343's own EIFN runs, against which the lead at 24 is 1.3× with an interval spanning 0 (by C's rule, the only score those runs have); and (d) level with (a) from 4 to 16 at ¼ of the compute (its dashed line is drawn in). | `orc/results_pkgfn` arms `pkgfn_long`, `pkgfn_d_long`, `eifn_sab`; `value_at` on a 0.05-pass grid; `lead_16_to_24` |
| 5 | 4:11–5:09 | 5. Where the money goes | Seed 21 replayed, all 360 steps, ending as the narration gives its count. Each box flashes when chosen, and shows its running spend and count. There is a step counter and the budget spent. A square appears for each composition the run screened (134), and the one it atomized turns blue. Beside it, seed 21's regret for pKGFN (a) and EIFN. Then the 48-run summary (6,044 of 6,100 stopped at CALPHAD), the knowledge gradient per dollar (CALPHAD 1.4×10⁻⁷ against atomization 6.5×10⁻⁹), and an honest end: EIFN ends lower on this seed, though pKGFN is better on 31 of 48. | the seed-21 run file (`history`, `records`, `spend`, `n_eval`); `results_pkgfn/summary.json` `spend`, `kg` |
| 6 | 5:09–5:45 | 6. What to use now | Two lists: what to use now (aligned SAAS draws and the SAAS prior; MC pending points with `sample_around_best`, fantasy models at 12 or more, on the four-node problem; pKGFN, at 5 to 21 times EIFN's compute, with (d) cheaper through 16 and (a) safer to 24), and what is still open (whether a rule that looks further ahead screens better; what real CALPHAD data are worth). | `MCMC_DIMENSION.md` recommendations 1, 3, 5 and 9, and its open questions |
| 7 | 5:45–5:54 | Data and code | The Zenodo concept DOI, the two PRs, the repository, how the video was made, and that the drawings marked Schematic are not data. | |

## The step-by-step campaign: which seed, and why

The rule takes the pKGFN (a) run whose share of spending by step type (CALPHAD, powder, tracks,
pads, thermal, density, tensile) is closest, by L1 distance, to the mean share over all 48 runs.
That run is **seed 21** (distance 0.049; the next are seeds 38, 36 and 22 at 0.052, 0.062 and
0.069). The rule looks only at how a run spends, not at how well it does. Seed 21's final refined
regret ranks 35th of 48 (7.0×10⁻³ against a median of 4.1×10⁻³), and on this seed EIFN ends lower
(3.9×10⁻³). The narration says so. The run's last step, a $300 tensile test, starts at 23.9
passes and ends at 24.2, so the counter ends at "24.2 of 24 passes". The regret curves, like the
tables, are read at 24, before that step.

## What is schematic

The model glyphs in scene 1, the draws and threads in scene 2, and the lanes in scene 3 are
drawings, labeled "Schematic" on screen. Everything else is plotted from the saved runs:
per-seed curves are the step functions the analyses use (`analyze.step_at`,
`pkgfn_analyze.value_at`), not smoothed. The vertical jitter of the dots in the strips is only
for legibility, from a fixed seed, and their horizontal positions are exact.

## Short version (89 s)

[`short_cut.py`](short_cut.py) cuts an 89-second version from the finished video. It adds no new
pictures or narration: it takes whole narration lines, so every frame and word in it passed the
main video's checks. It keeps four pieces:

| short | from | lines |
|---|---|---|
| 0:00–0:13 | scene 0 | the question, and the notice that the functions are synthetic |
| 0:13–0:33 | scene 1 | the seven steps, their costs, and a full pass at $1,051 |
| 0:33–1:21 | scene 4 | pKGFN against EIFN on 48 seeds: 1.9× 16 passes into the budget, 1.5× at 24, and whether EIFN closes the gap by the end (unclear) |
| 1:21–1:29 | scene 7 | where the data and code are |

It leaves out scenes 2, 3, 5 and 6, and scene 4's last three lines: the 60% that the first 25 seeds
suggested, the comparison with issue 343's own EIFN runs (1.3×, not significant), and the median
model. The pieces are joined by a 0.4 s dip through white (0.2 s out, 0.2 s in), like the main video's scene changes.
The sound is cut only in the pauses between lines, and the first and last frames of a piece are
held for the pauses at a cut.
Scene titles keep their numbers (1 and 4), which say where each piece sits in the full video. The
subtitles are [`subtitles_short.srt`](subtitles_short.srt), the main cues re-timed. Its transcript
check, with the sound measured in each dip, is [`transcript_check_short.md`](transcript_check_short.md).
