# Library-built reference planners for `bofn-prelim` (issue 655)

**Draft; the numbers below are being filled in as runs finish.**

The MS&T benchmark's planners rebuilt from Ax, BoTorch and the pKGFN authors' own code
(`frazier-lab/partial_kgfn`). They sit beside the hand-written planners in `../policies.py` (stored
runs) and `../rerun-651/` (issue 651's rerun with an optimized search). Truth, costs, starting data,
seeds, the $100k budget and the scoring all come from the stored benchmark (`../bofn_alloy.py`,
`../policies.py`), imported unchanged.

## Planners

| Planner | Built from | Custom code (one line each) |
|---|---|---|
| Standard BO (`ax_standard_bo.py`) | Ax 1.4.0 `Client` with every default: 7 continuous parameters on [0, 1], one objective, the 5 starting experiments attached as completed trials | Replaying Ax's trials through `bofn_alloy.Lab` on resume, so the lab's inventory matches Ax's experiment |
| Tiered screening (`tiered_lib.py`) | Stage 1 is the stored screen (256 compositions, 4 kept). Stage 2 uses BoTorch: `SingleTaskGP` with its defaults, `fit_gpytorch_mll`, `qLogNoisyExpectedImprovement`, and `optimize_acqf` with `fixed_features` for each option | The option list (reprints of shortlisted lots, new lots of shortlisted alloys), because no built-in knows this lab's inventory. Not built in Ax: Ax counts abandoned trials as pending points, so trying every option and abandoning the rest would bias every later step. |
| BOFN with powder reuse (`bofn_reuse.py`, `network.py`) | BoTorch: one `SingleTaskGP` per node (`Standardize`, `Normalize`), `qLogExpectedImprovement` on the network posterior with a `GenericMCObjective`, `optimize_acqf` for new alloys and `optimize_acqf_mixed` for reprints | (1) The network model, because BoTorch has no function-network model. (2) Comparing a new alloy with a reprint by log EI minus log cost, because BoTorch's cost-aware tools target multi-fidelity KG, not a choice between kinds of item. |
| pKGFN (`pkgfn_authors.py`) | The authors' acquisition, optimizer, GP network, discretization set and node choice, imported unchanged at commit `501924b` in their pinned environment | The changes listed below |
| Random (`random_stored.py`) | The stored code, re-run and compared with the stored runs | None |

## pKGFN from the authors' code

- **Source and license:** `frazier-lab/partial_kgfn` at commit `501924b9568f834920e9e5502135107d3be85a02`
  (2025-06-21), MIT License, "Copyright (c) 2024 frazier-lab". MIT allows use and modification
  with the notice kept. Nothing from their repository is copied here: the adapter imports it from
  a checkout, and the two-line patch is in `upstream.patch`.
- **Environment:** their pinned versions (`pKGFN_env.yml`): Python 3.9, BoTorch 0.8.4,
  GPyTorch 1.10, NumPy 1.23.5, SciPy 1.10.1, with torch 2.0.1 (CPU).

**Every change** (also listed in the docstring of `pkgfn_authors.py`):

1. **The problem.** The alloy network's DAG, node groups, inputs and costs, written as one
   `SyntheticTestFunction` like the authors' own test problems.
2. **The starting data, budget and scoring of the stored runs.** The authors' `run_one_trial`
   starts from Sobol designs and keeps no physical inventory.
3. **The objective needs X.** It subtracts the known critical-mineral burden of the composition.
   The authors' acquisition and Thompson sampler call the objective without X, so
   `upstream.patch` passes X in those two places.
4. **Which parent outputs may be combined.** With `impose_assump=True` the authors combine every
   observed output of every parent group. Here outputs come bundled in physical items: a
   composition's CALPHAD result, a powder lot, an untested build. `available_parent_outputs`
   replaces their `retrieve_available_evaluations` with that inventory. When a node has no
   available input (no untested build yet), it returns an empty table, so their own "no valid
   input" branch handles it. Their code checks for `None` only after calling `.to()`, so it
   crashes as shipped in that case (first attempt:
   `logs/pkgfn_ref_k1_s0.crash-none-check.proc.log`).
5. **Running the chosen node input through `bofn_alloy.Lab`.** The lab enforces the physical
   rules and the costs.
6. **Memory only: raw samples are scored in chunks of 4.** The authors score all 700 raw
   samples at once. On this network that needs more than 4 GB, and the runner's 16 GB has to
   hold several processes. A candidate's value doesn't depend on the chunk it is scored in.
7. **Search effort, cut and measured.** The authors use 10·d = 70 restarts from 100·d = 700 raw
   samples for every node input and every Thompson-sample maximizer, one restart at a time. On
   this network one step at those settings takes 1–2 CPU-hours: the 10 Thompson-sample
   maximizers alone take 221 s, the composition node 1,022 s, and each of the 37 or more
   compositions on the atomize node about 111 s. The runs here use 2 restarts from 16 raw
   samples for the KG searches and 10 restarts from 100 for the Thompson-sample maximizers. The
   acquisition, discretization set, node choice and posterior-mean maximizer are unchanged.
   `check/bench_pkgfn_search.py` measured what the cut loses on the same acquisition
   (`out/bench_pkgfn_k1s0.json`): within 0.7% of the authors' best value on the composition
   node, and identical (to 7 digits) on the atomize node.

**Reproducing one of the authors' examples (GPs-1, costs 1 and 49, budget 200).** The authors'
`run_one_trial` with their settings: `repro/repro_gps1.py`, with the summary in
`repro/gps1_summary.md`. Two things in their repository don't work as shipped:

- Their GPs-1 runner hard-codes `impose_assump=False`, and in that mode pKGFN needs
  `parent_bounds`, which GPs-1 sets to `None` (TypeError). The reproduction uses
  `impose_assump=True`, the mode the alloy network needs.
- The optimum written in `GPs1.py` (−0.984 at x = 0.459) is the same number as in `GPs2.py`
  and doesn't match the function the pinned versions build: the grid maximum is 1.511 at
  x = −0.880. Regret is measured against the grid maximum. (`GPs2` can't be built as shipped: a
  ragged tensor in its constructor.)

⟨GPS1 TABLE⟩

## Results

⟨TABLES⟩

## How often the library planners pick a bound

⟨BOUNDS⟩

## Ax's choices and the package versions

Every Ax run used the generation strategy `Center+Sobol+MBM:fast`. After the 5 attached starting
experiments, it generated one Sobol trial (all 20 seeds), then model-based trials:
- model: `SingleTaskGP` with an RBF kernel and BoTorch's default priors, `GaussianLikelihood`
  with inferred noise (about 0.0065 at the first model-based step), and no BoTorch-level
  transforms;
- Ax adapter transforms: FillMissingParameters, Cast, MapKeyToFloat, RemoveFixed,
  ChoiceToNumericChoice, OneHot, Log, Logit, Derelativize, Winsorize, BilogY, StandardizeY;
- acquisition: `qLogNoisyExpectedImprovement`, optimized with Ax's defaults (20 restarts from
  1,024 raw samples);
- recommendation: `get_best_parameterization(use_model_predictions=True)`.

Each run's JSON records these choices (`ax_choices_first_mbm`, `ax_choices_last`, `ax_nodes`).
Versions: Python 3.14.4, torch 2.16.0+cpu, BoTorch 0.19.0, GPyTorch 1.15.2, linear_operator
0.6.2, Ax 1.4.0, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2. The pKGFN environment is listed above.

## How the runs were made

- **Isolation.** Every run is its own process under a hard memory cap
  (`systemd-run --scope -p MemoryMax=… -p MemorySwapMax=0`), so a process that outgrows its cap
  is killed alone and the runner survives. The caps add up to at most about 11.5 GB of the
  runner's 15.6 GB. Every process uses one thread.
  - Caps come from measured peaks: Ax 0.58 GB, tiered 0.56 GB, BOFN 0.7 GB, pKGFN 1.6 GB.
  - Two capped processes were killed and nothing else was affected: the pKGFN search benchmark
    (10 restarts optimized jointly need about 2.6 GB) and a first GPs-1 pKGFN attempt at a
    1.5 GB cap.
- **Resuming.** Every planner saves its state after every step (`ckpt/`) and its fitted models
  every 5 steps (`model_itNNN.pt`), so it resumes where it stopped. `run_queue.py` runs the
  queue files, and `python common.py <planner> <kappa> <seed>` runs one cell.
- **Logs.** Each cell has a log (`logs/<planner>_k<kappa>_s<seed>.log`) and its
  `/usr/bin/time -v` output (`.proc.log`).

⟨REMAINING⟩

## Files

| File | What it is |
|---|---|
| `common.py` | Shared starting data, run records, bound counting and the resumable cell runner |
| `ax_standard_bo.py`, `tiered_lib.py`, `bofn_reuse.py`, `network.py`, `pkgfn_authors.py`, `random_stored.py` | The planners |
| `upstream.patch` | The two-line patch to the authors' code (change 3) |
| `run_queue.py`, `queue*.txt` | Capped process queue and the cells it ran |
| `analysis.py` | Tables (best tested, spend to reach a level, recommendations, paired tests, bounds) |
| `check/` | pKGFN search benchmark and profile; 651's bound counts |
| `repro/` | GPs-1 reproduction with the authors' code |
| `results/`, `ckpt/`, `logs/`, `out/` | Run results, saved states and models, logs, check outputs |

These files were first written in run 51750159689, which ran out of memory before pushing
anything. They were recovered from that run's log and finished in run 51759607811.
