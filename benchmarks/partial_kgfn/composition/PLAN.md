# The next function-network benchmark: CALPHAD as features, powder that runs out, and a lab calendar

A plan, a test problem and a pilot for issue 464, revised on 2027-01-02 with Sterling's decisions.
Nothing here has run as a campaign, and nothing ran on ORC. The pilot ran on a 4-core GitHub runner
to find bugs and measure time and memory; it says nothing about which method is better. The test
problem is synthetic, and so are its powders and prices: where a number stands for something in the
lab, its source is given, and a range where it is uncertain. The morning version of this plan, with
CALPHAD as a node and 50 g a run, is at
[`14a16858e`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14a16858e/benchmarks/partial_kgfn/composition/PLAN.md).

- [Summary](#summary)
- [1. Sterling's decisions, and where they change the plan](#1-sterlings-decisions-and-where-they-change-the-plan)
- [2. The test problem: CALPHAD as features that are wrong in places](#2-the-test-problem-calphad-as-features-that-are-wrong-in-places)
- [3. How the published runs treated CALPHAD](#3-how-the-published-runs-treated-calphad)
- [4. The starting powders](#4-the-starting-powders)
- [5. Stock, prices and the budget](#5-stock-prices-and-the-budget)
- [6. The lab calendar](#6-the-lab-calendar)
- [7. Choosing while experiments run](#7-choosing-while-experiments-run)
- [8. Scoring with two limits](#8-scoring-with-two-limits)
- [9. The pilot](#9-the-pilot)
- [10. Size and compute on ORC](#10-size-and-compute-on-orc)
- [11. The main comparison, fixed in advance](#11-the-main-comparison-fixed-in-advance)
- [12. Work before the runs](#12-work-before-the-runs)
- [13. Decisions](#13-decisions)
- [Files](#files)

## Summary

Sterling's four decisions are built in: CALPHAD as features, the `baseline` starting set, 25 g of
powder an atomizer run, and choosing experiments while others run. The rest of the morning plan
stands except where [section 1](#1-sterlings-decisions-and-where-they-change-the-plan) says.

1. **Test problem:** [`lpbf_calphad.py`](lpbf_calphad.py) at `medium` error. CALPHAD is no longer a
   node. Its freezing range and strengthening, with the composition, are inputs to the GPs of the
   four nodes composition acts on directly: D50, apparent density, part density (cracking) and
   yield strength. CALPHAD is wrong by a smooth error, small for well-studied alloys and large
   toward the exotic addition, where it overestimates the freezing range. Choosing the composition
   from CALPHAD alone, with everything else tuned perfectly, leaves a regret of 8.6e-3: better than
   98.7% of random compositions, about what the best starting powder leaves, and 1.5 to 2.5 times
   where the stored methods ended. CALPHAD helps but doesn't give the answer away.
2. **The published runs** treated CALPHAD as a $1 noisy node with its own GPs. That probably didn't
   change which method did better, because composition barely mattered on that problem, but "99% of
   screened compositions stopped at CALPHAD" describes that setup, not a workflow
   ([section 3](#3-how-the-published-runs-treated-calphad)).
3. **Powder:** at 25 g a run a full evaluation of a new composition costs 2,800 and 8 atomizer runs.
   The starting set's 16 full evaluations would take the lab 96 runs (32 weeks): sunk in the
   benchmark, but [decision 3](#13-decisions) offers a partial start.
4. **Budget:** the stored 25,224 buys 9 new compositions, about as many as one atomizer can make in
   26 weeks anyway, but the methods that print on powders on hand spend it by week 13. Recommended:
   50,448 with a 26-week calendar, so that both limits bind.
5. **Calendar:** one atomizer and one printer, with durations from the lab's digital twin; each
   method chooses again whenever a machine frees up. EIFN uses BoTorch's pending points; pKGFN
   assumes each running step will return what its models predict. With nothing pending both make
   their one-at-a-time choice (tested).
6. **Scoring:** both limits are hard, and the primary measure is each seed's mean log10 regret over
   the weekly checkpoints of weeks 13-26. The main comparison is pKGFN (a) against EIFN with reuse
   or new; their one-at-a-time versions are secondary comparisons.
7. **Pilot and compute:** {{PILOT_SUMMARY}}

![CALPHAD's predictions against the true behavior](figures/calphad_vs_truth.png)

*Top row: what CALPHAD predicts for every composition (a, c) and the true behavior at the
recommended `medium` error (b, d), on the composition triangle (corner 1 the eutectic former, 2 the
solutes, 3 the exotic addition). Red: where half of the cracking sets in. Dashed: the scale of
CALPHAD's error, which grows with the exotic addition. Bottom: the regret of each composition's
best powder with its best process (e-g, darker is better), with the true optimum (star), the
composition CALPHAD alone would choose (X) and the four OEM alloys (squares); and (h) the regret
CALPHAD's choice leaves, against the best of a seed's 16 starting powders and a random composition.
Synthetic: no real alloy data.*

## 1. Sterling's decisions, and where they change the plan

| decision (2027-01-02) | what it changed | the earlier recommendation it replaces |
|---|---|---|
| CALPHAD gives contextual features for later nodes, not a node, and it is wrong in places | a new test problem, [`lpbf_calphad.py`](lpbf_calphad.py): no CALPHAD node, cost or noise; composition and CALPHAD's two features go into the GPs of the nodes composition affects; CALPHAD's error depends on composition; direct effects on cracking and strength ([section 2](#2-the-test-problem-calphad-as-features-that-are-wrong-in-places)) | [`lpbf_composition.py`](lpbf_composition.py), where CALPHAD was a node and composition reached the network only through the powder; "no cracking and strengthening edges" (old decision 7) |
| starting set `baseline` | 4 OEM alloys, each bought and made in-house, 4 literature, 2 AI-suggested, 2 exploration ([section 4](#4-the-starting-powders)) | `balanced` (old decision 2) |
| 25 g of usable powder per atomizer run | a full evaluation of a new composition costs 2,800 and takes 8 atomizer runs (13.3 working days); the starting set takes 96 runs ([section 5](#5-stock-prices-and-the-budget)) | 50 g, with 25 g as a sensitivity arm (old decision 3) |
| choose experiments while others run: now | a lab calendar with one atomizer and one printer; every method chooses again whenever a machine frees up; EIFN with BoTorch's pending points, pKGFN with its running steps believed ([sections 6](#6-the-lab-calendar) and [7](#7-choosing-while-experiments-run)) | later, as its own benchmark (old decision 5) |

**Where the decisions change other recommendations**, which otherwise stand:

- **How strong composition is** (old decision 1, `medium` packing in `lpbf_composition.py`): now
  set by how wrong CALPHAD is, with `medium` error recommended. The powder's packing gain drops
  to the old `weak` level (0.1), because cracking and strength now carry most of composition's
  effect; at 0.3 the powder alone pinned the optimum to CALPHAD's center and CALPHAD gave the
  answer away.
- **Budget** (old decision 8, the stored 25,224): it buys 9 full evaluations of new compositions
  at 2,800, against 24 in the stored runs and 14 at 50 g. That is enough for new compositions,
  since one atomizer can't make more than about 10 in 26 weeks anyway, but the methods that print
  on powders on hand spend it by week 12 or 13 and the lab then sits idle, so it is too small for
  a 26-week calendar ([section 5](#5-stock-prices-and-the-budget), [decision 1](#13-decisions)).
- **The starting set's full evaluations** (old decision 4): at 25 g a run they take 96 atomizer
  runs, 32 weeks at 3 runs a week, and cost 37,400, more than the campaign's budget and calendar.
  The benchmark doesn't count them (as before), but the lab couldn't run them.
  [Decision 3](#13-decisions) asks again whether the start should stop short of tensile bars on
  in-house powders.
- **pKGFN's groups:** its CALPHAD group is gone; a composition enters as the powder group (an
  atomizer run, then size, flow and density).
- **The main comparison** is now scored on the calendar, with dollars as a cap
  ([section 8](#8-scoring-with-two-limits)), and includes the one-at-a-time versions as a
  secondary comparison.
- **Compute** falls: without the CALPHAD group and with 8 nodes instead of 10, a pKGFN step takes
  seconds instead of minutes ([section 10](#10-size-and-compute-on-orc)).

## 2. The test problem: CALPHAD as features that are wrong in places

[`lpbf_calphad.py`](lpbf_calphad.py) (23 tests in [`test_lpbf_calphad.py`](test_lpbf_calphad.py)).
`lpbf_problem.py` and the stored results are unchanged.

**The graph** has 8 nodes instead of 10. The two CALPHAD nodes are gone; their outputs are now
inputs that every method computes for free from the composition:

| node | output | the GP's inputs (own, then parents) | observed by |
|---|---|---|---|
| 0 | D50 | atomization (2), composition (3), CALPHAD (2) | a new lot's powder measurements |
| 1 | apparent density | atomization (2), composition (3), CALPHAD (2) | the same |
| 2 | melt-pool width | power, speed, spot; D50, apparent density | single tracks |
| 3 | melt-pool depth | power, speed, spot; D50, apparent density | single tracks |
| 4 | layer quality | hatch, rotation, contour; width, depth | multi-track pads |
| 5 | residual stress | preheat, dwell; layer quality, depth | thermal monitoring |
| 6 | part density | **composition (3), CALPHAD (2)**; depth, layer quality, stress | a density cube |
| 7 | yield strength | **composition (3), CALPHAD (2)**; part density | a tensile test |

The 13 inputs, the process window and objective (yield strength minus the window's violation,
penalty 1) and the noise model (3% of each node's output range over 2^14 Sobol points, a fixed
function of the evaluated point) are those of `lpbf_problem.py`.

**CALPHAD's two features,** for any composition, at no cost and without noise:

- the **freezing range** (a Scheil solidification range): the demo's, 0.3 at the near-eutectic
  center (0.7, 0.2, 0.1) and rising toward 1 away from it;
- the **strengthening** (the fraction of strengthening phases): rising with the solutes
  (component 2, such as magnesium, copper or zinc) and the exotic additions (component 3, such as
  scandium, zirconium or rare earths), and a little with eutectic silicon (component 1).

**Which nodes get the features, and why.** The GP of a node gets the composition and CALPHAD's
features when composition acts on that node directly, so that the GP can learn where CALPHAD is
wrong there:

- **D50 and apparent density (0, 1):** an alloy's freezing range shapes its droplets (a narrow range
  gives round particles with few satellites, which pack densely). The features replace the
  CALPHAD node these nodes had as a parent.
- **Part density (6):** hot cracking, which is set by the alloy's freezing range and the thermal
  strain, not by the melt pool.
- **Yield strength (7):** solid-solution and precipitation strengthening, set by the alloy.
- **Not the melt pool, layer quality or residual stress (2-5):** in this problem composition reaches
  them only through the powder bed (their parents), so their inputs are unchanged. In the lab an
  alloy's absorptivity and conductivity change the melt pool too; adding that would be one more
  edge and is left out to keep the process side as it was.

**How CALPHAD is wrong** (`truth`). The alloy's true freezing range and strengthening are
CALPHAD's plus an error. The error is a fixed smooth random field (8 cosines on the triangle, the
same on every seed) times an error map that depends on composition: 0.15 where alloys are well
studied (no exotic component), rising smoothly to 1 at 40% of the exotic component, where
thermodynamic databases have little data. In the exotic region the freezing range's error is also
biased: CALPHAD overestimates it there, so exotic alloys crack less and pack better than CALPHAD
predicts. The size of the whole error is the accuracy level. All of this is assumed; the shape
follows Sterling's note that CALPHAD is worst "in compositional space and combinations where there
is less data (exotic elements, especially)".

**Direct effects on cracking and strength** (two new edge sets; trends from aluminum LPBF in
direction only, sizes assumed):

- **Cracking** (`part_density`): a crack-prone alloy loses part density in proportion to the
  residual stress, `sigmoid(1.5 depth + 1.0 layer - 0.8 stress - 1.5 crack(fr) stress)`, where
  `crack(fr)` rises from 0 to 1 around a true freezing range of 0.55 (width 0.06). The trend, hot
  cracking of wide-freezing-range alloys such as 6061 and 7075 under laser melting, is well
  documented; the threshold, steepness and size are assumed.
- **Strength** (`yield_strength`): a dense part's strength rises with the true strengthening,
  `0.3 + (0.5 + 0.5 (ss - 0.5)) sigmoid(6 (density - 0.5))`. The trend (more solute and
  precipitate formers, as in scandium-modified alloys, raise strength) is well documented; the
  size is assumed.
- **Powder** (kept from `lpbf_composition.py` at its `weak` packing, 0.1): a narrow true freezing
  range packs better and couples more laser power into the bed, so a powder measurement gives a
  first hint of the true freezing range.

Strength pulls toward the solutes and exotic additions, cracking pulls toward the near-eutectic
center, so the best composition is a compromise that CALPHAD's errors move.

**Three accuracy levels** (plus `none`, CALPHAD exact), from
[`calphad_analysis.py`](calphad_analysis.py) ([`out/calphad_tables.md`](out/calphad_tables.md)).
Regrets x 1e-3 on the noiseless network, each composition with its best atomization and process;
starting floors are the best of a seed's 16 `baseline` powders with the process re-tuned, median
[10th, 90th percentile] over 48 seeds:

| error level | amplitude | optimum: composition | CALPHAD's choice: regret | a random composition: median | random compositions better than CALPHAD's choice | best starting powder (`baseline`) |
|---|---|---|---|---|---|---|
| none | 0 | 0.574, 0.237, 0.189 | 0 | 62 | 0% | 2.97 [1.23, 2.97] |
| small | 0.15 | 0.561, 0.227, 0.212 | 1.45 | 94 | 0.1% | 4.54 [1.19, 8.56] |
| **medium** (recommended) | 0.35 | 0.545, 0.209, 0.246 | **8.59** | 134 | 1.3% | 8.11 [2.78, 18.33] |
| large | 0.5 | 0.001, 0.547, 0.452 | 35.11 | 180 | 3.7% | 32.69 [23.70, 45.14] |

"CALPHAD's choice" is the composition that maximizes the objective if CALPHAD were right, made
with the best atomization and process for the true alloy: what a lab that trusted CALPHAD and
tuned everything else perfectly would get.

- **`small`:** CALPHAD nearly gives the answer away (1.45e-3, below where the stored methods end,
  3.5e-3 to 5.5e-3).
- **`medium`, recommended:** CALPHAD helps but doesn't give the answer away. Its choice beats 98.7%
  of random compositions (and closes 94% of a median one's regret), but it leaves 8.6e-3, about where the best
  starting powder leaves a seed (8.1e-3) and 1.5 to 2.5 times where the stored methods ended. So a
  method has to learn where CALPHAD is wrong, with powders, density cubes and tensile tests, to get
  below it. The optimum moves toward the exotic addition (0.246 against 0.189 with CALPHAD exact),
  where CALPHAD is least reliable.
- **`large`:** the optimum jumps to another region (the solute-exotic edge), far from every OEM and
  literature alloy, and CALPHAD's choice is 35e-3 behind. A stress test of exploration, not the
  main question.

**What matters, by grouped Sobol indices** (total effects; 95% bootstrap intervals in
`out/calphad_tables.md`). Over the whole 13-input box the process still decides almost all of the
variation (0.99 at every level), because most random process settings miss the window. Among
powders with the process tuned, which is what decides whether to make a new composition,
composition's share is 0.99 at `medium` and atomization's 0.01 (today's problem: 0.03 and 1.00).

**Which kind of starting powder is best** (`baseline`, of 48 seeds at `medium`): AI-suggested 33,
literature 10, bought OEM 5, in-house OEM 0, exploration 0. The AI's compositions sit near
CALPHAD's choice, so a good AI does most of what CALPHAD does (decision 5).

**What the problem can't represent.** The node functions are made up and no function is fitted to
data. Composition has three components, so an "exotic addition" stands for a whole class of
elements. The error field is smooth and the same on every seed; real CALPHAD errors can be abrupt
(a missed phase). Cracking and strength have no interaction with the process beyond residual stress
and part density.

## 3. How the published runs treated CALPHAD

From the stored logs and tables only ([`orc/RESULTS.md`](../orc/RESULTS.md); no new campaigns).

**What they did.** Every published LPBF run (issue 464's pKGFN (a) and (d), EIFN, random search,
and PR 468's reuse arms) used `lpbf_problem.py`, where CALPHAD was the network's first step: a $1
experiment with noise (standard deviations 0.030 and 0.021 on its two outputs), modeled by its own
SAAS GPs like any other node. EIFN paid it in every full evaluation (1 of 1,051) and drew its
outputs from their GPs when it searched. pKGFN could stop a composition there: over the whole runs
(a) made 127 CALPHAD evaluations a run, 34% of its steps but 0.5% of its spend, and 99% of the
compositions it screened went no further (6,044 of 6,100). Downstream nodes saw CALPHAD's noisy
outputs as their parents, not the computed values, and no node saw the composition itself.

**Could that have changed their conclusions?**

- **Which method did better (pKGFN (a) ahead of EIFN): probably not.** On that problem composition
  and powder barely mattered: the best of a seed's 16 design powders, process re-tuned, was within
  0.4e-3 of the optimum, and the recommended powder accounts for 8% of either arm's final regret
  (0.43 of 5.58e-3 for pKGFN (a) and 0.62 of 7.86e-3 for EIFN, arithmetic means). Handling CALPHAD better could change
  only the powder part. If it removed it entirely for both arms, the gap in those means would go
  from 2.28e-3 to 2.09e-3. The lead came from single tracks and pads on the design powders (62%
  and 14% of pKGFN's spend), which CALPHAD doesn't touch.
- **What pKGFN's steps were for: yes, partly.** "Screens with CALPHAD" and "99% stopped at CALPHAD"
  describe that setup, not a workflow: CALPHAD was cheap enough that its knowledge gradient per
  dollar, mostly drift (the gain was exactly 0 for 89% of CALPHAD candidates at the starting
  states), ranked near single tracks. With CALPHAD as features there is no such step.
- **Runs with a wall-clock cap: possibly.** pKGFN spent a third of its steps on CALPHAD. Each cost
  a refit and a knowledge gradient, so in the 3 h 10 min runs those steps took compute from other
  groups. How much that moved those runs' regret can't be read from the logs.
- **The reuse question (PR 468): not testable there.** Whether printing on powders on hand beats
  making new ones depends on how much composition matters, which that problem all but removed.
  That, not CALPHAD's role, is why this benchmark has a new problem.

## 4. The starting powders

[`calphad_powders.py`](calphad_powders.py) (`starting_set`). Sterling chose `baseline`: 16 powders,
each with one full evaluation at the stored runs' Sobol design for the seed (8 process inputs, and
2 atomization inputs for in-house powders).

| kind | count | in the lab | in the synthetic problem |
|---|---|---|---|
| OEM, bought | 4 | buy the powder as the baseline | 4 fixed compositions, the same on every seed, 0.10-0.12 from CALPHAD's center toward each corner and the middle: printable and good, none the best. The vendor's powder is as good as the best the lab's atomizer could make of the alloy; the methods see its measured D50 and apparent density, not atomization inputs |
| OEM, made in-house | 4 | make the same alloys here | the same compositions at the seed's design atomization: each pair shows how close the lab's powder comes to the vendor's |
| literature | 4 | make, print and test published AM alloys; don't use their published data | random compositions whose CALPHAD freezing range is at most 0.5 (published AM alloys were designed to print, often with CALPHAD) |
| AI-suggested | 2 | compositions an AI proposes | CALPHAD's own best composition with an error of 0.05 in each component: an AI that knows what CALPHAD knows |
| exploration | 2 | where the model is most uncertain | the compositions farthest from all others chosen (greedy maximin) |

The best regret reachable with only these 16 powders (process re-tuned, medians over 48 seeds) is
8.11e-3 at `medium` (`balanced`: 7.60e-3; `discovery`: 6.25e-3). So `baseline` leaves the most
room for new compositions of the three, and the benchmark still rewards them. In the benchmark, the
starting set's full evaluations are back at time 0 and their cost is sunk, the same for every
method (as in the stored runs); [section 5](#5-stock-prices-and-the-budget) gives what they would
cost the lab.

## 5. Stock, prices and the budget

[`calphad_powders.py`](calphad_powders.py) (`Ledger`: `powder_plan.Ledger` at 25 g a run, without
CALPHAD's $1). Every powder has a stock in grams; an experiment needs a load on hand (single tracks
and pads 15 g, thermal and density builds 30 g, tensile bars 164 g) and uses part of it (2, 3, 5,
5 and 45 g); a powder with too little is restocked first (another atomizer run of 25 g for an
in-house powder, 250; another 1 kg container for a bought one, 100). The morning plan's section 4
([`14a16858e`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/14a16858e/benchmarks/partial_kgfn/composition/PLAN.md#4-stock-and-restocking))
gives the sources of every number; only the powder per run changes, to Sterling's 25 g.

| at 25 g a run | price | atomizer runs |
|---|---|---|
| full evaluation of a new composition | 2,800 | 8 (the first run and 7 restocks, 6 of them for the tensile load) |
| full evaluation on an in-house powder that has had one | 1,250 | 2 |
| full evaluation on a bought powder | 750 | 0 |
| the `baseline` starting set (16 full evaluations) | 37,400 | 96 (32 weeks at 3 runs a week) |
| the same at 50 g a run | 25,400 | 48 |

**Is the stored budget still enough?** 25,224 after the starting set buys 9 full evaluations of new
compositions, 20 on in-house powders already made, or 33 on bought ones. 

- **For new compositions, yes.** One atomizer at 3 runs a week makes about 9.75 new compositions in
  26 weeks at 8 runs each, so even an unlimited budget buys at most about 10 evaluations of new
  compositions in half a year. In the pilot's whole campaigns (tiny settings, seed 0,
  [section 9](#9-the-pilot)), EIFN with new powder and random search spent 25,200 on 9 compositions
  by day 110, with the atomizer busy 120 of the 130 days: dollars and the atomizer ran out together.
- **For everything else, no.** The methods that print on powders on hand spend it much sooner:
  EIFN with reuse or new by day 60 (20 evaluations on powders on hand and 2 new compositions), and
  pKGFN by day 65 (147 steps: 23 new lots, 67 single tracks, 21 pads, 15 thermal, 13 density cubes
  and 8 tensile tests). Both spent about 2,000 a week. The lab would then sit idle for the second
  half of a 26-week campaign, and the calendar wouldn't limit the main comparison at all.
- **Recommendation ([decision 1](#13-decisions)):** twice the stored budget, 50,448 after the
  starting set, with 26 working weeks. Both limits then bind for every method: the atomizer for the
  new-only methods (about 27,300 in 26 weeks), and dollars at about week 25 for the methods that
  reuse powder. The cheaper alternative keeps 25,224 and a 13-week calendar: the reuse methods then
  also meet both limits together, but the new-only methods make only about 5 compositions.

## 6. The lab calendar

[`lab_calendar.py`](lab_calendar.py) (tests in [`test_calendar_methods.py`](test_calendar_methods.py)).
Time is in working days. One atomizer and one printer; every experiment occupies its machine for a
while, and its result comes back some time after:

| experiment | machine | machine time | result after | source |
|---|---|---|---|---|
| first atomizer run of a lot | atomizer | 5/3 day | +0.5 day (size, flow, density) | 6 h a run at up to 3 runs a week: `atom_h_run`, `atom_runs_week_max` in [`custom-ded/compare/twin.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4e7123c9d/custom-ded/compare/twin.py); measurement time estimated |
| restock run | atomizer | 5/3 day | 0 | the same run, checked for size only |
| bought container | none | 0 | 10 days | a lead time (estimate) |
| single tracks, pads, thermal, density | printer | 0.5 day | +1, +0.5, +0.25, +1 day | 2 builds a day of 2.5 h: `lpbf_builds_day`, `lpbf_h_build` in twin.py; sectioning, polishing and measuring: 1.5-3.5 h of hands-on work a composition (`char_h`), spread over the days shown (estimate) |
| tensile bars | printer | 0.5 day | +3 days | machining and testing (estimate) |

An experiment starts at the first gap on its machine long enough for it, after the material it
needs: an experiment on a powder waits for that powder's booked atomizer runs (or container), not
for its measurements. The experiments of one action are booked in order. People, the bench,
failed builds (10-20% in twin.py) and machine faults are not modeled.

**The loop** (`simulate`). Whenever a machine is idle, the method is asked for an action whose
first booking uses an idle machine. It knows what is running and when it will finish, but not the
results. It may book one or decline, and it is asked again until it declines or no machine is idle.
Then time moves to the next event (a machine coming free, a result coming back, or a checkpoint),
and results that came back are handed to the method, which uses them at its next choice.

**What that means at 25 g a run.** A new composition's full evaluation holds the atomizer for 8 runs
(13.3 working days), so the atomizer allows about 9.75 new compositions in 26 weeks, close to the 9
the budget buys; its tensile result is back 16.8 days after the first run starts. The printer can do
about 260 builds in 26 weeks.

## 7. Choosing while experiments run

[`cal_eifn.py`](cal_eifn.py), [`cal_pkgfn.py`](cal_pkgfn.py), [`cal_common.py`](cal_common.py).

**EIFN** (arms `new` and `choice`, reuse-or-new). An evaluation is pending until its last result is
back; each result is used as soon as it arrives (a node gets its row once it and its parents are
observed). The expected improvement takes the pending evaluations as BoTorch's pending points:
`set_X_pending` stores them and `concatenate_pending_points` appends them to every candidate, so
the candidate and the running evaluations are sampled jointly from the network and the improvement
is that of the best of them (the same quasi-Monte Carlo `qLogEI` that `NetworkLogEI` uses, with
measured D50 and density where a pending evaluation's powder has been measured). A running
evaluation near the candidate already captures most of the improvement there, so the candidate
adds little. To choose between a new composition and a powder on hand, EIFN compares what each
adds to the pending points, per dollar: the joint expected improvement minus the pending points' own
(`PendingLogEI.marginal`), divided by the ledger's price. Dividing the joint value by the price
would favor the cheaper option just for the pending points' value. A new composition can be chosen
when the atomizer is idle, a powder on hand when the machine of its first booking is.

**pKGFN (a).** One step at a time, the experiment with the largest knowledge gradient per dollar
among those whose first booking can start now, as before but without the CALPHAD group. For steps
that are running, in plain words: **pKGFN assumes each running step will return what its models
now predict, and stops being uncertain about it.** Before scoring candidates, it adds each running
step to its models as if observed at the models' own prediction (the posterior mean of each of the
8 configurations, with BoTorch's `condition_on_observations`; a "Kriging believer"). The
predictions don't move, but the uncertainty the running step will resolve is removed, so a
candidate that would repeat or sit near a running step has little left to learn and a small
knowledge gradient, and pKGFN picks something else. With nothing running, the models are unchanged
and the step is the one-at-a-time step. The exact version would average the knowledge gradient
over samples of the running steps' outcomes (BoTorch's `fantasize`), at one knowledge gradient per
sample; the believer is its cheap form.

**Random search** draws new compositions whenever the atomizer is idle, ignoring what runs.

**Checks** ([`test_calendar_methods.py`](test_calendar_methods.py), 12 tests, 41 s):

- with nothing pending, EIFN's acquisition equals its one-at-a-time value and its marginal; EIFN
  and pKGFN make the same first choice with and without waiting for results (same kind, powder,
  inputs and knowledge gradient per dollar);
- a pending evaluation at the chosen point lowers the value of repeating it by more than a factor
  of e (EIFN), and a running step lowers the knowledge gradient of repeating it (pKGFN), whose
  believed models keep the mean and cut the variance at the running step;
- machines are never double-booked, experiments fill gaps and wait for their powder, results come
  back in order and only when due, a new composition is 8 atomizer runs and 2,800 in both the
  calendar and the ledger, and a method that keeps booking work that starts later can't stall the
  loop.

## 8. Scoring with two limits

Sterling asked for a way to score runs when both dollars and calendar time are limited, with one
primary measure fixed in advance. Proposal:

- **Both limits are hard.** A campaign runs for 26 working weeks (130 days) from the day the
  starting set's results are in, and never spends more than the budget: an action is booked only if
  the ledger's price, restocks included, fits in what is left. When a method can't afford anything,
  it stops choosing and its last recommendation stands.
- **The axis is calendar time.** The recommendation is scored every working week (days 5, 10, ...,
  130) on the noiseless network, by the stored runs' rule (the refined recommendation). In the lab
  the question is what is known by a date, with money as the cap. A method that spends its budget
  early is scored on what it learned, for the rest of the calendar.
- **The primary measure:** for each seed, the mean of log10 regret over the weekly checkpoints of the
  second half, weeks 13 to 26 (days 65 to 130, 14 checkpoints). Like PR 468's band over 12 to 24
  evaluations, it leaves out the start, where every method is much the same, and it averages over
  checkpoints instead of hanging on one. A method that gets good early and stays good scores best.
- **Secondary views,** reported but not tested: the same statistic at equal spend (regret at every
  1,051 of spend, over the second half of the budget), the stored runs' view, which ignores time;
  and the regret at the end of the calendar.
- **Why not one limit.** With spend alone, a method that keeps three experiments running looks the
  same as one that waits for every result, though it learns in a fraction of the time. With time
  alone and no cap, a method could buy its way ahead.
- **The one-at-a-time versions** run under the same two limits: each method waits until all its
  results are back before it chooses again. Comparing a method with its one-at-a-time version
  measures what choosing while experiments run is worth.

## 9. The pilot

{{PILOT}}

## 10. Size and compute on ORC

{{COMPUTE}}

## 11. The main comparison, fixed in advance

- **Primary:** pKGFN (a) against EIFN with reuse or new, both choosing while experiments run, on
  `lpbf_calphad` at `medium` error, with the `baseline` starting set at 25 g a run, one atomizer
  and one printer, and the budget and calendar of [decision 1](#13-decisions) (recommended: 50,448
  and 26 weeks).
- **Statistic:** the primary measure of [section 8](#8-scoring-with-two-limits); the paired
  difference (pKGFN minus EIFN) over 48 seeds (0-47, each with its own starting set, shared by
  every method); its mean with a 95% percentile bootstrap interval (10,000 resamples of seeds) and
  a two-sided sign-flip test (100,000 random flips). An interval below 0 means pKGFN is better; the
  ratio of geometric means is 10 to the minus mean.
- **Power:** PR 468's reuse comparison had a standard error of about 0.064 on its band statistic, so
  48 seeds detect a difference of about 0.18 (1.5 times) with 80% power. Timing adds variation
  here; the pilot's few seeds can't estimate it and aren't used to.
- **Secondary, Holm-adjusted together (7):** pKGFN (a) against EIFN with new powder; EIFN with
  reuse or new against EIFN with new powder; each of the three against random search; pKGFN (a) and
  EIFN with reuse or new each against its one-at-a-time version.
- **Sensitivity, with intervals but no tests:** `small` and `large` error (EIFN and random search,
  and pKGFN only if the primary result is close); 50 g a run; the partial start
  ([decision 3](#13-decisions)); the stored budget with 13 weeks; the recommendation that maximizes
  the expected objective over the window.
- **Described, not tested:** regret by week; spend by experiment and by restock; machine use;
  experiments running at each choice; lots made, restock runs and containers bought; compositions
  made and tensile-tested, and how far each is from CALPHAD's choice and from the optimum; how
  often the recommendation is a composition never made.
- **Rules:** the analysis script is committed before the arrays are submitted. No arm or seed is
  added after results are seen. A seed that can't finish in two resumes is reported as missing,
  and the primary analysis uses the seeds where both arms finished. A regret under 1e-6 would be
  set to 1e-6 and flagged.

## 12. Work before the runs

1. **Done here:** the problem and its optima, the starting set and the ledger at 25 g a run, the
   calendar, calendar EIFN (both arms), pKGFN (a) and random search, 35 tests, and the pilot.
2. **Resume.** A calendar run keeps its state in memory. The pilot's longest run was far under
   ORC's 48-hour cap ([section 9](#9-the-pilot)), but a node failure would lose it; add a steps log
   and a replay, as the stored runs have, before the arrays.
3. **The decisions below:** the budget and calendar, and the start.
4. **An ORC array script** for `pilot.py` with the pinned versions of `orc/orc.sh` (BoTorch 0.17.2,
   GPyTorch 1.15.2, torch 2.15.0, pyro-ppl 1.9.2), one seed of one method per task.
5. **The analysis script** for [section 11](#11-the-main-comparison-fixed-in-advance), committed
   before the arrays.
6. **Optional:** check pKGFN's believer against the exact average over the running steps' outcomes
   at a few saved states.

## 13. Decisions

Each with the answer this plan recommends.

1. **Budget and calendar.** 50,448 after the starting set (twice the stored budget) and 26 working
   weeks, so that both limits bind for every method. The stored 25,224 is enough for new
   compositions (one atomizer makes at most about 10 in 26 weeks), but the methods that reuse powder
   spend it by week 13 ([section 5](#5-stock-prices-and-the-budget)). The alternative, 25,224 with
   13 weeks, costs half the compute.
2. **Primary measure.** The mean of log10 regret over the weekly checkpoints of weeks 13-26, with
   both limits hard ([section 8](#8-scoring-with-two-limits)).
3. **Does every starting powder get a full evaluation?** Yes in the benchmark, as in the stored runs
   and the pilot: sunk, and the same for every method. But the lab can't run it at 25 g a run (96
   atomizer runs, 32 weeks, 37,400). Add the partial start as a sensitivity arm: the 12 in-house
   powders stop before tensile bars (24 runs, 8 weeks, 15,800 with the 4 bought powders' full
   evaluations), so only the bought powders start with strength data.
4. **Accuracy level.** `medium`: CALPHAD's choice leaves 8.6e-3, about what the best starting powder
   leaves, so a method has to learn where CALPHAD is wrong to get below it. `small` and `large` as
   sensitivity arms.
5. **The AI-suggested powders.** Keep them at CALPHAD's own best composition with an error of 0.05.
   An AI powder is then the best starting powder on 33 of 48 seeds, so the benchmark asks what the
   methods add to an AI that reads CALPHAD.
6. **What the calendar leaves out.** Failed builds (10-20% in twin.py), staff time and machine
   faults. Keep them out of the main comparison; a failure rate is an easy sensitivity arm later.
7. **Running steps in pKGFN.** The believer ([section 7](#7-choosing-while-experiments-run)). The
   exact version costs one knowledge gradient per sample of the running steps' outcomes, 8 to 16
   times more.
8. **One-at-a-time versions.** Include pKGFN (a) and EIFN with reuse or new one at a time, as
   secondary comparisons ({{OAAT_COST}}).
9. **Durations.** The result lags and the container's lead time in
   [section 6](#6-the-lab-calendar) are estimates; replace them with the lab's numbers when it has
   them.

## Files

| file | what |
|---|---|
| [`lpbf_calphad.py`](lpbf_calphad.py) | the test problem: `CalphadLPBFNetwork(accuracy)`, CALPHAD, the truth, the best process for a powder, the optimum |
| [`calphad_powders.py`](calphad_powders.py) | the starting sets, bought powder, the ledger at 25 g a run |
| [`calphad_analysis.py`](calphad_analysis.py) | accuracy levels, CALPHAD's choice, starting floors, Sobol indices, the figure (`--figure-only` redraws it) |
| [`lab_calendar.py`](lab_calendar.py) | the calendar and `simulate` |
| [`cal_common.py`](cal_common.py) | node models, network samples with measured powders, `PendingLogEI`, the recommendation, booking |
| [`cal_eifn.py`](cal_eifn.py), [`cal_pkgfn.py`](cal_pkgfn.py) | EIFN (`new`, `choice`) and random search; pKGFN (a) |
| [`pilot.py`](pilot.py), [`run_pilot.py`](run_pilot.py) | one seed of one method (the ORC task); the pilot's jobs |
| [`test_lpbf_calphad.py`](test_lpbf_calphad.py), [`test_calendar_methods.py`](test_calendar_methods.py) | 35 tests (about a minute and a half) |
| [`out/calphad_tables.md`](out/calphad_tables.md), `out/calphad_summary.json`, `out/calphad_optimum_<level>.json` | the analysis's tables and optima |
| [`out/pilot/`](out/pilot/) | the pilot's outputs and logs |
| [`figures/calphad_vs_truth.png`](figures/calphad_vs_truth.png) | the figure above |
| `lpbf_composition.py`, `powder_plan.py`, `analyze.py`, `plan_analysis.py` and their tests | the morning version's problem and plans, kept (the ledger and its prices are reused) |
