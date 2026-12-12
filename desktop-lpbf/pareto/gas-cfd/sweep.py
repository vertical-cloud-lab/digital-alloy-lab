"""Design sweep for an even slot exit (porous-faced diffuser box, DMLS nozzle, or MK-27 with its exit made even):
a Sobol batch, then SAASBO rounds (BoTorch's SaasFullyBayesianSingleTaskGP), on 2D center-plane cases on the medium
mesh (issue 389). The 2D model read within 2 % of the 3D one on the even 120 x 4 slot (out/cases/t2d.json vs
out/cases/U120_T3_coarse.json); the best points are re-run in 3D on three meshes (study.py).

Variables (bounds in BOUNDS): exit height h, its bottom's height over the bed z0, downward angle theta, gap from the
exit to the plate's front edge, argon flow, exit turbulence intensity, the collector opening's top z1 and its gap
behind the plate. The plate is fixed per sweep (T3 by default); the exit is the plate's width plus 8 mm.

Objective (maximised): the slowest sheet speed over the plate 3 mm up, scaled by 2.5 m/s and capped at 2.7 m/s, less
a penalty for peak shear over 0.094 Pa (0.8 of the 0.118 Pa top of the 63 um pick-up band, where the optimizer run's
shear score reaches 1), less a penalty for fume not caught, less a small one for argon flow:
    f = min(u3_min, 2.7) / 2.5 - 5 max(0, tau_max - 0.094) / 0.094 - 2 (1 - fume) - 0.1 lpm / 100
(The Sobol batch first used the share at 2.5 m/s in place of u3_min; it is zero on 46 of the 48 points, too flat for
a GP, so the slowest speed, which is smooth, replaced it. u3_min >= 2.5 means the whole plate is at 2.5 m/s.)
Every run's metrics are kept, so the surrogates of each metric (out/surrogate/) can be refitted on any objective.

  python sweep.py sobol --plate T3 --n 32            # Sobol batch (scrambled, seed 389)
  python sweep.py saasbo --plate T3 --rounds 3 --q 4 # SAASBO rounds on all runs so far
  python sweep.py table --plate T3                   # out/sweep_T3.csv
  python sweep.py repost --plate T3                  # re-read finished cases whose post-processing failed
  python sweep.py surrogate --plate T3               # fit and save one SAAS GP per metric (out/surrogate/T3/)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch  # noqa: E402
import families as F  # noqa: E402

BOUNDS = {          # name: (low, high)
    "h": (3.0, 12.0),
    "z0": (0.0, 6.0),
    "theta": (0.0, 15.0),
    "gap": (5.0, 30.0),
    "lpm": (25.0, 100.0),
    "tu": (0.02, 0.10),
    "col_z1": (6.0, 16.0),
    "col_gap": (3.0, 20.0),
    "col_z0": (0.0, 3.0),
}
NAMES = list(BOUNDS)
LO = np.array([BOUNDS[k][0] for k in NAMES])
HI = np.array([BOUNDS[k][1] for k in NAMES])
RES = "medium"
MODE = "2d"
SEED = 389


def lpm_scale(plate):
    """The flow bounds are for the T3's 120 mm exit; narrower plates scale them with the exit's width."""
    return F.slot_width(plate) / 120.0


def to_spec(x: np.ndarray, plate: str) -> dict:
    v = dict(zip(NAMES, (float(a) for a in x)))
    return F.spec("SLOT", plate, h=v["h"], z0=v["z0"], theta=v["theta"], gap=v["gap"], lpm=v["lpm"] * lpm_scale(plate),
                  tu=v["tu"], col_z1=v["col_z1"], col_gap=v["col_gap"], col_z0=v["col_z0"], mode=MODE, iters=1500, avg=500)


def objective(m: dict) -> float:
    if "error" in m:
        return float("nan")
    umin = m["sheet"]["z3"]["min"]
    tmax = m["shear"]["plate"]["max"]
    fume = m["fume"]["caught"]
    lpm = m["spec"]["noz"]["lpm"] / lpm_scale(m["spec"].get("plate_id", "T3"))
    return min(umin, 2.7) / 2.5 - 5.0 * max(0.0, tmax - 0.094) / 0.094 - 2.0 * (1.0 - fume) - 0.1 * lpm / 100.0


def runs(plate: str):
    out = []
    for p in sorted((HERE / "out" / "cases").glob(f"sw_{plate}_*.json")):
        m = json.loads(p.read_text())
        if "x" not in m:
            continue
        out.append(m)
    return out


def run_points(X: np.ndarray, plate: str, tag: str, start: int, workers=4):
    items = []
    for i, x in enumerate(X):
        name = f"sw_{plate}_{tag}{start + i:03d}"
        s = to_spec(x, plate)
        items.append((name, s, RES))
    res = batch.run_cases(items, workers=workers)
    # keep the design vector with the metrics
    for i, x in enumerate(X):
        name = f"sw_{plate}_{tag}{start + i:03d}"
        p = HERE / "out" / "cases" / f"{name}.json"
        m = json.loads(p.read_text())
        m["x"] = dict(zip(NAMES, map(float, x)))
        m["objective"] = objective(m)
        p.write_text(json.dumps(m, indent=1))
    return res


def sobol(plate: str, n: int, workers=4):
    from scipy.stats import qmc
    s = qmc.Sobol(d=len(NAMES), scramble=True, seed=SEED)
    U = s.random(n)
    X = LO + U * (HI - LO)
    run_points(X, plate, "s", 0, workers)


def fit_saas(X01: np.ndarray, y: np.ndarray, warmup=256, samples=128, thin=16):
    import torch
    from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
    from botorch.fit import fit_fully_bayesian_model_nuts
    from botorch.models.transforms import Standardize
    tX = torch.tensor(X01, dtype=torch.double)
    tY = torch.tensor(y, dtype=torch.double).unsqueeze(-1)
    gp = SaasFullyBayesianSingleTaskGP(train_X=tX, train_Y=tY, outcome_transform=Standardize(m=1))
    fit_fully_bayesian_model_nuts(gp, warmup_steps=warmup, num_samples=samples, thinning=thin, disable_progbar=True)
    return gp


def saasbo(plate: str, rounds: int, q: int, workers=4):
    import torch
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    from botorch.optim import optimize_acqf
    torch.manual_seed(SEED)
    torch.set_num_threads(2)
    for r in range(rounds):
        R = [m for m in runs(plate) if "error" not in m]
        X = np.array([[m["x"][k] for k in NAMES] for m in R])
        y = np.array([objective(m) for m in R])
        X01 = (X - LO) / (HI - LO)
        gp = fit_saas(X01, y)
        acq = qLogNoisyExpectedImprovement(model=gp, X_baseline=torch.tensor(X01, dtype=torch.double), prune_baseline=True)
        bounds = torch.stack([torch.zeros(len(NAMES), dtype=torch.double), torch.ones(len(NAMES), dtype=torch.double)])
        cand, _ = optimize_acqf(acq, bounds=bounds, q=q, num_restarts=8, raw_samples=256)
        Xn = LO + cand.detach().numpy() * (HI - LO)
        nb = len([m for m in runs(plate) if m["name"].startswith(f"sw_{plate}_b")])
        print(f"round {r}: best so far {y.max():.3f}; lengthscales (median):",
              dict(zip(NAMES, np.round(gp.median_lengthscale.detach().numpy(), 2).tolist())), flush=True)
        run_points(Xn, plate, "b", nb, workers)


def repost(plate: str):
    """Post-process again any sweep case whose JSON holds an error but whose OpenFOAM run finished."""
    import gpost
    for p in sorted((HERE / "out" / "cases").glob(f"sw_{plate}_*.json")):
        m = json.loads(p.read_text())
        if "error" not in m:
            continue
        d = pathlib.Path("/tmp/gcfd") / m["name"]
        try:
            n = gpost.metrics(str(d))
        except Exception as e:  # noqa: BLE001
            print(m["name"], "still fails:", e)
            continue
        n["name"] = m["name"]
        for k in ("x", "clock_solve_s", "clock_post_s"):
            if k in m and k not in n:
                n[k] = m[k]
        n["objective"] = objective(n)
        p.write_text(json.dumps(n, indent=1))
        print(m["name"], "re-posted; objective", round(n["objective"], 4))


TARGETS = {   # metric name: (getter, transform for the GP)
    "objective": (lambda m: m["objective"], None),
    "share_ge_2p5_3mm": (lambda m: m["sheet"]["z3"]["share_ge_2p5"], None),
    "mean_3mm_m_s": (lambda m: m["sheet"]["z3"]["mean"], None),
    "tau_max_Pa": (lambda m: m["shear"]["plate"]["max"], "log"),
    "tau_p99_Pa": (lambda m: m["shear"]["plate"]["p99"], "log"),
    "fume_caught": (lambda m: m["fume"]["caught"], None),
    "p_exit_total_Pa": (lambda m: m["pressure"]["inlet_total_Pa"], "log"),
}


def surrogate(plate: str, warmup=256, samples=128, thin=16):
    """Fit one SAAS GP per metric on every finished run and save it (state dict with the MCMC samples, the training
    data and the bounds) to out/surrogate/<plate>/<metric>.pt; surrogate.py loads and evaluates them."""
    import torch
    R = [m for m in runs(plate) if "error" not in m]
    X = np.array([[m["x"][k] for k in NAMES] for m in R])
    X01 = (X - LO) / (HI - LO)
    out = HERE / "out" / "surrogate" / plate
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for m, x in zip(R, X):
        r = {"name": m["name"], **dict(zip(NAMES, map(float, x)))}
        for t, (g, _) in TARGETS.items():
            r[t] = float(g(m))
        rows.append(r)
    with (out / "train.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summary = {"plate": plate, "n_train": len(R), "names": NAMES, "lo": LO.tolist(), "hi": HI.tolist(),
               "mode": MODE, "res": RES, "nuts": dict(warmup=warmup, samples=samples, thin=thin), "metrics": {}}
    for t, (g, tr) in TARGETS.items():
        y = np.array([r[t] for r in rows])
        yt = np.log(np.maximum(y, 1e-9)) if tr == "log" else y
        torch.manual_seed(SEED)
        gp = fit_saas(X01, yt, warmup, samples, thin)
        torch.save({"state_dict": gp.state_dict(), "train_X": torch.tensor(X01), "train_Y": torch.tensor(yt).unsqueeze(-1),
                    "names": NAMES, "lo": LO.tolist(), "hi": HI.tolist(), "transform": tr, "metric": t}, out / f"{t}.pt")
        # leave-one-out-free check: the posterior mean at the training points
        with torch.no_grad():
            post = gp.posterior(torch.tensor(X01))
            mu = post.mixture_mean.squeeze(-1).numpy()
        ls = gp.median_lengthscale.detach().numpy().ravel()
        summary["metrics"][t] = {"transform": tr, "median_lengthscale": dict(zip(NAMES, np.round(ls, 3).tolist())),
                                 "fit_rmse": float(np.sqrt(np.mean((mu - yt) ** 2))), "y_std": float(np.std(yt))}
        print(t, "fit; lengthscales", summary["metrics"][t]["median_lengthscale"], flush=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def table(plate: str):
    R = runs(plate)
    rows = []
    for m in R:
        if "error" in m:
            continue
        r = dict(name=m["name"], **{k: round(v, 3) for k, v in m["x"].items()},
                 share_ge_2p5_3mm=round(m["sheet"]["z3"]["share_ge_2p5"], 4), mean_3mm=round(m["sheet"]["z3"]["mean"], 3),
                 min_3mm=round(m["sheet"]["z3"]["min"], 3), tau_max_Pa=round(m["shear"]["plate"]["max"], 4),
                 tau_mean_Pa=round(m["shear"]["plate"]["mean"], 4), frac_above_0p118=round(m["shear"]["plate"]["frac_above_hi"], 4),
                 fume_caught=round(m["fume"]["caught"], 3), p_exit_total_Pa=round(m["pressure"]["inlet_total_Pa"], 1),
                 u_exit=round(m["pressure"]["u_exit_m_s"], 3), objective=round(m["objective"], 4), cells=m["cells"])
        rows.append(r)
    rows.sort(key=lambda r: -r["objective"])
    p = HERE / "out" / f"sweep_{plate}.csv"
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(p, len(rows), "runs; best:", rows[0])
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("sobol", "saasbo", "table", "repost", "surrogate"))
    ap.add_argument("--plate", default="T3")
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--q", type=int, default=4)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.what == "sobol":
        sobol(a.plate, a.n, a.workers)
    elif a.what == "saasbo":
        saasbo(a.plate, a.rounds, a.q, a.workers)
    elif a.what == "repost":
        repost(a.plate)
    elif a.what == "surrogate":
        surrogate(a.plate)
    table(a.plate)
