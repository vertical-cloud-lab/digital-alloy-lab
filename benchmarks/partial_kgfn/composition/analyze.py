"""How much composition, atomization and the process matter, at each level of the composition effect.

For ``none`` (today's ``LPBFNetwork``) and the three levels of ``lpbf_composition``, this script
computes and writes to ``out/``:

1. the optimum (``optimum_<level>.json``);
2. the regret of the best powder a composition can make (best atomization, best process),
   against the composition's CALPHAD phase fraction, which is all of the composition that reaches
   the rest of the network;
3. the best regret reachable with only a seed's 16 design powders (the stored runs' Sobol design,
   seeds 0-47), with any one of them, and with random powders, all with the 8 process inputs
   re-optimized on the true function;
4. a random powder's regret split into its composition's part and its atomization's part;
5. grouped Sobol indices (composition, atomization, process) of the objective and of plain yield
   strength over the 13-input box, and of the best-process value over the 5 powder inputs.

Run from the repo root (about 10 minutes on 4 cores):
``python -m benchmarks.partial_kgfn.composition.analyze``. ``--figure-only`` redraws the figure
from ``out/summary.json``.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)

from benchmarks.partial_kgfn.composition import lpbf_composition as C  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FIG = HERE / "figures"
LEVEL_NAMES = ["none", "weak", "medium", "strong"]
GROUPS = {"composition": [0, 1, 2], "atomization": [3, 4], "process": list(range(5, 13))}
# geometric-mean final regrets of the stored runs on today's problem at 24 full evaluations
# (orc/RESULTS.md, PR 468's reuse arms, refined recommendation), for scale
STORED_FINAL = {"pKGFN (a)": 3.5e-3, "EIFN, reuse only": 5.5e-3, "EIFN, new powder": 5.4e-3}


def value_grid(prob):
    """Best-process value as a function of (D50, apparent density), on a grid, for fast use where
    1e-4 accuracy is enough (Sobol indices of the powder value, the atomization search)."""
    from scipy.interpolate import RegularGridInterpolator

    D = torch.linspace(0.45, 0.85, 41)
    A = torch.linspace(0.45, 1.5, 106)
    G = torch.stack(torch.meshgrid(torch.linspace(0, 1, 201), torch.linspace(0, 1, 41), torch.linspace(0, 1, 6),
                                   indexing="ij"), -1).reshape(-1, 3)
    V = np.empty((len(D), len(A)))
    with torch.no_grad():
        for i in range(len(D)):
            for j in range(len(A)):
                V[i, j] = float(C._downstream(prob, D[i], A[j], G)[0].max())
    interp = RegularGridInterpolator((D.numpy(), A.numpy()), V, method="cubic")
    return lambda d50, ad: interp(np.stack([np.asarray(d50), np.asarray(ad)], -1))


def sobol_groups(f, d, n_log2=14, seed=0, n_boot=200):
    """First-order (Saltelli 2010) and total (Jansen 1999) indices of ``f`` for the input
    groups, with 95% bootstrap intervals over the base rows."""
    from scipy.stats import qmc

    Z = torch.tensor(qmc.Sobol(2 * d, scramble=True, seed=seed).random(2**n_log2))
    A, B = Z[:, :d], Z[:, d:]
    fA, fB = f(A), f(B)
    # centering leaves the indices unchanged and removes the mean's contribution to the
    # first-order estimator's variance
    mu = np.concatenate([fA, fB]).mean()
    fA, fB = fA - mu, fB - mu
    var = np.var(np.concatenate([fA, fB]))
    rng = np.random.default_rng(seed)
    boots = rng.integers(0, len(fA), size=(n_boot, len(fA)))
    out = {}
    for g, cols in GROUPS.items():
        cols = [c for c in cols if c < d]
        if not cols:
            continue
        AB = A.clone()
        AB[:, cols] = B[:, cols]
        fAB = f(AB) - mu
        s1 = fB * (fAB - fA)
        st = 0.5 * (fA - fAB) ** 2
        b1 = np.array([s1[b].mean() for b in boots]) / var
        bt = np.array([st[b].mean() for b in boots]) / var
        out[g] = {"first": float(s1.mean() / var), "first_ci": np.quantile(b1, [0.025, 0.975]).tolist(),
                  "total": float(st.mean() / var), "total_ci": np.quantile(bt, [0.025, 0.975]).tolist()}
    out["variance"] = float(var)
    return out


def design_powders(seed):
    from botorch.utils.sampling import draw_sobol_samples

    bounds = torch.tensor([[0.0] * 13, [1.0] * 13])
    return draw_sobol_samples(bounds=bounds, n=16, q=1, seed=seed).squeeze(-2)[:, :5]


def best_atomization(prob, vg, pf, polish=True):
    """Best atomization inputs for a composition of phase fraction ``pf``, and its value."""
    from scipy.optimize import minimize

    w = C.weights_for(pf)
    a = np.stack(np.meshgrid(np.linspace(0, 1, 101), np.linspace(0, 1, 101), indexing="ij"), -1).reshape(-1, 2)
    X5 = torch.tensor(np.concatenate([np.tile(w, (len(a), 1)), a], 1))
    _, d50, ad = prob.powder(X5)
    i = int(np.argmax(vg(d50.numpy(), ad.numpy())))
    if not polish:
        return a[i], float(vg(d50[i:i + 1].numpy(), ad[i:i + 1].numpy())[0])
    r = minimize(lambda u: -C.powder_value(prob, np.concatenate([w, np.clip(u, 0, 1)])), a[i], method="Nelder-Mead",
                 options={"xatol": 1e-5, "fatol": 1e-9, "maxiter": 200})
    return np.clip(r.x, 0, 1), float(-r.fun)


def run_level(level):
    torch.set_num_threads(1)
    prob = C.CompositionLPBFNetwork(level)
    opt = C.optimum(prob, OUT / f"optimum_{level}.json")
    fstar = opt["f"]
    vg = value_grid(prob)
    res = {"level": level, "packing": prob.packing, "coupling": prob.coupling, "f_star": fstar,
           "x_star": opt["x"], "noise_sd": prob.noise_sd.tolist()}

    # 2. the value of a composition against its phase fraction
    pfs = np.concatenate([[1e-4], np.linspace(0.05, 1.0, 20)])
    curve = []
    for pf in pfs:
        a, v = best_atomization(prob, vg, float(pf))
        curve.append({"phase_fraction": float(pf), "atomization": a.tolist(), "regret": max(fstar - v, 0.0)})
    res["composition_curve"] = curve

    # 3. regret floors: the design's 16 powders, any design powder, random powders
    seeds = []
    for seed in range(48):
        X5 = design_powders(seed)
        pf, d50, ad = prob.powder(X5)
        vals = [C.process_value(prob, float(d50[i]), float(ad[i]))[0] for i in range(16)]
        reg = [max(fstar - v, 0.0) for v in vals]
        seeds.append({"seed": seed, "regret_by_powder": reg, "phase_fraction": pf.tolist()})
    res["design"] = seeds
    rng = torch.Generator().manual_seed(7)
    Xr = torch.rand(400, 5, generator=rng)
    pf, d50, ad = prob.powder(Xr)
    rr = [max(fstar - C.process_value(prob, float(d50[i]), float(ad[i]))[0], 0.0) for i in range(len(Xr))]
    res["random"] = {"regret": rr, "phase_fraction": pf.tolist()}

    # 4. a random powder's regret: composition part and atomization part
    cpf = np.array([c["phase_fraction"] for c in curve])
    creg = np.array([c["regret"] for c in curve])
    comp_part = np.interp(pf.numpy(), cpf, creg)
    res["random"]["composition_part"] = comp_part.tolist()
    res["random"]["atomization_part"] = (np.array(rr) - comp_part).clip(min=0).tolist()

    # 5. Sobol indices
    def objective(X):
        with torch.no_grad():
            return prob.objective_true(X).numpy()

    def yield_strength(X):
        with torch.no_grad():
            return prob.evaluate_true(X)[..., 9].numpy()

    def powder_val(X5):
        _, d50_, ad_ = prob.powder(X5)
        return vg(d50_.numpy(), ad_.numpy())

    res["sobol_objective"] = sobol_groups(objective, 13)
    res["sobol_yield_strength"] = sobol_groups(yield_strength, 13)
    res["sobol_powder_value"] = sobol_groups(powder_val, 5, n_log2=16)
    print(f"{level}: done", flush=True)
    return res


def q(a, p):
    return float(np.quantile(np.asarray(a), p))


def gmean(a, floor=1e-6):
    a = np.clip(np.asarray(a, dtype=float), floor, None)
    return float(np.exp(np.log(a).mean()))


def tables(summary):
    L = ["# Composition effect: tables", "",
         "Written by `analyze.py` from `out/summary.json`. Regrets are x 1e-3, on the noiseless objective, with the 8",
         "process inputs re-optimized for each powder. Seeds 0-47 use the stored runs' 16-point Sobol design.", "",
         "## Regret floors", "",
         "| level | packing | coupling | f* | best of a seed's 16 design powders: median [range], geometric mean | any design powder: median, 90th pct | random powder: median, 90th pct | random powders outside the window's reach (regret > 60e-3) |",
         "|---|---|---|---|---|---|---|---|"]
    for r in summary:
        best = [min(s["regret_by_powder"]) for s in r["design"]]
        anyp = [v for s in r["design"] for v in s["regret_by_powder"]]
        rr = r["random"]["regret"]
        L.append(f"| {r['level']} | {r['packing']} | {r['coupling']} | {r['f_star']:.5f} | "
                 f"{1e3 * np.median(best):.2f} [{1e3 * min(best):.2f}, {1e3 * max(best):.2f}], {1e3 * gmean(best):.2f} | "
                 f"{1e3 * np.median(anyp):.2f}, {1e3 * q(anyp, 0.9):.2f} | {1e3 * np.median(rr):.2f}, {1e3 * q(rr, 0.9):.2f} | "
                 f"{np.mean(np.array(rr) > 0.06):.1%} |")
    L += ["", "For scale, the stored runs on today's problem end at geometric-mean regrets of "
          + ", ".join(f"{1e3 * v:.1f} ({k})" for k, v in STORED_FINAL.items()) + " after 24 full evaluations.", "",
          "## A random powder's regret, split", "",
          "Composition part: the regret of the best powder its composition can make. Atomization part: the rest.", "",
          "| level | total: median, 90th pct | composition part: median, 90th pct | atomization part: median, 90th pct | composition's share of the mean |",
          "|---|---|---|---|---|"]
    for r in summary:
        t, c, a = (np.array(r["random"][k]) for k in ("regret", "composition_part", "atomization_part"))
        L.append(f"| {r['level']} | {1e3 * np.median(t):.2f}, {1e3 * q(t, 0.9):.2f} | {1e3 * np.median(c):.2f}, {1e3 * q(c, 0.9):.2f} | "
                 f"{1e3 * np.median(a):.2f}, {1e3 * q(a, 0.9):.2f} | {c.mean() / t.mean():.0%} |")
    L += ["", "## The value of a composition against its phase fraction", "",
          "Regret x 1e-3 of the best powder a composition can make. The phase fraction is 1 at the CALPHAD center",
          "(0.7, 0.2, 0.1) and falls as exp(-8 d^2) with the distance d from it. The atomization search is",
          "accurate to about 0.05e-3, so the small values in the `none` column are search error.", "",
          "| phase fraction | " + " | ".join(r["level"] for r in summary) + " |", "|---" * (len(summary) + 1) + "|"]
    for i, c in enumerate(summary[0]["composition_curve"]):
        L.append(f"| {c['phase_fraction']:.2f} | " + " | ".join(f"{1e3 * r['composition_curve'][i]['regret']:.2f}" for r in summary) + " |")
    for key, title in [("sobol_objective", "the objective over the 13-input box"),
                       ("sobol_yield_strength", "plain yield strength over the 13-input box"),
                       ("sobol_powder_value", "the best-process value over the 5 powder inputs")]:
        L += ["", f"## Sobol indices of {title}", "",
              "First-order and total indices of each input group, with 95% bootstrap intervals (2^14 base rows, 2^16 for the powder value, which is read off a grid).", "",
              "| level | " + " | ".join(f"{g} first | {g} total" for g in GROUPS if g in summary[0][key]) + " |",
              "|---" * (1 + 2 * sum(g in summary[0][key] for g in GROUPS)) + "|"]
        for r in summary:
            s = r[key]
            L.append(f"| {r['level']} | " + " | ".join(
                f"{s[g]['first']:.3f} [{s[g]['first_ci'][0]:.3f}, {s[g]['first_ci'][1]:.3f}] | {s[g]['total']:.3f} [{s[g]['total_ci'][0]:.3f}, {s[g]['total_ci'][1]:.3f}]"
                for g in GROUPS if g in s) + " |")
    return "\n".join(L) + "\n"


def figure(summary):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"none": "#9c9c9c", "weak": "#84b9f3", "medium": "#2370cd", "strong": "#0e3d7e"}
    names = {"none": "today's problem", "weak": "weak", "medium": "medium", "strong": "strong"}
    ink, ink2 = "#191919", "#666666"
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": ink2, "axes.labelcolor": ink, "xtick.color": ink2,
                         "ytick.color": ink2, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.3), gridspec_kw={"width_ratios": [1.2, 1.0, 0.95]})
    floor = 1e-5

    # A. the value of a composition (linear, x 1e-3)
    ax = axes[0]
    best_pf = [max(s["phase_fraction"]) for s in summary[0]["design"]]
    lo, med, hi = np.quantile(best_pf, [0.1, 0.5, 0.9])
    ax.axvspan(lo, hi, color="#efefef", zorder=0, lw=0)
    ax.text((lo + hi) / 2, 24.5, "where a seed's best\nstarting composition\nsits (10th-90th pct)", ha="center",
            va="top", fontsize=7.5, color=ink2)
    for r in summary:
        c = r["composition_curve"]
        x = np.array([p["phase_fraction"] for p in c])
        y = 1e3 * np.array([p["regret"] for p in c])
        ax.plot(x, y, color=colors[r["level"]], lw=2, zorder=3)
        ax.text(0.02, y[0] + 0.6, names[r["level"]], color=ink, fontsize=8, va="bottom")
    ax.set_ylim(0, 25)
    ax.set_xlim(0, 1)
    ax.set_xlabel("CALPHAD phase fraction of the composition")
    ax.set_ylabel("regret of the best powder it can make, x 1e-3")
    ax.set_title("A. What a composition is worth", loc="left", fontsize=10, color=ink)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)

    # B. the best regret reachable with a seed's 16 starting powders (log)
    ax = axes[1]
    for k, v in enumerate([STORED_FINAL["pKGFN (a)"], STORED_FINAL["EIFN, reuse only"]]):
        ax.axhline(v, color=ink2, lw=1, ls=":", zorder=1,
                   label="where the stored runs end on today's problem:\n3.5 pKGFN (a), 5.5 EIFN (reuse only)" if k == 0 else None)
    ax.legend(frameon=False, fontsize=7, loc="upper left", handlelength=2.2)
    for i, r in enumerate(summary):
        best = np.array([min(s["regret_by_powder"]) for s in r["design"]])
        jitter = np.random.default_rng(i).uniform(-0.18, 0.18, len(best))
        ax.scatter(i + jitter, np.clip(best, floor, None), s=14, color=colors[r["level"]], edgecolor="white",
                   linewidth=0.6, zorder=3)
        m = np.median(best)
        ax.plot([i - 0.28, i + 0.28], [max(m, floor)] * 2, color=ink, lw=2, zorder=4)
        ax.text(i + 0.31, max(m, floor), f"{1e3 * m:.1f}" if m >= 1e-4 else f"{1e3 * m:.2f}", va="center",
                fontsize=7.5, color=ink)
    ax.set_yscale("log")
    ax.set_ylim(floor, 6e-2)
    ax.set_xlim(-0.5, len(summary) - 0.35)
    ax.set_xticks(range(len(summary)), ["today" if r["level"] == "none" else r["level"] for r in summary])
    ax.set_ylabel("best regret with only the 16 starting powders")
    ax.set_title("B. Starting powders only (with all powders: 0)", loc="left", fontsize=10, color=ink)
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)

    # C. a random powder's regret, split into its composition's part and its atomization's part
    ax = axes[2]
    comp = [np.array(r["random"]["composition_part"]) for r in summary]
    atom = [np.array(r["random"]["atomization_part"]) for r in summary]
    x = np.arange(len(summary))
    cm = np.array([np.median(c) for c in comp])
    am = np.array([np.median(a) for a in atom])
    ax.bar(x - 0.19, 1e3 * cm, width=0.36, color="#f47230", label="composition part")
    ax.bar(x + 0.19, 1e3 * am, width=0.36, color="#00b894", label="atomization part")
    for xi, c_, a_ in zip(x, cm, am):
        ax.text(xi - 0.19, 1e3 * c_ + 0.3, f"{1e3 * c_:.1f}", ha="center", fontsize=7.5, color=ink)
        ax.text(xi + 0.19, 1e3 * a_ + 0.3, f"{1e3 * a_:.1f}", ha="center", fontsize=7.5, color=ink)
    ax.set_xticks(x, ["today" if r["level"] == "none" else r["level"] for r in summary])
    ax.set_ylim(0, 25)
    ax.set_ylabel("median regret of a random powder, x 1e-3")
    ax.set_title("C. A random powder's regret, split", loc="left", fontsize=10, color=ink)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)

    fig.suptitle("Synthetic LPBF network with a composition effect: regret with the 8 process inputs "
                 "re-optimized for each powder (noiseless)", fontsize=10.5, color=ink, x=0.01, ha="left")
    fig.tight_layout()
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / "composition_effect.png", dpi=160)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure-only", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    if not args.figure_only:
        with ProcessPoolExecutor(4) as ex:
            summary = list(ex.map(run_level, LEVEL_NAMES))
        (OUT / "summary.json").write_text(json.dumps(summary))
    summary = json.loads((OUT / "summary.json").read_text())
    (OUT / "tables.md").write_text(tables(summary))
    figure(summary)
    print((OUT / "tables.md").read_text())


if __name__ == "__main__":
    sys.exit(main())
