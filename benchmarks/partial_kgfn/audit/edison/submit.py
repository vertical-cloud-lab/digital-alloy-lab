"""Submit one Edison Analysis job as a rubber duck for the audit (issue 464).

The job gets the problem definition and two point sets, and a question that does not state the
audit's own answers. It recomputes, with its own code: the maximum of the noiseless LPBF
objective, how much of that maximum a fixed powder (composition and atomization) can lose once
the process inputs are re-optimized, whether the L1 penalty is exact, and the true objective on
the 1024-point recommendation grid. Its reply is an opinion to compare with ``check_optimum.py``
and ``check_powder_value.py``, not evidence.

Run from the repo root (never in the background):
    python benchmarks/partial_kgfn/audit/edison/submit.py
Writes ``_task_id.json`` next to this file. ``fetch.py`` polls, fetches, redacts and saves.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
INPUTS = HERE / "inputs"

QUESTION = """\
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
"""


def build_inputs() -> list[Path]:
    """The four files the question needs, written to ``inputs/`` (all public in this repo)."""
    import torch
    from botorch.utils.sampling import draw_sobol_samples

    INPUTS.mkdir(exist_ok=True)
    shutil.copy(ROOT / "benchmarks" / "partial_kgfn" / "lpbf_problem.py", INPUTS / "lpbf_problem.py")
    shutil.copy(ROOT / "benchmarks" / "bofn_expanded_demo.py", INPUTS / "bofn_expanded_demo.py")
    bounds = torch.tensor([[0.0] * 13, [1.0] * 13], dtype=torch.double)
    cols = ",".join(f"x{i}" for i in range(13))
    rows = ["seed,i," + cols]
    for seed in range(10):
        X = draw_sobol_samples(bounds=bounds, n=16, q=1, seed=seed).squeeze(-2)
        rows += [f"{seed},{i}," + ",".join(repr(float(v)) for v in x) for i, x in enumerate(X)]
    (INPUTS / "design_points_seeds0-9.csv").write_text("\n".join(rows) + "\n")
    G = draw_sobol_samples(bounds=bounds, n=1024, q=1, seed=4242).squeeze(-2)
    (INPUTS / "rec_grid_1024.csv").write_text(
        cols + "\n" + "\n".join(",".join(repr(float(v)) for v in x) for x in G) + "\n")
    return [INPUTS / n for n in ("lpbf_problem.py", "bofn_expanded_demo.py",
                                 "design_points_seeds0-9.csv", "rec_grid_1024.csv")]


def main() -> None:
    from edison_client import EdisonClient, JobNames, TaskRequest

    files = build_inputs()
    (HERE / "question.md").write_text(QUESTION)
    client = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
    uris = []
    for f in files:
        uris.append(client.upload_file(str(f)))
        print("uploaded", f.name, flush=True)
    task_id = client.create_task(task_data=TaskRequest(name=JobNames.ANALYSIS, query=QUESTION), files=uris)
    (HERE / "_task_id.json").write_text(json.dumps({"task_id": str(task_id), "job": "analysis",
                                                    "files": [f.name for f in files]}, indent=1))
    print("task submitted; id saved to _task_id.json", flush=True)


if __name__ == "__main__":
    main()
