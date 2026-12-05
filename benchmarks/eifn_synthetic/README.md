# 5-node multi-objective function network for EIFN (issue #265)

[`five_node_mo_network.py`](five_node_mo_network.py) defines `FiveNodeMOFunctionNetwork`, a synthetic
test problem for Bayesian optimization of function networks (EIFN, Astudillo & Frazier 2021; p-KGFN,
Buathong et al. 2024). It follows the structure of the `ackley_sin.py` template attached to the issue
(`n_nodes`, `node_groups`, `parent_nodes`, `dag`, `active_input_indices`, `node_dims`, `node_costs`,
`parent_bounds`, `evaluate(X, idx)`), and it is also a BoTorch `MultiObjectiveTestProblem`, so
`problem(X)` returns the two objectives.

```mermaid
flowchart LR
    x["x1..x20"] --> N1["1: Styblinski-Tang"]
    x1["x1..x10"] --> N2["2: DTLZ2, 2 outputs"]
    x --> N3["3: Rastrigin"]
    x --> N4["4: ZDT4, 2 outputs"]
    N1 --> N2 --> N3 --> N4 --> N5["5: ZDT4, 2 objectives"]
```

| Node | Function | Literature domain | Inputs | Outputs, mapped onto |
|---|---|---|---|---|
| 1 | Styblinski–Tang, 20-D | [-5, 5] | x1..x20 | 1, onto DTLZ2's [0, 1] |
| 2 | DTLZ2, 11-D, 2 objectives | [0, 1] | x1..x10, node 1 | 2, onto Rastrigin's [-5.12, 5.12] |
| 3 | Rastrigin, 22-D | [-5.12, 5.12] | x1..x20, node 2 | 1, onto ZDT4's [-5, 5] |
| 4 | ZDT4, 21-D, 2 objectives | x1 in [0, 1], rest in [-5, 5] | x1..x20, node 3 | f1 = x1 as is (ZDT4's [0, 1]); f2 onto [-5, 5] |
| 5 | ZDT4, 2-D, 2 objectives | u1 in [0, 1], u2 in [-5, 5] | node 4 | the two objectives (minimized) |

Each parent output goes through a fixed min–max map onto the child's literature domain for that
input. The range it maps from is exact for node 1 and a rigorous bound for nodes 2 to 4, built from
per-coordinate maxima, because all four functions are sums of one-variable terms. So every
node's output lies in the domain of the node it feeds, and no function is evaluated outside its
literature domain. BoTorch's `StyblinskiTang`, `DTLZ2` and `Rastrigin` raise on inputs outside their
bounds, so this is checked on every evaluation, and the tests check it on 4,000+ points including the
corners of the feasible box. ZDT4 is not in BoTorch, so it is implemented here with BoTorch's ZDT
conventions.

## Input domain and constraints

- `bounds` is `[-5, 5]^20`, the domain of Styblinski–Tang and of ZDT4's distance variables.
- x1..x10 also feed DTLZ2 (domain `[0, 1]`), and x1 is ZDT4's position variable (`[0, 1]`), so
  `0 <= x_i <= 1` for `i = 1..10`. These are in `problem.inequality_constraints`, a list of 20
  `(indices, coefficients, rhs)` tuples meaning `sum_i X[indices[i]] * coefficients[i] >= rhs`.
  That is the format `optimize_acqf(..., inequality_constraints=...)` and `evaluate_feasibility`
  take. BoTorch's constraints are non-strict, so `0 < x < 1` is stored as `0 <= x <= 1`.
- `problem.feasible_bounds` is the box the constraints cut out (`[0, 1]^10 x [-5, 5]^10`). Use it for
  Sobol initial designs.
- `problem.get_inequality_constraints(normalized=True)` gives the same constraints for optimizers
  that work on the unit cube, such as the BOFN code. There, `x_i` in `[0, 1]` is `z_i` in
  `[0.5, 0.6]`.
- `evaluate` rejects inputs more than `1e-6` outside the feasible box and clamps smaller violations,
  such as the `~1e-9` steps SLSQP can take.

## Known Pareto front

Node 5 is ZDT4 on node 4's outputs `(u1, u2)`, where `u1 = x1`. So `f1 = x1` and
`f2 = g (1 - sqrt(f1 / g))` with `g = 1 + u2^2 + 10 (1 - cos(4 pi u2)) >= 1`.

- **No input does better than `f2 = 1 - sqrt(f1)`.** This holds because `g >= 1` and
  `g - sqrt(t g)` increases with `g`.
- **Every point of that curve is reached.** Fix `x1 = t` and move x2..x20 from 0 towards the
  maximizers of ZDT4's distance term. Node 4's mapped f2, `u2`, goes from below -4.3 to above 3.9
  along that path. It is continuous, so it passes through 0, where `g = 1`.

So the network's Pareto front is exactly the ZDT1/ZDT4 front `f2 = 1 - sqrt(f1)`, `f1` in `[0, 1]`.
`gen_pareto_front(n)` returns it. `gen_pareto_set(n)` returns feasible inputs that reach it, found by
bisection along that path; their objectives match the front to `1e-10` in the tests. The Pareto set
is not unique, and `gen_pareto_set` returns one input per point of the front.

**Reference point: `(11, 11)`** (`problem.ref_point`, negated when `negate=True`). This is BoTorch's
reference point for the ZDT problems, from Yang et al. (2019). The front's nadir is `(1, 1)`. f2
ranges up to about 26 on random inputs, and about 54% of random inputs dominate `(11, 11)`, so the
hypervolume is informative from the first batch. The maximum hypervolume is
`problem.max_hv = 11 * 11 - 1/3 = 120 + 2/3`. `problem.max_hv_for_ref_point(r)` gives it for any
other reference point; for example, `(1.1, 1.1)` gives `1.21 - 1/3`.

How hard the problem is: the hypervolume regret of Sobol random search, averaged over 5 seeds, with
reference point `(11, 11)`:

| Random points | 21 | 42 | 100 | 300 | 1,000 | 4,096 | 20,000 |
|---|---|---|---|---|---|---|---|
| HV regret | 11.8 | 6.27 | 3.38 | 1.96 | 0.97 | 0.28 | 0.20 |

Random inputs pile up on ZDT4's local fronts (`g ≈ 1.25, 2, 3.25, ...`), and only a thin
level set of x2..x20 reaches `g = 1`.

![Left: objectives of 2,000 random feasible inputs above the known front f2 = 1 - sqrt(f1), with the
15 gen_pareto_set inputs on it. Right: random-search hypervolume regret falling from 11.8 at 21
inputs to 0.20 at 20,000.](figures/five_node_mo_network.png)

*Left: node 5's outputs for 2,000 Sobol inputs drawn in `feasible_bounds`. Points with f2 > 4.5 are
cut off, which is 1,424 of them. The orange curve is the known front; the green points are 15
inputs from `gen_pareto_set`, which sit on it. Right: the regret table above.
`python benchmarks/eifn_synthetic/plot_five_node_mo_network.py` redraws the figure.*

### Brute-force check of the front

[`brute_force_pareto_front.py`](brute_force_pareto_front.py) searches the 20 inputs directly, three
ways, without using the argument above. Only then does it compare what it found with
`f2 = 1 - sqrt(f1)`, through the gap `f2 - (1 - sqrt(f1))`. A negative gap would be an input that
beats the analytic front. A best gap that stays above 0 over some range of `f1` would be a part of
the curve the network can't reach.

| Search | Inputs evaluated | Smallest gap | Best gap, worst part of `f1` | Hypervolume (max 120.6667) |
|---|---|---|---|---|
| Sobol sampling of `feasible_bounds` | 134,217,728 | +9.9e-14 | 5.0e-6 (best in each 0.001-wide bin of `f1`; median 4.5e-8) | 120.6659, from 21,727 non-dominated points |
| L-BFGS-B on x2..x20 at 101 values of x1, 128 separate random starts each | 202,188 | 0 | 0 (every one of the 101 values of x1) | 120.661463, the same as the analytic front at those 101 values of `f1` |
| NSGA-II (pymoo), 5 seeds, population 200, 500 generations | 5 × 100,000 | +1.4e-10 | 0.008 to 0.055 (worst point of each seed's 200-point front) | 120.537 to 120.658 |

None of the 135 million inputs lands below `f2 = 1 - sqrt(f1)`, and all three searches reach it
across the whole range of `f1`. L-BFGS-B hits it exactly, to the last bit, at all 101 values of x1.
At each value, 11 to 28 of the 128 starts reach it, and the rest stop on ZDT4's local fronts.
`brute_force_pareto_front.json` has all the numbers.

The objectives depend on the inputs only through `x1` and node 4's mapped output `u2`, so the Pareto
set is the whole level set `u2(x) = 0` of the feasible box. That is a 19-dimensional surface, not
the 1-D segment of ZDT4 on its own. This is why as many as 0.25% of random inputs land within 0.01 of the
front.

![Left: the non-dominated set of 134 million random inputs lies on the analytic front f2 = 1 -
sqrt(f1). Right: on a log scale, the best gap above the analytic front is at most 5e-6 for random
sampling in every f1 bin, 0 for L-BFGS-B at all 101 values of x1, and 1e-10 to 0.01 for
NSGA-II.](figures/brute_force_pareto_front.png)

*Left: the non-dominated set of all 134 million Sobol inputs (blue), over the analytic front (black
dashes). Gray: those of the first 4,000 inputs with f2 <= 1.6, for scale. Right: the gap above the analytic front for each
search. Gaps of 0 are drawn at 1e-16. `python benchmarks/eifn_synthetic/brute_force_pareto_front.py`
reruns the searches and redraws the figure in about 7 minutes on 4 cores. It needs `pymoo`.*

## Usage

```python
import torch
from botorch.utils.sampling import draw_sobol_samples
from benchmarks.eifn_synthetic import FiveNodeMOFunctionNetwork

problem = FiveNodeMOFunctionNetwork(negate=True)  # maximize -f, as BoTorch's MOBO expects
X = draw_sobol_samples(problem.feasible_bounds, n=42, q=1).squeeze(-2)
Y = problem.evaluate(X)                    # 42 x 8: [n1, n2a, n2b, n3, n4a, n4b, obj1, obj2]
F = problem.network_to_objective(Y)        # 42 x 2, same as problem(X)
problem.evaluate(Y[:, [4, 5]], idx=[6, 7]) # node 5 alone, from node 4's outputs
```

One multi-objective EIFN step: a GP network over the 8 scalar nodes, qLogEHVI on samples from the
network, and constrained `optimize_acqf`. The last test in
[`test_five_node_mo_network.py`](test_five_node_mo_network.py) runs exactly this:

```python
from botorch.acquisition.multi_objective.logei import qLogExpectedHypervolumeImprovement
from botorch.optim import optimize_acqf
from botorch.sampling import StochasticSampler
from botorch.utils.multi_objective.box_decompositions.non_dominated import FastNondominatedPartitioning
from benchmarks.partial_kgfn.gp_network import GaussianProcessNetwork, fit_gp_network
from benchmarks.partial_kgfn.utils import construct_obs_set

train_X, train_Y = construct_obs_set(X, Y, problem.parent_nodes, problem.active_input_indices)
model = GaussianProcessNetwork(train_X=train_X, train_Y=train_Y, dag=problem.dag,
                               active_input_indices=problem.active_input_indices,
                               node_groups=problem.node_groups, node_dims=problem.node_dims)
fit_gp_network(model)
acqf = qLogExpectedHypervolumeImprovement(
    model=model, ref_point=problem.ref_point.tolist(),
    partitioning=FastNondominatedPartitioning(ref_point=problem.ref_point, Y=F),
    sampler=StochasticSampler(torch.Size([64])), objective=problem.get_objective())
candidate, _ = optimize_acqf(acqf, bounds=problem.bounds, q=1, num_restarts=10, raw_samples=512,
                             inequality_constraints=problem.inequality_constraints)
```

In BOFN's own `GaussianProcessNetwork`, use the same `dag` and `active_input_indices`. That code
optimizes on `[0, 1]^d`, so unnormalize with `problem.bounds` and pass
`get_inequality_constraints(normalized=True)`. For p-KGFN, `node_groups` lists which scalar nodes are
evaluated together. `parent_bounds[k]` and `node_input_bounds[g]` are the boxes to optimize a node's
input over, and `node_costs` takes either 5 costs (one per group) or 8 (one per scalar node).

## Training data with one entry per node

A GP network with one model per node keeps its training data in two lists with one entry per node.
`train_X[k]` is node k's input: its x columns, then its parents' outputs. `train_Y[k]` is node k's
output, with 2 columns for nodes 2, 4 and 5. [`training_data.py`](training_data.py) builds both lists
from `problem.evaluate(X)`:

```python
from benchmarks.eifn_synthetic.training_data import node_training_data

X = draw_sobol_samples(problem.feasible_bounds, n=42, q=1).squeeze(-2)  # not problem.bounds
train_X, train_Y = node_training_data(X, problem.evaluate(X))
```

| Node | `train_X[k]`: x columns, then parent outputs | `train_Y[k]`: columns of `evaluate(X)` |
|---|---|---|
| 1 | x1..x20 (20 columns) | 0 |
| 2 | x1..x10, node 1 (11) | 1, 2 |
| 3 | x1..x20, node 2's 2 outputs (22) | 3 |
| 4 | x1..x20, node 3 (21) | 4, 5 |
| 5 | node 4's 2 outputs (2) | 6, 7, the objectives |

- **Draw initial designs in `feasible_bounds`.** A Sobol draw in `problem.bounds` puts x1..x10 in
  `[-5, 5]`, and `evaluate` raises.
- **The column order is the one each node uses.** The tests check that
  `problem.evaluate(train_X[k], idx=problem.node_groups[k])` returns `train_Y[k]`.
- **The problem's structure attributes are per scalar output, not per node.** `parent_nodes`,
  `active_input_indices`, `node_dims` and `dag` have 8 entries; node k's are at index
  `problem.node_groups[k][0]`. For a GP network with one GP per scalar output, such as
  `benchmarks/partial_kgfn/gp_network.py`, `construct_obs_set` gives the 8-entry lists instead.

**Noise.** Adding `N(0, 1)` to every output, which is what the `noisy` option of the campaign script
in issue #265 does, swamps 5 of the 8 outputs, because their spread over the feasible inputs is
smaller than 1. The noisy outputs also become the children's inputs. The table gives the held-out
R² of a `SingleTaskGP` fitted to each node on 42 Sobol inputs, averaged over 5 seeds
(`python -m benchmarks.eifn_synthetic.training_data`, about 3 minutes on 4 cores):

| Output | Spread (std) | R², no noise | R², `N(0, 1)` | R², 0.1 × spread |
|---|---|---|---|---|
| node 1 | 0.060 | −0.20 | −109 | −0.20 |
| node 2a | 1.71 | 0.89 | 0.66 | 0.87 |
| node 2b | 1.71 | 0.89 | 0.62 | 0.88 |
| node 3 | 0.59 | −0.23 | −1.54 | −0.25 |
| node 4a (= x1) | 0.29 | 1.00 | −4.60 | 0.99 |
| node 4b | 0.59 | −0.24 | −1.81 | −0.23 |
| objective 1 | 0.29 | 1.00 | −1.41 | 1.00 |
| objective 2 | 6.41 | 0.04 | −0.04 | −0.02 |

Noise at 10% of each output's spread leaves R² where it is without noise. Even without noise, 42
inputs don't let a default `SingleTaskGP` learn nodes 1 and 3, node 4's second output or
objective 2 (R² near 0).

## The campaign layer

The Dec 4 meeting asked for this test to be validated and made as realistic as possible: with
constraints like the real problem's (the existing ones are "not exactly the types of ones we
have"), with noise ("I don't think this one is very noisy"), with the initialization built in, and
with the lab's results differing from published ones. [`realistic.py`](realistic.py) adds all of
that around the network without changing `FiveNodeMOFunctionNetwork`, and
[`validate_synthetic.py`](validate_synthetic.py) checks it against what is known about the real
problem. [`tunable_network.py`](tunable_network.py) adds the one change to the function itself, a
ruggedness knob.

```python
from benchmarks.eifn_synthetic.realistic import RealisticCampaign, ConstraintSpec

camp = RealisticCampaign(seed=0)                     # ruggedness 0.1, the calibrated value
lit = camp.literature_data()                          # published pseudo-data: offset, scattered, gappy
X0, roles = camp.initial_design({"baseline": 2, "literature": 3, "space_filling": 1}, lit=lit)
rec = camp.run(X0)                                    # noisy, partial; rec.status has FAILED / ABANDONED
train_X, train_Y = camp.node_training_data(rec.X_measured, rec.Y)   # per node, missing rows dropped
camp.target                                           # beat AlSi10Mg-like with less Sc than Scalmalloy-like
camp.max_hv(), camp.single_objective_optimum(0.825)   # optima under the campaign's constraints

# the Dec 2026 situation: Zr arrives after 3 runs, Fe after 9
late = RealisticCampaign(seed=0, constraints=ConstraintSpec.with_feedstock_delays())
```

The 20 inputs get physical roles. x1..x10 are ten alloying additions, each as a fraction of its
cap in the [PR #72](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/72) design box,
in the order Sc, Zr, Mg, Si, Mn, Cr, Ti, Fe, Zn, Er. Since x1 is Sc, objective 1 (`f1 = x1`) plays
the critical-mineral burden. x11..x20 are ten process settings: melt temperature, laser power,
speed, hatch, layer, plate temperature, atomizer amplitude, ageing temperature and the two sieve
cuts, each mapped from `[-5, 5]` onto its physical range (log-linear for the four LPBF settings).

### Ruggedness

Nodes 3 to 5 have cosine terms that oscillate 10 to 20 times across each input's range. Moving
every input by 1 % of its range changes objective 2 by about 7, as much as its interquartile range
over feasible designs (7 to 20). `TunableFiveNodeNetwork(ruggedness=a)` multiplies those
frequencies by `a`. The chain, the scalings' guarantees and the Pareto front `f2 = 1 - sqrt(f1)`
are unchanged at every `a`, and `a = 1` is the original network exactly.

To pick `a`, `validate_synthetic.py` runs the two baselines 400 times each with the campaign's
composition and process scatter, and compares the spread of objective 2 with the room for
improvement (the AlSi10Mg-like baseline's value minus the best value at the Scalmalloy-like
burden). For the real campaign, tensile scatter is 3–14 MPa within a build and 8–23 MPa from
build to build (Edison [q14](../../bofn-seeding/edison/q14-noise-and-lab-offsets/answer.md)),
against about 280 MPa between as-built AlSi10Mg and the best LPBF Al alloys: 0.01–0.05 and
0.03–0.08 of the room. Remaking the powder for every run adds composition and powder variation on
top of that.

| `a` | AlSi10Mg-like f2 | Scalmalloy-like f2 | Room | Replicate SD / room: run-to-run (with measurement) | Feasible designs meeting the target | Inputs carrying 90 % of objective 2's variance |
|---|---|---|---|---|---|---|
| 1 | 5.02 | 3.30 | 4.93 | 1.45 and 1.20 (1.48, 1.22) | 13 % | 18 |
| 0.3 | 4.04 | 2.16 | 3.94 | 0.30 and 0.09 (0.32, 0.11) | 13 % | 17 |
| 0.2 | 6.54 | 4.91 | 6.45 | 0.21 and 0.06 (0.23, 0.08) | 14 % | 16 |
| **0.1** | **1.05** | **0.12** | **0.96** | **0.06 and 0.09 (0.10, 0.11)** | **14 %** | **11** |
| 0.05 | 1.80 | 0.96 | 1.71 | 0.06 and 0.07 (0.10, 0.09) | 11 % | 9 |
| 0 | 2.25 | 1.35 | 2.16 | 0.04 and 0.04 (0.09, 0.07) | 11 % | 10 |

At `a = 1`, two runs of the same recipe disagree by more than the whole room, so no optimizer
can tell a better alloy from a lucky one. From `a = 0.1` down the scatter is in the realistic
range. `RealisticCampaign` uses 0.1, which keeps a few broad local optima; pass
`ruggedness=1.0` for the original function. At 0.1 the Scalmalloy-like baseline is close to the
front at its own burden (0.12 against 0.09), so beating it outright is rare (0.1 % of feasible
designs), as it is for real; the target is the one in #255: beat AlSi10Mg with less Sc than
Scalmalloy (14 % of feasible designs).

### Constraints like the real problem's

| Real problem | Here | How an optimizer gets it |
|---|---|---|
| Element caps from PR #72, Al ≥ 85 wt% (total solute ≤ 15), Sc + Zr ≤ 1.5, Mn + Cr ≤ 7, Mg + Zn ≤ 10 wt% (Mg + Si ≤ 6 optional, since it excludes AlSi10Mg) | linear in x1..x10 | `constraints.inequality_constraints` |
| LPBF energy density 40–120 J/mm³ | linear in the log-mapped x12..x15 | same list |
| Sieve cuts at least 15 µm apart | linear in x19, x20 | same list |
| Melt at least 50 °C above the liquidus (Zr, Ti, Cr, Mn and Sc raise it steeply; COST 507 tables from [`first-six`](../../bofn-seeding/first-six/results/calphad/)) | nonlinear, known | `constraints.nonlinear_inequality_constraints` |
| At most four additions, each at least 0.1 wt% if used | combinatorial | `sample` and `is_feasible`; inside one element set, `fixed_features_for(x)` and `bounds_for(x)` |
| Zr and Fe not on the shelf yet | by run index | `ConstraintSpec.with_feedstock_delays()`, `available_mask(run_index)` |
| A melt that makes no usable powder; cubes that crack | unknown until run | ABANDONED (below) |
| A clogged nozzle, a recoater crash, a bad grip | random | FAILED (below) |

All linear constraints use `optimize_acqf`'s `(indices, coefficients, rhs)` format, raw or with
`get_inequality_constraints(normalized=True)` for the unit cube. On uniform draws from the base
problem's feasible box, the solute cap passes 27 % of points, the energy-density window 41 %, the
superheat rule 59 % and the four-addition rule none (uniform draws use all ten), so random designs
are never feasible; `constraints.sample` gives feasible ones directly, with 1 to 4 additions in
equal shares ([`validation/constraints.json`](validation/constraints.json)). A test runs
`optimize_acqf` with all of these at once and checks the result.

### Noise

Levels are noise-to-signal ratios: the noise SD over the output's robust spread (IQR / 1.349)
across feasible designs.

| Kind | Default | Basis |
|---|---|---|
| Realized vs charged composition | Recovery mean ± SD: Mg 0.88 ± 0.05, Zn 0.80 ± 0.07, Zr and Ti 0.85 ± 0.10, the rest 0.95–0.98 | Mg and Zn evaporate: LPBF alone loses 6–19 % of the Mg and 14–27 % of the Zn (q14). Zr and Ti master alloys dissolve incompletely (a guess) |
| Composition as measured | 5 % of the amount | ICP: about ±0.03 wt% for Mg and Zn (q14), 5 % at 0.6 wt% |
| Run-to-run, passed downstream | Powder (node 2) 0.20, print (node 3) 0.10, microstructure (node 4b) 0.05 | A coarse powder is the powder that gets printed. Routine gas-atomized batches vary 2–5 % in D50 (q14); a small ultrasonic atomizer with remade feedstock varies more (a guess) |
| Measurement of what is reported | Node 2: 0.05, node 3: 0.15, node 4b: 0.15 | Laser diffraction repeats D50 within 1 % (q14). Density replicates in the Barrionuevo AlSi10Mg rows: median 0.17 of the spread |
| Objective 2 | SD `sqrt((0.05 room)^2 + (0.05 f2)^2)` | Tensile scatter (above), plus more for weak alloys |

`NoiseSpec.none()` turns all of it off; a test checks that a noise-free, failure-free run returns
the network's values exactly.

### Failed and abandoned runs (#274)

Each run goes through atomize → print → test. FAILED means something mechanical went wrong, at
10 %, 5 % and 2 % per stage regardless of the inputs: that stage and everything after it are
lost, and the same inputs can be run again. ABANDONED means the inputs don't work: at atomize when
node 2a is above its 85th percentile over feasible designs (no usable powder), and at print when
node 3 is above its 75th (the cubes crack). The stage's own outputs are still reported and nothing
downstream is, so `node_training_data` keeps the upstream rows for the upstream nodes. At `a = 0.1`
that gives 57 % completed, 28 % abandoned and 15 % failed
([`validation/failures.json`](validation/failures.json)). Each run's cost counts only the stages
it reached.

### Initialization and the literature

`literature_data()` makes a published record that differs from the lab's function the way the
real one does (see [`bofn-seeding/seed-data/`](../../bofn-seeding/seed-data/)):

- rows cluster on six alloy families (AlSi10Mg-like, Scalmalloy-like, Al–Mn–Cr–Zr, Al–Fe–Mg–Zr,
  Al–Mg–Si–Ti, 7xxx+Zr), each paper at its own best process setting;
- a systematic offset plus a smooth discrepancy field, so the gap is not the same everywhere.
  Published strength looks better by 0.2 of the room (about 55 MPa, inside q14's 10–20 % between
  a new lab and the literature), with a field of SD 0.15 of the room. For the print node the
  field's SD is a whole spread, because in the Barrionuevo AlSi10Mg rows papers printing at the
  same energy density disagree by 1.2 spreads;
- twice the lab's scatter (four times the variance, the between-lab ratio of the NIST round
  robin in q14);
- gaps: the powder is reported in 10 % of rows, the print in 60 %, microstructure in 40 %,
  strength in 80 %. The baselines are always reported.

`initial_design(recipe)` turns a recipe into seed runs, in run order: `baseline` (AlSi10Mg-like,
then Scalmalloy-like, each at its 10th-percentile process setting, so there is room to improve on
both), `literature` (the best published alloys that meet the burden target, one per family, as an
agent would pick them), `space_filling` (maximin around the others) and `sobol`. A seed that needs
feedstock not yet on the shelf moves later. The same recipe on every policy gives the common seed
set that the #275 plan asks for.

### What the validation found

`python -m benchmarks.eifn_synthetic.validate_synthetic` (about 11 minutes; `--quick` about 2)
writes [`validation/`](validation/).

| Check | What is known for the real problem | Synthetic, `a = 1` | Synthetic, `a = 0.1` |
|---|---|---|---|
| Replicate SD / room for improvement | Tensile 0.01–0.05 within a build, 0.03–0.08 build to build | 1.2–1.5 | 0.06–0.09 (0.10–0.11 measured) |
| Held-out GP R² at 25 points | Density from print settings: 0.92 within one paper, 0.20 pooled across papers | Objective 2: −0.6 | Objective 2: −0.3 |
| How many inputs matter | Density: power, speed and hatch (ARD lengthscales 0.15–0.24), layer thickness barely (0.76) | 18 of 20 for 90 % of objective 2's variance | 11 of 20 |
| Front reachable under the campaign's constraints | — | Not found by local search (gaps 0.2–5.7 at every f1) | Yes: exactly for f1 ≥ 0.125, within 0.0015 at f1 = 0 |
| Run outcomes | — | 51 % completed | 57 % completed |

Three things don't match the real problem, and should be kept in mind when reading results:

- **Every input matters about equally.** Rastrigin and ZDT4 are sums over all their inputs, so
  9 to 18 inputs share each node's variance (Sobol total-effect indices), while real print
  density depends on three settings. SAASBO, which is being implemented for the function network
  (Dec 4, point 3), assumes that a few inputs matter. This test therefore can't show
  SAASBO's advantage on a sparse problem, and may understate it. A relevance weight on each
  input inside the sums would fix that; it isn't done here.
- **The process can always make up for the composition.** At `a = 0.1`, each of the three
  element sets tried reaches the front with the right process settings
  ([`optimum_check.json`](validation/optimum_check.json)). Real alloys have composition-set
  ceilings.
- **Most nodes can't be learned from 25 points.** Held-out R² at 25 Sobol points is below 0 for
  node 3, node 4b and objective 2 at every `a`; only nodes 2a and 2b (0.79 and 0.99) and the Sc
  pass-through are learned. That follows from the first point: ten or more inputs matter at once.
  Real density is learned well from one paper's 25 rows (0.92). Node 1 stands for CALPHAD, which
  is computed for any candidate, so an optimizer can take it as known instead of learning it.

### A single-objective version

For a single-objective optimizer (SAASBO first, as planned at the Dec 4 meeting), minimize
objective 2 subject to objective 1 below the Scalmalloy-like burden: `camp.burden_constraint()`
is that limit as one more linear constraint on x1, and `camp.single_objective_optimum(0.825)`
(0.092) is the best value, which the optimum check reaches at `a = 0.1`. A SAAS GP models one
output, so a function network needs one per scalar node output, in a `ModelListGP`.

### What the constraints change in the optimum

The minimum dose cuts the open interval `0 < f1 < 0.125` (0.1 wt% Sc) out of the front, so
`max_hv()` is the full front's `120 + 2/3` minus `(2/3) 0.125^1.5`. `single_objective_optimum(f)`
is the best objective 2 with at most burden `f`; at the Scalmalloy-like burden (0.825) it is
0.092. `validation/optimum_check.json` shows the front is still reached at `a = 0.1` with three
different element sets; at `a = 1` local search doesn't find it, so the known front may not be
reachable there under these constraints.

## Choices made where the issue left room

- **Multi-objective nodes.** Nodes 2, 4 and 5 are 2-output test functions. Each output is one
  scalar node, because EIFN fits one GP per scalar output. The outputs of one node form a node group,
  evaluated together from the same input.
- **Node 5's inputs.** The issue says "node 4 outputs and node 4 outputs feed into node 5". This is
  read as node 4's outputs only. That is also what keeps node 5's front known: with any of x1..x20 as
  extra inputs to node 5, the front of the network would no longer be ZDT4's.
- **Why ZDT4 at nodes 4 and 5.** Node 4 must take all 20 inputs and node 3's output. Suppose node
  5's front needed node 4's distance term at its minimum. Then x2..x20 and node 3's output would all
  have to be 0 at once, which the chain cannot guarantee for every x1, and the front would not be
  known. ZDT4 avoids this in two ways. Its first objective is its position variable x1, which sweeps
  `[0, 1]` freely. Node 5's distance optimum (`u2 = 0`) is in the interior of `[-5, 5]`, so it is a
  level set node 4 can always reach. Of the ZDT and DTLZ families, ZDT4 is also the one whose domain
  is `[-5, 5]`. DTLZ2 at node 5 would have the same property but was rejected as too easy: with one
  distance input, half of all random inputs would land within 1% of its front.
- **Styblinski–Tang instead of the template's Ackley at node 1.** Its literature domain is exactly
  `[-5, 5]`, and it is separable, so the map onto DTLZ2's `[0, 1]` uses its exact range. Ackley's
  literature domain is `[-32.768, 32.768]`; using it here would need a restricted domain and a looser
  range.

## Tests

```bash
python -m pytest benchmarks/eifn_synthetic -q   # 62 tests, ~90 s
```

The tests of the network itself cover:

- the scaling constants, recomputed from scratch;
- every node's outputs within the next node's domain;
- node-by-node evaluation matching the full network;
- the constraint format, checked with `evaluate_feasibility`, raw and normalized;
- no input beating the front, and `gen_pareto_set` reaching it;
- `max_hv` against BoTorch's `Hypervolume`;
- ZDT4 against its published formula;
- one constrained EIFN-style qLogEHVI step;
- the per-node training data (`test_training_data.py`): shapes, each node's `train_X` giving its
  `train_Y`, agreement with `construct_obs_set`, noisy outputs reaching the children, and a GP fit on
  each node.

[`test_tunable_network.py`](test_tunable_network.py) checks that ruggedness 1 is the original
network, that outputs stay in the next node's domain and `gen_pareto_set` stays on the front at
every ruggedness, and that low ruggedness is smoother. [`test_realistic.py`](test_realistic.py)
covers the campaign layer: the sampler and each constraint rule, raw and normalized constraints,
`optimize_acqf` with the linear and nonlinear constraints and fixed features, the feedstock
schedule, noise-free runs equal to the network, reproducibility, composition losses, the missing
outputs for each status, literature pseudo-data, seed designs (with late feedstock), per-node
training data with missing rows, and the optima under the Sc floor.

The training-data test needed a one-line fix in `benchmarks/partial_kgfn/gp_network.py`.
`MultivariateNormalNetwork.rsample` expanded the inputs with sizes of 1 instead of -1, so any MC
acquisition function that drew more than one sample from a network with a non-root node failed.

## References

- Styblinski & Tang (1990), *Neural Networks* 3(4):467–483.
- Rastrigin (1974); Mühlenbein, Schomisch & Born (1991), *Parallel Computing* 17:619–632.
- Zitzler, Deb & Thiele (2000), *Evolutionary Computation* 8(2):173–195 (ZDT4).
- Deb, Thiele, Laumanns & Zitzler (2005), in *Evolutionary Multiobjective Optimization*, Springer,
  pp. 105–145 (DTLZ2).
- Yang, Emmerich, Deutz & Bäck (2019), *Swarm and Evolutionary Computation* 44:945–956 (ZDT
  reference point).
- Astudillo & Frazier (2021), *Bayesian Optimization of Function Networks*, NeurIPS (EIFN).
- Buathong, Astudillo, Frazier et al. (2024), *Bayesian Optimization of Function Networks with
  Partial Evaluations*, ICML (p-KGFN).
- Surjanovic & Bingham, *Virtual Library of Simulation Experiments*,
  https://www.sfu.ca/~ssurjano/ (domains of the single-objective functions).
