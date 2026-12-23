#!/usr/bin/env python3
"""Bayesian calibration of the DEM contact parameters (issue 501).

1. collect: every set of every finished simulation under <root>/<powder>/<test>_E<tag>/s*/result.json becomes one row
   (unit-cube design coordinates -> simulated responses). Repeat-seed simulations (the design's first K points with
   another seed) give the simulation noise of each response.
2. emulate: one Gaussian-process emulator per (powder, stiffness, response), Matern 5/2 with a white-noise term, on the
   unit cube (log axes for w and mu_r). Leave-one-out error reported per response.
3. calibrate: prior (posterior_v0.json's ranges for the powder, truncated to the design box) x Gaussian likelihood of
   the targets, with variance = target spread^2 + model discrepancy^2 + emulator variance + simulation noise.
   Sampled with emcee (affine-invariant ensemble MCMC).
Usage: python calibrate.py collect --root sims/cal --out cal_rows.json
       python calibrate.py fit --rows cal_rows.json --powder alsi10mg_ref --E 50e6 --targets targets.json --out post.json
"""
import argparse, glob, json, math, os, sys
import numpy as np

NAMES = ["w", "mu_pp", "mu_pw", "mur", "e"]
BOUNDS = {"w": (1e-5, 5e-3, "log"), "mu_pp": (0.1, 0.8, "lin"), "mu_pw": (0.1, 0.8, "lin"),
          "mur": (0.005, 0.32, "log"), "e": (0.2, 0.8, "lin")}
RESP = {"pack": ["phi_poured", "phi_tapped", "hausner", "Z_poured", "Z_tapped"],
        "heap": ["heap_angle_deg", "heap_angle_hr_deg", "phi_poured", "runout_ratio", "Z_poured"]}


def to_unit(p):
    u = []
    for k in NAMES:
        lo, hi, kind = BOUNDS[k]
        v = p[k]
        u.append((math.log(v / lo) / math.log(hi / lo)) if kind == "log" else (v - lo) / (hi - lo))
    return u


def from_unit(u):
    out = {}
    for x, k in zip(u, NAMES):
        lo, hi, kind = BOUNDS[k]
        out[k] = float(lo * (hi / lo) ** x) if kind == "log" else float(lo + (hi - lo) * x)
    return out


def set_to_p(s):
    return {"w": s["w_pp"], "mu_pp": s["mu_pp"], "mu_pw": s["mu_pw"], "mur": s["mur_pp"], "e": s["e_pp"]}


def collect(root):
    rows = []
    for f in sorted(glob.glob(os.path.join(root, "*", "*", "s*", "result.json"))):
        parts = f.split(os.sep)
        powder, tdir = parts[-4], parts[-3]
        r = json.load(open(f))
        cfg, meta = r["cfg"], r["meta"]
        test = cfg.get("test_name") or ("pack" if cfg.get("test") == "tap" else "heap")
        for k, res in enumerate(r["results"]):
            p = set_to_p(res["params"])
            row = {"powder": powder, "test": test, "E": cfg["E"], "dir": tdir, "sim": parts[-2], "seed": cfg.get("seed", 1),
                   "ladder": tdir.endswith("_ladder"), "check": tdir.endswith("_dtchk"), "set": k, "p": p, "u": to_unit(p),
                   "design_id": (cfg.get("design_ids") or [None] * 99)[k]}
            for key in RESP[test] + ["col_stands", "tap_convergence"]:
                if key in res:
                    row[key] = res[key]
            row["steps_per_s"] = meta.get("steps_per_s")
            row["n_particles"] = meta.get("n_particles")
            row["dyn_wall_s"] = meta.get("dyn_wall_s")
            rows.append(row)
    return rows


def noise_sd(rows, test, key):
    """Std of a response across seeds at the same design point (pooled over points)."""
    by = {}
    for r in rows:
        if r["test"] == test and not r["ladder"] and not r.get("check") and r.get("design_id") is not None and key in r:
            v = r[key]
            if v is not None and np.isfinite(v):
                by.setdefault(r["design_id"], []).append(v)
    var, dof = 0.0, 0
    for v in by.values():
        if len(v) > 1:
            var += np.var(v, ddof=1) * (len(v) - 1)
            dof += len(v) - 1
    return (math.sqrt(var / dof), dof) if dof else (float("nan"), 0)


def fit_gp(X, y):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
    ym, ys = float(np.mean(y)), float(np.std(y) or 1.0)
    k = ConstantKernel(1.0, (1e-2, 1e2)) * Matern(length_scale=[0.5] * X.shape[1], length_scale_bounds=(0.05, 20.0),
                                                   nu=2.5) + WhiteKernel(1e-2, (1e-6, 1.0))
    gp = GaussianProcessRegressor(kernel=k, normalize_y=False, n_restarts_optimizer=4, random_state=0)
    gp.fit(X, (y - ym) / ys)
    # leave-one-out with the fitted kernel held fixed
    from sklearn.base import clone
    loo = []
    for i in range(len(y)):
        m = np.ones(len(y), bool)
        m[i] = False
        g2 = GaussianProcessRegressor(kernel=gp.kernel_, optimizer=None, normalize_y=False)
        g2.fit(X[m], (y[m] - ym) / ys)
        loo.append(float(g2.predict(X[i:i + 1])[0] * ys + ym))
    loo = np.array(loo)
    return {"gp": gp, "ym": ym, "ys": ys, "loo_rmse": float(np.sqrt(np.mean((loo - y) ** 2))),
            "loo_r2": float(1 - np.sum((loo - y) ** 2) / max(np.sum((y - y.mean()) ** 2), 1e-30)),
            "kernel": str(gp.kernel_), "n": int(len(y))}


def gp_predict(m, X):
    mu, sd = m["gp"].predict(X, return_std=True)
    return mu * m["ys"] + m["ym"], sd * m["ys"]


def prior_from_v0(v0, powder):
    """Prior box per parameter from posterior_v0.json (truncated to the design box), as unit-cube bounds."""
    P = v0["powders"][powder]["params"]
    key = {"w": "w_pp_J_m2", "mu_pp": "mu_pp", "mu_pw": "mu_pw", "mur": "mur_pp", "e": "e_pp"}
    lo_u, hi_u = [], []
    for k in NAMES:
        q = P[key[k]]
        a = to_unit({**{n: BOUNDS[n][0] for n in NAMES}, k: max(q["lo"], BOUNDS[k][0])})[NAMES.index(k)]
        b = to_unit({**{n: BOUNDS[n][0] for n in NAMES}, k: min(q["hi"], BOUNDS[k][1])})[NAMES.index(k)]
        lo_u.append(max(0.0, a))
        hi_u.append(min(1.0, b))
    return np.array(lo_u), np.array(hi_u)


def run_mcmc(models, targets, lo_u, hi_u, nwalk=40, nstep=6000, seed=1):
    import emcee
    keys = list(targets)

    def logp(u):
        if np.any(u < lo_u) or np.any(u > hi_u):
            return -np.inf
        ll = 0.0
        for k in keys:
            mu, sd = gp_predict(models[k], u[None, :])
            t = targets[k]
            var = t["sd"] ** 2 + t.get("disc", 0.0) ** 2 + sd[0] ** 2 + t.get("noise", 0.0) ** 2
            ll += -0.5 * (mu[0] - t["value"]) ** 2 / var - 0.5 * math.log(2 * math.pi * var)
        return ll

    rng = np.random.default_rng(seed)
    p0 = lo_u + rng.random((nwalk, len(NAMES))) * (hi_u - lo_u)
    sam = emcee.EnsembleSampler(nwalk, len(NAMES), logp)
    sam.run_mcmc(p0, nstep, progress=False)
    try:
        tau = sam.get_autocorr_time(tol=0)
    except Exception:
        tau = np.full(len(NAMES), np.nan)
    burn = nstep // 3
    chain = sam.get_chain(discard=burn, flat=True)
    lp = sam.get_log_prob(discard=burn, flat=True)
    return chain, lp, tau, float(np.mean(sam.acceptance_fraction))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("collect")
    c.add_argument("--root", default="sims/cal")
    c.add_argument("--out", default="cal_rows.json")
    f = sub.add_parser("fit")
    f.add_argument("--rows", default="cal_rows.json")
    f.add_argument("--powder", required=True)
    f.add_argument("--E", type=float, required=True)
    f.add_argument("--targets", required=True, help="json: {response: {value, sd, disc}} with response = test:key")
    f.add_argument("--v0", default="params/posterior_v0.json")
    f.add_argument("--out", required=True)
    f.add_argument("--nstep", type=int, default=6000)
    a = ap.parse_args()
    if a.cmd == "collect":
        rows = collect(a.root)
        json.dump(rows, open(a.out, "w"))
        print(f"{len(rows)} rows from {a.root}")
        return
    rows = [r for r in json.load(open(a.rows)) if r["powder"] == a.powder and abs(r["E"] - a.E) < 1e-6 * a.E
            and not r["ladder"] and not r.get("check")]
    targets = json.load(open(a.targets))
    models, diag = {}, {}
    for tk, t in targets.items():
        test, key = tk.split(":")
        ok = [r for r in rows if r["test"] == test and key in r and r[key] is not None and np.isfinite(r[key])]
        # one row per design point for the emulator: seed 1, or the lowest other seed when the seed-1 run failed
        # (the other seeds of a point only feed the noise estimate)
        best = {}
        for r in ok:
            d = r.get("design_id")
            if d is None or d not in best or r.get("seed", 1) < best[d].get("seed", 1):
                best[d if d is not None else id(r)] = r
        rr = list(best.values())
        X = np.array([r["u"] for r in rr])
        y = np.array([r[key] for r in rr])
        models[tk] = fit_gp(X, y)
        nsd, ndof = noise_sd(rows, test, key)
        t["noise"] = nsd if np.isfinite(nsd) else 0.0
        diag[tk] = {k: v for k, v in models[tk].items() if k not in ("gp",)}
        diag[tk].update({"noise_sd": nsd, "noise_dof": ndof, "y_range": [float(y.min()), float(y.max())]})
        print(tk, json.dumps(diag[tk]))
    v0 = json.load(open(a.v0))
    lo_u, hi_u = prior_from_v0(v0, a.powder)
    chain, lp, tau, acc = run_mcmc(models, targets, lo_u, hi_u, nstep=a.nstep)
    P = np.array([[from_unit(u)[k] for k in NAMES] for u in chain])
    i_map = int(np.argmax(lp))
    q = {k: [float(x) for x in np.quantile(P[:, j], [0.05, 0.25, 0.5, 0.75, 0.95])] for j, k in enumerate(NAMES)}
    # prior-to-posterior contraction on the unit cube (1 = fully pinned, 0 = nothing learned)
    var_prior = (hi_u - lo_u) ** 2 / 12
    contraction = {k: float(1 - np.var(chain[:, j]) / var_prior[j]) for j, k in enumerate(NAMES)}
    # posterior predictive of every emulated response
    sub = chain[np.random.default_rng(2).choice(len(chain), size=min(4000, len(chain)), replace=False)]
    pp = {}
    for tk, m in models.items():
        mu, sd = gp_predict(m, sub)
        pp[tk] = [float(x) for x in np.quantile(mu, [0.05, 0.5, 0.95])]
    rng = np.random.default_rng(3)
    keep = rng.choice(len(P), size=min(400, len(P)), replace=False)
    out = {"powder": a.powder, "E_sim": a.E, "targets": targets, "emulators": diag, "prior_unit_box": [lo_u.tolist(), hi_u.tolist()],
           "mcmc": {"walkers": 40, "steps": a.nstep, "burn": a.nstep // 3, "acceptance": acc,
                    "autocorr_steps": [float(x) for x in tau], "n_samples": int(len(chain))},
           "quantiles_5_25_50_75_95": q, "map": {k: float(P[i_map, j]) for j, k in enumerate(NAMES)},
           "contraction": contraction, "corr": np.corrcoef(chain.T).round(3).tolist(), "posterior_predictive_5_50_95": pp,
           "samples": [{k: float(P[i, j]) for j, k in enumerate(NAMES)} for i in keep]}
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("quantiles_5_25_50_75_95", "map", "contraction", "posterior_predictive_5_50_95")}, indent=1))


if __name__ == "__main__":
    main()
