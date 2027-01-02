# Background to the LPBF benchmark code

> **Note (2027-01-02, CALPHAD's role).** The LPBF benchmark treats CALPHAD as the network's first step,
> a $1 noisy experiment with its own GPs, as `bofn_expanded_demo.py` does. That isn't how the lab
> means to use it. CALPHAD is a calculation, so its outputs are meant to be contextual features:
> known for any composition, and given to the later nodes along with the composition. "Screened with
> CALPHAD" and "stopped at CALPHAD" describe this benchmark's setup, not the planned workflow. The
> results stay as they are, and whether the setup affected their conclusions hasn't been tested yet.
> The next benchmark uses CALPHAD as features
> ([decision](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/464#issuecomment-8305768121)).

This is the longer explanation that used to sit in the docstrings of the code that
[`READING_GUIDE.md`](READING_GUIDE.md) asks you to review (PR 468 moved it here). The code says what
it does; this file says why it does it that way, and what it was checked against.

## The SAAS network model, option (a) (`saas_network.py`)

A `SaasFullyBayesianSingleTaskGP` is a batch of `M` GPs, one per MCMC draw of the
hyperparameters. Its `posterior` inserts the draws as a batch dimension at `MCMC_DIM = -3`
(`botorch/models/fully_bayesian.py`, `X.unsqueeze(MCMC_DIM)`). Pushing MC samples through a DAG
of such nodes with that `posterior` adds one new `M` dimension per node, so the final output
carries `M ** depth` combinations of hyperparameters. Option (a) keeps a single configuration
dimension `C = M` instead: configuration `c` uses draw `c` at every node (zip, not product).
`sample_nodes` calls `BatchedMultiOutputGPyTorchModel.posterior`, which skips the `unsqueeze`,
so the model's batch dimension lines up with the configuration dimension of its inputs and draw
`c` of a child sees exactly the samples that draw `c` of its parents produced.
[`MCMC_DIMENSION.md`](MCMC_DIMENSION.md) compares the five options, and
[`BOTORCH_MCMC_INTERNALS.md`](BOTORCH_MCMC_INTERNALS.md) traces the BoTorch code involved.

`Network.posterior` exists for BoTorch's `sample_around_best` option of `optimize_acqf`.
`get_X_baseline` looks for `X_baseline` on the acquisition function, then for the model's
training inputs (`optim/utils/acquisition_utils.py:129-169` at v0.17.2). A network has no
training inputs, so without `NetworkLogEI`'s `X_baseline` BoTorch warns "Failed to extract
X_baseline." and adds no points. With it, `sample_points_around_best` ranks the observed points
by `acq_function.model.posterior(X).mean` (`optim/initializers.py:1157-1260`) and adds
`raw_samples` truncated-normal perturbations of the best 5% of them (at least one), with standard
deviation `sample_around_best_sigma` in units of the box width, to the Sobol raw samples.

**The incumbent** of EI is the largest plug-in objective at the observed points (the mean over
configurations, as the recommendation ranks points), not the largest noisy observation, which is
biased upward. In the `reuse` and `choice` arms below, each observed point is scored with its
powder's measured D50 and apparent density, as their search scores a powder already made
(`measured_incumbent`; the published runs used the full network's plug-in there too). **Regret**
is measured on the noiseless network. The recommendation is the maximizer of the plug-in objective
over a fixed 1024-point Sobol set and the evaluated points (for pKGFN, the complete lineages); the
refined recommendation starts L-BFGS-B from its best points and, as pKGFN's does, from the last
refined recommendation (EIFN's since 2027-01-02).

## EIFN with powder reuse (`eifn_lpbf.py`)

Issue 464's EIFN baseline makes a new composition and powder at every evaluation, at the full
pass's 1051, while pKGFN prints most of its single tracks on powders it already has. The audit at
`645d0ad` (finding 7, `audit/reuse_eifn_rerun.py`) found that a powder buys almost nothing on this
problem, and that on a MAP model an EIFN restricted to the design powders ended 1.4x to 1.6x lower
at equal spend. The `reuse` and `choice` arms (PR 468) run the same test on the SAAS arm that
pKGFN is compared with: issue 464's EIFN with BoTorch's `sample_around_best` (job 16439780), from
the same seeds, C's 16-point design and initial NUTS fits (`orc/results_followup/c_lpbf/init/`),
noise, incumbent, acquisition function (64 MC samples), NUTS settings and seeds
(`10^5 seed + 100 b + node` after evaluation `b`), recommendation rules and total budget, 24 full
passes (25,224) after the design. Only two things change: which powder an evaluation prints on,
and what it is charged.

- `reuse` pays 750 per evaluation (the full pass without CALPHAD, atomization and the powder
  measurements, 1 + 300), so the budget buys 33 evaluations (24,750; a 34th would pass 25,224).
- `choice` picks the larger of log EI minus log cost. When less than 1051 is left, only reuse.

**A powder already made** is searched over every eligible powder (the 16 design powders, plus,
in `choice`, those the run made). The candidate is the powder plus the eight process inputs
(power, speed, spot size, hatch, rotation, contour, preheat, dwell), and its value conditions on
the powder's *measured* D50 and apparent density, as pKGFN's lineages do: it is the log EI of the
six nodes downstream of the powder (`powder_network`), whose melt-pool GPs take those two
measurements as inputs. The 13-input network would draw the powder's CALPHAD and powder outputs
again from their GPs, forgetting the measurements; its training data has the measurements. For
each powder: 32 Sobol process points and 16 of BoTorch's `sample_points_around_best`
perturbations of the best observed points (their process inputs). The best raw point of every
powder, and the 4 best raw points overall besides, start one L-BFGS-B run of `optimize_acqf` over
the process inputs, each start with its own powder held fixed (BoTorch's
`FixedFeatureAcquisitionFunction`). `optimize_acqf_mixed` would run one `optimize_acqf` per powder,
16 to 40 times the cost.

**An evaluation on a powder already made** observes the six downstream nodes with the problem's
noise (a fixed function of the 13 inputs, as for every EIFN evaluation). The powder's CALPHAD and
powder readings are not drawn or charged again: its record keeps the readings from when the powder
was made, only the six downstream nodes get a training row, and only they are refitted. A new
powder's evaluation adds a row to every node and refits all ten.

**Memory layout and the last bits.** The `new` arm rebuilds every node's training data from the
full table after each evaluation (`construct_obs_set`), as the stored runs did, so each node's
outputs are a strided view of the table. The `reuse` and `choice` arms append rows, which gives
contiguous copies. The values are the same, but NUTS rounds the two layouts differently in the
last bits, so each arm keeps the layout of its stored runs. Before PR 468's refactor, the
`reuse_eifn.py --arm new` check appended rows and matched the stored runs for 3 evaluations on
seeds 0 and 1 (`orc/results_reuse/repro_check/`); with the stored layout it matched them bit for
bit (`orc/reuse_repro_check.py`).

**Records and resuming.** Every evaluation appends one line to `{arm}_seed{S}.steps.jsonl`: the
evaluation, its readings, the NUTS draws and raw parameters (`state_dict`) of every refitted node,
and the history entry, so the file is every checkpoint of the run. Rebuilding from the draws
alone is not exact in the last bits, and the noise is a function of the inputs' bytes, so the
raw parameters are saved too. A run that stops resumes from the file to the same history as a run
that never stopped (tested). `orc/pkgfn_analyze.value_at` reads the finished runs at any budget.

## pKGFN on the LPBF network (`pkgfn_lpbf.py`)

The port's pKGFN (`batch/mcmc_batch.pkgfn_batch`) evaluates one node at a time, builds a
downstream node's candidates from any observed parent outputs, and charges each node its own cost.
That fits Manu (Buathong et al. 2024), not the lab's network, where one experiment observes
several nodes, a measurement can only be made on material an earlier step made, and atomization is
paid once per powder. Issue 464 added four pieces on top of the same knowledge gradient (option
(a), mixture fantasies):

1. **Evaluation groups**, the table in `pkgfn_lpbf.py`'s docstring. One evaluation of a group
   fantasizes all its nodes at once (each node from its own normals, with the same fantasy index
   and configuration), and they are all refitted after it.
2. **Lineages.** A powder is atomized from one composition (one CALPHAD record), single tracks are
   printed from one powder, a pad from one single track's laser settings, and so on. A record's
   true values are the noiseless network at its inputs (the powder depends on the alloy, not on
   CALPHAD's noisy reading of it), and its observations add each node's noise, a fixed function of
   the record's inputs. Manu's port paired any observed y1 with any observed y2; here a GP input
   takes parent outputs from one lineage only.
3. **The shared atomization cost.** The powder group atomizes one composition and makes the file's
   three powder measurements on it: 200 + 50 + 30 + 20 = 300 (the flowability test is made and paid
   for, although v2's network does not use it). `group_costs(atomization)` changes the 200 (the
   one-tenth variant: 20, so a powder costs 120 and a full pass 871).
4. **The process window inside the inner maximum.** With the plug-in window alone, every single
   track's knowledge gradient came out negative on seed 0's initial fit (at most -6e-4): near the
   window's edge, where the optimum lies, the objective is concave in the width and depth means,
   so any fantasy that spreads them lowers it. In expectation over 16 fixed normal draws of width
   and depth (`expected_objective`), the tower property holds for the window's own nodes, and the
   single tracks' knowledge gradient was positive (up to 1.0e-2; the best single track at seed 0's
   first step of the stored (a) run, 2.3e-3). A candidate can still come out slightly negative,
   since there are only 8 fantasies and the configurations keep equal weights.

**The budget** is EIFN's, the cost of 24 full passes after the design, and it is strict: a run
chooses each step as if the budget were not there, and stops when that step costs more than what is
left. Switching to a cheaper group instead would fill the end of the budget with $1 CALPHAD steps.
Before 2027-01-02 the last step could pass the budget by up to one group's cost.

**The inner set and the candidates.** The inner maximum is taken over a discrete set of 257
points: 128 Sobol points, the recommendation, and 128 from BoTorch's `sample_points_around_best`
(σ = 0.025), which perturbs the best 5% of `X_baseline` by the plug-in objective. `X_baseline` is
every record's *completion*: its inputs, followed by the recommendation's for the groups its
lineage has not reached. Each group's candidates are also half global (Sobol inputs on random
parents) and half local, but their local half is the recommendation's inputs for the group, as
they are and perturbed (sd 0.025), on the best-scored parents.

**Fantasy weights.** Every fantasy weights the configurations equally. Weighting each fantasy's
configurations by its likelihood would make the mixture mean a martingale, but with aligned draws a
fantasy at one node then reweights every node's draws, and on seed 0's initial fit that spread
CALPHAD's knowledge gradient over ±8e-4 against 2e-5 with equal weights. No stored run used the
likelihood weights (`--kg-reweight`), and the option was removed on 2027-01-02 (commit `8278b836`
still has it). The inner set's points are evaluated one at a time (no `G x G` covariance), and the
nodes upstream of the evaluated group are not evaluated again; one step's acquisition took 17 s
instead of 85 s on a GitHub runner.

**Resuming a run from its log** (`--replay-log`). Issue 464's long (a) array lost 23 tasks to
ORC's home file quota after about 20 h, and a run writes its chosen inputs only at its end. Every
step is a deterministic function of the run's seed and the steps before it: the candidates'
generator is seeded per step, the fantasies, window draws and inner set by fixed seeds, each NUTS
refit by its own seed, and the noise by the inputs. So a run can repeat a logged run's steps
without searching every group. [`orc/pkgfn_replay.py`](orc/pkgfn_replay.py) does this by handing
`run_pkgfn_lpbf` its own `choose_step`: each repeated step draws every group's candidates, as
`pkgfn_step` does, and computes the knowledge gradient of the logged group only, about a quarter of
a step's acquisition time. Each repeated step must give the logged group and cost, the logged
knowledge gradient per unit cost to within 1%, and both regrets to within 1.5e-4 of the four
decimals logged, or the run stops. Repeated steps are flagged `replayed` in the history, with the
logged run's times (`acq_seconds_log`, `fit_seconds_log`), which `wall` adds up in place of the
replay's own; their `by_group` holds only the logged group (and any earlier group with no
candidates). The result's `replay` gives the log's sha256, how many steps were repeated and how
many matched every logged figure exactly. Until 2027-01-02 this code was part of `pkgfn_lpbf.py`
(`pkgfn_step(..., only_group=g)`); the move changed no result (`orc/refactor_check2/`).
