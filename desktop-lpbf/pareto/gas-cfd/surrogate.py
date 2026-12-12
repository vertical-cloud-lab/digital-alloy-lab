"""Load the saved SAAS surrogates of the gas sweep (issue 389) and predict a metric at new design points.

  python surrogate.py T3 tau_max_Pa h=4 z0=2 theta=0 gap=7 lpm=86 tu=0.05 col_z1=8 col_gap=7 col_z0=2

  from surrogate import load
  f = load("T3", "share_ge_2p5_3mm")     # f(X) -> (mean, std) on the metric's own scale; X rows in sweep.NAMES order
  mean, std = f([[4, 2, 0, 7, 86, 0.05, 8, 7, 2]])

Each out/surrogate/<plate>/<metric>.pt holds a BoTorch SaasFullyBayesianSingleTaskGP's state dict (the NUTS samples of
its hyperparameters), its training inputs (scaled to [0, 1] by the sweep's bounds) and targets, and the target's
transform ("log" for shear and pressure). out/surrogate/<plate>/train.csv has the same data in plain units, and
summary.json each metric's median lengthscales (a short lengthscale marks a variable that matters).

The surrogates are of the 2D centre-plane model on the medium mesh (sweep.py), not of the 3D cases: the 3D studies
(out/studies/) read the sheet up to 5 % faster and the peak shear up to 10 % higher than 2D at the same settings.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def load(plate: str, metric: str):
    import torch
    from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
    from botorch.models.transforms import Standardize
    d = torch.load(HERE / "out" / "surrogate" / plate / f"{metric}.pt", weights_only=False)
    gp = SaasFullyBayesianSingleTaskGP(train_X=d["train_X"], train_Y=d["train_Y"], outcome_transform=Standardize(m=1))
    gp.load_state_dict(d["state_dict"])
    gp.eval()
    lo, hi = np.array(d["lo"]), np.array(d["hi"])

    def f(X):
        X = np.atleast_2d(np.asarray(X, float))
        X01 = torch.tensor((X - lo) / (hi - lo), dtype=torch.double)
        with torch.no_grad():
            post = gp.posterior(X01)
            mu = post.mixture_mean.squeeze(-1).numpy()
            sd = np.sqrt(post.mixture_variance.squeeze(-1).numpy())
        if d["transform"] == "log":
            return np.exp(mu), np.exp(mu) * sd          # the median and a first-order spread
        return mu, sd
    f.names = d["names"]
    return f


if __name__ == "__main__":
    plate, metric = sys.argv[1], sys.argv[2]
    kv = dict(a.split("=") for a in sys.argv[3:])
    s = json.loads((HERE / "out" / "surrogate" / plate / "summary.json").read_text())
    x = [float(kv[k]) for k in s["names"]]
    f = load(plate, metric)
    mu, sd = f([x])
    print(f"{metric} at {dict(zip(s['names'], x))}: {mu[0]:.4g} +- {sd[0]:.2g} (2D model, n_train {s['n_train']})")
