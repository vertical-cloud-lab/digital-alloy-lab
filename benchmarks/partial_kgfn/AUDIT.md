# Audit of the BOFN benchmark code and conclusions (issues 343 and 464)

State audited: `c070ecab` (PR 468's branch, stacked on PR 381). Asked for in
[issue 464](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/464): find what is
wrong, not confirm what is written. Nothing under audit was changed; everything the audit made is
in [`audit/`](audit/). Runs were on a GitHub runner (4 cores, 2026-12-25), with the package
versions of ORC's `pip_freeze.txt` (torch 2.15.0, BoTorch 0.17.2, GPyTorch 1.15.2, Pyro 1.9.2). No
ORC jobs.

Each finding is marked **confirmed** (reproduced by a script or test here, after an attempt to
disprove it), **likely** (the evidence points one way, but the run that would settle it did not
fit on the runner) or **unverified** (an estimate or a reading that still needs its check).
"Published" means the text and tables at `c070ecab`: `MCMC_DIMENSION.md`, `orc/RESULTS.md`, the
PR 381 and PR 468 descriptions and `video/narration.json`. d is a paired difference in log10
regret over seeds, mean [95% bootstrap interval], with a sign-flip p; "1.5x" is a ratio of
geometric means, as in the published tables.

## Verdict

No published number was found miscomputed. Every table of issues 343 and 464 recomputes from the
raw per-seed files, the statistics are implemented correctly, the arms start from the same data,
no arm sees the truth, and the estimators match BoTorch and by-hand algebra. What does not hold
up is what several of the numbers are taken to mean, and two baselines.

**Standing.** pKGFN ends below EIFN on the LPBF network from about 12 full evaluations on (1.3
to 1.9 times, against either EIFN arm and on every score an experimenter could compute);
aligned draws (a) end below the median model (d) there on the oracle score the text reports (1.5
to 1.6 times; on the model's recommendation the direction is the same and the interval reaches 0,
finding 10); a fully Bayesian SAAS fit ends below a
MAP fit there (by 2.5 times once the MAP fit has current priors); exact conditioning, one Sobol sequence for all nodes, and the batch results at
q = 12 and 24.

**Standing with a smaller number.** "Still 1.5 times lower at 24": 1.3 to 1.5, and 1.33 with
p = 0.21 against the baseline the request named (finding 6). "Keep the SAAS prior ... 4.9
times" on the LPBF network: the MAP arm has priors BoTorch dropped in 0.12, and with the
installed default the 4.9 becomes 2.5 (finding 4).

**Not standing as written.** The same recommendation's "8 and 16 times" on the 20-input Manu:
with the installed default priors the 16 becomes none at the end of the budget (SAAS gets there
sooner), and the 8 becomes 4.2 with an interval that touches 1 (finding 4), and none once the
MAP arm's acquisition search is widened as well; with the published priors the wider search
changes nothing (finding 9). "At every budget": true on one of the two published scores; by
PR 381's own rule EIFN leads for the first 5 evaluations (finding 5). "Not through staged
screening" and the multi-step rule it calls for: composition and powder are worth under a tenth
of anyone's regret on this problem, so it cannot test screening (finding 1). "The knowledge
gradient by group says why" and "keep 8 fantasies": single tracks aside, the logged values are a
drift or fantasy noise, and at 5 of 7 later states rebuilt exactly the step the
run bought changes the recommendation in none of its fantasies (finding 3). Item E's bold q = 2
result: its interval excludes 0 only with the 1e-6 regret floor, by one run (finding 11).

**Open, and able to move the headline of issue 464.** The EIFN baseline atomizes a new powder at
every evaluation, which this problem does not reward. From the committed runs, pricing EIFN's
evaluations as prints on a powder already made puts pKGFN's lead at 1.4 times instead of 1.7,
and in a direct rerun on a MAP model (21 seeds) an EIFN restricted to the design powders ends
1.4 to 1.6 times lower at equal spend than the unrestricted one; the interval excludes 0 on the
best evaluated point and reaches it on the model's recommendation (finding 7). So part of "partial evaluations beat full ones" may
be "do not remake the powder". Two things that looked open are less so: both arms recommend on
the wrong side of the keyholing limit, and a rule that takes the window in expectation lowers
the regret of both by about 1.4 times but leaves pKGFN's lead where it was (finding 2); and
EIFN's acquisition search, too narrow on the 20-input Manu, is steady on the arm pKGFN is
compared with; on the LPBF network a wider search is not shown to change the MAP arm's final regret (-0.09 [-0.26, +0.08] on 20 seeds), and no SAAS arm was rerun with one (finding 9). On the repo's other problem, Manu, the text never compares
the two: pKGFN is 8 to 37 times ahead for the first half of the budget and 12 times behind at
its end, where its recommendation stays 0.045 short in one input (finding 8).

| headline | where | verdict |
|---|---|---|
| Carry aligned draws, (a) | PR 381, recommendation 1 | Stands. Pairing, estimator and gradients verified. |
| (d) is a fallback; 1.6x behind (a) on the LPBF network | recommendation 2, narration `s2_result` | Stands on the oracle score (1.5x to 1.6x, steady over the last third). By the model's recommendation it is 1.2x to 1.8x over the last five steps and 1.4x over the last third, with an interval reaching 0 (finding 10). |
| Keep the SAAS prior: MAP 8x and 16x behind on the 20-input Manu, 4.9x on the LPBF network | recommendation 3, `s2_result`, `s6_draws` | The direction stands on the LPBF network; none of the three numbers does (finding 4): the MAP arm has BoTorch's pre-0.12 priors. With the installed default: 2.5x on the LPBF network (from 4.9x); level at the end of the budget for pKGFN on the 20-input Manu (from 16x), where SAAS gets there sooner; 4.2x for EIFN there (from 8x), with an interval that touches 1, and level once the MAP arm's acquisition search is widened as well (finding 9), so on the 20-input Manu a lead for SAAS at the end of the budget is not shown. |
| Don't pass moments down the DAG | recommendation 4 | Recomputes. Not re-examined further. |
| Batches: MC pending points with local starts; `sample_around_best` 2.0x lower at q = 2 | recommendation 5 | The recommendation stands (`sample_around_best` is nowhere worse). The bold q = 2 figure does not stand as written: its interval excludes 0 or not depending on the floor, the test and one run (finding 11). |
| Condition fantasy models exactly; they lead at q = 12 and 24 | recommendation 6, `s3_large` | Stands. q = 12 is the weaker of the two (27 of 48 seeds). |
| One Sobol sequence for all nodes | recommendation 7 | Stands (index correlation 0.64 against 0.02). |
| Greedy batches are fine | recommendation 8 | Recomputes. Not re-run. |
| Partial evaluations beat full ones at equal cost at every budget | recommendation 9, PR 468, `s4_lead16`, `s6_partial` | From about 12 on, yes. Before 8, only on the refined score; by C's rule EIFN leads at 1 to 5 (finding 5). Part of the lead may be the price of powders EIFN re-buys (finding 7); on Manu pKGFN is far ahead for the first half of the budget and 12x behind at its end (finding 8). |
| 1.9x at 16, still 1.5x at 24 | recommendation 9, PR 468, `s4_lead24` | 16 stands. At 24: 1.3x to 1.5x by EIFN arm (finding 6). |
| ...but not through staged screening; a multi-step or budget-aware rule would be needed | recommendation 9, PR 468, `s5_why`, `s6_open` | Does not follow: nothing on this problem rewards screening (finding 1). |
| The gain comes from single tracks and pads on the design powders | recommendation 9 | Stands, and is simpler than it reads: 4.3 times the melt-pool measurements, half the scatter around one limit (finding 2). |
| The knowledge gradient by group says why; keep 8 fantasies and 257 inner points | recommendation 9, `orc/RESULTS.md` | Does not follow (finding 3). |
| (d) keeps pace with (a) at a quarter of the compute | recommendation 9, `s4_d` | Stands as wall-clock; (a) ran on 2 threads (smaller points). |

## What changed since the first session's comment

The first session was cut off by a runner shutdown and left 16 preliminary findings in its
comment on issue 464. The second session tried to disprove each one, with new code, small
reruns and three independent reviewers (items C and E; the Manu comparison, the incumbent and
the smaller points; every citation and quotation in this file). This table maps that comment's
numbers to this file's and says what happened to each.

| first comment | here | what the second session did to it |
|---|---|---|
| 1, composition and powder are worth almost nothing | finding 1 | Survives. A gradient-free global search agrees with the first solver to 5e-12 on 44 fixed-powder problems. |
| 2, the lead is a tighter fix on one boundary | finding 2 | Survives, said more carefully: the square-root-of-count law holds within pKGFN; between arms the three ratios had intervals too wide to be a test; at matched counts pKGFN is not ahead. The recommendation-rule numbers are final here and smaller than the interim ones. |
| 3, "at every budget" | finding 5 | Survives; recomputed with independent code. One caution added: the best measured point is weak support for the late lead. |
| 4, "1.5 times at 24" | finding 6 | Survives, and one error corrected in its favor: the request did name the EIFN baseline (PR 381's own runs), against which the lead at 24 is 1.33x with p = 0.21. |
| 5, the two PRs headline different scores | finding 5's table | Survives. |
| 6, item C is on an oracle score | finding 10 | The oracle point survives. **Withdrawn:** "half of the (a) over (d) gap by recommendation is there on the 16 starting points". |
| 7, item E's q = 2 result and the floor | finding 11 | Narrowed: the floor decides the mean, not a rank test, and its effect is one run. |
| 8, runs do not reproduce across machines | finding 13 | Survives. |
| 9, EIFN re-buys a powder at every evaluation | finding 7 | Survives, and its untested assumption now has a direct test: an EIFN arm restricted to the design powders (MAP model, 21 seeds) does as well per evaluation as the unrestricted one and ends 1.4x to 1.6x lower at equal spend (the interval excludes 0 on the best evaluated point and reaches it on the model's recommendation). |
| 10, what the benchmark measures | the next section | Survives. |
| 11, "on Manu pKGFN ends 12x behind EIFN" | finding 8 | **True at the end of the budget only.** pKGFN is 8 to 37 times ahead up to half of it, level at two thirds, and ahead throughout on the 20-input Manu. It is a mixed result the text does not report, not a counterexample. |
| 12, EIFN's acquisition search stops short | finding 9 | **Changed twice.** At single steps it holds on item C's arms (three states) and not on the arm pKGFN is compared with, whose search is steady at 6 of 6 states and which ends no lower than item C's (a) runs; so "the EIFN baseline is held back by its search" is not supported as written. Whole-run reruns of the MAP arms then showed what the settings cost where that could be tested: on the 20-input Manu, 5.1x for the arm with the default priors (-0.71 [-1.19, -0.23]), which brings it level with SAAS, and nothing shown for the arm with the published priors; on the LPBF network the same search is not shown to change the MAP arm's final regret (1.2x lower on the best evaluated point, -0.09 [-0.26, +0.08]; 20 seeds). No SAAS arm was rerun. |
| 13, EIFN's plug-in incumbent | finding 12 | The inconsistency survives. **"it does not look like the cause of that gap" is changed to "untested"**: the split behind it could not have detected an effect of the size of the gap. |
| 14, "most of what pKGFN logs as a knowledge gradient is not information" | finding 3 | **Narrowed.** True of every group but the single tracks, which carry 62% of the spend and whose values are mostly information. What survives is sharper: off the single tracks the drift picks the step. The late state quoted in the comment was not the run's own state (next row). |
| 15, pKGFN's refined score is not reproducible across machines | smaller points | **Withdrawn as stated.** The audit's rebuilds used 1 thread and the runs 2, and NUTS draws depend on the thread count. With 2 threads the runner reproduces every group's logged knowledge gradient at every state rebuilt, and the refined point at all but one. What is left is narrower: the numbers depend on the thread count and no text says so, and the warm start is worth up to 0.2 in log10 at single late states. |
| 16, the stored optimum and the recommendation grid | smaller points (the optimum) and finding 5 (the grid) | Survives. |
| the MAP baseline's outdated prior | finding 4 | Survives, with final numbers: 4.9x becomes 2.5x on the LPBF network (48 seeds; the comment had "about 2.5x" at 38), 16x becomes level at the end of the budget, 8x becomes 4.2x with an interval that touches 1. **Added:** both Manu factors are end points (with pKGFN, SAAS is far ahead of the default-prior MAP for the first half of the budget; with EIFN, under the published search, the gap is in the runs that end on a local optimum, as many with either prior). **Changed:** "the unchanged arm matches ORC's" rested on results that died with the runner. Rerun, it repeats ORC's runs step for step on the Manu pKGFN arm (4 of 4 seeds) and is level with ORC's arm on the other two (19 and 24 seeds), which is all a rerun on another machine can show there. **Added late in the session:** with a wider acquisition search the 20-input Manu's MAP arm ends level with SAAS (finding 9). |

## What the LPBF benchmark measures

Most findings below follow from one property of the problem, so it comes first
([`audit/check_sensitivity_output.md`](audit/check_sensitivity_output.md),
[`audit/check_optimum.json`](audit/check_optimum.json), and Edison's analytic reduction in
[`audit/edison/answer.md`](audit/edison/answer.md)). At the optimum one input is interior: laser
power, at 0.7145, where the keyholing limit (depth / width <= 0.8) binds. Speed, spot size,
preheat and dwell sit on their upper bounds. Composition, rotation and contour do nothing: moving
any of them by 0.1 changes the objective by under 0.03e-3, and the stored optimum and the audit's
have quite different compositions and the same value to 1e-5.

| move from the optimum | loss in the objective (x 1e-3) |
|---|---|
| any composition input, rotation or contour by 0.1 | 0.00 to 0.03 |
| an atomization input by 0.1, power re-tuned | 0.01 to 0.11 |
| hatch, preheat or dwell by 0.1 | 0.18 to 0.59 |
| speed by 0.1, power re-tuned | 0.36 |
| spot size by 0.1, power re-tuned | 2.1 |
| power by 0.01, to the safe side | 0.54 |
| power by 0.01, into keyholing | 3.45 |

The arms end at mean regrets of 5.6e-3 to 7.9e-3 (finding 2 has the parts). About 2e-3 of that is
position along a ridge: speed and power trade off along the keyholing limit at 0.36e-3 per 0.1 of
speed, and the final recommendations are spread along it (speed above 0.9 on 42% of pKGFN's seeds
and 31% of EIFN's). The larger part is which side of the limit the recommended power falls on,
seen through noisy width and depth measurements (noise sd 0.023 and 0.024, 3% of each node's
range): an error of 0.01 on the wrong side costs as much as the whole of that part, and the same
error on the safe side a sixth of it. Issue 464's comparison is, in effect, a comparison of how
two methods locate one noisy boundary, and of where they choose to stand next to it.

## Findings

The numbers are the first draft's and are kept because the tests and outputs cite them. In order
of how much each could change a conclusion, after the second session's checks: 1, 7, 2, 4, 9, 3,
5, 6, 8, 10, 11, 12, 13. Finding 7 moved up (its untested assumption now has a direct test), and
finding 9 sits next to finding 4 because whole-run reruns showed that the search settings move
the same published factors as the prior does.

### 1. The LPBF problem cannot test staged screening: composition and powder are worth almost nothing on it (confirmed)

**Where.** The problem itself: `lpbf_problem.py:135-146` (the node functions, taken from
`bofn_expanded_demo.py`) and `:112-126` (the window objective). The claims:
`MCMC_DIMENSION.md:109-111` and `:122-126` (recommendation 9: "but not through staged screening",
"Screening compositions in stages would need a multi-step or budget-aware rule"), `:927-928`,
`:949-950` and `:964-966` (the first open question); `orc/RESULTS.md:1059-1061` and `:1083-1087`
("This is the one-step ratio rule's myopia"), `:1297-1299`; the PR 468 description ("so staged
screening would need a multi-step or budget-aware rule"); narration `s5_why` and `s6_open`.

**Evidence.** [`audit/check_powder_value.py`](audit/check_powder_value.py) fixes the five
composition and atomization inputs at a powder, re-optimizes the eight process inputs on the true
function (SLSQP from many starts), and reports how far the result is from the global maximum:

| powder held fixed | regret left after re-optimizing the process (x 1e-3) |
|---|---|
| the best of a seed's 16 design powders (48 seeds) | median 0.116, geometric mean 0.101, range 0.008 to 0.362 |
| any one design powder (768) | median 0.70, largest 1.63 |
| a random powder (300) | median 0.74, largest 1.59 |

Edison's independent solve (analytic process optimum per powder, 1,000 random powders and the
design powders of seeds 0-9; [`audit/edison/`](audit/edison/)) gives the same figures: median
0.75, largest 1.64, and a best design powder between 0.03 and 0.26 on its ten seeds. The arms end at 3.5 (pKGFN (a))
and 5.4 (EIFN) x 1e-3. In the runs themselves
([`audit/decompose_regret.py`](audit/decompose_regret.py)), the part of the final regret that the
recommended powder accounts for is 0.43 of pKGFN (a)'s mean 5.58 x 1e-3 and 0.62 of EIFN's 7.86:
8% for both. The rest is the eight process inputs.

**What it means.** Every design powder is already within 1.6e-3 of the optimum and the best one
within 0.4e-3, so there is nothing for a new composition to win. A rule with perfect foresight
would also leave screened compositions at CALPHAD and spend on the process side. "99% of the
screened compositions stopped at CALPHAD" is the right decision on this problem, so it is not
evidence that the one-step knowledge gradient is myopic, and the proposed follow-up (a multi-step
or budget-aware rule) could lower the regret here by at most the 8% the powder accounts for. The
data cannot separate "the rule undervalues the chain" from "the chain has no value".

**Tried to disprove it.** A second solver (Edison's, analytic) agrees to the 9.4e-6 by which
the stored optimum is low (smaller points). The decomposition of the runs' own recommendations gives the same 8% by a different
route. Tests: `test_audit.py::test_composition_and_powder_are_worth_under_2e3` and
`::test_one_design_powder_live`. SLSQP and the analytic reduction both treat the problem as
smooth with one active constraint, so they could share a blind spot (another basin, or the
balling or lack-of-fusion limit becoming active for some powder). The second session therefore
solved the same 44 fixed-powder problems (the 32 design powders of seeds 0 and 1, and the powder
of each arm's final recommendation on seeds 0-5) by differential evolution on the penalized
objective itself, with no gradients and no constraint handling
([`audit/powder_value_de.py`](audit/powder_value_de.py)): the largest difference from the
first session's values is 4.9e-12, and 40 new random powders leave a median of 0.66e-3 and at
most 1.58e-3. The finding survives.

**Claims touched, and by how much.** No number changes. The explanation ("the one-step ratio
rule's myopia") and the next experiment it motivates lose their support; "not through staged
screening" stands as a description of what pKGFN did, but not as a finding about staged screening.
The $1 CALPHAD screens (127 a run, 0.5% of spend) are also untested as screens: there was nothing
to screen for.

**Smallest fix or check.** Reword those sentences. To test staged screening, first make it
possible: a network on which the regret left with the best starting powder (the table's first
row) is larger than the regret the methods reach, then the same two arms.

### 2. pKGFN's lead is a tighter fix on one boundary, from 4.3 times the width and depth measurements; and both arms' recommendation rule stands on the wrong side of it (confirmed)

**Where.** The recommendation: `orc/lpbf.py:145-160` and `pkgfn_lpbf.py:578-592`, both through
`refine_recommendation_obj`, the maximizer of the *plug-in* objective (posterior means pushed
through the network, then the window applied to the mean width and depth). The explanation it
replaces: `MCMC_DIMENSION.md:120-126`, `orc/RESULTS.md:1057-1061` and `:1077-1087`, narration
`s5_why`.

**Evidence.**

1. *The lead is all window violation.* Final regret at 24, refined recommendation, arithmetic
   means x 1e-3 so that the parts add up ([`audit/decompose_regret_output.md`](audit/decompose_regret_output.md)):

   | arm | mean regret | = window violation | + yield shortfall | recommendations outside the true window |
   |---|---|---|---|---|
   | pKGFN (a) | 5.58 | 3.44 | 2.14 | 36 of 48 |
   | pKGFN (d) | 7.09 | 5.44 | 1.65 | 41 of 48 |
   | EIFN, `sample_around_best` | 7.86 | 6.09 | 1.77 | 27 of 48 |

   pKGFN (a) minus EIFN, paired: regret -2.28 [-4.53, -0.22], violation -2.65 [-4.98, -0.49],
   yield shortfall +0.37 [-0.45, +1.22].
2. *It is a twice-tighter scatter around the keyholing limit.* On the noiseless network, the
   keyholing constraint g at each recommendation (g > 0 violates;
   [`audit/boundary_margin_output.md`](audit/boundary_margin_output.md)):

   | budget | pKGFN (a): mean g, sd | EIFN: mean g, sd | EIFN's sd over pKGFN's | square root of the ratio of their width and depth measurements |
   |---|---|---|---|---|
   | 8 | +0.0082, 0.0127 | +0.0069, 0.0223 | 1.76 | 1.81 (78 against 24) |
   | 16 | +0.0042, 0.0064 | +0.0042, 0.0166 | 2.57 | 1.98 (126 against 32) |
   | 24 | +0.0026, 0.0053 | +0.0029, 0.0114 | 2.14 | 2.07 (172 against 40) |

   pKGFN buys a width and depth measurement for 100 on a powder it has, EIFN for 1051 with a new
   powder (finding 7). 86% of pKGFN's single tracks (a median of 156 a run) are its "local" candidates, half
   of them within 0.05 of the final recommendation's power, speed and spot size, on a median of
   15 powders ([`audit/single_tracks_output.md`](audit/single_tracks_output.md)). The scatter ratio is close to the square root of the count
   ratio at all three budgets (how much that shows is under "Tried to disprove it").
3. *Both arms stand on the violating side.* The mean of g is positive at every budget for every
   arm (at 24: +0.0026 with a standard error of 0.0008 for pKGFN (a), +0.0051 (0.0008) for (d),
   +0.0029 (0.0016) for EIFN), where a unit of error costs 6.5 times what it costs on the safe
   side. A maximizer of a plug-in estimate picks the place along the ridge where the modeled
   limit is most optimistic. pKGFN's own knowledge gradient does not value points that way: its
   inner value is the window objective in expectation over the width and depth posterior
   (`pkgfn_lpbf.py:396-417`), chosen after the plug-in version gave negative knowledge gradients
   on seed 0 (`orc/RESULTS.md:879-884`). The recommendation kept the plug-in rule.

4. *A rule that takes the window in expectation removes most of the violations in both arms and
   leaves the lead where it was* ([`audit/rec_rule_check.py`](audit/rec_rule_check.py),
   [`audit/rec_rule_check_output.md`](audit/rec_rule_check_output.md); seeds 0 to 36 of both
   arms, the 37 that fit on the runner). A run's final models are not stored, so its ten node
   GPs are refit on its final data with the runs' NUTS settings, a replicate of the run's last
   fit (its plug-in recommendation scores 3.07e-3 against the recorded 3.38e-3 for pKGFN and
   5.02e-3 against 4.94e-3 for EIFN, geometric means). On those models the same search is run
   twice: on the plug-in objective, as published, and on the objective in expectation over the
   width and depth posterior, the value pKGFN's knowledge gradient already uses
   (`pkgfn_lpbf.expected_objective`).

   | arm | rule | geometric-mean regret (x 1e-3) | mean regret = violation + yield shortfall (x 1e-3) | recommendations outside the true window |
   |---|---|---|---|---|
   | pKGFN (a) | plug-in, refined (as published) | 3.07 | 4.56 = 2.69 + 1.87 | 21 of 37 |
   | pKGFN (a) | expected objective, refined | 2.14 | 2.94 = 0.34 + 2.60 | 7 of 37 |
   | EIFN, `sample_around_best` | plug-in, refined (as published) | 5.02 | 7.46 = 5.84 + 1.62 | 22 of 37 |
   | EIFN, `sample_around_best` | expected objective, refined | 3.78 | 4.34 = 0.85 + 3.49 | 7 of 37 |

   Expected objective minus plug-in, on the same models: -0.16 [-0.31, -0.02] for pKGFN
   (p = 0.037, 1.44x), -0.12 [-0.26, +0.01] for EIFN (p = 0.08, 1.33x), and -0.14 [-0.23, -0.05]
   with the two arms averaged per seed (p = 0.003, 1.38x, lower on 27 of 37 seeds). Nearly all of
   the violation goes, and about a third of it comes back as yield given up by standing off the
   limit. pKGFN minus EIFN is -0.21 [-0.40, -0.03] under the plug-in rule and
   -0.25 [-0.39, -0.11] under the expected one (p = 0.001); by C's rule, -0.18 and -0.23.

**Tried to disprove it.** If the violation were an artifact of the refinement, C's rule (no
refinement) would show a different lead at 16 and 24; it shows the same. The polished plug-in
maximizer is, if anything, the riskier rule: EIFN's refined regret is 12% to 23% above its
C's-rule regret from 2 to 16 (`recompute_464_output.md`, section 11).

The first draft's own test of the count reading ("the scatter ratio tracks the square root of the
count ratio at three budgets") is weaker than it reads: a ratio of two standard deviations from
48 seeds each has wide intervals (1.76 [1.15, 3.03], 2.57 [1.95, 3.33] and 2.14 [1.58, 3.05] at 8,
16 and 24), so agreement to within a quarter is what chance allows. The second session tried
three sharper ones ([`audit/count_matched_output.md`](audit/count_matched_output.md)):

- *One curve.* If the scatter is set by the count, sd(g) x sqrt(n) is one number. For pKGFN it
  is 0.068 to 0.072 at six of seven budgets from 2 to 24 (0.112 at 8), while n grows five-fold
  (34 to 172). For EIFN it falls from 0.159 at 2 to 0.072 at 24, as its evaluations move from
  exploring to the limit. So the count law holds within pKGFN, and the two arms are on the same
  curve at the full budget and not before it. This supports the reading.
- *Matched counts.* pKGFN at the state where it has made n single tracks, against EIFN after n
  full evaluations. At n = 24 pKGFN has spent 2.5 full evaluations and its regret is 9.5e-3
  against EIFN's 5.4e-3 (d = +0.24 [+0.11, +0.38], p = 0.001); at n = 4 to 16 they are level.
  One of EIFN's full evaluations is worth more than one single track, as it should be at 10.5
  times the price. The lead is therefore the count that equal cost buys, not a better use of
  each measurement.
- *Dose and response across seeds.* Among the 48 pKGFN runs at 24, the number of single tracks
  (123 to 220) does not correlate with |g| (Spearman +0.04) or with the regret (+0.21, p = 0.16).
  The counts differ by only a quarter either way, which predicts a 12% difference in scatter, so
  this test could not have shown the effect; it is reported because it was run.

At equal budgets the two arms' mean g is the same (+0.0026 against +0.0029 at 24, +0.0042 and
+0.0042 at 16, +0.0082 and +0.0069 at 8): the optimism of the plug-in rule is common to both, and
what differs is the scatter. The finding survives, with "the square root of the count ratio" read
as a law within pKGFN and a coincidence of the full budget between arms.

**Claims touched, and by how much.** The explanation of the result. "The gain comes from single
tracks and pads on the design powders" (recommendation 9) stands and can be said more simply: it
is the gain from measuring the melt pool 4.3 times as often. Nothing in it needs staged
decisions, lineages beyond "reuse a powder", or the composition side of the network.
The recommendation rule is a second thing: both arms lose regret to it, about 1.4 times, which
is as much as the difference between the two methods at 24 (1.3 to 1.5 times, finding 6), and
the lead does not depend on it. The first comment's interim figures for this (1.5 and 1.7 times,
on 22 and 17 runs) were larger than the final ones.

**Smallest fix or check.** Recommend by the expected objective (or any rule with a margin on the
window) in both arms and rescore the stored runs; say in the text that the lead is measurement
count on the melt-pool nodes.

### 3. pKGFN's knowledge gradient includes a drift that is not information, and off the single tracks the drift is what picks the step: at 5 of 7 later states rebuilt exactly, the step the run bought had no gain in its fantasies (confirmed at those states; how often over a run, and what it does to the regret, unverified)

**Where.** `pkgfn_lpbf.py:444-456` (`lpbf_group_kg`: the mean over 8 fantasies of the inner
maximum, minus the current maximum) and `:496-506` (the step taken is the largest value per unit
cost over all groups and candidates). The reading it bears on: `orc/RESULTS.md:1061-1089` (the
knowledge-gradient table, positive in 97% to 100% of steps for four groups and 87% for a fifth, and "The knowledge
gradient by group says why"), `MCMC_DIMENSION.md:122-129` and the PR 468 description ("because a
$1 screen's one-step knowledge gradient per dollar seldom pays for a $300 atomization", "Keep the
knowledge gradient's 8 fantasies and 257 inner points").

**What is disclosed already.** `MCMC_DIMENSION.md:853-858` says the mixture mean with equal
weights is not a martingale under the fantasies, so a knowledge gradient can come out negative;
`orc/RESULTS.md:1087-1089` says the density and tensile groups' values are noisy around 0; and
`pkgfn_lpbf.py:60-63` says the window is taken in expectation so that the tower property holds
"for the window's own nodes", the single tracks' width and depth. The audit measured what is
left for the other groups, and what it does to the choice of step.

**Evidence.** For a candidate measurement, write x* for the current maximizer of the inner value
U over the 257-point inner set, and U_f for the value after fantasy f. Then

    kg = gain + drift,   gain = mean_f [max_x U_f(x) - U_f(x*)] >= 0,   drift = mean_f U_f(x*) - U(x*).

`gain` is what the measurement can change about the recommendation, and it is exactly 0 when the
maximizer stays at x* in all 8 fantasies. `drift` is the change in the value at x* itself. For a
consistent model its expectation is 0 (measuring something cannot be expected to change what
the current recommendation is worth), and either way it says nothing about what to measure.
The split is the independent reviewer's ([`audit/pkgfn_review_kg_late.py`](audit/pkgfn_review_kg_late.py),
which also checks `lpbf_group_kg` against explicit loops). Three checks use it.

1. *The starting state of 24 runs* ([`audit/kg_drift.py`](audit/kg_drift.py),
   [`audit/kg_drift_output.md`](audit/kg_drift_output.md); seeds 0 to 23; the cached initial fits
   are the runs' own, and the rebuilt pick is the group the run logged at 24 of 24). Of the 384
   candidates per group, the gain is exactly 0 for 89% of the CALPHAD screens, 82% of the pads,
   96% of the thermal candidates and 62% of the powders, against 13% of the single tracks. The
   first step is a single track at 18 of the 24 and a CALPHAD screen at 6; of those 6 screens, 4
   are all drift (seeds 2, 4, 20 and 23) and 5 would be a single track by gain per cost. The
   picked candidate's value is under 2 standard errors of its 8-fantasy mean at 14 of 24.

2. *The same step with the 8 fantasies redrawn*
   ([`audit/kg_replicates.py`](audit/kg_replicates.py),
   [`audit/kg_replicates_output.md`](audit/kg_replicates_output.md)): everything the run had at
   that state is kept (models, recommendation, inner set, candidates, window draws) and only
   the fantasy normals change; replicate 0 uses the run's own and gives the run's logged step.
   Two redraws pick the same group 75% of the time at the four starting states and 59% at
   the six mid-run states, and the same candidate 40% and 46%. Ranking by gain alone is
   steadier at the starting states (89% and 64%) and no steadier mid-run (63% and 21%): the
   fantasy noise is in the gain as well as in the drift.

3. *States after step 0, rebuilt exactly.* A later state needs the run's NUTS refits, and
   those depend on the thread count (smaller points): refit with the runs' 2 threads, the
   rebuilt state gives the run's logged value for every group to 6 digits or better at
   7 of 7 states (seeds 0, 3, 6 and 7 at steps 60, 120 or 180, and seed 0's last step before
   the budget ran out), so these are the runs' own states and not look-alikes. In the table,
   "energy" is a single track and "scan" a pad.

| seed | state | spend | the run's step (cost) | its kg, the run's fantasies | mean kg | mean gain | fantasies' share of kg that is gain | replicates with gain exactly 0 | t of the drift | picks by kg per cost | picks by gain per cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | step0 | 16816 | calphad (1) | +4.30e-05 | +3.24e-05 | 2.37e-05 | 73% | 3 of 8 | +0.6 | calphad 4, energy 4 | energy 6, calphad 2 |
| 1 | step0 | 16816 | calphad (1) | +1.36e-04 | +1.28e-04 | 1.53e-04 | 120% | 0 of 8 | -1.1 | calphad 8 | calphad 8 |
| 2 | step0 | 16816 | calphad (1) | +7.51e-06 | +6.50e-06 | 0.00e+00 | 0% | 8 of 8 | +2.6 | energy 6, calphad 2 | energy 8 |
| 3 | step0 | 16816 | energy (100) | +4.50e-03 | +3.55e-03 | 3.77e-03 | 106% | 0 of 8 | -1.0 | energy 8 | energy 8 |
| 0 | step60 | 20589 | scan (100) | +1.32e-04 | +9.82e-05 | 1.22e-06 | 1% | 5 of 6 | +4.1 | scan 4, calphad 2 | energy 4, powder 2 |
| 0 | step180 | 30271 | scan (100) | +4.03e-05 | +2.41e-05 | 6.25e-06 | 26% | 0 of 4 | +5.5 | scan 2, calphad 1, density 1 | energy 2, scan 1, powder 1 |
| 3 | step60 | 20143 | calphad (1) | +5.81e-06 | +7.23e-06 | 0.00e+00 | 0% | 6 of 6 | +23.9 | calphad 6 | energy 6 |
| 3 | step180 | 29824 | mech (300) | +4.66e-05 | +3.34e-06 | 0.00e+00 | 0% | 4 of 4 | +0.1 | mech 2, calphad 1, energy 1 | energy 2, calphad 1, powder 1 |
| 6 | step60 | 19648 | calphad (1) | +1.03e-06 | +1.44e-06 | 0.00e+00 | 0% | 6 of 6 | +4.4 | calphad 4, energy 2 | powder 5, energy 1 |
| 7 | step120 | 24366 | energy (100) | +1.15e-04 | +1.26e-04 | 1.34e-04 | 106% | 0 of 4 | -2.3 | energy 4 | energy 4 |
| 0 | budget | 41894 | mech (300) | +2.56e-05 | -1.53e-05 | 0.00e+00 | -0% | 3 of 3 | -0.5 | energy 2, mech 1 | energy 3 |

After step 0: at 5 of 7 states the step the run took has a gain of exactly 0 in all replicates or all but one, and at 6 of 7 the group picked most often by gain per cost is another group.

At those 5 states the gain is exactly 0 under the run's own fantasies too: two CALPHAD screens,
two tensile tests (one of them the last purchase of seed 0's run) and a pad. The other two are
the single track at seed 7, step 120, whose value is all gain, and the pad at seed 0, step 180,
a third gain in the run's fantasies and a quarter over the redraws.

So the claim has two halves, and the first comment's version ("most of what pKGFN logs as a
knowledge gradient is not information") was too broad. **Single tracks:** the gain is the
larger part of their values (it exceeds the size of the drift for 66% of the candidates at the
starting states and 43% at the later ones, and summed over candidates it is 1.5 to 2.0 times the drift),
a single track is the first step at 18 of 24 starting states (22 by gain per cost), and single
tracks take 62% of pKGFN's spend after the design. For them the knowledge gradient is mostly
doing what it says. **Every other group:** the gain exceeds the size of the drift for 0% to 25%
of the candidates at the starting states and 0% to 5% later; at the median candidate the
value *is* the drift (for powders it is a small gain minus a larger negative drift). And the
drift is not noise that averages out: it has a fixed sign per candidate (|t| > 2 over the
redraws for 58% to 88% of these groups' candidates at the starting states and 50% to 87%
later, where noise alone would give 9% with the 8 redraws of the starting states and 13% with
the 3 to 6 of the later ones). Per dollar that
offset is largest for the cheapest step: a drift of 1e-6 is nothing next to a single track's
value, but divided by a CALPHAD screen's $1 it is the largest number on the table. A published
run takes a mean of 127 CALPHAD screens, 36% of its steps (0.5% of its spend after the design),
and 35 pads (14% of that spend).

**Why the drift has a sign.** Two approximations, both disclosed, break the expectation: node
means are passed through the network as plug-in values, and the 8 configurations keep equal
weights under a fantasy. The code takes the window in expectation over width and depth, which
repairs it for the single tracks only. A fantasy of an upstream node (a CALPHAD screen, a
powder) or of a node the window does not contain moves the plug-in inputs of the nodes below
it at x*, which sits on the modeled edge of the window, and the hinge turns a symmetric change
into a one-sided one.

**Tried to disprove it.** The split is exact (kg - gain - drift is 0 to rounding, and the code's
value is reproduced to 1e-16 by explicit loops over fantasies). It is not a rebuild error: at
every state above replicate 0 returns the run's logged group and value. It is not one unlucky
set of fantasies: that is what the redraws are for, and the zero gain holds over all of them.
It is not specific to the run's NUTS draws: a state rebuilt with other draws of the same
posteriors (1 thread; seed 1, step 60, in the output's last table) has the same negative offset
for powders, although there the CALPHAD screen it picks does carry gain, so the drift does not
decide every step. A zero gain is a statement about the estimator and not
about the measurement: the inner maximum is taken over 257 points (128 Sobol points, 128
near the best completed points, and the recommendation), so a screen of a composition that
none of the good ones is near cannot move it, and a continuous inner search might give that
screen a positive gain. That does not rescue the logged
value, which is a drift either way; it does mean that the rule's blindness to composition may
sit in the inner set (one of the two known gaps) and not in its one-step horizon. What the check
cannot say is how often over a whole run the drift decides: 7 states
after step 0 on 4 seeds is a small sample of about 16,800 steps.

**Claims touched, and by how much.** No regret changes. Three readings do.

- *"The knowledge gradient by group says why" (`orc/RESULTS.md:1061`), with CALPHAD "within a
  factor of 2 of single tracks" per dollar and beating atomization "21 times over".* Those are
  medians of logged values, which for CALPHAD are drift at the states rebuilt, and for powders
  are a gain with a negative drift subtracted: by gain per dollar the best powder is level with
  or above the best CALPHAD screen at all 7 later states (the best screen's gain, pooled over
  the redraws, is exactly 0 at 6 of them).
- *"This is the one-step ratio rule's myopia"* as the reason the composition side stops at
  CALPHAD. At the rebuilt states the screens are bought on drift, and a rule on gain alone
  would most often have bought a single track at 6 of the 7 and atomized a powder at the seventh
  (seed 6, step 60). Whether a
  drift-free rule would atomize more over a run, and whether that would help on a problem
  where the powder is worth almost nothing (finding 1), was not run.
- *"pKGFN leads EIFN" as support for a cost-aware knowledge gradient.* The lead comes from the
  single tracks (finding 2), where the estimator is sound. What the benchmark does not show is
  that the method allocates well across groups: the pads, thermal steps and CALPHAD screens,
  about a sixth of the spend and half of the steps, are chosen by a number that is not
  information at the states rebuilt. PR 468's random-search arm is a test of how much the
  allocation matters.

"Keep the knowledge gradient's 8 fantasies and 257 inner points" does not follow from the probe
(smaller points); with 8 fantasies two redraws of the same step disagree on the group a quarter
of the time at the starting states and two times in five mid-run.

**Smallest fix or check.** Rank candidates by `gain` (it is non-negative and has no drift) and
log `drift` and the standard error over fantasies next to it; the `kg_reweight` option
(`orc/step3.py:404`) addresses one of the two causes but is off. Then rerun a few seeds and
compare the steps taken and the regret.

### 4. "Keep the SAAS prior": the MAP baseline has priors BoTorch dropped in 0.12; with the installed default the 4.9 times on the LPBF network becomes 2.5, the 16 times on the 20-input Manu becomes none at the end of the budget, and the 8 times becomes 4.2, and none once the acquisition search is widened as well (confirmed by reruns on the runner; SAAS still leads on the LPBF network, by less)

**Where.** `orc/step3.py:141-169`: `fit_map_node` gives the MAP GP a Gamma(3, 6) lengthscale
prior, Gamma(2, 0.15) on the outputscale and Gamma(1.1, 0.05) on the noise (`:156-159`). Its
comment says so ("BoTorch's priors before 0.12 (the ones the original p-KGFN code was written
with)"); the text built on it does not. The claims: `MCMC_DIMENSION.md:61-64` (recommendation 3,
"a MAP GP with the usual priors ended 8 times (EIFN) and 16 times (pKGFN) higher than SAAS, and on
the LPBF network 4.9 times"), `:560`, `:570`, `:619-620`, `:764`; PR 381, recommendation 3;
narration `s2_result` ("a standard fit without the SAAS prior") and `s6_draws`.

**Why it matters.** The pinned BoTorch (0.17.2) no longer fits a `SingleTaskGP` with those
priors. Since 0.12 its default is a LogNormal lengthscale prior whose location grows with the
input dimension (Hvarfner et al. 2024, "Vanilla Bayesian optimization performs great in high
dimensions"), introduced because the Gamma(3, 6) prior, with its mean of 0.5 on unit-scaled
inputs, does badly as inputs are added. The 20-input Manu adds 8 inputs that do nothing to each
root node, which is the case the new default was made for. So the published comparison is SAAS
against a prior known to fail in that setting, not against "the usual priors" or "a standard fit"
in the installed library (`test_audit.py::test_map_baseline_uses_the_priors_from_before_botorch_012`).

**Evidence.** [`audit/map_prior_rerun.py`](audit/map_prior_rerun.py) reruns the published MAP arms
through the audited code path (`orc/step3.py run --nodes map`, same seeds, designs and settings)
with one function replaced: `dimscaled` keeps the repo's Matern-5/2 ARD kernel and gives it the
installed default's priors (`get_covar_module_with_dim_scaled_prior`, the default LogNormal noise
prior, outputs standardized as before). BoTorch's default kernel is RBF with that same prior; the
kernel was kept so that the priors are the one change. The model the rerun hands to the
acquisition is the fitted GP to 1e-13
(`test_audit.py::test_the_reruns_default_prior_model_is_the_fitted_gp`). Regret at the end of the
run, as a factor between geometric means with the paired d
([`audit/map_prior_output.md`](audit/map_prior_output.md) has each arm along the run). Every
interval is this audit's bootstrap of the per-seed differences, so in the published column an
end can differ from the printed one in the second decimal (the text prints the two 20-input Manu
rows as [+0.28, +1.54] and [+0.82, +1.59]):

| arm (seeds) | published: MAP with the pre-0.12 priors over SAAS (a) | rerun: MAP with the installed default priors over SAAS (a) | the rerun against the published MAP |
|---|---|---|---|
| LPBF network, EIFN, best evaluated point (48) | 4.9x, +0.69 [+0.57, +0.82] | **2.5x**, +0.40 [+0.27, +0.53] | 2.0x lower, -0.29 [-0.39, -0.20] |
| LPBF network, EIFN, the model's recommendation (48) | 3.8x, +0.58 [+0.39, +0.77] | 2.7x, +0.44 [+0.25, +0.62] | 1.4x lower, -0.14 [-0.30, +0.00], p = 0.07 |
| 20-input Manu, EIFN (24) | 8.0x, +0.90 [+0.26, +1.57] | 4.2x, +0.62 [+0.01, +1.24], p = 0.07 | 1.9x lower, -0.28 [-0.77, +0.20], p = 0.27 |
| 20-input Manu, EIFN, the rerun with a wider acquisition search (24) | | **1.2x the other way**, -0.09 [-0.75, +0.57], p = 0.80 | 9.8x lower, -0.99 [-1.51, -0.48] |
| 20-input Manu, pKGFN, at cost 2240 (24) | 15.8x, +1.20 [+0.82, +1.58] | **1.2x**, +0.07 [-0.04, +0.19], p = 0.25 | 13x lower, -1.12 [-1.54, -0.72] |

The end-of-run factors hide four things.

- **LPBF network.** The prior is worth the same 0.24 to 0.33 at every checkpoint from 4
  evaluations to 24, so the published 3.4x to 5.0x becomes 1.9x to 2.5x throughout; on the
  model's recommendation it is worth less (1.4x, interval reaching 0). SAAS (a) stays ahead of
  the rerun on 40 of 48 seeds, and the median model (d), a point estimate taken from the same
  NUTS draws, on 33 of 48 (1.6x, +0.20 [+0.09, +0.31]).
- **20-input Manu, pKGFN.** At the end of the budget the rerun is level with SAAS because both
  sit on Manu's plateau (finding 8; regret 4.2e-4 against 3.5e-4), which the published MAP arm
  had not reached (5.6e-3). Before that SAAS is far ahead of the rerun as well: 23x at cost 840
  (+1.37 [+0.97, +1.76]), 9x at 1120, 1.7x at 1400, and 1.2x to 1.3x with intervals that reach 0
  from 1680 on. So the "16 times" is the old prior, and what a MAP fit with current priors loses to SAAS here is
  time: it is on the plateau after 12 to 16 evaluations' worth of spend, SAAS after 8.
- **20-input Manu, EIFN.** The "8 times" is an end point and a count of runs. Along the
  published runs MAP over SAAS is 1.7x to 2.6x from 4 evaluations to 20, with intervals that
  include 0 from 8 on, and 8.0x at 24. What grows is the gap between runs that keep improving and
  runs that have stopped on a local optimum of the function: 10 of 24 published MAP runs end
  above 0.01, 8 of them at a regret of 0.129 to 0.130, where the function has a local optimum
  (the optimum's first two inputs, the other two at the opposite end of their ranges;
  `test_audit.py::test_manu_has_a_local_optimum_where_the_stuck_map_runs_end`), against 3 of 24
  SAAS runs (8 seeds for MAP only, 1 for SAAS only; exact paired p = 0.04). The default
  priors leave that count at 10 of 24, 7 of them the same seeds, and the rerun is level with
  SAAS until 16 evaluations (from 1.2x behind to 2.0x ahead, every interval including 0). So
  under the published search the prior is not shown to matter on this arm, and MAP against SAAS
  is a difference in how often a run ends on a local optimum: on the 13 seeds where neither run
  ends above 0.01 the published MAP arm is level with SAAS (+0.09 [-0.58, +0.75]), and so is the
  rerun on its 13 (-0.24 [-0.83, +0.38]).
- **20-input Manu, EIFN: the prior and the search together.** The published search is 4
  restarts from 128 raw samples, the setting chosen for Manu's 4 inputs. Both MAP arms were rerun
  with 16 restarts from 512 raw samples (same models, seeds, designs and iteration limit; finding
  9 has the detail). Geometric-mean final regret on the runner:

  | | published search | wider search |
  |---|---|---|
  | published priors (24 seeds) | 4.1e-3 | 5.2e-3 |
  | default priors (24 seeds) | 2.9e-3 | 5.6e-4 |
  | SAAS (a), ORC's runs (24 seeds) | 6.9e-4 | not run |

  Neither change alone closes the gap to SAAS: the default priors under the published search are
  worth 1.9x against ORC's arm (p = 0.27), and the wider search under the published priors ends 1.3x higher
  (+0.11 [-0.36, +0.54]), which leaves it 7.6x behind SAAS (+0.88 [+0.19, +1.56]), about the published factor.
  Together they are worth 9.8x (-0.99 [-1.51, -0.48]), and the MAP arm is then level with
  the published SAAS arm (-0.09 [-0.75, +0.57]), whose search is the narrow one. With the wider
  search the prior is worth 9.3x (-0.97 [-1.46, -0.50], p = 0.001), and with the default priors the search is
  worth 5.1x (-0.71 [-1.19, -0.23], p = 0.009), all of it in the last four evaluations. So the "8 times" is the
  outdated prior and the narrow search together; what a wider search would do for the SAAS arms
  was not run (finding 9).

**Why the old priors do badly** (first session; `audit/eifn_review_map_priors_hd.py` and
`eifn_review_step1_priors.py`). On the 20-input Manu's root nodes (10 inputs, 2 of them active)
the old priors leave the fit no better than the mean at 20 and at 32 points (error over the box
1.03 and 0.92 of the output's standard deviation, medians of 8 fits), where the default priors
reach 0.39 and 0.29 and a MAP fit under the SAAS prior 0.33 and 0.32. On the LPBF network, one acquisition from the
same 16 points on 24 seeds, scored on the true function (the new picks computed on the runner,
whose replay of the old-prior pick matches the committed file to 5e-8): the old-prior MAP's pick is +0.55 [+0.35, +0.78]
behind (a)'s, the default-prior MAP's +0.24 [+0.06, +0.43], and the default is better than the
old by -0.31 [-0.50, -0.11], the size of the whole-run difference. A MAP fit under the SAAS prior
itself is +0.50 [+0.26, +0.75] behind (a) at that step, no better than the old priors.

**Tried to disprove it.** (1) *Is it the machine and not the prior?* The repo's MAP arm was
rerun unchanged on the runner (`old`) for each of the three arms. On the 20-input Manu with
pKGFN the runner repeats ORC's committed runs step for step (4 of 4 seeds; finding 13 says why
that arm can). On the LPBF network a rerun cannot match ORC's run step for step: the noise is a
hash of the input bytes (finding 13), so the first 5e-8 difference in a pick starts a different
run, and the check is statistical. On 19 seeds the runner's unchanged arm ends where ORC's does
(+0.02 [-0.15, +0.19]; -0.05 [-0.29, +0.19] by the model's recommendation), and the default
prior against it, both on the runner, is -0.36 [-0.55, -0.17] (p = 0.003, better on 14 of 19),
which agrees with the -0.29 against ORC's arm in the table. On the 20-input Manu with EIFN the
runner's unchanged arm is level with ORC's too (-0.13 [-0.60, +0.34] on the 24 seeds; 12 of
24 runs end stuck, against ORC's 10), and the default prior against it on the runner is -0.15
[-0.74, +0.43], no clearer than against ORC's arm. (2) *Is the
rerun a different model by accident?* No: its packed model equals the fitted GP, and the pKGFN
scoring step rebuilt each rerun's models and matched the run's own record at 7 of 7 checkpoints
on every seed. (3) *Is the comparison paired fairly?* The SAAS arms are ORC's committed runs and
the reruns are the runner's, from the same seeds and designs; the same-machine evidence is the
one-step replay above. (4) What the reruns do not separate: the prior from the inference. The
remaining lead is of SAAS fit by NUTS over a point estimate with another prior, and the one-step
replay suggests the SAAS prior without NUTS would not have it. No arm fits the default prior by
NUTS. The 4-input Manu rows (MAP level with SAAS for EIFN, 1.8x behind for pKGFN) were not rerun,
and neither was BoTorch's default RBF kernel.

**Claims touched, and by how much.** Recommendation 3's direction stands on the LPBF network: a
fully Bayesian SAAS fit ends 2.5 times lower than a MAP GP with current priors, and 1.6 times
lower even as a point estimate. Its three numbers do not. "4.9 times" is 2.5; "16 times (pKGFN)"
is 1.2 with an interval that includes 1 at the end of the budget, and a large lead before it
(23x at cost 840);
"8 times (EIFN)" is 4.2 with an interval that touches 1 once the priors are current, and gone
once the acquisition search is widened as well (1.2 times the other way, with an interval from
5.6 times lower to 3.7 times higher). It takes both: with the published priors the wider search
does not help. The SAAS arms were not rerun with that search.
"A MAP GP with the usual priors" and the narration's "a standard fit without the SAAS prior"
describe priors that BoTorch replaced in 0.12; the pinned version is 0.17.2. The sentence that the regret
"came mostly from the prior's fit" (`MCMC_DIMENSION.md:63-64`) is not what the reruns show on
the LPBF network: 0.29 of the 0.69 was the outdated prior, and these arms cannot assign the
other 0.40 to the prior or to NUTS.

**Smallest fix or check.** Replace the MAP arm's priors with the installed default (one function)
and rerun the three MAP arrays on ORC, where they take minutes; or keep the arm and call it what
it is, a MAP GP with BoTorch's pre-0.12 priors. To say "prior" and not "inference", add one arm:
NUTS with the default prior, or MAP with the SAAS prior.

### 5. "pKGFN led EIFN at every budget" holds on one of the two published scores (confirmed)

**Where.** `MCMC_DIMENSION.md:109-113` ("partial evaluations beat full ones at equal cost at every
budget up to the full one", "pKGFN ... led EIFN at every budget") and `:909-910` ("Yes, at every
budget"); the PR 468 description ("pKGFN leads EIFN at every budget"). `orc/RESULTS.md:977-985`
and `MCMC_DIMENSION.md:919-921` do say that by C's rule pKGFN trails at 2 and 4; the two
headlines dropped it. The scores: `pkgfn_lpbf.py:578-592` and `orc/lpbf.py:145-160`.

**Evidence** ([`audit/recompute_464_output.md`](audit/recompute_464_output.md), sections 2, 4 and
5; [`audit/alt_scores_464_output.md`](audit/alt_scores_464_output.md)). pKGFN (a) minus EIFN,
48 seeds:

| score | budgets 1 to 6 | budget 8 | budgets 12 to 24 |
|---|---|---|---|
| refined recommendation, EIFN `sample_around_best` | -0.18 [-0.29, -0.07] | -0.12 [-0.29, +0.05] | -0.24 [-0.37, -0.11] |
| C's rule, the two EIFN arms pooled | +0.20 [+0.13, +0.27], EIFN ahead | level | -0.21 [-0.32, -0.10] |
| pKGFN refined, EIFN (pooled) by C's rule: each arm's better rule early | -0.06 [-0.15, +0.03] | +0.02 [-0.14, +0.17] | -0.17 [-0.29, -0.06] |
| best measured point (no model, no oracle) | EIFN 5x to 7x ahead at 2 and 4 | +0.01 to +0.16 | -0.23 to -0.47, pKGFN 1.7x to 3x ahead |
| best completed point, noiseless (the oracle score of PR 381's item C) | EIFN 7x to 9x ahead at 2 and 4 | EIFN 2.6x to 3.5x ahead | -0.02 to +0.13, level |

On the refined score pKGFN is ahead at all 24 integer budgets, with the interval below 0 at 21 of
them. By C's rule EIFN is ahead at budgets 1 to 5 (1 to 6 against C's own EIFN runs).

Two things make the early comparison hard to read either way. C's rule cannot credit pKGFN early:
no point of its 1024-point grid has a regret below 1.06e-2 (21 of the 1024 are inside the window;
`test_audit.py::test_recommendation_grid_cannot_score_below_1e2`), and no pKGFN run is under
that floor at budgets 2 or 4 (a median of 0 new complete points by then). And the refined score at one state is noisy early: at budget 2
the published d is -0.23, the first state at or past the budget gives -0.13, and the mean over the
last full evaluation's worth of states -0.15 (at 16 and 24 the three agree to 0.03). The refined
score is also the worse one for EIFN before 16: its refined regret is 12% to 23% above its own
C's-rule regret at budgets 2 to 16 (finding 2 says why a polished plug-in maximizer is risky). With
each arm on the rule that suits it early, the lead over budgets 1 to 6 is the table's third row:
not distinguishable from none.

**A caution on the best measured point** (second session). It is the one score that needs no
model and no oracle, and the first draft counted it as support for the late lead. It is weak
support. EIFN's regret on it does not fall with the budget (13.4e-3 at 2, 13.8e-3 at 24, while
its recommendation improves from 13.2e-3 to 5.4e-3), and the point with the best measured
objective truly violates the window on 40 of 48 seeds for EIFN and 34 of 48 for pKGFN at 24: the
best of many noisy readings next to a limit is usually a point whose noise made it look
feasible. EIFN picks among 40 complete evaluations and pKGFN among a median of 26, so part of
pKGFN's 2.7x on this score is having fewer chances to be fooled, not knowing more.

**Claims touched, and by how much.** "At every budget" becomes "from about 12 full evaluations on,
by the model's recommendation under either rule; before 8, only by the refined recommendation".
The late lead is the robust part: it holds against either EIFN arm on both recommendation scores
(against C's own runs the interval excludes 0 at nine of the ten budgets from 14 to 23, and not
at 21 or 24; finding 6). On the
oracle score there is no lead at any budget.

**Smallest fix or check.** Wording, in recommendation 9 and the PR 468 description.

### 6. "Still 1.5 times lower" at 24 depends on which EIFN arm and on a few seeds (confirmed)

**Where.** `MCMC_DIMENSION.md:115-117`, the PR 468 description, narration `s4_lead24`;
`orc/RESULTS.md:968-990`. The comparator is the `sample_around_best` EIFN arm, added for this
issue; PR 381's own EIFN runs on the same seeds, design and fits (C's runs) are the other.

**Evidence** ([`audit/recompute_464_output.md`](audit/recompute_464_output.md), sections 4 and 5;
`test_audit.py::test_lead_at_24_depends_on_the_eifn_arm`). pKGFN (a) minus EIFN at 24, 48 seeds:

| against | score | d | ratio of geometric means | seeds pKGFN better |
|---|---|---|---|---|
| EIFN `sample_around_best` | refined | -0.19 [-0.34, -0.05], p = 0.016 | 1.54x | 31 |
| EIFN `sample_around_best` | C's rule | -0.20 [-0.33, -0.06], p = 0.007 | 1.57x | 32 |
| EIFN, C's runs | C's rule | -0.12 [-0.31, +0.06], p = 0.21 | 1.33x | 26 |
| the two EIFN arms pooled | C's rule | -0.16 [-0.29, -0.03], p = 0.020 | 1.44x | |

"Times lower" is a ratio of geometric means, and the per-seed ratios have heavy tails: the median
per-seed ratio is 1.25x and the ratio of medians 1.31x (0.98 against C's runs). On the refined
score the Wilcoxon p is 0.037 and the sign test's 0.059; without the two most favorable seeds
(36 and 32) d is -0.13 (p = 0.055). Holm's adjustment over the seven published budgets gives
0.047 (refined) and 0.036 (C's rule). At 16 the lead survives all of this (Wilcoxon p = 0.002;
-0.20, p = 0.005, without the three most favorable seeds). Over budgets 12 to 24 together it
holds against every comparator (finding 5's table).

Issue 464 fixed "pKGFN against EIFN at equal cost, 48 seeds" in advance, and the request that
started the ORC session also named the baseline: "Reuse C's EIFN runs as the baseline if their
cost accounting matches" (it does: `orc/RESULTS.md:876-878`). The `sample_around_best` arm was
added by that session, at the same time as the pKGFN arrays and so before any result, as the
like-for-like arm for pKGFN's local candidates. Neither the score nor the budget was fixed. So
the comparison the request asked for is the table's third row, 1.33x with p = 0.21, and the
headline quotes the other arm. (The first draft of this audit said the EIFN arm had not been
fixed in advance; that was wrong, in the direction that understated this finding.)
`orc/RESULTS.md` and the narration (`s4_c`) give the 1.3x; recommendation 9 and the PR
description give only the 1.5x. The second session recomputed every number of this finding and
of finding 5 with code that shares nothing with the first session's
([`audit/recheck_464.py`](audit/recheck_464.py)): the same values to the printed digits.

**Claims touched, and by how much.** At 24: 1.3x to 1.5x, with an interval excluding 0 against one
EIFN arm of two. The lead at 16 and over the last half of the budget stands.

**Smallest fix or check.** Quote both arms where the 1.5x is quoted, or the pooled 1.4x.

### 7. EIFN pays for a new composition and powder at every evaluation; pKGFN prints on powders it has (the asymmetry is confirmed; that it carries part of the lead is likely, and a direct test on a MAP model points the same way; its size on the SAAS arm is unverified)

**Where.** `orc/lpbf.py:141` and `:176` (`cost += args.q * full`, with `full` = 1051: CALPHAD 1,
atomization and powder measurements 300, the five downstream experiments 750);
`orc/RESULTS.md:876-878` ("C's runs are a valid baseline as they are"); pKGFN's lineages,
`pkgfn_lpbf.py:146-240`.

**Evidence.** pKGFN (a) spends 62% of its budget on single tracks, nearly all on the 16 design
powders, and atomized 56 new compositions in 48 runs (`orc/RESULTS.md:1017-1061`). EIFN's 24
evaluations spend 24 x 301 = 7,224 of their 25,224 (29%) on a new composition and powder each.
By finding 1 that money buys almost nothing: the best design powder is within 0.4e-3 of the
optimum on every seed, and a full evaluation printed on a powder already made would cost 750. So
"partial evaluations beat full ones at equal cost" mixes two things: stopping part-way down the
network, which needs pKGFN, and not re-making the powder, which does not.

No arm separates them. The nearest question the committed runs answer
([`audit/reuse_counterfactual.py`](audit/reuse_counterfactual.py)): where is pKGFN when it has
spent what EIFN's n evaluations would cost at 750 each, next to the published design at the same
spend? Each seed's mean of d over n = 13 to 24 (spends of 9.3 to 17.1 full passes; the runs stop
at 24 evaluations, so nothing can be said past 17.1):

| pKGFN | EIFN arm, score | published design, same spend | EIFN at 750 an evaluation |
|---|---|---|---|
| (a) | `sample_around_best`, refined | -0.23 [-0.34, -0.12], 1.70x | -0.15 [-0.26, -0.03], p = 0.019, 1.40x |
| (a) | `sample_around_best`, C's rule | -0.23 [-0.35, -0.11], 1.69x | -0.13 [-0.25, -0.01], p = 0.044, 1.35x |
| (a) | C's runs, C's rule | -0.10 [-0.23, +0.02], 1.27x | -0.09 [-0.21, +0.03], 1.24x |
| (d) | `sample_around_best`, refined | -0.18 [-0.30, -0.06], 1.51x | -0.09 [-0.22, +0.03], p = 0.15, 1.24x |
| (d) | `sample_around_best`, C's rule | -0.16 [-0.29, -0.02], 1.44x | -0.06 [-0.21, +0.08], 1.15x |

At the last comparable point alone (EIFN's 24 evaluations, a spend of 17.1), pKGFN (a)'s refined
lead is -0.08 [-0.24, +0.07] (1.21x) against -0.27 (1.86x) for the published design at that
spend; single points are noisy, which is why the table averages.

**A direct test of the assumption** (second session;
[`audit/reuse_eifn_rerun.py`](audit/reuse_eifn_rerun.py),
[`audit/reuse_eifn_dimscaled_output.md`](audit/reuse_eifn_dimscaled_output.md)). The table above
is a counterfactual, not a run. It assumes that an EIFN restricted to powders already made would
do as well per evaluation as the EIFN that was run. An arm that does exactly that was run on the
MAP model (a SAAS seed takes an hour, a MAP seed minutes): the audited EIFN code path, with the
acquisition maximized over the eight process inputs on one of the seed's 16 design powders, the
six nodes downstream of the powder observed, 750 charged, and 33 evaluations (the spend of 24
full ones). It is compared with the same MAP model unrestricted at 1051 an evaluation (the
`dimscaled` reruns of finding 4), on the same seeds and designs. d is reuse minus unrestricted:

| comparison (21 seeds) | the model's recommendation (C's rule) | best evaluated point, noiseless |
|---|---|---|
| after the same number of evaluations (24) | -0.01 [-0.29, +0.29] | -0.09 [-0.24, +0.07] |
| at the same spend (33 evaluations against 24) | -0.15 [-0.41, +0.12], 1.4x | -0.20 [-0.36, -0.04], p = 0.03, 1.6x |
| at the same spend, each seed's mean over the second half of the budget | -0.15 [-0.34, +0.06], 1.4x | -0.19 [-0.33, -0.05], p = 0.02, 1.6x |

So the assumption holds as far as 21 seeds can show: per evaluation the restricted arm is level
with the unrestricted one. At equal spend it is ahead by 1.4 to 1.6 times, about what the
counterfactual takes off pKGFN's lead. On the best evaluated point the interval excludes 0; on
the model's recommendation, the kind of score the headline uses, it does not. It printed on a
median of 9 of its 16 design powders.

**What is still unverified.** The size on the arm that matters. The direct test is on a MAP
model with BoTorch's default priors, not on the SAAS arm pKGFN is compared with; it stopped at
21 of 24 seeds when the session's reruns ended (seeds 0 to 20, in order); and on the model's
recommendation its interval includes 0.

**Claims touched, and by how much.** Recommendation 9's headline, PR 468's first bullet, narration
`s4_lead16`, `s4_lead24` and `s6_partial`. About a third to a half of the lead could be the price
of the powders: 1.7x to 1.4x for (a), and (d)'s lead would lose its interval. Printing on a powder
already made is itself a partial evaluation, so "partial evaluations beat full ones" is not
contradicted; what is in question is whether the lead needs pKGFN's knowledge gradient and
lineages, or only that one shortcut, which EIFN can take too.

**Smallest fix or check.** One EIFN arm on the same 48 seeds that prints on a powder already
made and optimizes only the process inputs, charged 750 (about an hour a seed, like the
`sample_around_best` arm). Until then, say that the baseline atomizes a new powder at every
evaluation.

### 8. On Manu, no sentence compares pKGFN with EIFN: pKGFN is 8 to 37 times ahead for the first half of the budget and 12 times behind at its end (confirmed; the cause of the plateau is unverified)

**Where.** `MCMC_DIMENSION.md:324` (EIFN on Manu, q = 1: 2.85e-05) and `:506-511` (pKGFN on Manu,
q = 1: 3.57e-04). One table has the two in adjacent columns (`MCMC_DIMENSION.md:554-556`,
`orc/RESULTS.md:502-504`); no sentence compares them. Manu's
pKGFN: `mcmc_batch.py:361-375` (`node_candidates`), `:465-466`, `:494-527` (`run_pkgfn`), with
the defaults at `:820-821` (`--n-cand 16`, `--grid 64`).

**Evidence** ([`audit/manu_pkgfn_vs_eifn_output.md`](audit/manu_pkgfn_vs_eifn_output.md);
by cost, [`audit/recheck_other_output.md`](audit/recheck_other_output.md) section A, an
independent recheck in the second session whose by-cost numbers were then recomputed a third
time; `test_audit.py::test_manu_pkgfn_ends_behind_eifn_at_equal_cost` and
`::test_manu_pkgfn_is_ahead_of_eifn_for_the_first_half_of_the_budget`). Same 48 seeds and the
same 8 starting evaluations (the step-0 record is identical in the two families on 48 of 48
seeds). Final regret at cost 2240:

| | geometric mean | pKGFN minus EIFN, d | seeds pKGFN better |
|---|---|---|---|
| pKGFN (a), refined recommendation | 3.57e-4 | | |
| EIFN (a), default starts, best evaluated point | 2.85e-5 | +1.10 [+0.84, +1.34], 12.5x | 8 of 48 |
| EIFN (a), default starts, its own recommendation | 3.19e-5 | +1.05 [+0.79, +1.29], 11.2x | 8 of 48 |
| EIFN (a), local starts, best evaluated point | 2.97e-5 | +1.08 [+0.72, +1.40], 12.0x | 9 of 48 |

The problem is noiseless, so EIFN's best evaluated point is a score it could act on. pKGFN's
best *evaluated* final-node value is far worse than its recommendation (5.5e-2; it completes a
median of 15 final-node evaluations), so the refined recommendation is the score that favors it.
The gap is not a few seeds (median d +1.33). One regret in the local-starts row is under the
1e-6 floor (7.9e-7); none in the others.

The first session stopped there and reported "12 times behind at equal cost". That is true of
the end of the budget and of nothing before it. The same comparison at each of pKGFN's
checkpoints, (a) on both sides, EIFN by its best evaluated point:

| cost | pKGFN (a) | EIFN (a) | d | | seeds pKGFN better |
|---|---|---|---|---|---|
| 840 | 1.86e-3 | 6.82e-2 | -1.56 [-1.81, -1.32] | pKGFN 36.6x ahead | 45 of 48 |
| 1120 | 5.12e-4 | 1.45e-2 | -1.45 [-1.69, -1.21] | 28.4x ahead | 46 of 48 |
| 1400 | 4.34e-4 | 3.64e-3 | -0.92 [-1.20, -0.65] | 8.4x ahead | 40 of 48 |
| 1680 | 4.07e-4 | 5.35e-4 | -0.12 [-0.40, +0.16] | level | 26 of 48 |
| 1960 | 3.64e-4 | 1.04e-4 | +0.54 [+0.27, +0.81] | 3.5x behind | 14 of 48 |
| 2240 | 3.57e-4 | 2.85e-5 | +1.10 [+0.84, +1.34] | 12.5x behind | 8 of 48 |

With (d) on both sides the two cross at the same place (26x, 19x and 5.0x ahead up to 1400;
1.3x, 6.3x and 13.3x behind from 1680). With MAP on both sides pKGFN is level at 840 and behind
from 1120 on (21.8x at 2240). On the 20-input Manu (24 seeds) pKGFN (a) is ahead at every
checkpoint (24x, 67x, 39x, 24x and 8.9x) and still 1.9x ahead at 2240, with an interval that
includes 0 (-0.29 [-0.77, +0.17]); (d) the same (1.6x at 2240); MAP 1.1x to 2.8x behind and
level at 2240.

pKGFN's curve is a plateau, 5.1e-4 at cost 1120 and 3.6e-4 at 2240, and the plateau is one
input. All 48 final recommendations of pKGFN (a) have x3 on its upper bound, where the optimum
is, and x4 between -1 and -0.964, 25 of them at -1. The optimum is at
x = (-0.555, 0.085, 1.000, -0.955), and the same point with x4 = -1 has regret 5.14e-4, which
`MCMC_DIMENSION.md:514-515` says. Moving only x4 of each final recommendation to -0.955 leaves a
regret of at most 1.9e-6. So pKGFN finds three of the four inputs at under half of EIFN's cost
and then does not resolve the last 0.045 of the fourth within the budget, while EIFN gets there
over its last 8 evaluations.

Two cautions about the 12x. By arithmetic mean pKGFN ends lower (4.0e-4 against 6.6e-4): EIFN
has 2 seeds above 1e-3 and 7 above the corner-point regret, pKGFN none above 5.2e-4, and the
geometric mean rewards EIFN's many runs below 1e-4. And the two scores are not one rule:
pKGFN's is a maximizer of the posterior mean refined by L-BFGS-B; EIFN's recorded recommendation
is the best of 1,024 Sobol points and its evaluated points by posterior mean, with no gradient
step (`mcmc_batch.py:345`). At the shared starting state, with the same models and no difference
in data, the refined score is 1.8x below the best evaluated point (-0.26 [-0.39, -0.15]). That
favors pKGFN, so it does not explain the end; it is part of the early lead.

**Why the cause of the plateau is unverified.** Manu's pKGFN has the known candidate-search gap
in a cruder form than the LPBF version: 16 candidates per node, Sobol points for the two root
nodes and observed parent values for the others, a 64-point Sobol inner set, no candidates near
the recommendation and no gradient step. That could be what keeps x4 from being resolved, and
so could the number of final-node evaluations (a median of 15 against EIFN's 24). Neither was
run.

**Claims touched, and by how much.** Issue 464's question is whether partial evaluations pay
off. On Manu they do for any target looser than about 5e-4, by more than on the LPBF network
(pKGFN is where EIFN gets at cost 1680 by cost 1120), and they stop paying below it. The first
session's draft of this finding counted Manu against issue 464's headline ("behind on the other
by 12x"), and its comment listed "ends 12x behind EIFN at equal cost" with no by-cost view. That
reading is withdrawn: Manu is a mixed result that the published text does not report at all.
It also bears on every comparison between pKGFN variants at the end of Manu's budget (MC pending
points against fantasy models, (d) against (a), MAP against SAAS; `MCMC_DIMENSION.md:506-511`
and `:554-560`): those arms sit on the plateau, so a difference there says how many runs left
the corner, as `MCMC_DIMENSION.md:514-515` itself says, and little about which variant models
better.

**Smallest fix or check.** Put the by-cost comparison where the two tables are. To find the
cause of the plateau, run Manu's pKGFN with the LPBF version's inner set (local candidates and
the recommendation) on the 48 seeds.

### 9. EIFN's acquisition search, set for 4 inputs, is too narrow for 20: on the 20-input Manu a wider search lowers the MAP arm's final regret 5 times and brings it level with SAAS (confirmed on that arm by a rerun; the published-prior arm there and the LPBF network's MAP arm do not show a gain from the same search; no SAAS arm was rerun)

**Where.** `mcmc_batch.py:187-192` (`_opt`) with the defaults of `orc/step3.py:373-375`: 4
L-BFGS-B restarts picked from 128 raw samples, 100 iterations (`MCMC_DIMENSION.md:303-304`,
set for Manu's 4 inputs and carried to the LPBF network's 13 at `:611-612`). BOFN's own code scales both with the dimension (10 restarts and
100 raw samples per input, plus the posterior-mean maximizer as a start). `mcmc_batch.py:50`
silences all warnings, and BoTorch only logs at INFO when L-BFGS-B stops at its iteration limit,
so a short search leaves no trace in the logs.

**Evidence.** The test holds the acquisition function fixed and changes only the seed of the
raw samples. A search that finds the maximum reaches the same value whatever that seed.

1. *Three states of item C's runs* ([`audit/eifn_review_search.py`](audit/eifn_review_search.py),
   output in [`audit/eifn_review_search_output.txt`](audit/eifn_review_search_output.txt)). Each
   state is rebuilt from the run's file; the rebuilt incumbent equals the file's `best_f` and the
   run's own seed returns the file's pick, so the rebuild is the run's.

   | state | log EI reached with the run's seed | with other seeds |
   |---|---|---|
   | MAP arm, seed 0, before step 9 | -8.85 | -7.13, -6.24, -7.06, -8.27, -6.48 |
   | (d), seed 0, before step 4 | -6.53 | -6.81, -6.49, -7.53, -32.9 |
   | (a) on the same data and draws | -7.28 | -6.10, -6.12 |

   At the MAP state the published pick is the worst of six, 13.5 times lower in EI than the best,
   and the six picks are 0.67 to 0.92 apart in the unit box. The (d) search that ended at -32.9
   stopped where no sample beats the incumbent.

2. *The arm pKGFN is compared with* ([`audit/search_miss.py`](audit/search_miss.py),
   [`audit/search_miss_output.md`](audit/search_miss_output.md)). Issue 464's baseline adds
   `sample_around_best` starts: half of the raw samples are drawn around the best observed points.
   The same test on states of those runs, each rebuilt from its file, and two more searches:
   the acquisition searched the way item C's runs search it (Sobol raw samples only), and the
   published search given 400 iterations instead of 100.

   | state | rebuilt incumbent minus the file's | log EI reached by the published search | three other seeds, same kind of starts | 16 restarts from 512 raw samples | four searches from Sobol starts only | 400 iterations |
   |---|---|---|---|---|---|---|
   | seed 0, before step 8 | +2e-16 | -6.76 | -6.76, -6.82, -6.96 | -6.91 | not run | not run |
   | seed 1, before step 12 | +7e-16 | -6.95 | -6.95, -6.96, -6.97 | -6.95 | not run | not run |
   | seed 2, before step 16 | -7e-16 | -7.09 | -7.09, -7.10, -7.09 | -7.25 | not run | not run |
   | seed 3, before step 20 | -9e-05 | -7.69 | -7.69, -7.69, -7.69 | -7.70 | not run | not run |
   | seed 4, before step 6 | -7e-16 | -5.49 | -5.49, -5.49, -5.49 | -5.49 | -5.52, -5.49, -5.49, -5.51 | -5.49 |
   | seed 5, before step 24 | -2e-15 | -7.97 | -7.97, -7.97, -7.98 | -8.00 | -7.21, -7.25, -7.21, -7.19 | -7.97 |
   | seed 6, before step 10 | -3e-16 | -6.72 | not run | not run | -6.75, -6.82, -7.04, -6.87 | not run |
   | seed 7, before step 14 | -4e-16 | -7.09 | not run | not run | -7.10, -7.23, -7.16, -8.10 | not run |
   | seed 8, before step 18 | +5e-05 | -6.84 | not run | not run | -8.95, -7.03, -7.05, -11.13 | not run |
   | seed 9, before step 22 | -3e-05 | -6.83 | not run | not run | -7.15, -6.94, -9.75, -6.84 | not run |
   | seed 10, before step 12 | -1e-15 | -6.19 | not run | not run | -8.08, -6.25, -6.24, -6.24 | not run |

   The published search is steady: with other seeds for the same kind of starts it is within 0.1
   of the best at 6 of 6 states, and 400 iterations change nothing at the 2 states tried. Steady
   is not always maximal. At 1 of the 7 states where Sobol-only searches were also run (seed 5,
   before step 24), all four of them found a point with 2.1 to 2.2 times the expected improvement
   of the published pick (0.73 to 0.78 in log EI, 0.79 to 0.82 on a 2048-sample reference), far
   from the best observed points. At the other 6 the published search reaches at least what the
   best of the four does, and at 4 of those the Sobol-only searches are 1.0 to 4.1 apart among
   themselves, which is item C's picture again. So `sample_around_best` makes the search
   converge, to the best maximum near the points the run already has; it is the better of the two
   searches at most states and can miss a higher maximum elsewhere. The rebuilt incumbent is the
   file's to rounding at 8 of the 11 states and within 9e-5 at the other 3.

   At these single steps a 16-restart search from 512 raw samples of the same kind is no better,
   and at two states it is worse (by 0.15 and 0.16 in log EI).
   With the pinned scipy (1.18.1), BoTorch 0.17.2 does not use its per-restart L-BFGS-B and
   optimizes all restarts as one problem under the one 100-iteration limit
   (`mcmc_batch.py:187-192`; `test_audit.py::test_restarts_share_one_lbfgsb_problem_with_the_pinned_scipy`),
   so more restarts make the search wider and not deeper.

3. *The two EIFN arms against each other, in the committed runs*
   ([`audit/recheck_464_output.md`](audit/recheck_464_output.md), section 4). The arm with the
   steadier search does not end lower: `sample_around_best` minus item C's (a) runs, by C's rule,
   is +0.17 [+0.03, +0.31] at 8 evaluations and +0.16 [+0.02, +0.31] at 12 (behind), +0.07
   [-0.12, +0.27] at 24, and +0.04 [-0.11, +0.18] averaged over evaluations 13 to 24 (+0.05
   [-0.10, +0.18] on the oracle score).

4. *A wider search over whole runs* ([`audit/map_prior_rerun.py`](audit/map_prior_rerun.py) with
   `--restarts 16 --raw 512`; [`audit/map_prior_output.md`](audit/map_prior_output.md)). The MAP
   arms are the ones cheap enough to rerun whole. They search the way item C's runs do (Sobol raw
   samples only). Three were run again with 16 restarts from 512 raw samples in place of 4 from
   128: same model, seeds, designs and iteration limit, both searches on the runner. Final regret
   is a geometric mean over the seeds both searches have; d is wider minus published, paired by
   seed.

   | arm (seeds) | published search | wider search | d | runs that end above 0.01 |
   |---|---|---|---|---|
   | 20-input Manu, MAP with the default priors (24) | 2.9e-3 | 5.6e-4 | -0.71 [-1.19, -0.23], p = 0.009, 5.1x lower | 10, then 7 |
   | 20-input Manu, MAP with the published priors (24) | 4.1e-3 | 5.2e-3 | +0.11 [-0.36, +0.54], p = 0.66, 1.3x higher | 12, then 14 |
   | LPBF network, MAP with the default priors, best evaluated point (20) | 4.5e-3 | 3.7e-3 | -0.09 [-0.26, +0.08], p = 0.33, 1.2x lower | not applicable |
   | LPBF network, the same runs, the model's recommendation (20) | 1.3e-2 | 1.0e-2 | -0.11 [-0.33, +0.14], p = 0.40, 1.3x lower | not applicable |

   On the 20-input Manu the wider search frees 4 of the 10 runs that end on the local optimum of
   finding 4 and strands 1 that did not; on the 13 seeds that end below 0.01 with both searches
   it ends 5.7 times lower (-0.75 [-1.35, -0.20]), so the wider search's gain is in the late,
   precise steps as well as in the choice of basin. (That is a gain over a search both published
   arms share; between those two the gap is in the stuck runs, finding 4.) With it the MAP arm is level with the published SAAS (a) arm
   (-0.09 [-0.75, +0.57]; 5.6e-4 against 6.9e-4), which was searched with the published settings
   (`test_audit.py::test_a_wider_search_lowers_the_20_input_manu_map_arm_to_the_saas_arm`).
   The gain comes late: the two searches are level through 20 evaluations (-0.17 [-0.55, +0.20]
   at 20) and the wider one is ahead at each of the last four (-0.50, -0.63, -0.70 and -0.71 at
   21 to 24, every interval excluding 0). That is the stretch in which the published SAAS arm
   leaves the narrow-search MAP arm behind (they are level through 16 evaluations, 1.7 times apart at 20 with an interval that includes 0, and 4.2 at 24; finding 4), so the "8 times"
   and its removal are both about the last sixth of the run.

   The second row is the published arm with only its search changed, and it does not gain from the same search (1.3x higher, +0.11 [-0.36, +0.54], p = 0.66; 24 seeds):
   12 of its 24 runs end stuck with the published search and 14 with the wider one, and it stays 7.6x
   behind the published SAAS arm (+0.88 [+0.19, +1.56], p = 0.02). So on this problem the
   prior and the search have to change together. Under the published search the default priors
   are worth 1.9x against ORC's arm (-0.28 [-0.77, +0.20], p = 0.27) and 1.4x against the same arm rerun on the
   runner (-0.15 [-0.74, +0.43]); under the wider search they are worth 9.3x (-0.97 [-1.46, -0.50], p = 0.001; 24 seeds). The
   two changes together take the MAP arm 9.8x below the published one (-0.99 [-1.51, -0.48]), which is where
   the published SAAS arm is. A model that is no better than the mean in 20 inputs (finding 4)
   gives a wider search nothing to find, and a better model does not show under a search that
   misses its late, sharp maxima.

   On the LPBF network the same wider search is not shown to change the default-prior MAP arm's final regret: on the best evaluated point it ends 1.2 times lower with an interval that includes 0 (-0.09 [-0.26, +0.08], p = 0.33; 20 seeds, lower on 13), and on the model's recommendation it is 1.3 times lower (-0.11 [-0.33, +0.14]). The interval on the best evaluated point allows anything from 1.8 times lower to 1.2 times higher.

**What is and is not shown.** On the 20-input Manu the search settings cost the default-prior MAP arm a factor of 5 in final regret, all of it in the last four evaluations, and the published-prior arm nothing that 24 seeds can show (item 4). On the LPBF network the same search is not shown to change the MAP arm's final regret (item 4). There, single steps of item C's arms end well short of what another seed finds (item 1), and the arm with the steadier search ends level with them (item 3). No SAAS arm was rerun with a wider search: one seed of
EIFN (a) takes about an hour, and a comparison that could resolve 0.1 in log10 regret needs the
48.

**Tried to disprove it.** *The single steps.* The spread is not a rebuild error (the run's seed
reproduces the file's pick to 3e-3 or better). It is not MC noise in the 64-sample estimate: a
2048-sample reference of the same acquisition at each pick ranks the picks the same way (the
output's "reference" column). At step 1 the search is stable (replays match the files to 1e-10
for (d) and 5e-8 for MAP), so it is a property of the later, sharper acquisition surfaces. PR 381
itself found the same thing on the 4-input Manu and says so (`orc/RESULTS.md:282`: "4x the
restarts and raw samples recovers part of the gap"; `:590`: greedy's first step "from 4 restarts"
missed the best point); the settings were then carried unchanged to 13 and 20 inputs. *The whole
runs.* The two arms of each pair differ in the search settings and nothing else (each run's file
records them: 16 and 512 against 4 and 128), share seeds and designs, and are compared by seed.
On the 20-input Manu's default-prior arm the gain is not a few runs (15 of 24 seeds end lower),
not only escapes from the local optimum (the 13 seeds that end below 0.01 either way), and not
one checkpoint (each of the last four evaluations). It is not a deeper search: the iteration
limit is the same and all restarts share it. And it is not general: the published-prior arm on
the same problem and the default-prior arm on the LPBF network were given the same search and do
not show it, which is why the finding is stated for one arm.

**Claims touched, and by how much.** *The 20-input Manu's EIFN numbers* (recommendation 3's "8
times", and "(d) still matches (a)", `MCMC_DIMENSION.md:570`): every arm there was searched with
the 4-input settings. The "8 times" survives a wider search as long as the MAP arm keeps its
published priors (7.6 times), so it is a fair measure of SAAS against those priors. Against
current priors it is 4.2 under the published search (finding 4) and gone under the wider one. So
the table does not show SAAS ahead of a MAP fit with the installed defaults on this problem;
whether it would be with the wider search on both sides was not run. *Item C's three arms on the LPBF network* share the search settings; the
one arm rerun with a wider search does not show a gain there, so the 2.5 times of finding 4 is
not put in question by this. *Issue 464's EIFN baseline*: the first comment's statement that it
is held back by a short search is not supported as written. Its search is the better of the two
at most states checked, the arm ends no lower than item C's, and the MAP arm on the same problem
does not gain from a wider search; no SAAS arm was rerun, so a small cost is not excluded.

**Smallest fix or check.** Scale the restarts and raw samples with the dimension, as BOFN's own
code does, raise the iteration limit with them (with the pinned scipy the restarts share one
limit), and log the L-BFGS-B stopping status instead of silencing it. To close the question
where it is open, rerun the SAAS EIFN arms of the 20-input Manu with the wider search (24 seeds
each, minutes a seed on ORC), and one EIFN arm of the LPBF network on its 48 seeds.

### 10. Issue 343, item C: the 1.6x and 4.9x are on an oracle score; by the model's recommendation the (a) over (d) factor is the end of a noisy curve (confirmed; one sentence of the first draft withdrawn)

**Where.** `MCMC_DIMENSION.md:619-622`, `:53-55` and `:62`; PR 381 (recommendations 2 and 3, and
"C" under Results); narration `s2_seeds` and `s2_result`. The score: `regret_best_observed`,
`orc/lpbf.py:145-151`, the best *noiseless* objective among the evaluated points.
`MCMC_DIMENSION.md:619-621` does name the score ("for the best evaluated point") and prints the
recommendation's d beside it, and `MCMC_DIMENSION.md:829-830` says what it is ("an oracle a lab
does not have"). The summary lines, `MCMC_DIMENSION.md:53-55` and `:62`, give the factors with
no score.

**Evidence** ([`audit/recompute_343_output.md`](audit/recompute_343_output.md), "Third session C"
and "LPBF network, q = 1: geometric-mean regret by scoring rule"; recomputed a second time with
independent code in [`audit/recheck_343_output.md`](audit/recheck_343_output.md);
`test_audit.py::test_item_c_headline_is_on_the_oracle_score` and
`::test_item_c_gap_by_recommendation_is_a_noisy_end_point`).

| score | (d) over (a) at 24 | at steps 20 to 24 | averaged over steps 17 to 24 | MAP over (a) at 24 | averaged over steps 17 to 24 |
|---|---|---|---|---|---|
| best evaluated point, noiseless (published headline) | 1.58x | 1.49x to 1.63x | 1.52x, d = -0.18 [-0.29, -0.07] | 4.95x | 4.7x, -0.67 [-0.79, -0.55] |
| the model's recommendation (C's rule) | 1.79x | 1.17x, 1.78x, 1.38x, 1.52x, 1.79x | 1.41x, d = -0.15 [-0.31, +0.01], p = 0.08 | 3.81x | 3.4x, -0.53 [-0.67, -0.39] |
| the point with the best measured objective | 1.60x | | | 1.92x | |

The noiseless value of an evaluated point is not something an experimenter has (in (a)'s runs
the point with the best measured objective ends worse than it on 44 of 48 seeds), and the text's
own item C says to report the model's recommendation on this network
(`MCMC_DIMENSION.md:629-632`). The direction is
the same on all three scores. On the oracle score the gap is steady over the last third of the
run. By the recommendation it is not: the value at 24 (-0.25, p = 0.018, 29 of 48 seeds) is the
largest of the last five steps, the interval of d excludes 0 at 8 of the 24 steps, and over the
last third (a) and (d) are not distinguishable (p = 0.08). MAP stays 2.9 to 4.0 times behind (a)
at every one of the last five steps.

**Withdrawn from the first draft.** It said that half of the gap by recommendation is there at
step 0, on the same 16 starting evaluations, and read that as "the starting model, not the
search". The arithmetic holds (-0.13 at step 0, p = 0.004; -0.13 [-0.35, +0.10] gained after).
The reading does not: the step-0 gap is gone by step 7 (+0.005), it does not predict a seed's
final gap (correlation -0.08), and the final gap is larger on the 22 seeds where the two arms
started from the same recommendation (-0.37) than on the other 26 (-0.16). The second session's
recomputation found this; the sentence and its test are replaced.

For scale ([`audit/random_anchor_output.md`](audit/random_anchor_output.md)): 24 uniformly random
evaluations end at 28e-3 on the oracle score, against 2.0e-3 for (a), 3.1e-3 for (d) and 9.8e-3
for the MAP arm, so every model-based arm is far ahead of random search there (issue 464's missing
random-search arm is about pKGFN's inner candidates, a different question; see below).

**Claims touched, and by how much.** The headline factors are oracle-score numbers. On the score
the PR recommends, MAP is 3 to 4 times behind (a), and (d) is 1.2 to 1.8 times behind depending
on the step: "(a) ahead of (d) on the LPBF network" stands on the oracle score and is not
established on the recommendation.

**Smallest fix or check.** At `MCMC_DIMENSION.md:53-55` and `:62`, name the score and say that it
is the oracle one; give the recommendation's factor as an average over the last steps, not the
end point.

### 11. Issue 343, item E at q = 2: the bold result rests on the 1e-6 regret floor, whose effect is one run (confirmed, and said more narrowly than in the first draft)

**Where.** `orc/analyze.py:31` (`FLOOR = 1e-6`, applied before the log);
`MCMC_DIMENSION.md:656-658`; PR 381 ("E ... **-0.31 [-0.62, -0.06]**").

**Evidence** ([`audit/recompute_343_output.md`](audit/recompute_343_output.md), Summary and
"Third session E"; [`audit/recheck_343_output.md`](audit/recheck_343_output.md), sections 11.1 to
11.5; `test_audit.py::test_item_e_q2_is_decided_by_the_regret_floor`).
`sample_around_best` minus local starts at q = 2: -0.31 [-0.62, -0.06], p = 0.024 as published;
with the regrets as recorded, -0.27 [-0.59, +0.04], p = 0.09; with a floor of 1e-7, already
-0.29 [-0.59, +0.00], p = 0.07. Five final regrets are under the floor, four of them in the
local-starts arm, so the floor removes part of that arm's best results. After Holm the published
p was already 0.073 (0.19 without the floor), and the conclusion drawn ("it is nowhere worse, so it can
replace `greedy_batch_local_starts`", `MCMC_DIMENSION.md:662`) does not need the q = 2 result.

The second session's independent recomputation reproduces every number and narrows the reading:

- *It is the mean that the floor decides.* A Wilcoxon signed-rank test gives p = 0.032 with the
  floor and 0.047 without; a sign test gives 0.11 either way (30 of 48 seeds).
- *The floor's effect is one run.* Seed 15 of the local-starts arm went from 2.6e-6 to 2.7e-8 at
  its last batch and is 79% of the shift. Without that seed the result is the same with and
  without the floor: -0.36 (p = 0.006) and -0.35 (p = 0.011).
- *The floored result leans on one run the other way.* On seed 45 the local-starts run stayed at
  a regret of 0.17; without it the published statistic is -0.22 [-0.44, -0.01], p = 0.050.

22 of the 66 published comparisons have at least one final regret under the floor (all on Manu,
none on the LPBF network); q = 2 is the only one whose interval changes sides. The q = 4 row's
upper end sits on 0 with or without the floor (+0.011 and +0.010 with the published resamples,
-0.002 and -0.005 with 10,000 others), so whether it excludes 0 is a matter of bootstrap
resamples, not of the floor.

**Claims touched, and by how much.** The bold in PR 381 and "2.0 times lower ... at q = 2"
(`MCMC_DIMENSION.md:85-86`): a difference of about 2x whose interval excludes 0 or not depending
on the floor, the test and one run. The first draft's "not distinguishable from level without
the floor" was too strong: that holds for the mean, not for the rank test.

**Smallest fix or check.** Report the unfloored d next to the floored one wherever a regret under
1e-6 enters, or state the floor as the resolution of the comparison.

### 12. EIFN's incumbent is a plug-in value: above the model's own expected objective in every arm, and above the truth in the (d) and MAP arms (confirmed as an inconsistency; whether it moves a published gap is untested)

**Where.** `orc/lpbf.py:91-97` (`_plugin_objective`) and `:132-134` (`incumbent`), used at
`:167`. `best_f` is the largest objective of the *propagated node means* over the evaluated
points. The EI it enters (`mcmc_network.NetworkQLogEI`) averages the objective of *sampled* node
values. The window penalty is a hinge, so at the same point the plug-in value sits above the
model's own expected objective, and the incumbent is not the quantity the samples are compared
with.

**Evidence** ([`audit/eifn_review_incumbent.py`](audit/eifn_review_incumbent.py),
[`audit/eifn_review_incumbent_files.py`](audit/eifn_review_incumbent_files.py) and their outputs;
[`audit/recheck_other_output.md`](audit/recheck_other_output.md) section B, an independent
recheck in the second session).

| | (a) | (d) | MAP |
|---|---|---|---|
| plug-in minus the model's expected objective at the incumbent, 24 starting states: mean (largest) | +0.011 (+0.059) | +0.007 (+0.040) | +0.011 (+0.059) |
| `best_f` minus the best true evaluated value, all steps of the 48 published runs [interval over seeds] | +0.0006 [-0.0004, +0.0017] | +0.0037 [+0.0022, +0.0054] | +0.0100 [+0.0069, +0.0134] |
| the best noisy observation minus the best true evaluated value, same steps | +0.0049 | +0.0071 | +0.0104 |
| share of steps with `best_f` above the true optimum | 18% | 21% | 22% |

For scale, the arms' final regrets are 0.0020, 0.0031 and 0.0098, and the yield-strength noise
sd is 0.0051. Three things the recheck added to the first session's table. Against the truth,
(a)'s incumbent is not shown to be inflated at all (its interval includes 0); (d)'s and the MAP
arm's are. The usual alternative, the best noisy observation (plain EI's incumbent), would be
more inflated than the plug-in value in (a) and (d) and the same in the MAP arm, so the plug-in
is the milder of the two choices, not a handicap peculiar to this code. And on the shared
starting data, (d)'s incumbent is above (a)'s by +0.0010 [-0.0003, +0.0022] over the 48 seeds
(the first session's "0.0015 to 0.003" was seeds 0 to 23 only). Where `best_f` is above the true
optimum no point can truly improve on it, and the search then favors uncertainty over the
region near the optimum: picks beat the best true value at 0% to 2% of such steps (0 of 256 in
the MAP arm), against 9% to 11% of the others (confounded: those are also the steps where a run
is already close).

**Tried to disprove that it matters, and could not tell either way.** The first session split
the seeds by whether (d)'s incumbent ever overshot the optimum, found the (a) over (d) gap no
larger where it did (-0.16 [-0.32, -0.01] on 30 seeds against -0.26 [-0.41, -0.11] on 18;
correlation with the share of such steps +0.03), and wrote "no sign that it drives a published
gap" in the first draft of this file (in its comment: "it does not look like the cause of that
gap"). The recheck shows that split could only have detected a difference of 0.31 (80% power),
more than the whole 0.20 gap, so it tests nothing. A measure that uses the size of the
inflation instead does go with the gap: the correlation over seeds between the gap and the
other arm's mean `best_f` minus best true value is -0.33 [-0.55, -0.03] for (d) and
-0.43 [-0.62, -0.23] for the MAP arm, and a least-squares line puts the gap at zero inflation
at -0.11 for (d) (all seeds: -0.20) and -0.53 for MAP (all seeds: -0.69). That is not a causal
estimate either: the inflation is measured during the run, and a run whose model is poor has
both a wrong incumbent and a bad end. At step 1, where the data are shared, the correlation is
absent (+0.09 for (d), -0.12 for MAP). A one-step replay with the expected-objective incumbent
at five states of one MAP run was inconclusive (better at 3, worse at 2).

**Claims touched, and by how much.** Item C's (a) over (d) and SAAS over MAP gaps. Unknown for
both: between none and, on the observational line above, half of the first and a quarter of the
second.

**Smallest fix or check.** Take the incumbent from the network's own posterior mean of the
objective at the evaluated points (`FullyBayesianNetwork.posterior`, `mcmc_network.py:482`) in
every arm, and rerun (a) and (d) on 8 to 16 seeds.

### 13. EIFN runs do not reproduce across machines, and on the LPBF network the noise is a hash of the input bytes (confirmed)

**Where.** `lpbf_problem.py:149-155` (`_noise`: sha256 of the row's bytes seeds the normal draw).

**Evidence.** The same code, seed and package versions on this runner and on ORC give the same
initial fit, and first chosen points that differ by 5e-8. The hash turns that into unrelated
noise, and the runs differ from step 2 on (LPBF MAP arm, seed 0;
`test_audit.py::test_noise_is_a_hash_of_the_input_bytes`). The 20-input Manu EIFN MAP arm, which
has no noise, also differs from ORC from step 1 on (final regret 2.7e-5 against 3.2e-5 for seed
0; rerun in the second session, with the same result), while its pKGFN MAP arm reproduced
ORC's committed runs step for step, to nine digits, on 4 of 4 seeds rerun. The difference is
the search: pKGFN picks among a fixed set of candidates, and EIFN's pick is the end point of an
L-BFGS-B run, where rounding differences between machines survive. On ORC itself every rerun and resume repeats exactly (72 of 72 cross-session reruns;
7,665 of 7,665 replayed steps).

**Claims touched, and by how much.** None of the published numbers. It limits what "reproduces"
means: a rerun elsewhere gives another sample from the same distribution, so checks made off ORC
(this audit's reruns included) compare distributions over seeds, not runs.

**Smallest fix or check.** Round the inputs (to 1e-6, say) before hashing, or say in the
reproduction notes that bitwise agreement needs ORC's nodes.

### Smaller points

Each is confirmed from the raw files unless marked; none changes a recommendation.

- **Fragile rows in issue 343** ([`audit/recompute_343_output.md`](audit/recompute_343_output.md)).
  The 20-input Manu EIFN "8 times" (`MCMC_DIMENSION.md:61-62`, `:570`) is +0.90 [+0.28, +1.54] on
  24 seeds with one seed at +5.11 (seed 5: MAP on the local optimum at 0.129, SAAS at the 1e-6
  floor); MAP is worse on 16 of 24, and without the three largest differences p = 0.08. The pKGFN
  "16 times" is solid as a comparison with that MAP arm (23 of 24 seeds). Finding 4 has what both
  become with current priors, and how they look before the end of the budget. Item B at q = 12 (+0.29,
  "2.0 times") is better on 27 of 48 seeds with a median difference of +0.08 (p = 0.057 without
  three seeds); q = 24 is solid. The bold pKGFN batch result at q = 4 on Manu (-0.12) has a
  median difference of 0.00.
- **Item D's "level with (a)"** (`MCMC_DIMENSION.md:52-54`): (a) minus (d) on Manu is -0.20
  (p = 0.21) at M = 32 and -0.22 (p = 0.075) at M = 64, and -0.21 (p = 0.035, post hoc) for the
  two averaged per seed. "Not shown to differ, leaning to (a)" is what the data give; the text
  says both, so this is wording only.
- **Item E's "default starts" arm** (`orc/followup_analyze.py:190-192`) is the first session's
  `pending` runs, not the like-for-like `pending_logmax`. Like for like the differences are -1.00,
  -1.44 and -0.83 (published -1.09, -1.21, -0.65): 7x to 28x instead of 4.5x to 16x, the same
  conclusion.
- **The knowledge-gradient fidelity probe** (`MCMC_DIMENSION.md:126-129`, `:936-950`;
  `orc/RESULTS.md:1271-1272`) has 4 to 8 seeds and at most 2 full evaluations of budget, with
  intervals of +/- 0.3 to 0.6 on d. "Changed which near-tied candidate won but not the regret or
  the groups chosen" is "could not have shown a change under about 2x"; with 32 fantasies it
  chose CALPHAD 159 times against 110. "Keep the knowledge gradient's 8 fantasies and 257 inner
  points" is a cost decision, not a finding that more would not help.
- **Compute ratios.** All 48 pKGFN (a) runs used 2 threads, pKGFN (d) and EIFN 1. "At a quarter
  of the compute, 5 times EIFN's compute per unit of budget against (a)'s 21 times"
  (`MCMC_DIMENSION.md:118-119`, narration `s4_d`, `s6_partial`) is wall-clock: in core-seconds (d) is about 0.12 of (a), and
  (a) about 43 times EIFN. PR 381's "1.9x the compute at q = 8" pairs runs from two sessions (2.1x
  within one).
- **The atomization-20 arm** (`orc/RESULTS.md:1007-1009`) is compared with the base arm at equal
  numbers of *its own* full passes (871 against 1051), so at "2" and "4" it has spent 17% less.
  The conclusion ("the shared cost does not drive it") does not depend on it.
- **Budget reading on Manu.** pKGFN arms are scored at the last state with cost <= 2240; EIFN
  arms are at exactly 2240. For q = 1 that state is at 2200 to 2240 (median 2235), and for q up
  to 8 no lower than 2010. For q = 12 and 24 it goes down to 1985 and 1545 (medians 2178 to 2188
  and 1978 to 2092), because a batch is large against what is left of the budget, so pKGFN's
  large-batch scores on Manu are at up to 41% less spend after the design than the EIFN scores
  beside them ([`audit/recheck_other_output.md`](audit/recheck_other_output.md), C5; the first
  session's "between 2010 and 2240" left those two out).
- **Density and tensile knowledge gradients are negative in over half the steps** (medians -7.9e-9
  and -1.2e-9; `orc/RESULTS.md:1068-1076`). With 8 fantasies and a discrete inner set the
  estimate's error is as large as the value for these groups, which is one more reason to read
  the "per dollar" ranking of near-tied groups as noisy (it bears on the two known gaps below).
- **Pre-specification** (`recompute_343_output.md`, "Fixed in advance, or chosen after seeing
  data"). A's test was fixed in advance, as the text says. B to E's criteria were in the note a
  day before the session; C's said only "the same signs as on Manu", with no score named. Issue
  464 fixed the arms' cost and seeds, and the request that started the ORC session named C's
  EIFN runs as the baseline; the score and the budget were not fixed (finding 6). The window in
  expectation inside pKGFN's inner maximum was chosen after the plug-in version was tried on
  seed 0's initial fit, as `orc/RESULTS.md:879-884` and `pkgfn_lpbf.py:58-59` say; seed 0 is one
  of the 48.
- **The repo's "Manu" is not the function of Buathong et al.** (confirmed by reading;
  `manufacturing_problem.py:57-100` against the authors'
  `partial_kgfn/test_functions/manufacter_gp.py:28-57`). The network, bounds and costs (5, 10,
  10, 45) are theirs. The node functions are not: each node here is a path of a current-BoTorch
  `SingleTaskGP` conditioned on 5 random points (lengthscales set by hand), where theirs is a prior draw from an empty
  model with the 0.8.4 defaults and an outputscale of 10 on the last node; the optimum is 1.2417
  here and -0.984 there. The conventions differ too (8 starting points against 2d + 1 = 9; the
  budget here includes the starting design; the authors score every method at the posterior-mean
  maximizer). `MCMC_DIMENSION.md:228` calls it "the four-node Manu network of Buathong et al.
  (2024)"; numbers on it cannot be set next to the paper's.
- **pKGFN's loop starts a step whenever any budget is left** (`pkgfn_lpbf.py:604`,
  `while cost < budget`), so every one of the 48 runs ends past the budget (by 1 to 272, median
  71); the authors' code never starts an evaluation that does not fit
  (`run_one_trial.py:403-410`). The published tables read the last state within the budget, so
  nothing past it is credited and pKGFN is scored a little under it. No number changes.
- **NUTS draws depend on the thread count; the first draft mistook that for an irreproducible
  refined score.** The same seed and data give different draws with 1 and 2 torch threads (node 7
  of seed 1 at step 60: first lengthscale draw 2.13 against 3.25). The 48 pKGFN (a) runs used 2
  threads, pKGFN (d) and EIFN 1 (the files' `threads`; `orc/pkgfn_lpbf.sh:92`), and the resume
  script keeps the 2 "so its steps match the died logs" (`orc/pkgfn_lpbf.sh:147`). The first
  session rebuilt pKGFN (a) states with 1 thread, found refined regrets 0.02 to 0.13 off in log10,
  and wrote that the refined score does not reproduce across machines. That was the audit's
  error. Rebuilt with 2 threads ([`audit/pkgfn_review_rebuild.py`](audit/pkgfn_review_rebuild.py),
  `PKGFN_REBUILD_THREADS=2`), the runs reproduce on the runner: every group's logged knowledge gradient to 6 digits or better
  at all 8 states rebuilt (the 7 later states of finding 3, and seed 0 at step 3), and the
  refined point to 1e-9 at 7 of the 8. With 1 thread
  the same state (seed 0, step 3) gives a C's-rule regret of 0.020 against the logged 0.043 and a
  CALPHAD knowledge gradient of 6.5e-6 against 2.15e-5. So a rerun or a rebuild must use the run's
  thread count. The job scripts set it (`orc/step3.sbatch:25`); no text says that the numbers
  depend on it. One residue is not explained: at seed 6, step 60, every group's knowledge gradient
  matches the log and the refined point does not (regret 0.0122 rebuilt against 0.0147 logged,
  0.19 apart in one input; the rebuilt point has the higher model objective), so the refinement
  has a dependence that the models and the thread count do not fix.
- **The refined recommendation's warm start is in one arm only.** pKGFN's refinement also starts
  from its previous refined point (`pkgfn_lpbf.py:585-587`); EIFN's does not
  (`orc/lpbf.py:154-159`). On the 48 starting fits it makes no difference (sound list).
  Later it can: at seven later states rebuilt exactly, dropping the warm start changes the
  refined regret by 0.00, -0.10 and +0.02 in log10 at step 60 (seeds 0, 3, 6), by 0.00 at step
  120 (seed 7), by +0.22 and +0.19 at step 180 (seeds 0, 3), and by -0.02 at the last step of
  seed 0's run. So at the two step-180 states the warm start is worth about what the lead is on
  that score, and at the one end-of-budget state rebuilt it is worth nothing. At one of the two
  it helps by crowding out a start: the refinement uses 3 starts, and without the warm start it
  reaches a higher model objective at a point that is worse in truth. Seven states cannot say
  which way it goes over 48 runs. The lead does not rest on it: C's rule has no refinement and
  gives the same lead (finding 5).
- **The initial-fit cache is keyed by seed only** (`mcmc_batch.py:160-166`) and would be reused
  under other NUTS settings. No harm found: each setting has its own output folder.
- **All warnings are silenced** (`mcmc_batch.py:50`), so an L-BFGS-B search that stops at its
  iteration limit leaves no trace (finding 9).
- **The stored LPBF optimum is 9.4e-6 low** (`lpbf_problem.py:251`, `optimum.json`): SLSQP from
  600 starts and Edison's analytic solve both reach 0.7282117 against the stored 0.7282023, with
  the keyholing constraint active. Every LPBF regret is 9.4e-6 too small, under 0.5% of any final
  geometric mean (`test_audit.py::test_stored_optimum_is_9e6_below_the_maximum`).

## The two known gaps: how far they reach

Both were given as known and are not re-found here: pKGFN scores 16 candidates per group with no
gradient step, and there is no random-search arm. PR 468's separate run is testing both on the
LPBF network. What this audit adds is where else they reach.

**The candidate search reaches PR 381's pKGFN on Manu, in a cruder form** (16 Sobol candidates
per root node, a 64-point inner set, no local candidates). There pKGFN is far ahead of EIFN for
the first half of the budget and then stays on a plateau one input short of the optimum, ending
12 times behind at equal cost; whether the search is why was not run: finding 8.

**EIFN's own search is a gap of another kind.** It optimizes its acquisition with BoTorch's
multi-start L-BFGS-B, so it has the gradient step pKGFN lacks, but from 4 restarts and 128 raw
samples whatever the dimension. On the 20-input Manu that costs the MAP arm with the default priors a factor of 5 in
final regret, and the arm with the published priors nothing that 24 seeds can show (finding 9). On the LPBF network single steps of item C's arms stop short of what another seed finds, and a whole-run rerun of the MAP arm with the wider search ends 1.2 times lower with an interval that includes 0 (20 seeds). On the `sample_around_best` arm that issue 464 compares pKGFN with, the
search is steady at every state checked and that arm ends no lower than item C's, so no cost to
issue 464's baseline is shown; none is excluded either, since no SAAS arm was rerun with a wider
search.

**No random-search arm, issue 343.** On the score that needs no model, random search is far
behind every model-based arm, so none of issue 343's EIFN comparisons is a comparison among
methods that are no better than chance: on Manu random search ends at 0.25 against about 3e-5 for
every EIFN arm ([`audit/random_anchor_manu_output.md`](audit/random_anchor_manu_output.md)), and on
the LPBF network at 28e-3 against 2.0e-3 to 9.8e-3
([`audit/random_anchor_output.md`](audit/random_anchor_output.md)). For pKGFN's *candidates* the
question stays open on both problems.

**The noisy knowledge gradient.** The density and tensile groups' knowledge gradient is negative
in more than half of pKGFN's steps on the LPBF network (`orc/RESULTS.md:1068-1076`, `:1087-1089`),
and the probe with 32 fantasies changed the choices from about the second step. Both say the
ranking of near-tied candidates is within the estimate's error.

**The discrete inner set reaches the reading of the knowledge gradient, not only the regret.**
Finding 3 shows that off the single tracks the logged values are a drift, with a gain of exactly
0 for most candidates. Part of that zero is the inner set: the inner maximum is over 257 points,
so a CALPHAD screen or a powder at a composition that none of the good points is near cannot
move it, whatever the fantasy says. A continuous inner search could give such a step a gain.
So the per-group table of `orc/RESULTS.md:1068-1076` cannot be read as "what each kind of
measurement is worth" until the inner search is fixed, which is one more thing PR 468's run on
the search can settle.

## What was checked and found sound

- **Every published number recomputes.** [`audit/recompute_343.py`](audit/recompute_343.py) and
  [`audit/recompute_464.py`](audit/recompute_464.py) read only the raw per-seed files and import
  none of the repo's analysis code. Issue 343: 66 of 66 published comparisons reproduce under the
  published rule. Issue 464: 88 of 88 regret cells, 95 of 95 paired entries, the spend,
  CALPHAD-stop and knowledge-gradient tables, the probe summary and the provenance counts.
- **The statistics are implemented correctly**: paired log10 differences, the percentile
  bootstrap, the two-sided sign-flip test and Holm's step-down adjustment. Paired t and Wilcoxon
  tests agree with the sign-flip p wherever the text draws a conclusion, except as noted in
  findings 6 and 11.
- **The LPBF optimum** holds to 1e-5 (smaller points, last item); the penalty of 1 is exact for the
  window (the keyholing multiplier at the optimum is 0.133, so any penalty above that gives the
  constrained maximum); stepping outside the window costs 6.5 times what backing off loses. **The
  Manu optimum** holds to 2.3e-13.
- **Costs**: the seven groups add up to 1051, every pKGFN step is charged its group's cost, and
  the budget rule (the last state at or under the budget) never credits pKGFN with spend past it.
- **Starting data**: on all 48 seeds the three arms of issue 464 start from the same 16
  evaluations (Sobol, the seed's), the same noisy values and the same NUTS draws; their step-0
  recommendations and regrets are identical
  (`test_audit.py::test_all_arms_start_from_the_same_state`).
- **No arm sees the truth.** Noise-free values are computed only to score regret
  (`orc/lpbf.py:145-160`, `pkgfn_lpbf.py:578-597`) and are stored in the records without being
  read back by any acquisition, fit or recommendation. A pKGFN evaluation is generated like a
  full one: the group's nodes from the noiseless chain at the lineage's inputs, plus noise on
  the observed nodes (`pkgfn_lpbf.py:221-234`), and both arms train on noisy parent readings.
- **The refined recommendation's warm start** (pKGFN's refinement also starts from its previous
  point, `pkgfn_lpbf.py:585-587`; EIFN's does not, `orc/lpbf.py:156`) gives pKGFN no advantage on
  the 48 initial fits: chaining four refinements changes log10 regret by -0.002 on average, and a
  2000-iteration refinement equals the 50-iteration one
  ([`audit/check_refine_chain.py`](audit/check_refine_chain.py)). Later in a run it moves
  single states by up to 0.2 in log10, in either direction (smaller points). C's rule, which
  has no refinement, gives the same lead at 16 and 24.
- **The EI estimator and the sample flow** (independent review, checks rerun here).
  `NetworkQLogEI` equals BoTorch's `qLogExpectedImprovement` to 4e-16 on a one-node network at
  q = 1, q = 3 and with pending points, with BoTorch's smoothing constants
  ([`audit/eifn_review_qlogei.py`](audit/eifn_review_qlogei.py)). Aligned draws, transforms, noise
  and gradients match a by-hand propagation to 7e-15, and a deliberately mis-paired control
  differs by 0.67 ([`audit/eifn_review_propagate.py`](audit/eifn_review_propagate.py)).
- **Fantasy models**: `condition_noiseless`, `fantasize_network` and the mixture conditioning
  match by-hand GP algebra to 3e-15, for exact and fitted noise; the disclosed
  `condition_on_observations` problem is as described (plain conditioning misses the conditioned
  values by 3.3e-2) ([`audit/eifn_review_conditioning.py`](audit/eifn_review_conditioning.py)).
- **NUTS fits are reproducible and in chain order**: a refit with the run's seed and thread count
  gives the cached draws to 4e-11 ([`audit/eifn_review_nuts_repro.py`](audit/eifn_review_nuts_repro.py);
  with another thread count it gives other draws, smaller points), and the
  stored draws are not sorted (rank correlations of the noise draws across nodes are what
  independent chains give), so pairing draw i of every node, option (a), samples the product of
  the nodes' posteriors as intended.
- **(d) is a coherent single GP**: the element-wise median of a node's draws has a log marginal
  likelihood 0.36 nats below the best draw's and never below the worst's, and predicts held-out
  node values as well as (a) (RMSE over sd 0.172 against 0.175;
  [`audit/eifn_review_fits.py`](audit/eifn_review_fits.py)). `torch.median` takes the lower of
  the two middle draws of 8 (`mcmc_network.py:151`), about 12% below the midpoint for
  lengthscales: a nit.
- **The MAP arm's optimizer is not what fails**: no retries in 40 fits, and the best of 8
  restarts from prior samples equals the default start
  ([`audit/eifn_review_map.py`](audit/eifn_review_map.py)). Part of its deficit is its prior (finding 4).
- **MC noise in EI is not a confound between (a) and (d)**: both use 64 base samples, and at the
  first step the 64-sample log EI at the pick is within 0.02 of a 2048-sample value for both.
- **pKGFN's ledger and records** (independent review, rerun here:
  [`audit/pkgfn_review_records.py`](audit/pkgfn_review_records.py), 48 runs, 16,883 steps, 22,259
  records, no violation). Each step is charged its group's cost once and the spend sums to the
  final cost; parent pointers and prefixes are consistent, with no duplicate records and at most
  one density and one tensile child per lineage; truth and noise recompute from the inputs alone
  to 1e-14; the standardized noise of pKGFN's own records has mean -0.006 and sd 1.005; the
  chosen step is always the logged largest value per cost; the inner set has 257 points at every
  step.
- **pKGFN's training data and arithmetic**: new records enter the node GPs with the same input
  layout as EIFN's and the parents' noisy observations
  ([`audit/pkgfn_review_inputs.py`](audit/pkgfn_review_inputs.py)); `mixture_fantasy_condition`
  matches the closed form to 1e-13, `propagate_mean_var` matches `propagate_mean` to 3e-13, and
  `lpbf_group_kg` matches explicit loops to 1e-16 and does not depend on `chunk`
  ([`audit/pkgfn_review_kg.py`](audit/pkgfn_review_kg.py)). What the knowledge gradient's value
  means is another matter (finding 3).
- **Provenance**: results files equal their logs at every one of 47,075 steps; the 23 resumed
  seeds replay their 7,665 logged steps exactly and do not differ from the other 25 in any
  headline difference; reading 32 of 48 runs from logs changes nothing.
- **Recommendation 7** (one Sobol sequence for all nodes): separately seeded one-dimensional Sobol
  normals do correlate by index, mean |corr| 0.64 at n = 64, against 0.02 for the columns of one
  engine.

## What was not checked

- **No BO-loop rerun of any SAAS arm.** The reruns here are the MAP arms (deterministic fits, a
  few minutes a seed). Findings 3, 7, 8, 9 and 12 each name the run that would settle them, and
  each needs SAAS arms on ORC: pKGFN with the drift removed from its knowledge gradient, EIFN
  (a) on the design powders, Manu's pKGFN with a working inner search, EIFN with a wider
  acquisition search (only MAP arms were rerun with one), and EIFN with a consistent incumbent.
- **pKGFN's states beyond the ones rebuilt.** A state of a published pKGFN (a) run takes about
  ten minutes of NUTS refits to rebuild, so the knowledge-gradient split (finding 3) rests on
  the starting states of 24 seeds and a handful of mid-run and late states of runs that were
  never resumed, not on a sample of all the runs' steps (about 16,800).
- **NUTS convergence.** One chain, 128 warmup steps, 8 kept draws per node, no diagnostics
  stored. The audit checked that refits reproduce and that held-out predictions are sound, not
  that 128 warmup steps reach the posterior.
- **The step-2 fixed-model numbers** (Wasserstein distances, the 11-13% understated spread,
  time and memory at M = 8 to 256) and the hosted-runner checks (greedy against exact batches,
  the Wilson bound) were recomputed from their stored files where a table exists but not rerun.
- **Batches (q > 1)** beyond the unit checks of pending points and fantasy conditioning: the
  q = 2 to 24 comparisons of issue 343 were recomputed from the raw files, not rerun.
- **`BOTORCH_MCMC_INTERNALS.md`**, the Zenodo bundle (`orc/zenodo/`, off limits), the figures
  and the video frames. The narration was checked line by line against the numbers, not the
  pictures.
- **pKGFN's inner search and the random-search arm on the LPBF network**: left to PR 468's run,
  as asked.

## Edison (rubber duck)

One Edison Analysis job, task `e2933b47-2de8-4128-b02a-fe13c7760ae7`: the question
([`audit/edison/question.md`](audit/edison/question.md)) attached `lpbf_problem.py`,
`bofn_expanded_demo.py`, the design points of seeds 0-9 and the 1024-point recommendation grid,
and asked for an independent recomputation of the optimum, the value of a fixed powder, the active
constraints and their multipliers, the grid's best regrets and the asymmetry at the boundary. It
gave none of the audit's numbers. The reply, the notebook, its code and results are in
[`audit/edison/`](audit/edison/) (e-mail addresses and phone numbers scrubbed with
`scripts/edison_redact.py`; none were found).

Its reply is an opinion, and each number used above was checked against the audit's own scripts:

| quantity | Edison | this audit |
|---|---|---|
| global maximum | 0.72821172 | 0.72821172 (`check_optimum.py`) |
| active constraint and multiplier | keyholing, 0.13331 | keyholing, 0.13331 |
| regret left with a random powder, median / largest (x 1e-3) | 0.75 / 1.64 (1,000 powders) | 0.74 / 1.59 (300 powders) |
| best design powder, seeds 0-9 (x 1e-3) | 0.031 to 0.263 | the same to 0.01 (`check_powder_value.json`, shifted by the 9.4e-6 of the stored optimum) |
| feasible grid points and the smallest grid regret | 21, 0.01058 | 21, 0.01057 (against the stored optimum) |
| loss per unit of boundary error, violating / safe side | 0.867 / 0.133 (6.5 to 1) | 0.867 / 0.133 |

Edison reduced the problem analytically (for a fixed powder the optimum is where depth / width
reaches 0.8 with speed and spot size at 1), which is a global argument the audit's multi-start
SLSQP is not; the two agree. Its last point, that an unbiased boundary estimate still has a
first-order expected shortfall of half the mean absolute error and that a small margin on the safe
side would lower it, is the reasoning behind finding 2; the audit tested it on the runs' own
models rather than taking it from the reply.

## How to rerun

From the repo root, with the packages of `orc/results/env/pip_freeze.txt` (and `pytest`):

```bash
python -m pytest benchmarks/partial_kgfn/audit/test_audit.py -q        # the findings as assertions, under a minute
python benchmarks/partial_kgfn/audit/recompute_343.py                  # issue 343 from the raw files
python benchmarks/partial_kgfn/audit/recompute_464.py                  # issue 464 from the raw files
python -m benchmarks.partial_kgfn.audit.<name>                         # every other script below
```

The reruns write one file per seed (or one line per state) and skip what is already there, so
an interrupted rerun continues where it stopped; `--summary` (or the analysis script) reads
whatever is on disk:

```bash
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
RAW=benchmarks/partial_kgfn/audit/map_rerun_raw
python -W ignore -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 47 --out $RAW/lpbf                                  # the LPBF MAP arm, default prior
python -W ignore -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 23 --problem manu_hd8 --out $RAW/manu_hd8           # 20-input Manu, EIFN
python -W ignore -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 23 --problem manu_hd8 --family pkgfn --out $RAW/manu_hd8   # and pKGFN
python -W ignore -m benchmarks.partial_kgfn.audit.map_prior_rerun old 0 23 --out $RAW/lpbf                                        # the repo's priors unchanged: the calibration (also with --problem manu_hd8, and --family pkgfn)
python -W ignore -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 23 --problem manu_hd8 --restarts 16 --raw 512 --out $RAW/manu_hd8   # a wider acquisition search
python -W ignore -m benchmarks.partial_kgfn.audit.map_prior_rerun old 0 23 --problem manu_hd8 --restarts 16 --raw 512 --out $RAW/manu_hd8         # the published priors with only the search widened
python -W ignore -m benchmarks.partial_kgfn.audit.map_prior_rerun dimscaled 0 23 --restarts 16 --raw 512 --out $RAW/lpbf                           # the wider search on the LPBF network
python -m benchmarks.partial_kgfn.audit.map_prior_analysis                                                                        # writes map_prior_output.md
python -W ignore -m benchmarks.partial_kgfn.audit.reuse_eifn_rerun 0 23 --evals 33 && python -m benchmarks.partial_kgfn.audit.reuse_eifn_rerun --summary
python -W ignore -m benchmarks.partial_kgfn.audit.rec_rule_check pkgfn_a 0 47 && python -m benchmarks.partial_kgfn.audit.rec_rule_check --summary
python -W ignore -m benchmarks.partial_kgfn.audit.kg_drift 0 0 && python -m benchmarks.partial_kgfn.audit.kg_drift --summary      # a starting state
# a mid-run state of a pKGFN (a) run: NUTS refits with the runs' 2 threads, then the fantasies redrawn 6 times
PKGFN_REBUILD_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_rebuild 0 60 6000
PKGFN_REBUILD_THREADS=2 python -W ignore -m benchmarks.partial_kgfn.audit.kg_replicates 0 60 6 && python -m benchmarks.partial_kgfn.audit.kg_replicates --summary
python -W ignore -m benchmarks.partial_kgfn.audit.search_miss 1 12 && python -m benchmarks.partial_kgfn.audit.search_miss --summary
```

| file in `audit/` | what it does |
|---|---|
| `test_audit.py` | each finding as an assertion on the problem or the committed per-seed files |
| `recompute_343.py`, `recompute_343_output.md`, `recompute_343_optimum_check.py` | issue 343's 66 published comparisons from the raw files, the regret floor, other tests, pre-specification |
| `recompute_464.py`, `recompute_464_output.md`, `recompute_464_per_seed.csv` | issue 464's tables from the raw files and logs, budget rules, other tests, both EIFN arms, provenance |
| `check_optimum.py` (`.json`, `_output.txt`) | the LPBF optimum by SLSQP, the multiplier, the recommendation grid's floor |
| `check_sensitivity.py` (`_output.md`) | which inputs matter near the optimum |
| `check_powder_value.py` (`.json`) | the regret left with the powder fixed and the process re-optimized |
| `decompose_regret.py` (`.json`, `_output.md`) | final regret as violation + yield shortfall and as powder + process |
| `boundary_margin.py` (`_output.md`) | the true keyholing constraint at each arm's recommendation: bias and scatter |
| `single_tracks.py` (`_output.md`) | where pKGFN puts its single tracks |
| `alt_scores_464.py` (`_output.md`) | pKGFN against EIFN on the best measured and best completed points |
| `reuse_counterfactual.py` (`_output.md`) | pKGFN at the spend of EIFN's evaluations at 750 each |
| `rec_rule_check.py` (`.jsonl`, `_output.md`) | refits each run's final models and recommends by the expected objective |
| `check_refine_chain.py` (`.jsonl`) | whether pKGFN's warm-started refinement helps it |
| `map_prior_rerun.py`, `map_prior_analysis.py`, `map_rerun_raw/`, `map_prior_output.md` | the MAP baseline rerun on the runner with BoTorch 0.17.2's default prior, unchanged (the calibration), and with a wider acquisition search: one file per seed as the audited code writes it, and the analysis that reads them |
| `eifn_review_step1_priors.py` (`.jsonl`, `_summary.txt`) | one acquisition step from the shared 16 points under four priors, 24 seeds |
| `kg_drift.py` (`.jsonl`, `_output.md`), `kg_replicates.py` (`.jsonl`, `_output.md`), `kg_sign_by_candidates.py` | the knowledge gradient split into gain and drift at rebuilt states; the same states with the 8 fantasies redrawn; signs of the logged values |
| `search_miss.py` (`.jsonl`, `_output.md`), `eifn_review_search.py` | EIFN's acquisition search with the acquisition held fixed and the raw-sample seed changed |
| `reuse_eifn_rerun.py`, `reuse_rerun_raw/`, `reuse_eifn_dimscaled_output.md` | a MAP EIFN arm that prints on the design powders at 750 an evaluation, against the same arm unrestricted |
| `count_matched.py` (`_output.md`) | second session: the scatter around the keyholing limit against the number of melt-pool measurements, three ways |
| `recheck_464.py` (`_output.md`), `s2_common.py` | second session: issue 464's comparisons recomputed again with new code |
| `recheck_343.py` (`_output.md`) | second session: findings 10 and 11 (issue 343, items C and E) recomputed from the raw files by an independent reviewer, with attempts to break them |
| `recheck_other.py` (`_output.md`) | second session: findings 8 and 12 and six smaller points recomputed from the raw files by a second independent reviewer; the Manu comparison by cost |
| `powder_value_de.py` (`_output.md`) | second session: the value of a fixed powder by a gradient-free global search |
| `eifn_review_*.py`, `pkgfn_review_*.py` and their outputs | the two independent reviewers' checks of EIFN and pKGFN, rerun here. `pkgfn_review_rebuild.py` refits a pKGFN run's state at a step; with `PKGFN_REBUILD_THREADS=2` (the runs' thread count) its draws go to `pkgfn_review_rebuild_cache_t2.json` and the state is the run's own. The files it wrote with 1 thread in the first session (`pkgfn_review_rebuild_output.jsonl`, `pkgfn_review_kg_late_output.txt`, `pkgfn_review_rebuild_cache.json`) are other draws from the same posteriors |
| `random_anchor.py`, `random_anchor_manu.py` (`_output.md`) | random search on the scores that need no model |
| `manu_pkgfn_vs_eifn.py` (`_output.md`) | PR 381's pKGFN and EIFN runs on Manu side by side at the end of the budget (by cost: `recheck_other.py`) |
| `edison/` | the Edison Analysis question, reply and artifacts |
