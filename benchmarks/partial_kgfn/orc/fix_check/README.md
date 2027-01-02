# What PR 468's three fixes change (2027-01-02)

The stored results in `orc/` used the code before these fixes; `7cdb8e8e` is the last commit that
reproduces them all. Each fix is one commit with one test. This folder shows what each one changes
on saved states of stored runs. It all ran on a GitHub runner with ORC's package versions (listed in
[`../refactor_check2/README.md`](../refactor_check2/README.md)), and no new campaign was run.

The EIFN states come from the steps files of the refactor check's full-budget runs
(`../refactor_check/out/new/reuse/reuse/q1/`, seed 0 of each arm, run on ORC at `814eb801`).
[`eifn_states.py`](eifn_states.py) rebuilds every state of such a run as a resumed run did before
`saas_network.node_from_saved`: the refitted nodes come from their saved NUTS draws and parameters.
That goes through BoTorch's `load_state_dict`, which standardizes the training targets a second
time and leaves a few of them one bit off: one target in each of 26 of the 642 nodes rebuilt here,
by at most 4.4e-16, so the models are the run's own to that. `node_from_saved`, which a resumed run
now uses, rebuilds them exactly; the numbers below come from the rebuild as it was. What runs on
those models (L-BFGS-B, `optimize_acqf`) can still take a slightly different path on the runner
than on ORC, so each fix is compared with the code before it on the runner, with the stored value
alongside.

## Fix 1: EIFN's refined recommendation also starts from the last one (`5d54608f`)

pKGFN refines its recommendation with L-BFGS-B from the 3 best points of the recommendation grid,
the complete points and its last refined recommendation. EIFN used only the first two. Now
`eifn_lpbf.regrets` adds the last refined recommendation, in every arm, and so does `orc/lpbf.py`'s
legacy new-powder path when run with `--refine-rec`.

EIFN's evaluations don't depend on the refined recommendation, so a run goes through the same
states and only `regret_refined` and `x_refined` change. [`eifn_refined.py`](eifn_refined.py)
computes the refined recommendation at every state before and after the fix, with the fixed code's
own last recommendation carried from the start:

| run, seed 0 | states | refined recommendation changed | change in regret_refined | final regret_refined, before → after |
|---|---|---|---|---|
| choice | 33 | 15 | −0.0050 to +0.0021 | 0.01093 → 0.01093 |
| new | 25 | 13 | −0.0016 to +0.0015 | 0.00774 → 0.00782 |
| reuse | 34 | 12 | −0.0072 to +0.0051 | 0.00794 → 0.00518 |

Of the 40 states where it changes, the new refined recommendation has the lower regret at 25
(choice 12, new 6, reuse 7) and the higher at 15. It doesn't always score higher under the run's
own models either: it scores higher at 22 and lower at 18 (choice 11 and 4, new 4 and 9, reuse 7
and 5). Taking the last recommendation as a start pushes out the third-best of the other starts,
and L-BFGS-B from that one sometimes climbed higher. pKGFN's refinement works the same way. Over all
states, the mean change in regret_refined is −0.00045 in choice, −0.00002 in new and −0.00012 in
reuse. The values before the fix match the stored ones to within 1e-9 at 26 of choice's 33 states,
22 of new's 25 and 29 of reuse's 34, and to within 1.5e-4 at all of them.

## Fix 2: the reuse arms' incumbent takes the measured powder values (`f7619735`)

`search_reuse` scores a powder already made with its measured D50 and apparent density
(`powder_network`). In the `reuse` and `choice` arms, EI's incumbent scored the observed points with
the full network's plug-in objective, which uses the upstream nodes' means in place of those
readings. Now both arms use `measured_incumbent`: the six downstream nodes' plug-in objective at
each observed point, with its powder's measured values. The `new` arm is unchanged.
[`eifn_incumbent.py`](eifn_incumbent.py) computes both incumbents at every state, and the next
evaluation each leads to after evaluation 16:

| run, seed 0 | states | change in the incumbent: mean | range | lower after the fix |
|---|---|---|---|---|
| reuse | 34 | +0.00003 | −0.00029 to +0.00093 | 20 |
| choice | 33 | +0.00004 | −0.00072 to +0.00093 | 9 |

The largest change, +0.00093, is at the start (0.70579 → 0.70672), which the two runs share.
After evaluation 16, both runs make the same kind of evaluation on the same powder either way:

- reuse: powder 0, log EI −7.533 → −7.525; the process inputs move by up to 0.028 (of the unit box).
- choice: reuse of powder 16 over a new powder either way. The log EI per dollar is −13.595 →
  −13.586 for reuse and −14.19 → −13.97 for a new powder (`optimize_acqf` found a better new point).
  The process inputs move by up to 0.019.

At these two states, then, the fix moves the chosen point about as much as the runner and ORC differ
in choosing it: 0.028 against 0.021 in reuse, and 0.019 against 0.038 in choice. Over a whole run,
such small moves would change every later evaluation, and only new runs can show what that does to
the regret.

**The recommendation has the same mismatch, left as it is.** `regrets` (`recommend` and
`refine_recommendation`) scores every point with the full network, so an observed point on a powder
already made also gets the predicted D50 and apparent density there, not the measured ones that
`search_reuse`, and now the incumbent, use. Its regret is computed on the noiseless objective of
the 13 inputs, whose powder values are what the upstream nodes predict; the measured values carry
the measurement noise.

## Fix 3: pKGFN's budget is strict (`7711c61f`)

A run took a step whenever its cost was below the budget, so the last step could pass the budget
by up to one group's cost. Now the run chooses the step as before and stops if it costs more than
what is left. It doesn't switch to a cheaper group, which would fill the end of the budget with $1
CALPHAD steps. Every earlier step is the same, so a stored run either ends as it did or one step
earlier, and [`pkgfn_budget.py`](pkgfn_budget.py) reads the fixed code's result off the stored file:

| campaign | runs | stopped by the time cap | passed the budget | by: mean, max | mean final regret_refined | mean final regret_recommended |
|---|---|---|---|---|---|---|
| (a) long (`pending_long`), finished | 25 | 0 | 25 | 91, 250 | 0.00473 → 0.00500 | 0.00501 → 0.00501 |
| (a) long, resumed (`pending_long4`) | 23 | 0 | 23 | 62, 272 | 0.00529 → 0.00621 | 0.00514 → 0.00530 |
| (d) long (`pending_point_long`) | 48 | 1 | 45 | 57, 277 | 0.00694 → 0.00709 | 0.00604 → 0.00621 |
| (d), `pending_point` | 41 | 36 | 4 | 102, 277 | 0.00648 → 0.00647 | 0.00684 → 0.00684 |
| (a), `pending`; `pending_atom20` | 16; 23 | all | 0 | | unchanged | unchanged |

For example, seed 0 of the (a) long runs chose a tensile test (300) at a cost of 41,894, with 146
left. It now ends there instead of at 42,194, with a final refined regret of 0.00319 instead of
0.00308.

**No published regret changes.** The regret tables and figures read each run at 0, 2, ..., 24
full evaluations as its last entry that cost at most that much (`analyze.step_at`), so they never
counted the step past the budget. The spend tables (`pkgfn_analyze.spend`: each group's share of
the budget and its evaluations, the records not continued, the median steps) do count it, and
would lose one evaluation per run. The largest such change is in single tracks, the most common
last step: 0.46 fewer per run in (a) long and 0.65 fewer in (d) long.

## Files

From the repository root (fix 1 took 13 to 20 minutes an arm on the runner, fix 2 4 to 6 minutes,
fix 3 under one):

```
M=benchmarks.partial_kgfn.orc.fix_check; D=benchmarks/partial_kgfn/orc/fix_check/out
for arm in choice new reuse; do python -m $M.eifn_refined $arm 0 $D/fix1_${arm}_seed0.json; done
for arm in reuse choice; do python -m $M.eifn_incumbent $arm 0 $D/fix2_${arm}_seed0.json --decide 16; done
python -m $M.pkgfn_budget $D/fix3_pkgfn_budget.json
```

- `out/fix1_<arm>_seed0.json`: every state's refined regret before and after, the stored value,
  and the plug-in objective of each point.
- `out/fix2_<arm>_seed0.json`: every state's incumbent before and after (with the stored one), and
  the decisions after evaluation 16 (the stored one, before, after).
- `out/fix3_pkgfn_budget.json`: each campaign's summary and every run's row.
