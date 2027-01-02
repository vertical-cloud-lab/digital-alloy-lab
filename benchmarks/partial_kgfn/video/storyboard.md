# Storyboard: "Which experiment next?" (issues 343 and 464)

A narrated tour, 6 minutes 21 seconds, of the two benchmark campaigns on the lab's LPBF network: issue 343
([PR 381](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/381)) and issue 464
([PR 468](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/468)). It is for the lab
and for collaborators who know Bayesian optimization but not this work. Every result in it comes
from synthetic test functions, most of them shaped like the network, not from lab data. Scene 0 says so, and a label
stays in the lower right corner from then on.

This is the second cut (December 28-29, 2026). It corrects the first from the
[audit at `645d0ad`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md)
and adds PR 468's powder-reuse runs ([`orc/results_reuse/`](../orc/results_reuse/tables.md)), and then
from two separate checks of every claim against both; "Second cut" below lists what changed. The finished videos are on the lab's YouTube channel, unlisted: the
[main video](https://www.youtube.com/watch?v=coy_1guXIWY) and the [short version](https://www.youtube.com/watch?v=1hd9apD092M). The uploaded files are
[`pkgfn_campaigns.mp4`](pkgfn_campaigns.mp4) (21.4 MB) and
[`pkgfn_campaigns_short.mp4`](pkgfn_campaigns_short.mp4) (6.8 MB), and their titles and
descriptions are in [`youtube.md`](youtube.md). The first cut's
[main video](https://www.youtube.com/watch?v=Jq9rzjOhwKQ) and
[short version](https://www.youtube.com/watch?v=Nnsntk9Onf4) stay up as they were, and their files
are in this folder's git history (commit `79be2767`).

The narration is [`narration.json`](narration.json): the subtitle text, plus the spelling the
voice reads where it differs. Its times are in [`timeline.json`](timeline.json), and the
subtitles are [`subtitles.srt`](subtitles.srt): cues of at most two lines of 42 characters, broken
after punctuation where they can be, and not between a number and what it counts or inside a term
where any other break fits. Each cue starts with its first word, as Whisper hears it in the
narration ([`subtitle_align.py`](subtitle_align.py)). The pictures come from
[`render.py`](render.py), and the data from [`data/video_data.json`](data/video_data.json), which
[`data_prep.py`](data_prep.py) extracts from the committed runs with the analyses' own functions.
The checks are [`number_check.md`](number_check.md), [`transcript_check.md`](transcript_check.md) and
[`frame_check.md`](frame_check.md).
[`build.sh`](build.sh) rebuilds it all.

## Colors (the same for each method in every scene)

| what | color | where |
|---|---|---|
| pKGFN (a), aligned draws | blue `#257de0` | scenes 4 and 5, and pKGFN's single steps |
| pKGFN (d), median model | aqua `#00b894`, dashed | scene 4 |
| EIFN (a), aligned draws | orange `#f47230` | scenes 2, 4 and 5 (in scenes 4 and 5 it is EIFN (a) with `sample_around_best`, which makes a new powder every pass: "EIFN, new powder") |
| EIFN that reuses its 16 starting powders ($750 a pass) | red `#ec4647` | scene 4 ("EIFN, reuse") |
| random search, whole passes | dark gray `#555555`, dotted | scene 4 (a reference line, labeled on the chart) |
| EIFN (d), median model | violet `#6a4ce2` | scene 2 |
| MAP GP (a single best-fit model, BoTorch's current default priors) | gray `#8c8c8c` | scene 2 |
| MC pending points / fantasy models | green `#008a17` / magenta `#ee7fac` | scene 3 (dots by which arm the seed favors) |

The dataviz skill's validator checked each set that shares a chart for colorblind separation:
{orange, violet}, {green, magenta}, {blue, orange}, and in scene 4 {blue, orange} and then {blue,
aqua, red} (worst pair, red and aqua, 10.2 for deuteranopes; 23.0 for normal vision). Red and orange
fail the normal-vision floor side by side (9.4), so new-powder EIFN is dimmed to a pale line, with a
dimmed legend entry, while reuse-only EIFN is drawn. Random search is a deliberately neutral
reference: gray fails only the chroma check, which asks a series color not to read as gray, and
with it in the set every pair still passes (worst 9.9). Every method is also named in text next to
its line, or in a legend, so color is never the only cue.

## Scenes

| # | time | chapter | what is shown | data |
|---|---|---|---|---|
| 0 | 0:00–0:16 | Title | The title, then the seven steps with their costs. A notice in the center says the results are synthetic test functions, not lab data, then shrinks into the corner label. | costs: `pkgfn_lpbf.group_costs()` (the run files' `group_costs`) |
| 1 | 0:16–1:00 | 1. The problem | The network appears faint, and each box is outlined as it is named (CALPHAD $1, powder $300, tracks $100, pads $100, thermal $50, density $200, tensile $300). A brace marks "One full pass: $1,051". A model glyph appears in each box, with a "Schematic" tag, and a dot runs downstream along the arrows. Then the goal (yield strength inside the process window) and a regret diagram. | costs, as above |
| 2 | 1:00–2:06 | 2. Carrying the uncertainty | A schematic labeled "Schematic, not data": one model per box, then 8 MCMC draws per box. The narration says issue 343 compared five ways to carry the draws, (a) to (e), and that two are shown. Option (a) is an orange thread that cycles through draw *i* in every box; option (d) keeps the violet median. Then section C's EIFN runs on the LPBF network (q = 1, 48 seeds): one thin line per seed, and thick geometric means for (a), (d) and the MAP GP, named at their ends. The MAP GP is the audit's rerun with BoTorch's current default priors (48 seeds, same design and budget); the first cut drew the pre-0.12 priors and said 4.9×. Result lines with intervals: (a) against (d) 1.6×; under it, in gray, the same pair on the model's own best guess, the score a lab can act on (1.4× over the last third, p = 0.08, not significant, as the narration says); against the MAP GP 2.5× (the audit's interval). The four-node result (no clear difference, with its interval) is in gray. The narration says these runs are scored by the true value of the best point tried, as the chart's title does. | `orc/results_followup` C (`c_lpbf`): `regret_best_observed`, paired at cost 42,040 (24 full evaluations); the MAP GP from `audit/map_rerun_raw/lpbf/eifn/q1/pending_map_dimscaled_seed*.json` at `645d0ad`, read from git |
| 3 | 2:06–2:56 | 3. Batches | A schematic of experiments in three lanes, some still running at "now", and a "next pick?" slot. Two cards: MC pending points and fantasy models. Then the paired per-seed differences, pending minus fantasy (four-node Manu, EIFN, cost 2240): one dot per seed, with the 95% interval and the mean. The rows are q = 8 on seeds 0–47 (the first look), q = 8 on seeds 48–95 (the confirmation test, fixed before the results: not confirmed), q = 12 and q = 24, with the seeds that favor fantasy models (27 and 37 of 48). A bold line gives the LPBF result for q = 2, 4 and 8. | `followup_analyze`: `OLD`/`OLD2` (q = 8, seeds 0–47), `a_q8`, `b_qlarge`; LPBF numbers from `results_followup/summary.json` `C.batch` |
| 4 | 2:56–4:42 | 4. pKGFN against EIFN | The chain again. EIFN lights every box at once ($1,051 a pass, with a new powder). pKGFN lights one box at a time, and these are seed 21's real first choices. Then all 48 seeds over the full budget, each scored by its current best guess (the refined recommendation, so a line can rise as well as fall): thin per-seed lines, with the geometric means drawn left to right as the budget is spent, and random search as a dotted reference that barely improves. A legend on the right, and one card under it that steps through the comparisons as they are spoken: its dot strip, interval, p and seed count. First against new-powder EIFN: clear from about 12 passes on, near its peak at 16 (1.9×), and 1.5× at 24 (shown as 1.54×, so that it reads level with the 1.55× against reuse-only EIFN that replaces it there), with a gray line saying that over the first 5 passes C's rule puts EIFN ahead, issue 343's own EIFN runs at 1.3× (p = 0.21, by C's rule, the only score those runs have), and the qualifier that pKGFN searched 16 candidates per group. pKGFN measures the melt pool far more often: 172 measurements to EIFN's 40, since a full pass costs about as much as 10 single tracks. Then new-powder EIFN dims and EIFN that reuses its 16 starting powders ($750 a pass) is drawn: level at 16, 1.55× lower at 24, and over 12 to 24 (the test fixed in advance, shaded) 1.35×, p = 0.04; by C's rule 1.25×, p = 0.13, not significant, and against PR 468's EIFN that may also make a new powder 1.36×, p = 0.06, borderline (its interval just excludes 0). The takeaway: on this network, where powder barely matters, much of the lead came from not remaking powder (over 12 to 24, 1.73× against new-powder EIFN, 1.35× against reuse-only), and partial evaluations add a smaller, late gain. Last, (d)'s dashed line (47 seeds at 24): level with reuse-only EIFN, in ¼ of (a)'s time on ½ its cores. | `orc/results_pkgfn` arms `pkgfn_long`, `pkgfn_d_long`, `eifn_sab`; `orc/results_reuse` (`reuse_analyze.arms`) arms `reuse` and `random`; `value_at` on a 0.05-pass grid; `lead_16_to_24`; `reuse_analyze.band` |
| 5 | 4:42–5:37 | 5. Where the money goes | Seed 21 replayed, all 360 steps, ending as the narration gives its count. Each box flashes when chosen, and shows its running spend and count. There is a step counter and the budget spent (at the end, "24.2 of 24 passes · scored at 24"). A square appears for each composition the run screened (134), and the one it atomized turns blue. Beside it, seed 21's regret for pKGFN (a) and EIFN. Then the 48-run summary (6,044 of 6,100 stopped at CALPHAD; 97–99% with a full candidate search, a rough estimate), why that is right here (a block headed "All 48 runs": the best starting powder, with the process re-tuned, leaves at most 0.4×10⁻³ of regret, against geometric means of 3.5×10⁻³ and 5.4×10⁻³ at 24 for pKGFN and EIFN), so reusing powder looks free here, which may not hold for real alloys; and an honest end: EIFN ends lower on this seed, though pKGFN is better on 31 of 48. | the seed-21 run file (`history`, `records`, `spend`, `n_eval`); `results_pkgfn/summary.json` `spend`; `audit/check_powder_value.json` at `645d0ad`; `results_reuse/summary.json` `geo` |
| 6 | 5:37–6:12 | 6. What to use now | Two lists: what to use now (aligned SAAS draws and the full SAAS fit, on the LPBF network; MC pending points with `sample_around_best`, fantasy models at 12 or more, on the four-node problem; on the LPBF network, reuse powder, and pKGFN (a) adds a smaller, late gain at about 10 times reuse-only EIFN's running time, on 2 cores to its 1), and what is still open (whether screening and new powders pay off where composition matters, as with real alloys; whether a fuller candidate search changes pKGFN's lead). | `MCMC_DIMENSION.md` recommendations 1, 2, 3, 5 and 9, and its open questions; `orc/RESULTS.md` compute |
| 7 | 6:12–6:21 | Data and code | The Zenodo concept DOI, the two PRs, the repository, the audit's commit (`645d0ad`, which holds scene 2's MAP runs), how the video was made, and that the drawings marked Schematic are not data. | |

## The step-by-step campaign: which seed, and why

The rule takes the pKGFN (a) run whose share of spending by step type (CALPHAD, powder, tracks,
pads, thermal, density, tensile) is closest, by L1 distance, to the mean share over all 48 runs.
That run is **seed 21** (distance 0.049; the next are seeds 38, 36 and 22 at 0.052, 0.062 and
0.069). The rule looks only at how a run spends, not at how well it does. Seed 21's final refined
regret ranks 35th of 48 (7.0×10⁻³ against a median of 4.1×10⁻³), and on this seed EIFN ends lower
(3.9×10⁻³). The narration says so. The run's last step, a $300 tensile test, starts at 23.9
passes and ends at 24.2, so the counter ends at "24.2 of 24 passes · scored at 24": the regret
curves, like the tables, are read at 24, before that step.

## What is schematic

The model glyphs in scene 1, the draws and threads in scene 2, and the lanes in scene 3 are
drawings, labeled "Schematic" on screen. Everything else is plotted from the saved runs:
per-seed curves are the step functions the analyses use (`analyze.step_at`,
`pkgfn_analyze.value_at`), not smoothed. The vertical jitter of the dots in the strips is only
for legibility, from a fixed seed, and their horizontal positions are exact.

## Short version (1:49)

[`short_cut.py`](short_cut.py) cuts a 109-second version from the finished video. It adds no new
pictures or narration: it takes whole narration lines, so every frame and word in it passed the
main video's checks. It keeps three pieces:

| short | from | lines |
|---|---|---|
| 0:00–0:15 | scene 0 | the question, and the notice that the functions are synthetic |
| 0:15–1:04 | scene 4 | how the two methods buy experiments, the same start and budget, random search, pKGFN's lead over new-powder EIFN (1.9× at 16, 1.5× at 24), and over issue 343's own EIFN runs (1.3×, not significant) |
| 1:04–1:49 | scene 4 | EIFN that reuses powder (level at 16, about 1.5× at 24, 1.35× over 12–24 with p = 0.04, not significant by C's rule, borderline against EIFN that may also make new powder), and the takeaway, with its reason: powder barely matters on this network |

It leaves out scenes 1, 2, 3, 5, 6 and 7, and two lines of scene 4: the melt-pool count and the
median model. The full-budget line (1.5× at 24 against new-powder EIFN) is in, so that the reuse
result's 1.5× at 24 is not read as the lead shrinking, and so is issue 343's own EIFN runs (1.3×,
not significant), since the audit asks for both EIFN arms wherever the 1.5× is quoted. To keep it
near 1:45, it ends on the takeaway, and the data and code links are in its description rather than
on an end card. The pieces are joined by a 0.4 s dip through white (0.2 s out, 0.2 s in), like the
main video's scene changes, and the last fades out to white.
The sound is cut only in the pauses between lines, and the first and last frames of a piece are
held for the pauses at a cut.
Scene titles keep their numbers (4), which say where each piece sits in the full video. The
subtitles are [`subtitles_short.srt`](subtitles_short.srt), the main cues re-timed. Its transcript
check, with the sound measured in each dip, is [`transcript_check_short.md`](transcript_check_short.md).

## Second cut (December 2026): what changed

- **Scene 2.** The MAP GP is the audit's rerun with BoTorch's current default priors: (a) is 2.5×
  lower, not 4.9× (that was against the pre-0.12 priors, audit finding 4). The narration says the
  runs are scored by the true value of the best point, which only a benchmark knows.
- **Scene 4.** EIFN that reuses its 16 starting powders and random search are drawn from PR 468's
  runs. The lead over new-powder EIFN (1.9× at 16, 1.5× at 24) now sits next to issue 343's own
  EIFN runs (1.3×, p = 0.21), with the qualifier that pKGFN searched 16 candidates per group. The
  closing-the-gap lines (32%, and the 60% early look) are cut. Against reuse-only EIFN, the main
  test (12–24, fixed in advance) gives 1.35×, p = 0.04, and 1.25× by C's rule (not significant);
  the median model only matches reuse-only EIFN.
- **Scene 5.** The knowledge-gradient comparison ("a screen wins per dollar, 21× over") is replaced
  by why stopping at CALPHAD is right on these functions, and that this makes reusing powder look
  free, which may not hold for real alloys. The 99% gets its full-search range, 97–99%.
- **Scene 6.** "Keep the full SAAS fit"; on the LPBF network, reuse powder, with partial evaluations
  adding a smaller, late gain at about 10× the running time; the open questions are a problem where
  composition matters and a fuller candidate search.
- **After a fresh check of every claim** against the audit and the reuse tables (a separate review,
  December 29): scene 2 adds that on the model's own best guess, the score a lab can act on, (a)'s gap
  to (d) is 1.4× over the last third and not significant (audit finding 10). In scene 4 the lead is
  "near its peak" at 16 (at every integer budget the largest mean lead is at 19, 2.1×; 16 is the
  largest of the tabulated budgets), a gray line says that over the first 5 passes C's rule puts EIFN
  ahead (audit finding 5), the melt-pool count is said as a fact rather than as the cause of the lead
  (reuse-only EIFN, with 49 measurements, is level with pKGFN at 16), PR 468's EIFN that may also make
  a new powder is given next to the main test (1.36×, p = 0.06), the takeaway shows its numbers and its
  reason, and (d)'s ¼ and ½ are of (a)'s time and cores. Scene 3 shows the seed counts at q = 12 and
  24 (27 and 37 of 48), scene 5 says the best starting powder's regret is with the process re-tuned,
  scene 6 gives the running time with the cores it ran on, scene 7 adds the audit's commit, scene 1's
  drawings are tagged "Schematic", and the corner label reads "Synthetic test functions, not lab
  data", which is also true of the four-node test problem.
- **After a second, separate check** (December 29): the short adds issue 343's own EIFN runs (1.3×,
  not significant) next to the 1.5×, and ends on the takeaway. Scene 5's regret block is headed "All
  48 runs" and its pKGFN and EIFN rows say geometric mean, since it sat beside seed 21's chart, where
  EIFN ends lower; its counter ends "scored at 24". The comparison with EIFN that may also make a new
  powder is called borderline rather than not significant (its interval just excludes 0, p = 0.06).
  The marker and card at 24 against new-powder EIFN show 1.54×, so that the switch to reuse-only
  EIFN's 1.55× there doesn't read as the lead growing. Scene 6's first item says it is for the LPBF
  network. The YouTube text says the powder result is for this network, where powder barely matters,
  and that the MAP model is compared with the full SAAS fit.
- **The short version** has the same corrections and the powder-reuse result, at 1:49.
