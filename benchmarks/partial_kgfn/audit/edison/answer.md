# Edison Analysis reply (task `e2933b47-2de8-4128-b02a-fe13c7760ae7`, status success)

An opinion to check, not evidence: `AUDIT.md` says which of these numbers the audit's own
scripts reproduce.

<details><summary>Question</summary>

```text
I am auditing a synthetic benchmark problem and want an independent recomputation. Please write
your own code; do not reuse `lpbf_optimum` from the attached file, and do not assume any number
is already known.

Attached:
- `lpbf_problem.py`: defines `LPBFNetwork`, a 13-input function network on the box [0, 1]^13, and
  its noiseless objective `LPBFNetwork(window=True).objective_true(x)`: the last node's output
  ("yield strength") minus the total violation of three "process window" constraints
  (`violation`), weight `PENALTY = 1`. It imports node and constraint functions from
- `bofn_expanded_demo.py` (only `calphad_fn`, `powder_psd_fn`, `powder_density_fn`,
  `energy_delivery_fn`, `scan_strategy_fn`, `thermal_mgmt_fn`, `integration_fn`,
  `characterization_fn`, `keyhole_constraint`, `balling_constraint` and `lof_constraint` matter).
  `lpbf_problem.py` also imports a small `DAG` helper that is not attached (it only stores the
  parent lists); reimplement or stub what you need instead of importing the files as they are.
- `design_points_seeds0-9.csv`: for each seed 0..9, 16 points of the box (columns x0..x12).
- `rec_grid_1024.csv`: 1024 points of the box.

Inputs x0..x2 are composition weights (the code normalizes them), x3..x4 are atomization
settings, and x5..x12 are process settings. Call the first five inputs (x0..x4) "the powder".

Questions:
1. What is the global maximum of `objective_true` over the box? Give the value to 8 significant
   digits and a maximizer, say how you checked that it is global, and say whether the maximizer
   is unique in the powder inputs or whether very different powders reach (almost) the same
   value.
2. For a fixed powder p, let V(p) be the maximum of `objective_true` over the eight process
   inputs x5..x12 with x0..x4 held at p. Report the distribution of (global maximum - V(p)):
   (a) over 1000 powders drawn uniformly from [0, 1]^5 (minimum, quartiles, 90th percentile,
   maximum); (b) for each seed in `design_points_seeds0-9.csv`, over that seed's 16 powders
   (the first five columns of each row): the smallest, the median and the largest value.
3. At the global maximizer, which constraints are active, and what is the sensitivity of the
   maximum to relaxing each active constraint (its Lagrange multiplier, in objective units per
   unit of the constraint function as the code defines it)? Is the penalty weight of 1 large
   enough that the penalized maximum equals the constrained maximum?
4. For the points in `rec_grid_1024.csv`: how many have zero constraint violation, and what are
   the five smallest values of (global maximum - objective_true)?
5. Near the global maximizer, how much does the objective fall for a small move that violates
   the active constraint, compared with an equally small move to the feasible side? If a
   recommended point lands on the estimated constraint boundary with a symmetric error, what
   does that asymmetry imply for its expected shortfall?

Please give numbers, the code you ran, and a short statement of how confident you are in each.

```

</details>

The global maximum of `objective_true` is **0.72821172** to eight significant digits. Only the **keyhole** constraint is active among the three process-window constraints. The penalty weight of 1 is large enough: the penalized and constrained global maxima are equal.

I ran [the standalone Python audit](lpbf_audit/recompute.py) without importing either benchmark module or using `lpbf_optimum`. [The full numerical results](lpbf_audit/results.json) include all 1,160 fixed-powder shortfalls and the input file hashes. As a cross-check, I evaluated the original node definitions separately on 2,184 points; the largest difference in penalized objective was \(7.2\times10^{-15}\) or less.

## 1. Global maximum and powder nonuniqueness

One maximizer, in `x0` through `x12` order, is

```text
(0.699, 0.199, 0.099, 0, 0.766403959939947,
 0.714515066775054, 1, 1, 0, 1, 1, 1, 1)
```

Its value before rounding is **0.7282117242662399** (`lpbf_audit/results.json`).

**Global check.** I reduced the problem analytically rather than relying on optimizer restarts. For a fixed powder, let \(D,W\) denote melt-pool depth and width, \(L=\operatorname{logit}(D)\), and \(K=0.66-0.22D_{50}+0.08\rho\), with \(\rho\) the apparent density. At fixed \(L\), the width logit is maximized by setting speed and spot size to 1; its upper bound is \(0.8L+K\). Setting hatch to 0 and rotation, contour, preheat and dwell to 1 can only improve the objective at given geometry. I used these settings and the width bound to build an upper bound on the penalized objective, dropping the balling and lack-of-fusion penalties only in the bound.

The upper bound peaks at \(D/W=0.8\). Below the crossing the bounded yield increases with depth. Above it, the keyhole penalty increases faster than yield: uniformly over the relevant depth and powder range, the ratio slope with respect to \(D\) is greater than 0.16678 and the yield slope is less than 0.10894. The crossing is attainable for every powder, and both dropped constraints are slack there, so the bound is attained. The crossing yield increases with \(K\). Differentiating \(K\) shows that it increases with phase fraction and decreases with `x3`; at the best values of those two variables, the derivative in `x4` changes sign once, at 0.766403959939947. This gives a global check for both the box maximum and every fixed-powder solve (`lpbf_audit/recompute.py`, `lpbf_audit/results.json`).

**The powder is not unique.** The maximizing normalized composition is \((0.7,0.2,0.1)\), but the raw weights \((x_0,x_1,x_2)=s(0.7,0.2,0.1)-0.001(1,1,1)\) all produce it whenever they lie in the box. More importantly, genuinely different normalized compositions also come close: with the same atomization settings, raw weights \((0,0,0)\) normalize to equal thirds and lose only \(8.5464\times10^{-6}\) after process reoptimization; \((0,0,1)\) loses only \(9.1475\times10^{-6}\) (`lpbf_audit/results.json`). **Confidence: very high** in the maximum and the distinction between exact raw-weight nonuniqueness and near-ties between different compositions.

## 2. Shortfall after process reoptimization

All entries in the next two tables are **shortfall × 1,000**. I independently optimized the process settings for each powder using the crossing above; I did not keep the process coordinates from the design CSV. The uniform sample uses NumPy `default_rng(20260418)` and linear sample quantiles (`lpbf_audit/results.json`).

| Uniform powders | Min | 25th pct. | Median | 75th pct. | 90th pct. | Max |
|---|---:|---:|---:|---:|---:|---:|
| 1,000 draws | 0.02681853 | 0.44910564 | 0.75152072 | 0.97683372 | 1.16999017 | 1.64069682 |

| Design seed | Min | Median | Max |
|---:|---:|---:|---:|
| 0 | 0.24681222 | 0.65334579 | 1.52703597 |
| 1 | 0.10253519 | 0.71423043 | 1.43091954 |
| 2 | 0.20717576 | 0.67025577 | 1.37823226 |
| 3 | 0.26302403 | 0.62843804 | 1.59477813 |
| 4 | 0.06965362 | 0.72123450 | 1.55072253 |
| 5 | 0.07026067 | 0.87995914 | 1.14234721 |
| 6 | 0.11627566 | 0.66205032 | 1.60705274 |
| 7 | 0.03098994 | 0.87140700 | 1.13707902 |
| 8 | 0.05080925 | 0.83922881 | 1.22675532 |
| 9 | 0.06183585 | 0.67864140 | 1.59396539 |

**Confidence: high** in the values for these particular powders. The uniform-sample summaries, especially the minimum and maximum, are not population limits.

## 3. Active constraints and penalty weight

The code uses the sign convention \(g\le 0\) for feasibility. The multipliers below are the gains in optimal yield per unit increase in the right-hand side of \(g\le b\) at \(b=0\) (`lpbf_audit/results.json`).

| Process-window constraint | Function value at optimum | Multiplier |
|---|---:|---:|
| Keyhole | 0 | **0.1333130040** |
| Balling | −0.2833809589 | 0 |
| Lack of fusion | −0.6865380750 | 0 |

The weight of 1 exceeds the keyhole multiplier. That is consistent with local exactness; the global bound in §1 establishes global equality, not just local equality. **Confidence: very high**; analytic differentiation and finite changes to the keyhole limit agreed.

## 4. Recommendation grid

**21 of 1,024** points have zero violation. The five smallest shortfalls, in **unscaled objective units**, are below. Row indices are zero-based and exclude the header (`lpbf_audit/results.json`).

| Row index | Global maximum − objective |
|---:|---:|
| 193 | 0.01057634330 |
| 489 | 0.01549285432 |
| 517 | 0.01563355811 |
| 886 | 0.01647769478 |
| 308 | 0.02021161883 |

All five are feasible. **Confidence: very high**; even the row closest to the feasibility threshold had its largest constraint value about 0.00215 away from zero.

## 5. Local asymmetry and expected shortfall

At the maximizer, vary power alone to put the keyhole function at \(-\epsilon\) or \(+\epsilon\). To first order, the feasible-side loss is **\(0.1333130\epsilon\)**, and the violating-side loss is **\(0.8666870\epsilon\)**, about **6.50 times larger**. For example, at \(\epsilon=10^{-4}\), the computed losses are \(1.33321\times10^{-5}\) and \(8.66695\times10^{-5}\), respectively (`lpbf_audit/results.json`).

If the estimated boundary has a small symmetric signed error \(E\) in **keyhole-function units**, and other errors are negligible, the leading expected loss is \(\tfrac12\mathbb E|E|\). The two sides are equally likely, but violations account for about **87%** of that expected loss. Thus a boundary estimate can be unbiased and still incur a first-order shortfall; a small feasibility margin can improve expected performance under this local error model. **Confidence: high** in the local slopes; the expectation is conditional on the symmetry, small-error, and single-direction assumptions.

**Discretionary analytical decisions**
- I used the analytic envelope and a bracketed scalar root for each powder so that all reported shortfalls use globally optimized process settings, rather than results that depend on starting points.
- I fixed and reported the uniform-sample seed and quantile convention for reproducibility.
- I measured boundary displacement in units of the constraint function and varied only power, making the two sides directly comparable to the multiplier.
