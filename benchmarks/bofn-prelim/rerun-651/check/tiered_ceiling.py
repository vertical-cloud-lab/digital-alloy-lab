"""Tiered screening's ceiling: the best true objective reachable on its own shortlist.

    python rerun-651/check/tiered_ceiling.py

For each seed and kappa, rebuild the seed data and the 256-composition CALPHAD screen
exactly as the planner does (policies.calphad_shortlist), then maximize the true
objective over atomizer setting, power and speed on a 41^3 grid for each of the four
shortlisted alloys. No search can take tiered screening above this, whatever its
acquisition function, because it never makes an alloy outside the shortlist.
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import torch

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
import analyze as A  # noqa: E402
from bofn_alloy import AlloyTruth  # noqa: E402
from policies import calphad_shortlist, initial_data  # noqa: E402

g = torch.linspace(0, 1, 41)
apv = torch.cartesian_prod(g, g, g)  # (a, P, v)
for kappa in (1.0, 0.5, 0.0):
    truth, opt = AlloyTruth(kappa), A.optimum(kappa)
    ceil = []
    for seed in range(20):
        d, lab = initial_data(truth, seed)
        best = -9.0
        for c in calphad_shortlist(d, lab, seed):
            with torch.no_grad():
                best = max(best, float(truth.objective(torch.cat([c.expand(len(apv), -1), apv], -1)).max()))
        ceil.append(best / opt)
    ceil = 100 * np.array(ceil)
    print(f"kappa = {kappa:g}: ceiling {ceil.mean():.1f}% of the optimum (seeds 0-19; min {ceil.min():.1f}, max {ceil.max():.1f})")
    print("   per seed:", " ".join(f"{v:.1f}" for v in ceil))
