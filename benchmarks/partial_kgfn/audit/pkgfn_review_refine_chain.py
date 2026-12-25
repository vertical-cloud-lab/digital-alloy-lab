"""pKGFN review: the refined recommendation is warm-started in the pKGFN arm only.

``pkgfn_lpbf.run_pkgfn_lpbf.record`` adds the previous refined recommendation to the starts of
``refine_recommendation_obj`` at every step; ``orc/lpbf.run_eifn_noisy.record`` (``--refine-rec``)
starts from the 1024-point grid and the evaluated points only. Here the model is held FIXED (the
shared initial NUTS fit: no new data), and the refinement is repeated the way pKGFN's loop does.
Whatever moves is optimizer effort, not information.

Run from the repo root (about 20 s a seed)::

    OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore -m benchmarks.partial_kgfn.audit.pkgfn_review_refine_chain 0 5
"""

from __future__ import annotations

import sys

import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn.audit import pkgfn_review_common as c
from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective, refine_recommendation_obj


def main(first: int, last: int, rounds: int = 8) -> None:
    rows = []
    for seed in range(first, last + 1):
        prob, X, Y, models, f_star = c.lpbf_state(seed)
        grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
        X_rec = torch.cat([grid, X])

        def score(x):
            with torch.no_grad():
                return (float(_plugin_objective(models, prob, x.unsqueeze(0))[0]),
                        f_star - float(prob.objective_true(x.unsqueeze(0))[0]))

        x = refine_recommendation_obj(models, prob, X_rec, n_starts=3)  # both arms' step 0
        traj = [score(x)]
        for _ in range(rounds):  # pKGFN's later steps, with the model unchanged
            x = refine_recommendation_obj(models, prob, torch.cat([X_rec, x.unsqueeze(0)]), n_starts=3)
            traj.append(score(x))
        # the same optimizer with no cap on its iterations, from the same 3 starts (no chain)
        x_long = refine_recommendation_obj(models, prob, X_rec, n_starts=3, maxiter=2000)
        rows.append((seed, traj, score(x_long)))
        print(f"seed {seed}: model objective {traj[0][0]:.5f} -> {traj[-1][0]:.5f} after {rounds} more rounds "
              f"(maxiter 2000, no chain: {rows[-1][2][0]:.5f}); regret {traj[0][1]:.5f} -> {traj[-1][1]:.5f} "
              f"(maxiter 2000: {rows[-1][2][1]:.5f}); regret by round: "
              + " ".join(f"{t[1]:.4f}" for t in traj), flush=True)
    for k in (0, 1, 2, 4, rounds):
        print(f"round {k}: geometric-mean regret {c.gmean(t[k][1] for _, t, _ in rows):.3e}, "
              f"mean model objective {sum(t[k][0] for _, t, _ in rows) / len(rows):.5f}")
    print(f"maxiter 2000, no chain: geometric-mean regret {c.gmean(s[1] for _, _, s in rows):.3e}, "
          f"mean model objective {sum(s[0] for _, _, s in rows) / len(rows):.5f}")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
