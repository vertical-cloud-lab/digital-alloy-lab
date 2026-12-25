"""How precise is the Manu optimum that every issue 343 regret is measured against? (audit)

Polishes ``orc/results/step3/optimum.json`` with tight L-BFGS-B tolerances (the published
optimum used scipy's defaults), from the stored point and from the best 64 of 2^16 Sobol
points with a seed the published scan did not use, and reports the gain. A gain near 1e-6
or larger would make regrets below the published 1e-6 floor meaningless; a gain near 1e-12
means they are real differences.

    OMP_NUM_THREADS=1 python benchmarks/partial_kgfn/audit/recompute_343_optimum_check.py
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1]))
torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn import mcmc_batch as mb  # noqa: E402

prob = mb.problem()
opt = json.loads((ROOT / "orc/results/step3/optimum.json").read_text())
f_star = opt["f"]


def f(x):
    xt = torch.tensor(x).unsqueeze(0).requires_grad_(True)
    y0 = prob.function0(xt[..., [0, 1]])
    y1 = prob.function1(y0)
    y2 = prob.function2(xt[..., [2, 3]])
    y3 = prob.function3(torch.cat([y1, y2], -1)).sum()
    (g,) = torch.autograd.grad(y3, xt)
    return -float(y3), -g[0].numpy()


def polish(x0):
    r = minimize(f, np.asarray(x0, float), jac=True, bounds=[(-1, 1)] * 4, method="L-BFGS-B",
                 options={"ftol": 1e-16, "gtol": 1e-13, "maxiter": 2000, "maxfun": 20000})
    return r.x, float(mb.true_final(prob, torch.tensor(r.x).unsqueeze(0)))


print(f"stored f*            {f_star:.15f} at {np.round(opt['x'], 6).tolist()}")
print(f"re-evaluated there   {float(mb.true_final(prob, torch.tensor(opt['x']).unsqueeze(0))):.15f}")
x1, f1 = polish(opt["x"])
print(f"polished from it     {f1:.15f}  gain {f1 - f_star:+.3e}  moved {np.abs(x1 - np.array(opt['x'])).max():.2e}")
X = draw_sobol_samples(bounds=prob.bounds, n=2 ** 16, q=1, seed=987).squeeze(-2)
y = torch.cat([mb.true_final(prob, X[i:i + 4096]) for i in range(0, X.shape[0], 4096)])
best = (f1, x1)
vals = []
for i in y.topk(64).indices:
    try:
        xx, ff = polish(X[i].numpy())
    except RuntimeError:
        continue
    vals.append(ff)
    if ff > best[0]:
        best = (ff, xx)
vals = np.array(vals)
print(f"new scan max         {float(y.max()):.6f}; polished from its best 64: max {vals.max():.15f}, "
      f"{int((vals > f_star - 1e-9).sum())} of {vals.size} reach f* to 1e-9, distinct local maxima (rounded 1e-6): "
      f"{sorted(set(np.round(vals, 6).tolist()), reverse=True)[:6]}")
print(f"best found           {best[0]:.15f}  gain over stored f* {best[0] - f_star:+.3e} at {np.round(best[1], 6).tolist()}")
