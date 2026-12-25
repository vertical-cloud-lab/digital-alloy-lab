"""Which settings land on a bound: those where the optimum is on that bound too, or others.

The optimum itself sits on a bound in 3 of its 7 settings at every `kappa` (two composition
settings and the last process setting), so a planner that has found it picks bounds on every
purchase. This splits each planner's bound picks into:
- "optimum's bound": a free setting on the same bound as the optimum's value of that setting;
- "other bound": a free setting on a bound where the optimum is interior, or on the opposite bound;
- "pure corner": a new alloy with all 7 settings on a bound.

Same purchases and tolerance as `common.at_bound` and `check/bounds_651.py`: all 7 settings for
a new alloy; atomizer setting, power and speed for a new lot of a shortlisted alloy (tiered);
power and speed for a reprint; for the authors' pKGFN, the free part of the chosen node input
(composition, atomizer setting, or power and speed). 651's rows come from its saved states (`../rerun-651/ckpt/`,
latest per run, so about the first 20 purchases of each run).

    /tmp/libref-venv/bin/python check/bound_coords.py 1 0.5 0   # writes out/bound_coords.json and .md
"""
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent.parent
PRELIM = HERE.parent
sys.path.insert(0, str(PRELIM))
sys.path.insert(0, str(PRELIM / "rerun-651"))

import torch  # noqa: E402
from bofn_alloy import COMP, D, IA, IPV, AlloyTruth  # noqa: E402

TOL = 1e-6


def argmax_truth(kappa):
    """The optimum's location: the analyze.optimum search, then an L-BFGS-B polish inside the box."""
    t = AlloyTruth(kappa)
    g = torch.Generator().manual_seed(0)
    X = torch.rand(400_000, D, generator=g)
    y = t.objective(X)
    best_x, best_y = None, -np.inf
    for x0 in X[y.topk(20).indices]:
        f = lambda v: -float(t.objective(torch.as_tensor(v, dtype=X.dtype).reshape(1, -1)))  # noqa: E731
        r = minimize(f, x0.numpy().astype(float), method="L-BFGS-B", bounds=[(0, 1)] * D)
        if -r.fun > best_y:
            best_x, best_y = np.clip(r.x, 0, 1), -r.fun
    return best_x, best_y


def classify(idx, vals, xstar):
    """Count free settings on the optimum's bound and on other bounds."""
    opt_b = oth_b = 0
    for i, v in zip(idx, vals):
        lo, hi = v <= TOL, v >= 1 - TOL
        if not (lo or hi):
            continue
        if (lo and xstar[i] <= 1e-4) or (hi and xstar[i] >= 1 - 1e-4):
            opt_b += 1
        else:
            oth_b += 1
    return opt_b, oth_b


def library_rows(kappa, kind):
    out = []
    for p in sorted((HERE / "results" / f"k{kappa:g}").glob(f"{kind}_s*.json")):
        r = json.loads(p.read_text())
        for row in r["rows"][1:]:
            if "at_bound" not in row or row.get("action") not in ("full", "reuse"):
                continue
            x = row["x"]
            if kind == "ax_ei" or (kind == "bofn_reuse_lib" and row["action"] == "full"):
                idx = list(range(D))
            elif row["action"] == "full":  # tiered: new lot of a shortlisted alloy
                idx = [IA] + IPV
            else:  # reprint
                idx = IPV
            out.append((idx, [x[i] for i in idx]))
    return out


def pkgfn_rows(kappa):
    """The authors' pKGFN: the free part of each chosen node input (finished runs and saved partial rows)."""
    files = {p.name: p for p in sorted((HERE / "out" / "partial" / f"k{kappa:g}").glob("pkgfn_ref_s*.json"))}
    files.update({p.name: p for p in sorted((HERE / "results" / f"k{kappa:g}").glob("pkgfn_ref_s*.json"))})
    idx_of = {"C": list(COMP), "A": [IA], "L": list(IPV)}
    out = []
    for p in files.values():
        for row in json.loads(p.read_text())["rows"][1:]:
            if row.get("action") in idx_of:
                idx = idx_of[row["action"]]
                out.append((idx, row["node_input"][: len(idx)]))
    return out


def r651_rows(kappa, plan):
    out = []
    root = Path(os.environ.get("R651_CKPT", PRELIM / "rerun-651" / "ckpt"))  # e.g. a git archive of 651's latest branch
    for d in sorted(glob.glob(str(root / f"k{kappa:g}" / f"{plan}_s*"))):
        files = sorted(glob.glob(d + "/it*.pt"))
        if not files:
            continue
        st = torch.load(files[-1], weights_only=False)
        if "builds" not in st:
            continue
        builds, lots, seen = st["builds"], st["lots"], set()
        for j, b in enumerate(builds):
            lot = b["lot"]
            first = lot not in seen
            seen.add(lot)
            if j < 5:
                continue
            L = lots[lot]
            comp_new = all(not torch.equal(L["c"], lots[k]["c"]) for k in range(lot))
            if first and comp_new and not plan.startswith("tiered"):  # tiered: the screen fixes the composition
                idx, vals = list(range(D)), [float(t) for t in L["c"]] + [float(L["a"])] + [float(t) for t in b["pv"]]
            elif first:
                idx, vals = [IA] + IPV, [float(L["a"])] + [float(t) for t in b["pv"]]
            else:
                idx, vals = IPV, [float(t) for t in b["pv"]]
            out.append((idx, vals))
    return out


def summarize(rows, xstar):
    n = len(rows)
    if not n:
        return None
    nset = sum(len(i) for i, _ in rows)
    opt_b = oth_b = with_oth = with_any = corners = full = 0
    for idx, vals in rows:
        a, b = classify(idx, vals, xstar)
        opt_b, oth_b, with_oth, with_any = opt_b + a, oth_b + b, with_oth + (b > 0), with_any + (a + b > 0)
        if len(idx) == D:
            full += 1
            corners += a + b == D
    return {"purchases": n, "settings": nset, "purchases_with_a_bound": with_any / n, "share_on_optimum_bound": opt_b / nset, "share_on_other_bound": oth_b / nset,
            "purchases_with_other_bound": with_oth / n, "new_alloys": full, "pure_corners": corners}


LABEL = {"ax_ei": "Standard BO (Ax defaults)", "tiered_lib": "Tiered screening (BoTorch)", "bofn_reuse_lib": "BOFN + powder reuse (BoTorch)",
         "651:ei": "Standard BO (651, `TinyGP` with its 0.25 floor)", "651:ei_nofloor": "Standard BO (651, floor removed)", "651:tiered": "Tiered screening (651, with the floor)",
         "651:tiered_nofloor": "Tiered screening (651, floor removed)", "651:eifn_reuse": "BOFN + powder reuse (651, with the floor)",
         "651:pkgfn": "pKGFN (651; builds only, each with the settings chosen for it)", "pkgfn_ref": "pKGFN (authors' code, runs so far; every node input)"}

if __name__ == "__main__":
    kappas = [float(v) for v in sys.argv[1:]] or [1.0]
    res, md = [], ["| Planner | `kappa` | purchases | purchases with a setting on a bound | chosen settings on the optimum's bound | chosen settings on another bound | purchases with a setting on another bound | new alloys at a pure corner |",
                   "|---|---|---|---|---|---|---|---|"]
    for kappa in kappas:
        xstar, ystar = argmax_truth(kappa)
        res.append({"kappa": kappa, "xstar": [round(float(v), 4) for v in xstar], "ystar": ystar,
                    "on_bound": [int(i) for i in range(D) if xstar[i] <= 1e-4 or xstar[i] >= 1 - 1e-4]})
        print(f"kappa {kappa:g}: optimum {ystar:.4f} at {np.round(xstar, 3).tolist()}")
        for key in LABEL:
            rows = r651_rows(kappa, key[4:]) if key.startswith("651:") else pkgfn_rows(kappa) if key == "pkgfn_ref" else library_rows(kappa, key)
            s = summarize(rows, xstar)
            if s is None:
                continue
            res.append({"kappa": kappa, "planner": key, **s})
            md.append(f"| {LABEL[key]} | {kappa:g} | {s['purchases']} | {100 * s['purchases_with_a_bound']:.0f}% | {100 * s['share_on_optimum_bound']:.0f}% | {100 * s['share_on_other_bound']:.0f}% | "
                      f"{100 * s['purchases_with_other_bound']:.0f}% | " + (f"{s['pure_corners']} of {s['new_alloys']} |" if s["new_alloys"] else "– |"))
    (HERE / "out" / "bound_coords.json").write_text(json.dumps(res, indent=1))
    (HERE / "out" / "bound_coords.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
