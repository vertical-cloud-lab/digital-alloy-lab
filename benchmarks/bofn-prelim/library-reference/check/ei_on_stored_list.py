"""Is the gap between Ax's standard BO and the stored one the model or the search?

Runs standard BO with BoTorch's default model (`SingleTaskGP`, `fit_gpytorch_mll`) and its
analytic `LogExpectedImprovement`, but picks each design from the stored planner's own candidate
list instead of maximizing over the box: the same 2,048 scrambled Sobol points and 5 x 64 local
perturbations per step, with the stored seeds (`policies.run_full_policy`, kind "ei"). Same
truth, starting data, costs and budget. If this recovers the stored planner's numbers, the
stored planner's edge comes from its candidate list, not from `TinyGP`.

    /tmp/libref-venv/bin/python check/ei_on_stored_list.py 0 0-11
    /tmp/libref-venv/bin/python check/ei_on_stored_list.py summary
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from common import initial, run_record, parse_seeds  # noqa: E402  (puts ../ on sys.path)

import torch  # noqa: E402
from botorch.acquisition.analytic import LogExpectedImprovement  # noqa: E402
from botorch.fit import fit_gpytorch_mll  # noqa: E402
from botorch.models import SingleTaskGP  # noqa: E402
from gpytorch.mlls import ExactMarginalLogLikelihood  # noqa: E402

from bofn_alloy import COSTS, D, local_perturb, sobol  # noqa: E402

FULL = COSTS["C"] + COSTS["A"] + COSTS["L"] + COSTS["T"]


def run(kappa, seed, budget=100_000.0):
    truth, d, lab = initial(kappa, seed)
    rec = run_record(d)
    rec.add("init")
    g = torch.Generator().manual_seed(3000 + seed)  # as in policies.run_full_policy
    it = 0
    while d.spent + FULL <= budget:
        it += 1
        X = torch.stack([x for x, _ in d.full]).double()
        y = torch.tensor([v for _, v in d.full]).double()
        gp = SingleTaskGP(X, y.unsqueeze(-1))
        fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
        P = torch.cat([sobol(2048, D, seed=it + 50 * seed), local_perturb(X[y.topk(min(5, len(y))).indices], 64, 0.05, g)])
        with torch.no_grad():
            v = LogExpectedImprovement(gp, best_f=y.max())(P.unsqueeze(-2))
        x = P[v.argmax()]
        lab.full_eval(x)
        nb = int(((x <= 1e-6) | (x >= 1 - 1e-6)).sum())
        rec.add("full", x=x, extra={"at_bound": nb})
    return {"kind": "ei_botorch_on_stored_list", "kappa": kappa, "seed": seed, "budget": budget, "rows": rec.rows}


def summary():
    """Per kappa: this variant against the stored planner and Ax at $100k (matched seeds, Wilcoxon)."""
    import numpy as np
    from scipy.stats import wilcoxon
    sys.path.insert(0, str(HERE.parent))
    import analyze as A
    lines = []
    for k in (0.0, 0.5, 1.0):
        opt = A.optimum(k)
        L, S, X, B = [], [], [], []
        for f in sorted((HERE / "out" / "ei_on_stored_list" / f"k{k:g}").glob("s*.json")):
            s = int(f.stem[1:])
            rows = json.loads(f.read_text())["rows"]
            L.append(100 * rows[-1]["best_validated"] / opt)
            S.append(100 * json.loads((HERE.parent / "results" / f"k{k:g}" / f"ei_s{s}.json").read_text())["rows"][-1]["best_validated"] / opt)
            X.append(100 * json.loads((HERE / "results" / f"k{k:g}" / f"ax_ei_s{s}.json").read_text())["rows"][-1]["best_validated"] / opt)
            B.append(np.mean([r.get("at_bound", 0) > 0 for r in rows[1:]]))
        L, S, X = map(np.array, (L, S, X))
        lines.append(f"kappa {k:g} (n={len(L)}), best tested at $100k, % of the optimum: BoTorch GP on the stored list {L.mean():.1f}, "
                     f"stored TinyGP {S.mean():.1f}, Ax {X.mean():.1f}; list minus stored {np.mean(L - S):+.1f} (p={wilcoxon(L - S).pvalue:.2g}), "
                     f"list minus Ax {np.mean(L - X):+.1f} (p={wilcoxon(L - X).pvalue:.2g}); purchases with a setting on a bound {100 * np.mean(B):.0f}%")
    (HERE / "out" / "ei_on_stored_list" / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    torch.set_num_threads(1)
    if sys.argv[1] == "summary":
        summary()
        sys.exit()
    kappa = float(sys.argv[1])
    out = HERE / "out" / "ei_on_stored_list" / f"k{kappa:g}"
    out.mkdir(parents=True, exist_ok=True)
    for s in parse_seeds(sys.argv[2]):
        f = out / f"s{s}.json"
        if f.exists():
            continue
        r = run(kappa, s)
        f.write_text(json.dumps(r))
        print(kappa, s, round(r["rows"][-1]["best_validated"], 4), flush=True)
