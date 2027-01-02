"""What fix 3 changes: pKGFN's budget is strict.

Before the fix, a run took a step whenever its cost was below the budget, so only its last step
could pass the budget. After it, the run chooses that step in the same state and stops instead of
taking it; every earlier step is the same. So each stored run either ends as it did, or one step
earlier. For each stored campaign: how many runs passed the budget, by how much, with which group,
and the mean final regrets with and without that last step.

From the repository root::

    python -m benchmarks.partial_kgfn.orc.fix_check.pkgfn_budget OUT.json
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter
from pathlib import Path

RES = Path(__file__).resolve().parents[1] / "results_pkgfn"
CAMPAIGNS = {
    "(a), 16 seeds": "pk_lpbf/pkgfn/q1/pending_seed*.json.gz",
    "(d), 41 seeds": "pk_lpbf/pkgfn/q1/pending_point_seed*.json.gz",
    "(a) long, finished": "pk_lpbf/pkgfn/q1/pending_long_seed*.json.gz",
    "(a) long, resumed": "resume/pk_lpbf/pkgfn/q1/pending_long4_seed*.json.gz",
    "(d) long": "pk_lpbf/pkgfn/q1/pending_point_long_seed*.json.gz",
    "(a), atomization 20": "pk_lpbf/pkgfn/q1/pending_atom20_seed*.json.gz",
}
REGRETS = ("regret_recommended", "regret_refined", "regret_best_completed")


def mean(xs):
    return sum(xs) / len(xs) if xs else None


if __name__ == "__main__":
    out = {}
    for name, pattern in CAMPAIGNS.items():
        runs = []
        for path in sorted(RES.glob(pattern)):
            res = json.loads(gzip.decompress(path.read_bytes()))
            h, budget = res["history"], res["budget"]
            over = h[-1]["cost"] - budget
            end = h[-2] if over > 0 else h[-1]  # where the fixed code ends
            runs.append({"file": path.name, "seed": res.get("seed"), "truncated": res["truncated"],
                         "budget": budget, "cost_before": h[-1]["cost"], "cost_after": end["cost"],
                         "over": max(over, 0.0), "group": h[-1]["group"] if over > 0 else None,
                         **{f"{k}_before": h[-1][k] for k in REGRETS}, **{f"{k}_after": end[k] for k in REGRETS}})
        hit = [r for r in runs if r["over"] > 0]
        out[name] = {
            "runs": len(runs), "truncated": sum(r["truncated"] for r in runs), "passed_budget": len(hit),
            "mean_over": mean([r["over"] for r in hit]), "max_over": max([r["over"] for r in hit], default=0.0),
            "groups": dict(Counter(r["group"] for r in hit)),
            **{f"mean_{k}_{w}": mean([r[f"{k}_{w}"] for r in runs]) for k in REGRETS for w in ("before", "after")},
            "final_refined_changed": sum(r["regret_refined_after"] != r["regret_refined_before"] for r in runs),
            "run_rows": runs,
        }
        s = out[name]
        print(f"{name}: {s['runs']} runs ({s['truncated']} truncated), {s['passed_budget']} passed the budget "
              f"(mean {s['mean_over'] or 0:.0f}, max {s['max_over']:.0f}; {s['groups']}); mean final regret "
              f"rec {s['mean_regret_recommended_before']:.5f} -> {s['mean_regret_recommended_after']:.5f}, "
              f"refined {s['mean_regret_refined_before']:.5f} -> {s['mean_regret_refined_after']:.5f}", flush=True)
    Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
