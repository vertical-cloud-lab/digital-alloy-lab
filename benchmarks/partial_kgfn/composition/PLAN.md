# The next function-network benchmark: composition that matters, and powder that runs out

A plan and a small prototype for issue 464 (2027-01-02). Nothing here has been run as a campaign,
and nothing ran on ORC. The test problem is synthetic, and so are the powders and prices in it:
where a number stands for something in the lab, its source is given, and a range where it is
uncertain.

- [Summary](#summary)
- [1. Why a new problem](#1-why-a-new-problem)
- [2. A test problem where composition matters](#2-a-test-problem-where-composition-matters)
- [3. The starting powders](#3-the-starting-powders)
- [4. Stock and restocking](#4-stock-and-restocking)
- [5. The methods, and what each pays](#5-the-methods-and-what-each-pays)
- [6. Several experiments at once](#6-several-experiments-at-once)
- [7. Size and compute](#7-size-and-compute)
- [8. The main comparison, fixed in advance](#8-the-main-comparison-fixed-in-advance)
- [9. Work before the runs](#9-work-before-the-runs)
- [10. Decisions](#10-decisions)
- [Files](#files)

## Summary

On today's LPBF network ([`lpbf_problem.py`](../lpbf_problem.py)) composition and powder barely
matter. With the process tuned, the best of a seed's 16 starting powders is 0.13e-3 (median) from
the optimum, below where every method ends (3.5e-3 to 5.5e-3 after 24 full evaluations). So
printing on a powder already made looks free, and a new composition can't pay for itself. The
benchmark also assumes the 16 starting powders are in stock and never run out.

What this plan recommends:

1. **Test problem:** [`lpbf_composition.py`](lpbf_composition.py) at the `medium` level. The graph,
   inputs, process window, objective and noise model stay; two node functions change, so that a
   powder's composition and atomization set how densely it packs and how well its bed takes up the
   laser. With the stored runs' 16 starting powders the best regret reachable becomes 8.3e-3
   (median), 1.5 to 2.4 times where the stored methods end, and 80% of a random powder's regret
   comes from its composition.
2. **Starting set:** the `balanced` plan. Three OEM alloys, each bought and also made in-house
   (6 powders), 4 literature alloys made in-house, 3 AI-suggested and 3 exploration compositions.
   With only these 16 powders, the best regret reachable at `medium` is 6.2e-3 (median; 3.5e-3
   to 8.0e-3 over seeds), so new compositions still pay. The best starting powder is an
   AI-suggested, literature or bought alloy about equally often, never an exploration one.
3. **Stock:** every powder has a stock in grams. An experiment needs a load on hand and uses part
   of it, and a restock is another atomizer run (about 50 g) for an in-house powder, or another
   1 kg container for a bought one. At 50 g a run, a full evaluation of a new composition costs
   1,801 benchmark dollars instead of 1,051, because its tensile load needs three more runs, and
   a full evaluation on an in-house powder already made costs 1,000 instead of 750.
4. **Methods:** EIFN with a new powder every time, EIFN choosing between reuse and new powder by
   expected improvement per dollar, pKGFN (a), and random search. All four book every action,
   restocks included, through the same ledger and prices.
5. **Several experiments at once:** later, as its own benchmark. Log each action's duration now
   so the sequential runs can be replayed on a lab calendar.
6. **Size:** 48 seeds and the stored runs' budget (25,224 after the starting set), about 1,900
   to 3,100 core-hours per level on ORC, 90% of it pKGFN. The main comparison is pKGFN (a) against EIFN
   with reuse or new, fixed in [section 8](#8-the-main-comparison-fixed-in-advance).

![Composition effect](figures/composition_effect.png)

*A: the regret of the best powder a composition can make, against its CALPHAD phase fraction
(everything of the composition that reaches the rest of the network). B: the best regret
reachable with only a seed's 16 starting powders (the stored runs' Sobol design), 48 seeds. C: a
random powder's regret split into the part its composition can't avoid and the part its
atomization adds. Process re-optimized on the true function throughout; regrets x 1e-3.*

## 1. Why a new problem

The audit of issues 343 and 464 ([`AUDIT.md` finding 1](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/645d0ad/benchmarks/partial_kgfn/AUDIT.md))
found that the LPBF network can't test staged screening: with any of a seed's 16 design powders
and the process re-optimized, the regret left is at most 1.6e-3, and 0.4e-3 with the best one.
PR 468's reuse arms ([`orc/RESULTS.md`](../orc/RESULTS.md#pr-468s-reuse-arms-2026-12-27-eifn-that-prints-on-powders-it-already-has))
then ran an EIFN that prints only on the 16 design powders at 750 an evaluation. It kept up with
pKGFN (a) until 16 full evaluations, and about half of pKGFN's lead was left (1.73 times became
1.35 times over 12 to 24). An EIFN that could choose made a new powder in 71 of its 1,565
evaluations.

Both results rest on two things the lab won't have: compositions that hardly matter, and powders
that never run out. In the lab, composition decides printability (eutectic-like alloys print
dense, wide-freezing-range alloys crack), the lab's atomizer makes tens of grams a run, and a
tensile build needs 164 g on hand. A benchmark that decides how the lab should choose experiments
needs both.

## 2. A test problem where composition matters

[`lpbf_composition.py`](lpbf_composition.py) (about 320 lines, 18 tests in
[`test_lpbf_composition.py`](test_lpbf_composition.py)).

**What stays.** The graph, the 13 inputs and their order, the process window and objective
(`window_objective`, penalty 1), the noise model (3% of each node's output range over 2^14 Sobol
points, a fixed function of the evaluated point, the same salt), and the functions of nodes 0-2
and 6-9. `CompositionLPBFNetwork("none")` is `LPBFNetwork`, bit for bit (a test checks it), and
every method's code runs on it unchanged.

**What changes.** In this graph composition reaches everything downstream only through the
powder's D50 and apparent density (nodes 2 and 3), and yield strength depends only on part
density. So composition can matter only through the powder and then the melt pool, and the
problem makes it matter there, with two numbers:

- **Packing** (node 3, apparent density): the demo's apparent density plus `packing * pf**8`,
  where `pf` is CALPHAD's phase fraction. The phase fraction is 1 at one composition, where the
  solidification range is narrowest, like a eutectic. Assumed trend: an alloy that freezes over a
  narrow range atomizes into round particles with few satellites, which pack better. The gain is
  concentrated near that composition.
- **Coupling** (nodes 4 and 5, melt-pool width and depth): both logits get
  `coupling * bed_coupling(D50, AD)`, which is 0 for the best possible bed and negative for every
  other: `AD - 10 (D50 - 0.6)**2 - (0.95 + packing)`. Trend: a densely packed bed of the right
  particle size takes up more of the laser's power, so it melts wider and deeper at the same
  settings. Aluminum reflects most of a 1 µm laser, so the bed matters more than for steels. Too
  coarse a powder packs and melts poorly, and too fine a powder spreads poorly. The same shift on
  both logits acts like a change in absorbed power. More power wins back part of it, but power
  deepens the melt pool faster than it widens it and runs into the keyhole limit, and speed and
  spot size already sit on their bounds at the optimum, so the process only partly makes up for a
  poor powder.

Nodes 6-9 are unchanged, so a powder's effect reaches yield strength through the melt pool:
layer quality, residual stress, part density and then strength, and the window.

**Does it work.** `analyze.py` re-optimizes the 8 process inputs for every powder on the true
function (a search over power, speed and spot size, since hatch 0 and rotation, contour, preheat
and dwell 1 are optimal for any melt pool; a test checks it against an 8-input search). Regrets
x 1e-3, [`out/tables.md`](out/tables.md):

| level | packing | coupling | best of a seed's 16 starting powders: median [range] | a random powder: median | composition's share of a random powder's regret | random powders no process can print in the window |
|---|---|---|---|---|---|---|
| none (today) | 0 | 0 | 0.13 [0.02, 0.37] | 0.73 | 2% | 0% |
| weak | 0.1 | 2.4 | 3.87 [1.84, 5.79] | 7.8 | 71% | 0% |
| medium | 0.3 | 2.4 | 8.33 [4.23, 11.89] | 15.1 | 80% | 0% |
| strong | 0.5 | 2.4 | 13.76 [5.08, 19.89] | 24.1 | 65% | 5.8% |

With all powders the best regret is 0 by definition. The optimum stays near today's (0.7258 to
0.7271 against 0.7282) and moves to the best composition (phase fraction 1) and a good
atomization. For scale, the stored runs on today's problem end at 3.5e-3 (pKGFN (a)), 5.4e-3
(EIFN, new powder) and 5.5e-3 (EIFN, reuse only).

How much of the objective's variation comes from each group of inputs (grouped Sobol indices,
total effect, with 95% bootstrap intervals in [`out/tables.md`](out/tables.md)):

| level | over the 13-input box: composition | atomization | process | among powders, process tuned: composition | atomization |
|---|---|---|---|---|---|
| none (today) | 0.000 | 0.000 | 1.00 | 0.03 | 1.00 |
| weak | 0.035 | 0.074 | 0.99 | 0.33 | 0.71 |
| medium | 0.052 | 0.078 | 0.99 | 0.47 | 0.55 |
| strong | 0.066 | 0.080 | 0.99 | 0.25 | 0.82 |

Over the whole box the process still decides almost all of the variation at every level, because
most random process settings miss the window. Composition's total index there rises from 0 to
0.05 at `medium`, mostly through its interaction with the process (its first-order index is
0.009), which is how it acts: it moves the window. Among powders with the process tuned, which is
what decides whether to make a new composition, composition's share rises from 3% to 47%. At
`strong` the atomization share rises again because some powders can't be printed in the window
at all.

**Three strengths, and which to run.**

- `weak` (packing 0.1): the starting powders' floor, 3.9e-3, is where the methods already end. A
  method that never makes a new composition loses little, so `weak` mostly repeats today's
  question.
- `medium` (packing 0.3), **recommended**: the floor is 1.5 to 2.4 times where the methods end
  (6.2e-3 with the recommended starting set, [section 3](#3-the-starting-powders)), so getting
  below it takes new compositions, but every powder can still be printed and the process still
  matters (atomization adds 2.5e-3 to a random powder's regret, and the window is unchanged).
- `strong` (packing 0.5): composition dominates, and 6% of random powders can't be printed in
  the window by any process (regret above 60e-3). Useful as a stress test, but a benchmark where
  some powders are unprintable is mostly about avoiding them.

We don't know the real size of the effect, so the plan runs `medium` for the main comparison, and
`weak` and `strong` only if the main result is close or compute allows
([decision 1](#10-decisions)).

**What this graph can't represent.** The largest composition effects in aluminum LPBF act on the
part, not on the powder: hot cracking over a wide freezing range, and solid-solution and
precipitation strengthening. Here yield strength depends only on part density, so the best
composition is the most printable one, not a compromise between printability and strength.
Representing both needs two more edges (solidification range to part density, phase fraction to
yield strength), which changes the graph and every method's node models. The plan keeps the
graph for this benchmark ([decision 7](#10-decisions)).

## 3. The starting powders

[`powder_plan.py`](powder_plan.py) (`starting_set`, 10 tests in
[`test_powder_plan.py`](test_powder_plan.py)).

Sterling's plan for the lab has four kinds of starting powder. In the synthetic problem
composition reaches the rest of the network only through the phase fraction, which is 1 at the
CALPHAD center and falls with the distance from it, so each kind is a rule for where its
compositions sit:

| kind | in the lab | in the synthetic problem |
|---|---|---|
| OEM, bought | buy the powder as the baseline | 4 fixed compositions, the same on every seed, at phase fractions 0.77, 0.68, 0.58 and 0.49: printable and good, not the best. The vendor's powder is as good as the best the lab's atomizer could make of the alloy; the methods see only its measured size and density, not atomization inputs |
| OEM, made in-house | make the same alloys here | the same compositions, atomized at the seed's design settings, so each pair shows how close the lab's powder comes to the vendor's |
| literature | make, print and test published AM alloys; don't use published property data | random compositions with phase fraction at least 0.3 (published AM alloys were designed to print) |
| AI-suggested | compositions an AI proposes | the CALPHAD center with an error of 0.2 in each weight (an AI with some skill, and an unknown amount of it) |
| exploration | where the model is most uncertain | before any data, the farthest compositions from all chosen so far (greedy maximin over 1,024 random compositions) |

Each starting powder gets one full evaluation, with the 8 process inputs (and, for in-house
powders, the 2 atomization inputs) of the stored runs' 16-point Sobol design for the seed, so
only the compositions, and the bought powders, differ from the stored runs' start.

**Three plans** (16 powders each, as the stored design):

| plan | OEM alloys (bought + in-house) | literature | AI | exploration | for |
|---|---|---|---|---|---|
| **balanced** (recommended) | 3 (6 powders) | 4 | 3 | 3 | a baseline on every seed, and room to explore |
| baseline | 4 (8) | 4 | 2 | 2 | validation first: how close the lab gets to bought powder |
| discovery | 2 (4) | 3 | 4 | 5 | more new compositions, fewer repeats |

**How they score** ([`plan_analysis.py`](plan_analysis.py), [`out/plan_tables.md`](out/plan_tables.md)).
The best regret reachable with only the 16 starting powders, process re-optimized, x 1e-3,
median [10th, 90th percentile] over 48 seeds; and what the start costs at 50 g a run:

| plan | weak | medium | strong | best starting powder at `medium`: bought OEM, literature, AI | starting set: cost, atomizer runs (weeks at 3 a week) |
|---|---|---|---|---|---|
| sobol (the stored design) | 3.87 [2.29, 4.93] | 8.33 [4.94, 11.12] | 13.76 [7.51, 19.00] | random compositions | 28,816; 64 (21) |
| **balanced** | 3.02 [1.86, 3.02] | 6.24 [3.45, 8.04] | 9.55 [4.56, 14.29] | 31%, 31%, 38% | 26,266; 52 (17) |
| baseline | 3.02 [1.37, 3.02] | 7.95 [2.50, 8.04] | 11.92 [3.65, 14.29] | 50%, 27%, 23% | 25,416; 48 (16) |
| discovery | 3.02 [1.27, 3.02] | 6.74 [2.15, 8.04] | 9.73 [2.88, 14.29] | 27%, 17%, 56% | 27,116; 56 (19) |

- Every plan leaves a floor at `medium` near or above where the stored methods end (3.5e-3 to
  5.5e-3), so the benchmark still rewards new compositions. The bought OEM alloy with the highest
  phase fraction caps the floor at 8.04e-3 on every seed (3.02e-3 at `weak`).
- The vendor's powder is as good as the best the lab's atomizer could make of the alloy, so it
  can't beat the optimum (a test checks this). The lab's own powder of the same alloy, at the
  design's atomization, is 2e-3 to 3e-3 behind it at `medium` (oem_1: 10.85 [8.38, 15.38]
  against 8.04): the gap the validation pair measures. It is never the best starting powder.
- Exploration compositions are never the best starting powder (their phase fractions are near
  0). They are there for the model, not for the floor.
- Where the methods start: the best of the 16 starting evaluations, at the design's process
  inputs, has a regret of 176e-3 (median, `balanced` at `medium`) against 201e-3 for the stored
  design. The process window still has to be found.
- The AI's skill (an error of 0.2 per weight) is a guess. A better AI lowers the floor, and the
  benchmark would then say less about new compositions.

## 4. Stock and restocking

[`powder_plan.py`](powder_plan.py) (`Ledger`). Every powder has a stock in grams. An experiment
needs a load of powder on hand and uses up part of it (what fuses, and what is lost in sieving);
the rest goes back. If a powder has less than the load, the ledger restocks it first and charges
for it: another atomizer run for an in-house powder, another container for a bought one.

**The numbers, with sources.** The repository's estimates come first; all are estimates unless
they say measured.

| quantity | used here | range | source |
|---|---|---|---|
| aluminum charge per atomizer run | 300 g | 250-300 g | `al_charge_kg`, [`custom-ded/compare/twin.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4e7123c9d/custom-ded/compare/twin.py) (2026-12-17, from `200w-induction/README.md` §1) |
| 20-63 µm powder per successful run | | 51 g (24-90 g): 17% of a run in the cut (8-30%) | [`desktop-lpbf/fast-track/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/6455a3d64/desktop-lpbf/fast-track/README.md) line 1076 (branch `claude/desktop-lpbf-fast-track`, 2026-12-31) |
| the same, by the twin model | | 4-47 g (JHU-like case, weight 0.6) or 90-210 g (slow pour) | `al_lpbf_g_low`, `al_lpbf_g_high`, twin.py |
| chance an aluminum run makes usable powder | | 10-70% (mode 35%); none of the lab's five post-training aluminum runs made a weighed amount | `p_run_al`, twin.py |
| **usable powder per attempted run (the benchmark's restock)** | **50 g** | 25-100 g | from the rows above: about 18-26 g at the central 35% success rate, about 50 g for a run that works at the fast track's cut, more in the slow-pour case; [decision 3](#10-decisions) |
| time per run, pace | 6 h; at most 3 runs a week | | `atom_h_run`, `atom_runs_week_max`, twin.py |
| materials per run | | about 100-260 dollars: argon 3-6 m³ at 17 dollars/m³, crucible and coatings 50-150, charge 0.3 kg at 5-20 dollars/kg | `atom_argon_m3`, `argon_usd_m3` (mode), `atom_consumables_usd`, `al_charge_usd_kg`, twin.py |
| load for single tracks and pads | 15 g | | the Ø25 sleeve's 15 g loads, `lpbf_g_d25`, twin.py |
| load for thermal and density builds | 30 g | 30-45 g | a 10 mm build on Ø40 takes about 30 g at a 1.8x dose, a 15 mm build about 45 g, fast-track README line 887 |
| load for tensile bars | 164 g | | FT-1T3's smallest build load, fast-track README line 856; "a 164 g load: 1-2 successful aluminum runs in the slow-pour case, 4 or more in the JHU-like case", [`custom-ded/compare/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4e7123c9d/custom-ded/compare/README.md) line 102 (2026-12-17) |
| unfused powder reusable after sieving | 85-90% | 80-95% | [`custom-ded/lab-fit/feedstock.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4e7123c9d/custom-ded/lab-fit/feedstock.md) line 234 (2026-12-16); twin.py reuses 90% |
| powder used up per experiment | tracks 2 g, pads 3 g, thermal 5 g, density 5 g, tensile 45 g | tracks 1-3 g, pads 2-5 g, thermal and density 3-8 g, tensile 35-60 g | this plan's estimate: what fuses (FT-1T3's three 104 x 13 mm blanks for sub-size E8 bars, if 2.5-3 mm thick, are 25-35 g) plus 5-20% of the rest lost in sieving |
| build time, pace | 2.5 h; 2 builds a day | | `lpbf_h_build`, `lpbf_builds_day`, twin.py |
| failed builds | not modeled | 10-20% | `p_fail_lpbf`, twin.py |
| bought powder, per kg | 100 benchmark dollars a 1 kg container | 25-400 dollars/kg by alloy and quantity | repository estimates: AlSi10Mg 30-60 dollars/kg, A20X 50-100, Scalmalloy 150-400 ([`pareto_front_analysis.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4e7123c9d/edison-trajectories/pareto-am-al-alloys/pareto_front_analysis.md) lines 161-163, Edison's estimates, 2026-10-15); public list prices read 2027-01-02 on MSE Supplies' aluminum powder page: MSE PRO 7075, 1 kg, from 197.95 dollars, and MSE PRO 6061 from 195.95 on sale (237.95 regular); the page showed no AlSi10Mg price ([link](https://www.msesupplies.com/products/mse-pro-alsi10mg-aluminum-based-metal-powder-for-additive-manufacturing-3d-printing)) |

**Prices in the benchmark.** The benchmark keeps the stored runs' units (the demo's
`NODE_COSTS`): CALPHAD 1, a new lot 300 (one atomizer run 200, and size 50, flow 30 and density
20), single tracks 100, scan pads 100, thermal 50, density 200, tensile 300. Restocking an
in-house powder is one more run checked for size, 250, for 50 g; restocking a bought powder is a
container, 100, for 1 kg. A bought powder's first container also pays for its measurements (100).
The materials estimate of about 100-260 dollars a run agrees with the demo's 200 per run, so the
units stay.

Two simplifications: a restocked lot is the same powder (same size and density), where in the
lab each run differs a little; and a method can restock a bought alloy but not buy one outside the
starting set.

**What follows** (`Ledger`, checked by the tests):

- With at least 179 g from a run, no experiment needs a restock and the ledger charges exactly
  the stored runs' prices (1,051 a full pass on a new composition, 750 on a powder on hand). The
  stored benchmark is the special case of an atomizer that makes enough powder in one run.
- At 50 g a run, the tensile load needs three more runs, so a full evaluation of a new
  composition costs 1,801 (2,801 at 25 g a run, 1,301 at 100 g). After it, the powder has 140 g
  left, so the next full evaluation on it needs one more run and costs 1,000. A bought powder has
  1 kg and costs 750 a full evaluation until it runs low.
- In-house powder costs about 5 benchmark dollars a gram (250 for 50 g), bought powder about
  0.1. So reuse is cheap for the powders the lab buys and costly for the ones it makes, and
  tensile tests on in-house powder are the expensive step.
- The starting set itself is costly: at 50 g a run, the `balanced` plan's 16 full evaluations
  cost 26,266, about the whole budget after them, and take 52 atomizer runs (17 weeks at 3 a
  week) and 80 builds (40 days at 2 a day); 104 runs at 25 g a run, 26 at 100 g. That cost is
  sunk and the same for every method, so the benchmark doesn't count it. It matters for the lab,
  though: the lab's own plan leaves tensile bars "to the few alloys that pass the screen"
  ([`custom-ded/compare/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/4e7123c9d/custom-ded/compare/README.md)
  line 103), and [decision 4](#10-decisions) asks whether the benchmark's start should do the same.

## 5. The methods, and what each pays

| method | compositions | powder | what one step pays |
|---|---|---|---|
| EIFN, new powder | a new one every evaluation | a new in-house lot every evaluation | a full evaluation of a new composition: CALPHAD, a new lot, the five experiments, and the runs the loads need (1,801 at 50 g a run) |
| EIFN, reuse or new | new, or any made or bought so far | a new lot, or any lot on hand | new: as above. Reuse of lot *p*: the five experiments (750) plus the restocks *p* needs now (in-house 250 a run, bought 100 a container). It picks the larger expected improvement per dollar at the ledger's current prices |
| pKGFN (a) | screens with CALPHAD (1) | makes a lot (300), then runs groups on lots on hand | each group's price plus the restock its lot needs now. It picks the largest knowledge gradient per dollar |
| random search | a new one every evaluation | a new lot every evaluation | as EIFN with new powder |

**Fairness checks.**

1. One ledger, one price list and one starting set (same powders, same stock) for every method
   and seed. The starting set's cost is sunk and not counted.
2. Every action is booked, restocks included, and the budget is dollars spent after the start.
   Methods are compared at equal spend.
3. The price a cost-aware method divides by is what the ledger then charges (a test checks this
   over 300 random actions).
4. A restock costs the same whichever method causes it, and depends only on the powder's stock,
   which every method can see. No method sees true values; the noise is a fixed function of the
   evaluated point, as before, for bought and in-house powders alike.
5. With enough powder per run, the ledger charges the stored runs' prices exactly (a test), so
   the new benchmark contains the old one.
6. One asymmetry is by design, not by accounting: EIFN and random search always run the tensile
   test, so they pay its load on every new composition, while pKGFN pays it only when it picks a
   tensile test. That is the question the benchmark asks.
7. Every method recommends by the same rule at the same spends. A recommendation is a composition,
   atomization and process (a powder the lab would make), or a bought powder with a process;
   its regret is on the noiseless network.

## 6. Several experiments at once

The lab will choose new experiments while others run: an atomizer run takes 6 hours, a build 2.5
hours, and characterization days. **Recommendation: not in this benchmark; in the next one.**

- The question here (does partial evaluation still pay when composition matters and powder runs
  out) can be answered one step at a time, and its answer decides whether a concurrent version is
  worth building.
- Concurrency multiplies the design choices: how long each step takes, how many machines of each
  kind, what runs while what waits, and the measure (dollars and calendar time are two budgets,
  and need their own pre-registration).
- pKGFN picks one step at a time. Choosing while others are pending needs fantasized pending
  groups, which is new code and a research question of its own. EIFN has pending-point batches
  (issue 343 item E), but only for full evaluations.

What to do now: give every ledger entry a duration (CALPHAD minutes, an atomizer run 6 h at up to
3 a week, a build 2.5 h at up to 2 a day, the tests), so each sequential run can be replayed on a
lab calendar with one atomizer and one printer. That shows how much time each method's choices
cost before anyone builds the concurrent version.

## 7. Size and compute

- **Seeds:** 48 (0-47), each with its own starting set, shared by all methods.
- **Level and plan:** `medium`, `balanced`, 50 g a run.
- **Budget:** 25,224 after the starting set (24 of the stored runs' full evaluations). At 50 g a
  run that is 14 full evaluations of new compositions, up to 33 on bought powder, and in between
  for a mix. Regret is recorded at every spend of *k* x 1,051, *k* = 1 to 24.
- **Compute,** from the stored runs' timings ([`orc/RESULTS.md`](../orc/RESULTS.md)):

| arm | stored time per seed | per level (48 seeds) | memory per task |
|---|---|---|---|
| pKGFN (a) | median 17.5 h on 2 threads (13.0-19.7 h; about 20-30 h for seeds that were resumed), 292-437 steps | about 1,700-2,900 core-hours | peaks 8.9-24.1 GiB: ask 32 GB |
| EIFN, reuse or new | median 2.1 h on 1 core (at most 3.1 h) | about 100-150 core-hours | 3.4 GB: ask 6 GB |
| EIFN, new powder | 1.0 h for 24 evaluations (14 here) | about 50 core-hours | 2.6 GB: ask 4 GB |
| random search | median 10.4 min (at most 17.8 min) | about 8 core-hours | 0.86 GB: ask 2 GB |

That is about 1,900-3,100 core-hours per level, 90% of it pKGFN, and a day or two of wall-clock
time with the 48 pKGFN tasks running at once (48 h cap, resumable from each run's steps file, as
the stored runs). `weak` and `strong` would each add the same. The starting set has 3 to 4 more
lots than the stored design (bought powders), and the ledger adds no measurable time.

## 8. The main comparison, fixed in advance

- **Primary:** pKGFN (a) against EIFN with reuse or new, at `medium`, with the `balanced`
  starting set and 50 g a run.
- **Score:** the regret of the refined recommendation (the stored runs' rule), on the noiseless
  network.
- **Statistic:** for each seed, the mean of log10 regret over the 13 spends of 12 to 24 full
  evaluations (12 x 1,051 to 24 x 1,051 after the start), as PR 468's band; the paired difference
  (pKGFN minus EIFN) over the 48 seeds; its mean with a 95% percentile bootstrap interval
  (10,000 resamples of seeds) and a two-sided sign-flip test (100,000 random flips). The interval
  below 0 means pKGFN is better; the ratio of geometric means is 10 to the minus mean.
- **Power:** PR 468's reuse comparison had a standard error of about 0.064 on this statistic, so
  48 seeds detect a difference of about 0.18 (1.5 times) with 80% power.
- **Secondary, Holm-adjusted together (5):** pKGFN (a) against EIFN with new powder; EIFN reuse or
  new against EIFN with new powder; each of the three against random search.
- **Sensitivity, reported with intervals but not tested:** the primary comparison at `weak` and
  `strong` (if run), at 25 g a run, by C's rule, and with the recommendation that maximizes the
  expected objective over the window (the audit found it lowers both arms' regret by about 1.4
  times).
- **Described, not tested:** regret at 2, 4, 8, 12, 16, 20 and 24; spend by step and by
  restock type; compositions screened, made and tensile-tested; lots made, restock runs and
  containers bought; how often the recommendation is a composition never made, and its phase
  fraction; each run's replayed calendar time.
- **Rules:** the analysis script is committed before the arrays are submitted. No arm or seed is
  added after results are seen. A run that stops resumes from its steps file; a seed that can't
  finish in two resumes is reported as missing, and the primary analysis uses the seeds where
  both arms finished, with the last logged regret carried forward as a sensitivity check. No
  regret floor is needed (the smallest regrets here are near 1e-3); a regret under 1e-6 would be
  set to 1e-6 and flagged.

## 9. Work before the runs

1. **Done here:** the problem (`lpbf_composition.py`), its optima (`out/optimum_<level>.json`),
   the starting sets and the ledger (`powder_plan.py`), and their tests.
2. **EIFN** (`eifn_lpbf.py`): start from the plan's starting set; a bought powder is a record
   with measured D50 and apparent density and no atomization inputs, so it trains nodes 0-1 and
   4-9 but not 2-3 (the reuse search already uses measured D50 and apparent density); prices and
   restocks from the ledger; arms `new` and `choice`; the recommendation may name a bought powder.
3. **pKGFN** (`pkgfn_lpbf.py`): each group's cost from the ledger at each step (the restock its
   lot would need added to its price); bought powders as lots with measured D50 and apparent
   density.
4. **Random search** (`random_lpbf.py`): the ledger.
5. **Durations** in the ledger ([section 6](#6-several-experiments-at-once)).
6. **Pilot:** 4 seeds of each arm on a runner at `medium`, to check the ledger inside the loop and
   the timings, then the ORC arrays.

## 10. Decisions

Each with the answer this plan recommends.

1. **How strong a composition effect?** `medium` for the main comparison; `weak` and `strong` only
   if the main result is close, or as EIFN and random search alone, which are cheap.
2. **Which starting set?** `balanced`: 3 OEM alloys bought and made in-house, 4 literature, 3 AI,
   3 exploration. It has a bought baseline and its in-house pair on every seed, all four kinds,
   and a floor (6.2e-3 at `medium`) that still leaves room for new compositions. `baseline` puts
   two more powders into validation and leaves a higher floor (8.0e-3); `discovery` lowers the
   floor only in its tail.
3. **How much usable powder does an atomizer run give?** 50 g for the main runs, 25 g as a
   sensitivity arm. It sets how expensive tensile tests on new compositions are, and the lab
   hasn't yet weighed an aluminum run.
4. **Does every starting powder get a full evaluation, tensile test included?** Yes in the
   benchmark, as the stored runs, so that EIFN starts with complete data. In the lab, a partial
   start (tracks, pads, thermal and density on all 16; tensile on the best few) saves most of
   the atomizer time, as the lab's own plan already does.
5. **Several experiments at once?** Later, as its own benchmark; log durations now.
6. **Which recommendation rule scores the main comparison?** The refined one, as PR 468, with the
   expected-objective rule as a sensitivity check.
7. **Add cracking and strengthening edges to the graph?** Not in this benchmark: it would change
   every method's node models, and today's graph already lets composition matter through the
   powder and melt pool.
8. **Budget?** The stored runs' 25,224 after the starting set, with the starting set not counted.

## Files

| file | what |
|---|---|
| [`lpbf_composition.py`](lpbf_composition.py) | the test problem: `CompositionLPBFNetwork(level)`, the best process for a powder, the optimum |
| [`analyze.py`](analyze.py) | the composition effect: optima, floors, regret split, Sobol indices, the figure |
| [`powder_plan.py`](powder_plan.py) | starting sets, bought powder, the stock ledger and prices |
| [`plan_analysis.py`](plan_analysis.py) | the starting-set plans scored, and prices under the ledger |
| [`test_lpbf_composition.py`](test_lpbf_composition.py), [`test_powder_plan.py`](test_powder_plan.py) | 28 tests (`python -m pytest benchmarks/partial_kgfn/composition -q`, about 2 minutes) |
| [`out/`](out/) | `optimum_<level>.json`, `summary.json` and `tables.md` (analyze.py), `plan_summary.json` and `plan_tables.md` (plan_analysis.py) |
| [`figures/composition_effect.png`](figures/composition_effect.png) | the figure above |
