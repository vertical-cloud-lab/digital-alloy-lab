"""Audit check: does the "refined" recommendation give pKGFN more optimizer effort than EIFN?

``pkgfn_lpbf.run_pkgfn_lpbf.record`` adds the previous refined recommendation to the starts of
``refine_recommendation_obj`` at every step (``state["x_rec"]``), so over a run of hundreds of
steps the refinement is a warm-started chain. ``orc/lpbf.run_eifn_noisy.record`` refines from the
1024-point grid and the evaluated points only, once per evaluation, with no carry-over. Each
refinement is L-BFGS-B, 50 iterations at most, from the 3 best starts, on an objective with an
L1 kink at the window's edge.

This script holds the model FIXED (each seed's initial NUTS fit, the state both arms start
from: no new data at all) and repeats the refinement the way pKGFN's loop does. Any fall in
regret along the chain is optimizer effort, not information.

Run from the repo root:
    python -m benchmarks.partial_kgfn.audit.check_refine_chain --seeds 0 47 --chain 20
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from types import SimpleNamespace

import torch

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective, install_lpbf, refine_recommendation_obj

from botorch.utils.sampling import draw_sobol_samples

HERE = Path(__file__).resolve().parent
C_OUT = HERE.parent / "orc" / "results_followup" / "c_lpbf"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", type=int, nargs=2, default=[0, 47])
    p.add_argument("--chain", type=int, default=20)
    p.add_argument("--out", default=str(HERE / "check_refine_chain.jsonl"))
    a = p.parse_args()
    install_lpbf(window=True)
    mb.OUT = C_OUT
    prob = mb.problem()
    f_star = json.loads((C_OUT / "optimum.json").read_text())["f"]
    args = SimpleNamespace(n_init=16, warmup=128, samples=64, thinning=8)
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    for seed in range(a.seeds[0], a.seeds[1] + 1):
        t0 = time.time()
        X, Y, models, _ = mb.initial_fit(prob, seed, args)
        X_rec = torch.cat([grid, X])
        with torch.no_grad():
            x_grid = X_rec[_plugin_objective(models, prob, X_rec).argmax()]

        def score(x):
            with torch.no_grad():
                return (float(_plugin_objective(models, prob, x.unsqueeze(0))[0]),
                        f_star - float(prob.objective_true(x.unsqueeze(0))[0]))

        rec = {"seed": seed, "grid": score(x_grid), "chain": []}
        x_ref = None
        for i in range(a.chain):
            starts = X_rec if x_ref is None else torch.cat([X_rec, x_ref.unsqueeze(0)])
            x_ref = refine_recommendation_obj(models, prob, starts, n_starts=3)
            rec["chain"].append(score(x_ref))
        # one long, well-converged refinement from the same 3 starts (what "converged" means here)
        x_long = refine_recommendation_obj(models, prob, X_rec, n_starts=3, maxiter=2000)
        rec["long"] = score(x_long)
        rec["seconds"] = time.time() - t0
        with open(a.out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        c = rec["chain"]
        print(f"seed {seed}: regret grid {rec['grid'][1]:.4f}; refined x1 {c[0][1]:.4f}, x5 {c[min(4, len(c) - 1)][1]:.4f}, "
              f"x{len(c)} {c[-1][1]:.4f}; maxiter 2000 {rec['long'][1]:.4f}; model objective x1 {c[0][0]:.5f} "
              f"x{len(c)} {c[-1][0]:.5f} long {rec['long'][0]:.5f} ({rec['seconds']:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
