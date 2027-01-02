# Old code against new: PR 468's second shortening of pKGFN (2027-01-02)

Commit `7cdb8e8e` shortened `pkgfn_lpbf.py` (563 to 536 lines), and no number may change. It moved
the replay of a logged run into [`../pkgfn_replay.py`](../pkgfn_replay.py), which hands
`run_pkgfn_lpbf` its own `choose_step`. It put one complete `SETTINGS` dict in place of the `getattr`
defaults and removed `reweight`, which no stored run used. It also split `pkgfn_step` into
`step_setup` and the scoring, and renamed `Lineages.g` to `Lineages.group`. This folder checks, on a
GitHub runner, that the old code (`8278b836`) and the new code (`7cdb8e8e`) give the same numbers
for options (a) and (d).

**Setup.** A 4-core GitHub runner with ORC's package versions in a Python 3.12.16 venv: torch
2.15.0+cpu, botorch 0.17.2, gpytorch 1.15.2, pyro-ppl 1.9.2, linear_operator 0.6.1, scipy 1.18.1
and numpy 2.5.5. The runner does not repeat ORC's NUTS refits bit for bit (seed 21's first (a) step
gives a recommended regret of 0.0106 here, 0.0241 in its ORC log), so each check runs both versions
on the runner, with the same settings and thread count as the stored runs: 2 threads and chunk 2
for (a), 1 thread and chunk 8 for (d). [`commands.sh`](commands.sh) has the commands.

**What was compared.** Every number both versions write ([`compare.py`](compare.py)), apart from
timings and the recorded settings (the new code's have no `kg_reweight`):

| check | option | values | different | largest difference |
|---|---|---|---|---|
| seed 21, first 4 steps | (a) | 2,072 | 0 | 0 |
| seed 0, first 6 steps | (a) | 2,218 | 0 | 0 |
| seed 21, first 4 steps | (d) | 2,082 | 0 | 0 |
| seed 0, first 6 steps | (d) | 2,234 | 0 | 0 |
| seed 0, the state after step 267 of the stored long run | (a) | 30,193 | 0 | 0 |
| seed 21, the state after step 267 of the stored long run | (d) | 7,173 | 0 | 0 |
| seed 21, a log of 3 steps replayed, then 2 more steps | (a) | 2,112 | 0 | 0 |

- **Early steps:** `step3.py run` with the stored runs' command line and `--max-batches 4` or `6`.
  The whole result file: every step's group, parent, inputs, knowledge gradient per unit cost (the
  best of each group too), the regrets and refined recommendation after it, and every record with
  its observations.
- **Late saved states** ([`late_state.py`](late_state.py)): the state after step 267 of a stored
  long run (of 296 and 285 steps), rebuilt from its records, with each node refitted as the run last
  refitted it (same rows, same seed). Then what the next step computes: the inner set, with every
  node's plug-in mean and the window nodes' variances there; every group's candidates and the
  knowledge gradient per unit cost of each; the fantasies each group's nodes are conditioned on for
  its first two candidates; the step `pkgfn_step` chooses; the refit after it; and the next refined
  recommendation.
- **Replay:** the old code's log of the (a) seed 21 run above, cut after 3 steps and part of the 4th
  line ([`out/replay_seed21.log`](out/replay_seed21.log)), repeated with `--replay-log` and 5 steps.
  This compares the repeated steps and the 2 searched after them, the `replay` summary (3 of 3 steps
  exactly as logged in both), and the flags and logged times of the repeated steps. Apart from
  timings and `by_group` (only the logged group's is computed), every field of the repeated steps
  also equals that of the run that was not replayed.

The two versions print different logs for a replay: the new one reports its summary at the end and
doesn't mark each repeated line `(replayed)`. It also checks the regrets of the repeated steps at
the end of the run instead of after each step (the knowledge gradient is still checked at once).

**Files.** `out/old/` and `out/new/` hold each check's output from each version (gzipped JSON;
`python compare.py out/old/X.json.gz out/new/X.json.gz` repeats a row), `out/table.jsonl` the table,
and `out/*.log` the printed logs (`A`: (a) seed 21, `A2`: (a) seed 0, `B`: (d) seed 21, `B2`: (d)
seed 0, `C`: the (d) state, `D`: the (a) state, `R`: the replay). About 0.8 MB in all.
