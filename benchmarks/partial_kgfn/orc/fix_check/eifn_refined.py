"""What fix 1 changes: EIFN's refined recommendation now also starts from the last one.

At every saved state of a stored run: the refined recommendation before the fix (``regrets``
without ``x_last``) and after it (from the fixed code's last refined recommendation, chained
from the start), their regrets on the noiseless objective, and their plug-in objective under the
run's models. EIFN's evaluations do not depend on the refined recommendation, so the fixed code
goes through the same states and only ``regret_refined`` and ``x_refined`` change.

From the repository root::

    python -m benchmarks.partial_kgfn.orc.fix_check.eifn_refined ARM SEED OUT.json
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import eifn_lpbf as E
from benchmarks.partial_kgfn.lpbf_problem import lpbf_optimum
from benchmarks.partial_kgfn.orc.fix_check.eifn_states import states
from benchmarks.partial_kgfn.saas_network import plugin_objective

STEPS = Path(__file__).resolve().parents[1] / "refactor_check" / "out" / "new" / "reuse" / "reuse" / "q1"

if __name__ == "__main__":
    arm, seed, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
    t0 = time.time()
    f_star = lpbf_optimum(E.C_LPBF / "optimum.json")["f"]
    rows, x_last = [], None
    for st in states(STEPS / f"{arm}_seed{seed}.steps.jsonl.gz", arm, seed):
        grid = draw_sobol_samples(bounds=st.prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
        before = E.regrets(st.models, st.prob, st.X, st.Y, grid, f_star, E.SETTINGS["rec_starts"])
        after = E.regrets(st.models, st.prob, st.X, st.Y, grid, f_star, E.SETTINGS["rec_starts"], x_last)
        x_last = torch.tensor(after["x_refined"], dtype=torch.double)

        def value(x, st=st):
            return float(plugin_objective(st.models, st.prob, torch.tensor(x, dtype=torch.double).reshape(1, -1)))

        rows.append({"b": st.b, "stored": st.record["regret_refined"], "before": before["regret_refined"],
                     "after": after["regret_refined"], "model_before": value(before["x_refined"]),
                     "model_after": value(after["x_refined"]), "same_point": before["x_refined"] == after["x_refined"]})
        print(f"{arm} seed {seed} b {st.b}: regret refined {rows[-1]['before']:.5f} -> {rows[-1]['after']:.5f} "
              f"(stored {rows[-1]['stored']:.5f})", flush=True)
    d = [r["after"] - r["before"] for r in rows]
    summary = {"arm": arm, "seed": seed, "states": len(rows), "changed": sum(not r["same_point"] for r in rows),
               "before_matches_stored": sum(r["before"] == r["stored"] for r in rows),
               "largest_decrease": min(d), "largest_increase": max(d),
               "model_lower_after": sum(r["model_after"] < r["model_before"] for r in rows),
               "final": {k: rows[-1][k] for k in ("stored", "before", "after")}, "seconds": time.time() - t0}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "rows": rows}, indent=1))
    print(json.dumps(summary), flush=True)
