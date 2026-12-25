"""Summarize the GPs-1 reproduction (the authors' code, their settings) as a table and a JSON file.

Reads the authors' own result files (`results/GPs1_1_49/<algo>/trial_<t>.pt`, written by their
`run_one_trial`), copies them into `repro/results/`, and reports, at cumulative costs 50, 100,
150 and 200, the two metrics their runner records: the true objective at the posterior-mean
maximizer (`pos_mean`, "inference regret" in the paper) and the best observed objective
(`obs_val`). The optimum is the maximum over a 20,001-point grid of the function this code
builds with the pinned versions (1.5112 at x = -0.8796); the `_optimal_value` written in
GPs1.py (-0.984 at 0.459) is the same number as in GPs2.py and does not match the function.

    /tmp/pkgfn-venv/bin/python repro/summarize_gps1.py /tmp/upstream/partial_kgfn/results/GPs1_1_49
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
OPT = 1.5112143878035762
CHECK = [50, 100, 150, 200]


def at_cost(costs, vals, c):
    """Value after the last step whose cumulative cost is <= c (the first entry is the initial data)."""
    out = float(vals[0])
    for k, v in zip(costs[1:], vals[1:]):
        if k is not None and k <= c:
            out = float(v)
    return out


def main(src):
    src = Path(src)
    dst = HERE / "results" / "GPs1_1_49"
    res = {}
    for algo_dir in sorted(p for p in src.iterdir() if p.is_dir()):
        algo = algo_dir.name
        for f in sorted(algo_dir.glob("trial_*.pt")):
            (dst / algo).mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst / algo / f.name)
            r = torch.load(f)
            t = int(f.stem.split("_")[1])
            costs = r["cumulative_costs"]
            res.setdefault(algo, {})[t] = {
                "pos_mean": {c: at_cost(costs, r["obj_at_best_designs"], c) for c in CHECK},
                "obs_val": {c: at_cost(costs, r["best_obs_vals"], c) for c in CHECK},
                "node_eval_counts": [int(v) for v in r["node_eval_counts"]],
                "steps": len(costs) - 1,
                "acq_seconds": float(sum(v for v in r["runtimes"] if v is not None)),
            }
    lines = ["| Method | trials | metric | " + " | ".join(f"cost {c}" for c in CHECK) + " | node evaluations (node 1, node 2) | seconds per run |",
             "|---|---|---|" + "---|" * len(CHECK) + "---|---|"]
    for algo, trials in res.items():
        n = len(trials)
        for m, label in (("pos_mean", "regret of the recommended design"), ("obs_val", "regret of the best observed design")):
            cells = []
            for c in CHECK:
                reg = np.array([OPT - v[m][c] for v in trials.values()])
                se = reg.std(ddof=1) / np.sqrt(n) if n > 1 else float("nan")
                cells.append(f"{reg.mean():.3f} ± {se:.3f}")
            counts = np.array([v["node_eval_counts"] for v in trials.values()]).mean(0)
            secs = np.mean([v["acq_seconds"] for v in trials.values()])
            lines.append(f"| {algo} | {n} | {label} | " + " | ".join(cells) + f" | {counts[0]:.0f}, {counts[1]:.0f} | {secs:.0f} |")
    table = "\n".join(lines)
    print(table)
    (HERE / "gps1_summary.json").write_text(json.dumps({"optimum": OPT, "checkpoints": CHECK, "results": res}, indent=1))
    (HERE / "gps1_summary.md").write_text(table + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/upstream/partial_kgfn/results/GPs1_1_49")
