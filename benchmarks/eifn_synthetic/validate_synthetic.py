#!/usr/bin/env python3
r"""
Check the 5-node synthetic network against what is known about the real
campaign (issue #265; asked for on #275 after the Dec 4 meeting).

    python -m benchmarks.eifn_synthetic.validate_synthetic            # about 11 min on 4 cores
    python -m benchmarks.eifn_synthetic.validate_synthetic --quick    # a smoke run

Writes ``benchmarks/eifn_synthetic/validation/``:

* ``real_lpbf.json``: what one real node looks like. The Barrionuevo et al.
  LPBF density dataset (``database-samples/lpbf_barrionuevo_dataset.xlsx``,
  353 AlSi10Mg rows from 15 papers): replicate scatter, scatter between
  papers at similar energy density, a GP's held-out R^2 at the campaign's
  budget, and its fitted length scales.
* ``ruggedness_sweep.csv``: the same quantities for the synthetic network at
  several ``ruggedness`` values (1 is the #265 function), plus how far
  replicate runs of one recipe scatter under the campaign's noise, the share
  of feasible designs in the target regions, and how many inputs carry 90%
  of each output's variance (Sobol total effects).
* ``constraints.json``: how much of the base problem's feasible box each
  real-problem constraint keeps.
* ``failures.json``: run statuses on random feasible designs.
* ``optimum_check.json``: whether the known front is still reached under the
  campaign's constraints (with x2..x10 = 0, so one addition).
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import time
import warnings
from collections import Counter
from typing import Dict, List

import numpy as np
import torch

from benchmarks.eifn_synthetic.realistic import (
    OUTPUT_NAMES,
    FailureSpec,
    RealisticCampaign,
    energy_density_J_mm3,
)
from benchmarks.eifn_synthetic.tunable_network import TunableFiveNodeNetwork

warnings.filterwarnings("ignore")
torch.set_default_dtype(torch.double)
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "validation"
REPO = HERE.parent.parent


# ---------------------------------------------------------------------------
# GP helpers
# ---------------------------------------------------------------------------


def fit_gp(X: torch.Tensor, y: torch.Tensor):
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.mlls import ExactMarginalLogLikelihood

    gp = SingleTaskGP(X, y.unsqueeze(-1), input_transform=Normalize(d=X.shape[-1]), outcome_transform=Standardize(m=1))
    try:
        fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    except Exception:  # keep the prior hyperparameters
        pass
    return gp


def r2(gp, X: torch.Tensor, y: torch.Tensor) -> float:
    with torch.no_grad():
        m = gp.posterior(X).mean.squeeze(-1)
    return float(1 - ((m - y) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def lengthscales(gp) -> List[float]:
    """ARD length scales in units of each input's range (inputs are
    normalized to [0, 1] by the input transform)."""
    return gp.covar_module.lengthscale.detach().flatten().tolist()


# ---------------------------------------------------------------------------
# A. One real node: LPBF density of AlSi10Mg
# ---------------------------------------------------------------------------


def real_lpbf(n_splits: int) -> Dict[str, object]:
    import pandas as pd

    path = REPO / "database-samples" / "lpbf_barrionuevo_dataset.xlsx"
    df = pd.read_excel(path, sheet_name="data")
    df = df[df["Material"].astype(str).str.strip() == "AlSi10Mg"].copy()
    df = df.rename(
        columns={
            "Laser Power (W)": "P",
            "Scan Speed (mm/s)": "v",
            "Hatch space (mm)": "h",
            "Layer thickness (mm)": "t",
            "RD (%)": "RD",
        }
    )
    df = df.dropna(subset=["P", "v", "h", "t", "RD"])
    df["VED"] = df.P / (df.v * df.h * df.t)
    out: Dict[str, object] = {
        "source": "database-samples/lpbf_barrionuevo_dataset.xlsx (Barrionuevo et al.), AlSi10Mg rows",
        "rows": int(len(df)),
        "papers": int(df.DOI.nunique()),
        "printers": int(df["Printer Model"].nunique()),
    }
    rd = df.RD.to_numpy()
    q25, q75 = np.percentile(rd, [25, 75])
    out["RD_sd"] = float(rd.std(ddof=1))
    out["RD_robust_spread"] = float((q75 - q25) / 1.349)

    # replicates: same paper, same P, v, h, t, same density method. (Rows that
    # differ only in the method disagree by up to 40 points of RD in one paper,
    # which is a method offset, not replicate scatter; reported separately.)
    def pooled_sd(keys):
        st = df.groupby(keys).RD.agg(["count", "var", "std"]).dropna()
        st = st[st["count"] >= 2]
        pooled = math.sqrt(float((st["var"] * (st["count"] - 1)).sum() / (st["count"] - 1).sum()))
        return st, pooled

    st, pooled = pooled_sd(["DOI", "P", "v", "h", "t", "Density Measurement Method"])
    out["replicate_groups"] = int(len(st))
    out["replicate_rows"] = int(st["count"].sum())
    out["replicate_sd_pooled"] = pooled
    out["replicate_sd_median"] = float(st["std"].median())
    out["replicate_nsr_median"] = out["replicate_sd_median"] / out["RD_robust_spread"]
    st_any, pooled_any = pooled_sd(["DOI", "P", "v", "h", "t"])
    out["same_parameters_any_method_sd_pooled"] = pooled_any
    out["same_parameters_any_method_sd_median"] = float(st_any["std"].median())

    # between papers at similar energy density: per-paper mean RD in log-VED bins
    df["bin"] = np.floor(np.log(df.VED) / 0.25)
    per = df.groupby(["bin", "DOI"]).RD.mean().reset_index()
    sds, ws = [], []
    for _, grp in per.groupby("bin"):
        if len(grp) >= 2:
            sds.append(grp.RD.var(ddof=1))
            ws.append(len(grp) - 1)
    out["between_paper_sd_same_VED_bin"] = math.sqrt(float(np.average(sds, weights=ws))) if sds else None
    out["between_paper_bins"] = len(sds)

    # GP learnability at the campaign's budget
    X_all = torch.tensor(np.log(df[["P", "v", "h", "t"]].to_numpy()), dtype=torch.double)
    y_all = torch.tensor(rd, dtype=torch.double)
    res = {}
    for n in (9, 25, 42):
        vals = []
        for s in range(n_splits):
            perm = torch.randperm(len(df), generator=torch.Generator().manual_seed(s))
            tr, te = perm[:n], perm[n:]
            vals.append(r2(fit_gp(X_all[tr], y_all[tr]), X_all[te], y_all[te]))
        res[n] = {"median": float(np.median(vals)), "mean": float(np.mean(vals))}
    out["gp_r2_all_papers"] = res

    # one lab: the paper with the most rows
    top = df.DOI.value_counts().index[0]
    one = df[df.DOI == top]
    X1 = torch.tensor(np.log(one[["P", "v", "h", "t"]].to_numpy()), dtype=torch.double)
    y1 = torch.tensor(one.RD.to_numpy(), dtype=torch.double)
    res1 = {}
    for n in (9, 25):
        if len(one) <= n + 5:
            continue
        vals = []
        for s in range(n_splits):
            perm = torch.randperm(len(one), generator=torch.Generator().manual_seed(s))
            tr, te = perm[:n], perm[n:]
            vals.append(r2(fit_gp(X1[tr], y1[tr]), X1[te], y1[te]))
        res1[n] = {"median": float(np.median(vals)), "mean": float(np.mean(vals))}
    out["one_paper"] = {"doi": top, "rows": int(len(one)), "gp_r2": res1}

    gp = fit_gp(X_all, y_all)
    out["gp_lengthscales_all_rows"] = dict(zip(["log P", "log v", "log h", "log t"], lengthscales(gp)))
    return out


# ---------------------------------------------------------------------------
# B. The synthetic network at several ruggedness values
# ---------------------------------------------------------------------------


def sobol_total_effects(problem, n: int, seed: int = 0) -> torch.Tensor:
    """Jansen's estimator of total-effect indices of every output over the base
    problem's feasible box (independent uniform inputs), ``20 x 8``."""
    from botorch.utils.sampling import draw_sobol_samples

    lb, ub = problem.feasible_bounds
    AB = draw_sobol_samples(torch.stack([torch.zeros(40), torch.ones(40)]), n=n, q=1, seed=seed).squeeze(-2)
    A = lb + (ub - lb) * AB[:, :20]
    B = lb + (ub - lb) * AB[:, 20:]
    fA = problem.evaluate(A)
    var = torch.cat([fA, problem.evaluate(B)]).var(0)
    ST = []
    for i in range(20):
        ABi = A.clone()
        ABi[:, i] = B[:, i]
        ST.append(((fA - problem.evaluate(ABi)) ** 2).mean(0) / (2 * var))
    return torch.stack(ST)


def n_for_90pct(st: torch.Tensor) -> int:
    v = st.clamp(min=0).sort(descending=True).values
    c = v.cumsum(0) / v.sum()
    return int((c < 0.9).sum()) + 1


def synthetic_row(a: float, n_seeds: int, n_sobol: int, n_rep: int) -> Dict[str, object]:
    camp = RealisticCampaign(seed=0, ruggedness=a)
    row: Dict[str, object] = {"ruggedness": a}
    row["baseline_f2_AlSi10Mg_like"] = float(camp.baseline_values[0, 1])
    row["baseline_f2_Scalmalloy_like"] = float(camp.baseline_values[1, 1])
    row["improvement_room"] = camp.improvement_room
    Yr = camp.Y_reference
    t = camp.target
    row["frac_beat_AlSi10Mg_with_less_burden"] = float(
        ((Yr[:, 6] < t["objective 1 below"]) & (Yr[:, 7] < t["objective 2 below"])).double().mean()
    )
    row["frac_dominate_Scalmalloy"] = float(
        ((Yr[:, 6] < camp.baseline_values[1, 0]) & (Yr[:, 7] < camp.baseline_values[1, 1])).double().mean()
    )
    # replicate runs of the two baselines under the campaign's noise
    rep = RealisticCampaign(seed=1, ruggedness=a, failures=FailureSpec.none())
    for k, name in enumerate(("AlSi10Mg_like", "Scalmalloy_like")):
        rec = rep.run(camp.baselines[k : k + 1].repeat(n_rep, 1), check=False)
        row[f"replicate_sd_over_room_{name}_actual"] = float(rec.Y_actual[:, 7].std() / camp.improvement_room)
        row[f"replicate_sd_over_room_{name}_measured"] = float(rec.Y[:, 7].std() / camp.improvement_room)
        row[f"replicate_node3_sd_over_spread_{name}"] = float(rec.Y[:, 3].std() / camp.spread[3])
    # GP learnability per output at the campaign's budget (designs from the
    # campaign's own sampler), noise-free and as measured
    noisy_camp = RealisticCampaign(seed=2, ruggedness=a, failures=FailureSpec.none())
    for n in (9, 25):
        clean, noisy = [], []
        for s in range(n_seeds):
            Xtr = camp.constraints.sample(n, seed=100 + s)
            Xte = camp.constraints.sample(1000, seed=500 + s)
            Ytr = camp.problem.evaluate(Xtr)
            Yte = camp.problem.evaluate(Xte)
            rec = noisy_camp.run(Xtr, check=False)  # trained on the measured composition
            Xtr_m, Ytr_noisy = rec.X_measured, rec.Y
            c, m = [], []
            for j in range(8):
                c.append(r2(fit_gp(Xtr, Ytr[:, j]), Xte, Yte[:, j]) if Ytr[:, j].std() > 0 else float("nan"))
                ok = ~torch.isnan(Ytr_noisy[:, j])
                m.append(r2(fit_gp(Xtr_m[ok], Ytr_noisy[ok, j]), Xte, Yte[:, j]) if Ytr_noisy[ok, j].std() > 0 else float("nan"))
            clean.append(c)
            noisy.append(m)
        clean_m = np.nanmedian(np.array(clean), axis=0)
        noisy_m = np.nanmedian(np.array(noisy), axis=0)
        for j, name in enumerate(OUTPUT_NAMES):
            row[f"gp_r2_n{n}_noise_free::{name}"] = float(clean_m[j])
            row[f"gp_r2_n{n}_measured::{name}"] = float(noisy_m[j])
    # length scales of objective 2 and node 3 with plenty of data
    Xbig = camp.constraints.sample(400, seed=900)
    Ybig = camp.problem.evaluate(Xbig)
    for j, key in ((3, "node3"), (7, "objective2")):
        ls = torch.tensor(lengthscales(fit_gp(Xbig, Ybig[:, j])))
        row[f"median_lengthscale_{key}"] = float(ls.median())
        row[f"min_lengthscale_{key}"] = float(ls.min())
    # Sobol total effects over the base feasible box
    st = sobol_total_effects(camp.problem, n_sobol)
    for j, name in enumerate(OUTPUT_NAMES):
        row[f"inputs_for_90pct_variance::{name}"] = n_for_90pct(st[:, j])
    return row


# ---------------------------------------------------------------------------
# C, D, E. Constraints, failures and the optimum under the constraints
# ---------------------------------------------------------------------------


def constraint_fractions(camp: RealisticCampaign, n: int = 2**15) -> Dict[str, object]:
    from botorch.utils.sampling import draw_sobol_samples

    X = draw_sobol_samples(camp.problem.feasible_bounds, n=n, q=1, seed=0).squeeze(-2)
    c = camp.constraints
    slack = c.linear_slack(X)
    out = {"base feasible box, uniform": n}
    for k, name in enumerate(c.constraint_names):
        if k < 20:
            continue
        out[name] = float((slack[:, k] >= 0).double().mean())
    out["melt >= liquidus + 50 C"] = float((c.superheat_margin(X) >= 0).double().mean())
    used = (X[:, :10] > 0).sum(-1)
    out["at most 4 additions (uniform box uses all 10)"] = float((used <= c.spec.max_additions).double().mean())
    out["all of them"] = float(c.is_feasible(X).double().mean())
    Xs = c.sample(2000, seed=1)
    out["campaign sampler: feasible share"] = float(c.is_feasible(Xs).double().mean())
    out["campaign sampler: additions per alloy"] = {str(k): v for k, v in sorted(Counter((Xs[:, :10] > 0).sum(-1).tolist()).items())}
    ved = energy_density_J_mm3(Xs)
    out["campaign sampler: VED range J/mm3"] = [float(ved.min()), float(ved.max())]
    return out


def failure_rates(a: float, n: int = 4000) -> Dict[str, float]:
    camp = RealisticCampaign(seed=7, ruggedness=a)
    X = camp.constraints.sample(n, seed=8)
    rec = camp.run(X)
    c = Counter(rec.status)
    return {k: v / n for k, v in sorted(c.items())}


def optimum_check(a: float, n_starts: int = 12) -> Dict[str, object]:
    """Is the known front still reached under the campaign's constraints?

    At each Sc level x1, with a fixed composition (Sc alone, Sc plus
    AlSi10Mg's Si and Mg, or Sc plus Scalmalloy's Zr, Mg and Mn), minimize
    u2^2 over x11..x20 (u2 is node 4's mapped f2; u2 = 0 puts objective 2 on
    the front) under the linear and superheat constraints, by SLSQP from
    several feasible starts. Reports the best gap above the front per x1.
    """
    from scipy.optimize import minimize

    from benchmarks.eifn_synthetic.realistic import family_x

    camp = RealisticCampaign(seed=0, ruggedness=a)
    c = camp.constraints
    floor = float(c.floors[0])
    grid = [0.0] + [float(v) for v in np.linspace(floor, 1.0, 8)]
    templates = {
        "Sc only": torch.zeros(10),
        "Sc + Si, Mg": family_x("AlSi10Mg-like"),
        "Sc + Zr, Mg, Mn": family_x("Scalmalloy-like"),
    }
    lin = [(i, co, r) for i, co, r in c.inequality_constraints if int(i.min()) >= 10]
    rows = []
    for x1 in grid:
        for tname, comp in templates.items():
            starts = c.sample(8 * n_starts, seed=1000, n_additions=[1])
            starts[:, :10] = comp
            starts[:, 0] = x1
            starts = starts[c.is_feasible(starts)][:n_starts]
            if len(starts) == 0:
                rows.append({"x1": x1, "composition": tname, "reached": False, "why": "no feasible start"})
                continue
            fixed = starts[0].clone()

            def full(z, fixed=fixed):
                x = fixed.clone()
                x[10:] = torch.as_tensor(z, dtype=torch.double)
                return x

            def fun(z, full=full):
                x = full(z).requires_grad_(True)
                v = camp.problem.evaluate(x.unsqueeze(0))[0, 5] ** 2
                v.backward()
                return float(v), x.grad[10:].numpy().copy()

            def sh(z, full=full):
                return float(c.superheat_margin(full(z)))

            def sh_jac(z, full=full):
                x = full(z).requires_grad_(True)
                c.superheat_margin(x).backward()
                return x.grad[10:].numpy().copy()

            cons = [{"type": "ineq", "fun": sh, "jac": sh_jac}]
            for i, co, r in lin:
                ii, cc = (i - 10).numpy(), co.numpy()
                cons.append(
                    {
                        "type": "ineq",
                        "fun": (lambda z, ii=ii, cc=cc, r=r: float(z[ii] @ cc - r)),
                        "jac": (lambda z, ii=ii, cc=cc: np.bincount(ii, weights=cc, minlength=10)),
                    }
                )
            best, best_x = math.inf, None
            for k in range(len(starts)):
                res = minimize(
                    fun,
                    starts[k, 10:].numpy(),
                    jac=True,
                    method="SLSQP",
                    bounds=[(-5, 5)] * 10,
                    constraints=cons,
                    options={"maxiter": 300, "ftol": 1e-14},
                )
                x = full(res.x)
                if bool(c.is_feasible(x)) and res.fun < best:
                    best, best_x = float(res.fun), x
            if best_x is None:
                rows.append({"x1": x1, "composition": tname, "reached": False, "why": "no feasible optimum"})
                continue
            y = camp.problem.evaluate(best_x.unsqueeze(0))[0]
            front = 1 - math.sqrt(x1)
            rows.append({"x1": x1, "composition": tname, "f2": float(y[7]), "front": front, "gap": float(y[7] - front), "u2": float(y[5])})
    best_per = {}
    for r in rows:
        if "gap" in r and (r["x1"] not in best_per or r["gap"] < best_per[r["x1"]]["gap"]):
            best_per[r["x1"]] = r
    return {
        "ruggedness": a,
        "note": "SLSQP over x11..x20 with the composition fixed; a gap near 0 means the known front is still reached under the campaign's constraints",
        "best_per_x1": list(best_per.values()),
        "max_best_gap": max(r["gap"] for r in best_per.values()) if best_per else None,
        "rows": rows,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    quick = args.quick
    rug = [1.0, 0.1] if quick else [1.0, 0.3, 0.2, 0.1, 0.05, 0.0]
    n_seeds, n_sobol, n_rep, n_splits = (2, 256, 100, 4) if quick else (5, 2048, 400, 20)

    real = real_lpbf(n_splits)
    (OUT / "real_lpbf.json").write_text(json.dumps(real, indent=2) + "\n")
    print(f"[{time.time() - t0:6.0f} s] real data done", flush=True)

    rows = []
    for a in rug:
        rows.append(synthetic_row(a, n_seeds, n_sobol, n_rep))
        print(f"[{time.time() - t0:6.0f} s] ruggedness {a} done", flush=True)
    keys = list(rows[0])
    with open(OUT / "ruggedness_sweep.csv", "w") as f:
        f.write(",".join(f'"{k}"' for k in keys) + "\n")
        for r in rows:
            f.write(",".join(f"{r[k]:.6g}" if isinstance(r[k], float) else str(r[k]) for k in keys) + "\n")

    camp = RealisticCampaign(seed=0, ruggedness=0.1)
    (OUT / "constraints.json").write_text(json.dumps(constraint_fractions(camp), indent=2) + "\n")
    fails = {str(a): failure_rates(a) for a in ([1.0, 0.1] if not quick else [0.1])}
    (OUT / "failures.json").write_text(json.dumps(fails, indent=2) + "\n")
    opt = [optimum_check(0.1, n_starts=4 if quick else 12), optimum_check(1.0, n_starts=4)]
    (OUT / "optimum_check.json").write_text(json.dumps(opt, indent=2) + "\n")
    print(f"[{time.time() - t0:6.0f} s] all done", flush=True)


if __name__ == "__main__":
    main()
