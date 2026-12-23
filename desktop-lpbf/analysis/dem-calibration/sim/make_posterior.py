#!/usr/bin/env python3
"""Write params/posterior_v<N>.json (issue 501): posterior_v0.json's structure, with the calibrated powders' contact
parameters replaced by their posterior (from calibrate.py fit outputs), plus joint posterior samples, the emulator
diagnostics and the posterior predictive of every target. Powders without a fit keep their prior and say so.
Usage: python make_posterior.py --version v1 --fits fit_alsi10mg_ref_E1M.json [...] --primary-E 1e6 --out params/posterior_v1.json
"""
import argparse, copy, json, time

KEYMAP = {"w": ["w_pp_J_m2", "w_pw_J_m2"], "mu_pp": ["mu_pp"], "mu_pw": ["mu_pw"], "mur": ["mur_pp", "mur_pw"],
          "e": ["e_pp", "e_pw"]}


def etag(E):
    return f"{E / 1e9:g} GPa" if E >= 1e9 else f"{E / 1e6:g} MPa"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v0", default="params/posterior_v0.json")
    ap.add_argument("--version", required=True)
    ap.add_argument("--fits", nargs="+", required=True)
    ap.add_argument("--primary-E", type=float, default=1e6, help="the stiffness whose fit fills params.<name>")
    ap.add_argument("--kind", default="")
    ap.add_argument("--extra", default=None, help="json merged at the top level (coverage notes, doser, ladder)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    v0 = json.load(open(a.v0))
    out = copy.deepcopy(v0)
    out["version"] = a.version
    out["created_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out["made_by"] = "desktop-lpbf/analysis/dem-calibration/sim/make_posterior.py (from sim/calibrate.py fits)"
    out["kind"] = a.kind
    fits = [json.load(open(f)) for f in a.fits]
    calibrated = {}
    for fit in fits:
        pw, E = fit["powder"], fit["E_sim"]
        P = out["powders"][pw]
        cal = P.setdefault("calibration", {})
        q = fit["quantiles_5_25_50_75_95"]
        entry = {"E_sim_Pa": E, "targets": fit["targets"], "emulators": fit["emulators"], "mcmc": fit["mcmc"],
                 "map": fit["map"], "median": {k: v[2] for k, v in q.items()}, "quantiles_5_25_50_75_95": q,
                 "contraction": fit["contraction"], "corr_order": ["w", "mu_pp", "mu_pw", "mur", "e"], "corr": fit["corr"],
                 "posterior_predictive_5_50_95": fit["posterior_predictive_5_50_95"], "samples": fit["samples"],
                 "samples_note": "joint posterior samples; w_pw = w_pp, mur_pw = mur_pp, e_pw = e_pp in this design"}
        cal[f"E_{etag(E).replace(' ', '')}"] = entry
        calibrated.setdefault(pw, []).append(E)
        if abs(E - a.primary_E) < 1e-6 * E:
            for k, keys in KEYMAP.items():
                for key in keys:
                    prior = P["params"][key]
                    P["params"][key] = {"point": q[k][2], "lo": q[k][0], "hi": q[k][4], "dist": "posterior",
                                        "q25": q[k][1], "q75": q[k][3], "map": fit["map"][k],
                                        "label": f"calibrated (simulated, real-size DEM at E_sim = {etag(E)})",
                                        "basis": "median and 5-95 % credible interval of the posterior: GP emulators of "
                                                 "real-size 3D DEM over a 64-point Sobol design, MCMC against "
                                                 + ", ".join(fit["targets"]) + "; prior = v0 range",
                                        "prior_v0": {kk: prior[kk] for kk in ("point", "lo", "hi", "dist") if kk in prior}}
            P["params_E_sim_Pa"] = E
    for pw, P in out["powders"].items():
        if pw not in calibrated:
            P["calibration_status"] = "not calibrated in " + a.version + ": prior from v0 (no measured target yet)"
        else:
            P["calibration_status"] = f"calibrated at E_sim = {', '.join(etag(E) for E in sorted(calibrated[pw]))}"
    if a.extra:
        for k, v in json.load(open(a.extra)).items():
            out[k] = v
    json.dump(out, open(a.out, "w"), indent=1)
    print("wrote", a.out, {pw: [etag(E) for E in Es] for pw, Es in calibrated.items()})


if __name__ == "__main__":
    main()
