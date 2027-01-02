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
