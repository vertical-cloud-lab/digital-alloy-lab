#!/usr/bin/env python3
"""Global sensitivity of real-size 3D spreading (and of the bulk tests) to the contact parameters (issue 501).

For each powder and response: a Gaussian-process emulator (Matern 5/2 + white noise) over the unit-cube design, then
first-order (S1) and total (ST) Sobol indices of the emulator mean, by the Saltelli (S1) and Jansen (ST) estimators on
N base samples. Uncertainty: the indices are recomputed on B bootstrap refits of the emulator (design rows resampled
with replacement); the 5-95 % range is reported. Leave-one-out R^2 says how well the emulator itself is pinned; an
index from an emulator with low R^2 means "mostly noise", not "no effect".
Usage: python sensitivity.py --root sims/spread --names-from sims/spread/design.json --out sens_spread.json
"""
import argparse, glob, json, math, os
import numpy as np

SPREAD_RESP = ["phi_layer", "phi_layer_eff", "coverage", "Sa_um", "void_frac_big", "void_max_eqd_um", "seg_ratio_d43",
               "fines_ratio", "islands_per_mm2", "island_largest_frac", "mean_height_um"]


def to_unit(p, names, bounds):
    u = []
    for k in names:
        lo, hi, kind = bounds[k]
        v = p[k]
        u.append(math.log(v / lo) / math.log(hi / lo) if kind == "log" else (v - lo) / (hi - lo))
    return u


def collect_spread(root, names, bounds):
    rows = []
    for f in sorted(glob.glob(os.path.join(root, "*", "*", "s*", "result.json"))):
        parts = f.split(os.sep)
        r = json.load(open(f))
        cfg = r["cfg"]
        for k, res in enumerate(r["results"]):
            row = {"powder": parts[-4], "dir": parts[-3], "sim": parts[-2], "E": cfg["E"], "seed": cfg.get("seed", 1),
                   "design_id": cfg["design_ids"][k], "u": to_unit(res["params"], names, bounds)}
            for key in SPREAD_RESP:
                if key in res:
                    row[key] = res[key]
            if res.get("fines_vol_feed"):
                row["fines_ratio"] = res["fines_vol_layer"] / res["fines_vol_feed"]
            rows.append(row)
    return rows


def fit_gp(X, y, restarts=3):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    ym, ys = float(np.mean(y)), float(np.std(y) or 1.0)
    k = ConstantKernel(1.0, (1e-2, 1e2)) * Matern([0.5] * X.shape[1], (0.05, 20.0), nu=2.5) + WhiteKernel(1e-2, (1e-6, 1.0))
    gp = GaussianProcessRegressor(kernel=k, n_restarts_optimizer=restarts, random_state=0).fit(X, (y - ym) / ys)
    return gp, ym, ys


def loo_r2(gp, X, y, ym, ys):
    from sklearn.gaussian_process import GaussianProcessRegressor
    pred = []
    for i in range(len(y)):
        m = np.ones(len(y), bool)
        m[i] = False
        g = GaussianProcessRegressor(kernel=gp.kernel_, optimizer=None).fit(X[m], (y[m] - ym) / ys)
        pred.append(g.predict(X[i:i + 1])[0] * ys + ym)
    pred = np.array(pred)
    return float(1 - np.sum((pred - y) ** 2) / max(np.sum((y - y.mean()) ** 2), 1e-30))


def sobol_indices(f, d, N=8192, seed=0):
    rng = np.random.default_rng(seed)
    A, B = rng.random((N, d)), rng.random((N, d))
    fA, fB = f(A), f(B)
    var = np.var(np.concatenate([fA, fB]))
    S1, ST = np.zeros(d), np.zeros(d)
    for i in range(d):
        ABi = A.copy()
        ABi[:, i] = B[:, i]
        fABi = f(ABi)
        S1[i] = np.mean(fB * (fABi - fA)) / var
        ST[i] = 0.5 * np.mean((fA - fABi) ** 2) / var
    return S1, ST


def collect_bulk(rows_file):
    """Rows from calibrate.py collect (5-D design): one pseudo-group per (powder, E, test)."""
    rows = [r for r in json.load(open(rows_file)) if not r.get("ladder") and not r.get("check")]
    out = []
    for r in rows:
        rr = {"powder": f"{r['powder']}:{r['test']}", "E": r["E"], "seed": r.get("seed", 1), "design_id": r["design_id"],
              "u": r["u"]}
        for k in ("phi_poured", "phi_tapped", "hausner", "Z_poured", "heap_angle_deg", "heap_angle_hr_deg",
                  "runout_ratio"):
            if k in r:
                rr[k] = r[k]
        out.append(rr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bulk-rows", default=None, help="calibrate.py rows: Sobol indices of the bulk tests instead")
    ap.add_argument("--root", default="sims/spread")
    ap.add_argument("--names-from", default="sims/spread/design.json")
    ap.add_argument("--out", default="sens_spread.json")
    ap.add_argument("--boot", type=int, default=10)
    ap.add_argument("--N", type=int, default=8192)
    ap.add_argument("--post", nargs="*", default=[], metavar="FIT.json",
                    help="calibrate.py fits: also report each spreading response's posterior predictive for that "
                         "fit's powder (w_pw = w_pp, mur_pw = mur_pp, e_pw = e_pp, as in the calibration design)")
    a = ap.parse_args()
    posts = {}
    for f in a.post:
        fit = json.load(open(f))
        posts[fit["powder"]] = fit
    global SPREAD_RESP
    if a.bulk_rows:
        names = ["w", "mu_pp", "mu_pw", "mur", "e"]
        rows = collect_bulk(a.bulk_rows)
        SPREAD_RESP = ["phi_poured", "phi_tapped", "hausner", "Z_poured", "heap_angle_deg", "heap_angle_hr_deg",
                       "runout_ratio"]
    else:
        des = json.load(open(a.names_from))
        names, bounds = des["names"], {k: tuple(v) for k, v in des["bounds"].items()}
        rows = collect_spread(a.root, names, bounds)
    out = {"names": names, "n_rows": len(rows), "groups": {}}
    groups = sorted({(r["powder"], r["E"]) for r in rows})
    for pw, E in groups:
        rr = [r for r in rows if r["powder"] == pw and r["E"] == E]
        g = {}
        for key in SPREAD_RESP:
            sel = [r for r in rr if r.get("seed", 1) == 1 and key in r and r[key] is not None and np.isfinite(r[key])]
            if len(sel) < 12:
                continue
            X = np.array([r["u"] for r in sel])
            y = np.array([r[key] for r in sel], float)
            gp, ym, ys = fit_gp(X, y)
            r2 = loo_r2(gp, X, y, ym, ys)
            S1, ST = sobol_indices(lambda Z: gp.predict(Z) * ys + ym, len(names), a.N)
            bs1, bst = [], []
            rng = np.random.default_rng(1)
            for b in range(a.boot):
                idx = rng.integers(0, len(y), len(y))
                try:
                    gb, ymb, ysb = fit_gp(X[idx], y[idx], restarts=0)
                    s1, st = sobol_indices(lambda Z: gb.predict(Z) * ysb + ymb, len(names), a.N // 4, seed=b + 10)
                    bs1.append(s1)
                    bst.append(st)
                except Exception:
                    pass
            # repeat-seed noise at the same design points
            reps = {}
            for r in rr:
                if key in r and r[key] is not None and np.isfinite(r[key]):
                    reps.setdefault(r["design_id"], []).append(r[key])
            nv = [np.var(v, ddof=1) for v in reps.values() if len(v) > 1]
            pp = None
            if pw in posts and not a.bulk_rows and abs(E - posts[pw]["E_sim"]) < 1e-6 * E:
                S = posts[pw]["samples"]
                P8 = [{"w_pp": q["w"], "w_pw": q["w"], "mu_pp": q["mu_pp"], "mu_pw": q["mu_pw"], "mur_pp": q["mur"],
                       "mur_pw": q["mur"], "e_pp": q["e"], "e_pw": q["e"]} for q in S]
                U = np.clip(np.array([to_unit(q, names, bounds) for q in P8]), 0, 1)
                mu_s, sd_s = gp.predict(U, return_std=True)
                mu_s = mu_s * ys + ym
                pp = {"quantiles_5_50_95": [float(x) for x in np.quantile(mu_s, [0.05, 0.5, 0.95])],
                      "emulator_sd_mean": float(np.mean(sd_s) * ys), "n_samples": len(S),
                      "fit_E_sim": posts[pw]["E_sim"], "note": "spread of the emulator mean over posterior samples; "
                      "add emulator_sd_mean and noise_sd for a single run's scatter"}
            g[key] = {"n": len(y), "loo_r2": r2, "posterior_predictive": pp, "mean": float(y.mean()), "sd": float(y.std()),
                      "range": [float(y.min()), float(y.max())],
                      "noise_sd": float(math.sqrt(np.mean(nv))) if nv else None,
                      "S1": dict(zip(names, S1.round(4).tolist())), "ST": dict(zip(names, ST.round(4).tolist())),
                      "S1_5_95": {k: [float(np.quantile([s[i] for s in bs1], q)) for q in (0.05, 0.95)] for i, k in enumerate(names)} if bs1 else None,
                      "ST_5_95": {k: [float(np.quantile([s[i] for s in bst], q)) for q in (0.05, 0.95)] for i, k in enumerate(names)} if bst else None,
                      "kernel": str(gp.kernel_)}
            print(pw, E, key, f"R2 {r2:.2f}", "ST", {k: round(v, 2) for k, v in zip(names, ST)})
        out["groups"][f"{pw}|E{E:g}"] = g
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
