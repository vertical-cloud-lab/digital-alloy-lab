# Library-built reference planners for `bofn-prelim` (issue 655)

The MS&T benchmark's planners rebuilt from Ax, BoTorch and the pKGFN authors' own code
(`frazier-lab/partial_kgfn`). They sit beside the hand-written planners in `../policies.py` (the
stored runs) and `../rerun-651/` (issue 651's rerun with an optimized search). Truth, costs,
starting data, seeds, the $100k budget and the scoring all come from the stored benchmark
(`../bofn_alloy.py`, `../policies.py`, `../analyze.py`), imported unchanged.

## Short answer

⟨SHORT ANSWER⟩

## Planners

| Planner | Built from | Custom code (one line each) |
|---|---|---|
| Standard BO (`ax_standard_bo.py`) | Ax 1.4.0 `Client` with every default: 7 continuous parameters on [0, 1], one objective, the 5 starting experiments attached as completed trials | Replaying Ax's trials through `bofn_alloy.Lab` on resume, so the lab's inventory matches Ax's experiment |
| Tiered screening (`tiered_lib.py`) | Stage 1 is the stored screen (256 compositions, 4 kept). Stage 2 uses BoTorch: `SingleTaskGP` with its defaults, `fit_gpytorch_mll`, `qLogNoisyExpectedImprovement`, and `optimize_acqf` with `fixed_features` for each option | The option list (reprints of shortlisted lots, new lots of shortlisted alloys), because no built-in knows this lab's inventory. Not built in Ax: Ax counts abandoned trials as pending points, so trying every option and abandoning the rest would bias every later step. |
| BOFN with powder reuse (`bofn_reuse.py`, `network.py`) | BoTorch: one `SingleTaskGP` per node (`Standardize`, `Normalize`), `qLogExpectedImprovement` on the network posterior with a `GenericMCObjective`, `optimize_acqf` for new alloys and `optimize_acqf_mixed` for reprints | (1) The network model, because BoTorch has no function-network model. (2) Comparing a new alloy with a reprint by log EI minus log cost, because BoTorch's cost-aware tools target multi-fidelity KG, not a choice between kinds of item. |
| pKGFN (`pkgfn_authors.py`) | The authors' acquisition, optimizer, GP network, discretization set and node choice, imported unchanged at commit `501924b` in their pinned environment | The 7 changes listed below |
| Random (`random_stored.py`) | The stored code, re-run and compared with the stored runs | None |

Recommendations, reported next to the best tested alloy:
- Standard BO: Ax's own pick, `get_best_parameterization(use_model_predictions=True)`.
- Tiered screening: the GP's best predicted tested design, which is what Ax's pick does.
- BOFN: the network's best predicted printed design, and its posterior-mean maximizer over the
  whole box.
- pKGFN: the same pair. The authors' recommendation is the posterior-mean maximizer.

## Results

⟨TABLES⟩

## How often the library planners pick a bound

⟨BOUNDS⟩

## pKGFN from the authors' code

- **Source and license:** `frazier-lab/partial_kgfn` at commit `501924b9568f834920e9e5502135107d3be85a02`
  (2025-06-21), MIT License, "Copyright (c) 2024 frazier-lab". MIT allows use and modification
  with the notice kept. Nothing from their repository is copied here: the adapter imports it from
  a checkout, and the two-line patch is in `upstream.patch`.
- **Environment:** their pinned versions (`pKGFN_env.yml`: Python 3.9, BoTorch 0.8.4,
  GPyTorch 1.10, NumPy 1.23.5, SciPy 1.10.1), with torch 2.0.1 (CPU). The full list is in
  `requirements/pkgfn-requirements.txt`.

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
   samples for every node input and every Thompson-sample maximizer, one restart at a time. The
   runs here use 2 restarts from 16 raw samples for the KG searches and 10 restarts from 100 for
   the Thompson-sample maximizers. The acquisition, discretization set, node choice and
   posterior-mean maximizer are unchanged. `check/bench_pkgfn_search.py` measured both settings
   on the same acquisition, at the starting data of `kappa = 1`, seed 0
   (`out/bench_pkgfn_k1s0.json`):

   | Search | Authors' setting (70 restarts / 700 raw) | 2 restarts / 16 raw |
   |---|---|---|
   | Composition node | 1,022 s, KG 0.002849 | 8.4 s, KG 0.002830 (99.3%) |
   | Atomize node, first composition | 111 s, KG 0.0041341 | 3.4 s, KG 0.0041341 |
   | Print node, first lot | 352 s | not measured: the benchmark was killed by its memory cap |
   | 10 Thompson-sample maximizers plus local points | 221 s | – |

**How it behaves here, and why.** From the same starting data, the two versions start
differently:

| Version | First steps (seed 0) | First steps (seed 1) |
|---|---|---|
| Authors' code | atomize ×4, then mostly CALPHAD | CALPHAD ×6, atomize, CALPHAD … |
| Stored | print first; 1 test in the first 3 steps, 3 in the first 10 | print ×3, atomize, test … |
| 651 | prints first on 12 of 13 seeds | |

At that same starting state, the KG values the stored code computes
(`policies.run_pkgfn(..., verbose=True)`) are:
- seed 0: CALPHAD 6e-17, atomize 1.1e-4, print 8.0e-3;
- seed 1: CALPHAD 3e-17, atomize 3e-7, print 1.1e-3.

The authors' code at that state gives (KG, before dividing by cost):
- seed 0: CALPHAD −1.4e-3, atomize +6.1e-3, print −3.3e-4;
- seed 1: CALPHAD +1.4e-2, atomize +9.3e-3, print +6.9e-3.

`check/pkgfn_kg_noise.py` rebuilds the authors' acquisition at that state and re-draws only its
random numbers 20 times (`out/pkgfn_kg_noise_k1_s*.json`):
- **The estimate is mostly a shared offset.** Almost all of it is the same for every candidate:
  the maximum over the 21 discretization points of 64-sample posterior means, minus the current
  value.
  - That offset averages 0.0016 (seed 0) and 0.0073 (seed 1), with a spread of 0.0036 and 0.0065
    from draw to draw.
  - Across 16–17 compositions and every existing lot, the candidate-dependent part is at most
    about 0.0004.
- **Dividing by cost then decides the step.** A positive draw gives the $10 CALPHAD step about
  250 times the per-dollar value of the same draw for a $2,500 print. So the step choice
  follows that shared, mostly positive offset divided by cost, not the value of the candidate.
- **Why the authors' test problems don't show this.** Their cost ratios (1 to 49 at most) are
  much narrower than this network's 1 to 250.
- **Why the stored code differs.** It uses quadrature fantasies, which give an exact zero for
  CALPHAD. Its discretization is 48 anchor points plus every candidate design of the step
  (`policies.py`, line 342). The design a print would test is therefore one of the points whose
  value it can raise. In the authors' set (10 Thompson-sample maximizers, 10 points near the
  posterior-mean maximizer, and the maximizer itself), it usually isn't.

**What it costs.** ⟨PKGFN COST⟩

**Reproducing one of the authors' examples (GPs-1).** The authors' `run_one_trial` with their
settings, on their GPs-1 problem: `repro/repro_gps1.py`, with the summary in
`repro/gps1_summary.md` and their result files in `repro/results/`.
- The setup: two nodes drawn from GP priors, costs 1 and 49, a 1-D input.
- The paper (Buathong et al., ICML 2024, Appendix D.7) runs GPs-1 to a budget of 700 over 30
  replications and reports pKGFN as performing comparably to the baselines there.
- Here, for time, the budget is the runner's default of 200, with 3 pKGFN trials and 10 each for
  EIFN and Random.

⟨GPS1 TABLE⟩

Per trial (0, 1, 2), the regret of the recommended design at cost 200 is:
- pKGFN: 0.000, 1.252, 0.105;
- EIFN: 0.231, 1.814, 0.024;
- Random: 0.180, 0.088, 0.136.

So the code runs as the authors describe and pKGFN lands where the baselines do, as the paper
reports for GPs-1. Two things in their repository don't work as shipped:
- Their GPs-1 runner hard-codes `impose_assump=False`, and in that mode pKGFN needs
  `parent_bounds`, which GPs-1 sets to `None` (TypeError). The reproduction uses
  `impose_assump=True`, the mode the alloy network needs.
- The optimum written in `GPs1.py` (−0.984 at x = 0.459) is the same number as in `GPs2.py`
  and doesn't match the function the pinned versions build: the grid maximum is 1.511 at
  x = −0.880. Regret is measured against the grid maximum. (`GPs2` can't be built as shipped: a
  ragged tensor in its constructor.)

## Ax's choices and the package versions

Every Ax run used the generation strategy `Center+Sobol+MBM:fast`. After the 5 attached
starting experiments, it generated one Sobol trial (all 44 runs), then model-based trials:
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
0.6.2, Ax 1.4.0, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2. The full list is in
`requirements/libref-requirements.txt`.

## Which planners to keep, and which hand-written code to delete

**Keep, as the reference planners from now on:**
- **Standard BO: `ax_standard_bo.py`** (Ax defaults). It matches the stored planner at
  `kappa = 1` and 0.5. At `kappa = 0` it trails it, because of its box-wide search (see the
  short answer). That is how Ax behaves for anyone who uses its defaults, so it is the fair
  baseline; quote the stored number next to it at `kappa = 0`.
- **Tiered screening: `tiered_lib.py`** (BoTorch). It matches the stored planner at
  `kappa = 1`, where both sit at the shortlist's ceiling. At `kappa = 0` and 0.5 it is about
  6 points lower, which is not significant on 12 seeds.
- **BOFN with powder reuse: `bofn_reuse.py` and `network.py`** (BoTorch). It matches or beats
  the stored planner at `kappa = 1`.
- **Random: the stored code** (`policies.run("random", …)`). The re-run is identical.
- **pKGFN: the authors' code through `pkgfn_authors.py`.** It is the method as published.
  Finishing its runs needs a cluster (below). Until they exist, label the stored pKGFN numbers
  as a hand-written approximation that behaves differently: it prints existing powders first
  and rarely runs CALPHAD.

**Delete once the library planners replace them in the main README:**

| Hand-written code | Lines | Replaced by |
|---|---|---|
| `TinyGP` in `../bofn_alloy.py` | 113–156 | BoTorch `SingleTaskGP` (Ax, tiered) |
| `Network` in `../bofn_alloy.py` (node GPs, network samples, KG) | 253–325 | `network.py` (BOFN), the authors' `GaussianProcessNetwork` (pKGFN) |
| `eps_for`, `network_ei_pool`, `expected_improvement` in `../policies.py` | 67–71, 112–125 | `qLogExpectedImprovement`, `LogExpectedImprovement` |
| The standard BO, tiered and BOFN-with-reuse branches of `run_full_policy` in `../policies.py` | 140–239 | `ax_standard_bo.py`, `tiered_lib.py`, `bofn_reuse.py` |
| `run_pkgfn` in `../policies.py` | 240–410 | `pkgfn_authors.py`, once its runs are done |
| `../rerun-651/policies_opt.py` and `../rerun-651/netacq.py` | all (855) | the library planners |

Keep the benchmark itself: `AlloyTruth`, `Data`, `Lab`, `design_of_build`, `sobol` and
`local_perturb` in `../bofn_alloy.py`; `initial_data`, `calphad_shortlist` and the random branch
in `../policies.py`; and `../analyze.py`. One dependency must move first: `policies.recommend`
and `Recorder` score every stored planner's recommendation with the hand-written `Network`.
Switch them to `network.py` before deleting `Network`.

The stored variants without a library version here can't go until one exists:
- full-pipeline BOFN (`eifn`): `bofn_reuse.py` with the reuse option switched off;
- `tiered_naive`, `pkgfn_free` and `pkgfn_la`.

## How the runs were made

- **Isolation.** Every run is its own process under a hard memory cap
  (`systemd-run --scope -p MemoryMax=… -p MemorySwapMax=0`), so a process that outgrows its cap
  is killed alone and the runner survives. The caps add up to at most about 11.5 GB of the
  runner's 15.6 GB. Every process uses one thread.
  - Measured peaks: Ax 0.57 GB, tiered 0.55 GB, BOFN 0.65 GB, random 0.57 GB, pKGFN 2 GB and
    growing with the inventory (cap 3.5 GB).
  - Mean time per run on this runner, sharing 4 vCPUs: Ax 36 s, tiered 2 min, BOFN 15 min,
    random 19 s.
  - Two capped processes were killed and nothing else was affected: the pKGFN search benchmark
    (10 restarts optimized jointly need about 2.6 GB) and a first GPs-1 pKGFN attempt at a
    1.5 GB cap.
- **Resuming.** Every planner saves its state after every step (`ckpt/`) and its fitted models
  every 5 steps (`model_itNNN.pt`), so it resumes where it stopped. `run_queue.py` runs the
  queue files, and `python common.py <planner> <kappa> <seed>` runs one cell.
- **Logs.** Each cell has a log (`logs/<planner>_k<kappa>_s<seed>.log`) and its
  `/usr/bin/time -v` output (`.proc.log`).

## What didn't fit, and how to finish it

⟨REMAINING LIST⟩

**Setup** (from the repository root):

```bash
# library planners (Ax, BoTorch): Python 3.14
uv venv -p 3.14 /tmp/libref-venv
uv pip install --python /tmp/libref-venv/bin/python -r benchmarks/bofn-prelim/library-reference/requirements/libref-requirements.txt \
    --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu
# the authors' pKGFN: their pinned environment and their code at commit 501924b, plus upstream.patch
uv venv -p 3.9 /tmp/pkgfn-venv
uv pip install --python /tmp/pkgfn-venv/bin/python -r benchmarks/bofn-prelim/library-reference/requirements/pkgfn-requirements.txt \
    --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cpu
git clone https://github.com/frazier-lab/partial_kgfn /tmp/upstream/partial_kgfn
git -C /tmp/upstream/partial_kgfn checkout 501924b9568f834920e9e5502135107d3be85a02
git -C /tmp/upstream/partial_kgfn apply "$PWD/benchmarks/bofn-prelim/library-reference/upstream.patch"
```

**Run or resume one cell** (each resumes from its own `ckpt/` state; one thread per process):

```bash
cd benchmarks/bofn-prelim/library-reference
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
# pKGFN at the search effort used here (change 7); PKGFN_SRC points at the patched checkout
export PKGFN_SRC=/tmp/upstream/partial_kgfn PKGFN_EFFORT=reduced PKGFN_KG_RESTARTS=2 PKGFN_KG_RAW=16 \
       PKGFN_TS_RESTARTS=10 PKGFN_TS_RAW=100 PKGFN_INIT_CHUNK=4
/tmp/pkgfn-venv/bin/python common.py pkgfn_ref 1 0      # resumes seed 0 from ckpt/k1/pkgfn_ref_s0/latest.pt
/tmp/libref-venv/bin/python common.py bofn_reuse_lib 0.5 3
# or a whole queue, each cell under its own memory cap (needs sudo for systemd-run)
/tmp/libref-venv/bin/python run_queue.py queue_p.txt --slots 2 --total-gb 7
```

On a cluster, give each cell one core and about 4 GB (pKGFN) or 1–2 GB (the rest), for
example a job array over the lines of a queue file, with
`common.py $(sed -n "${SLURM_ARRAY_TASK_ID}p" queue_p.txt)`.

## Files

| File | What it is |
|---|---|
| `common.py` | Shared starting data, run records, bound counting and the resumable cell runner |
| `ax_standard_bo.py`, `tiered_lib.py`, `bofn_reuse.py`, `network.py`, `pkgfn_authors.py`, `random_stored.py` | The planners |
| `upstream.patch` | The two-line patch to the authors' code (change 3) |
| `run_queue.py`, `queue*.txt` | Capped process queue and the cells it ran |
| `analysis.py` | Tables (best tested, spend to reach a level, recommendations, paired tests, pKGFN per seed, bounds) |
| `check/` | pKGFN search benchmark and profile, 651's bound counts, unfinished pKGFN rows |
| `repro/` | GPs-1 reproduction with the authors' code |
| `requirements/` | Frozen package lists of both environments |
| `results/`, `ckpt/`, `logs/`, `out/` | Run results, saved states and models, logs, check outputs |

These files were first written in run 51750159689, which ran out of memory before pushing
anything. They were recovered from that run's log and finished in run 51759607811.
