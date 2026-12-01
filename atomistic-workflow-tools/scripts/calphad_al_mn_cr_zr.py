"""Equilibrium and Scheil calculations for an Al-Mn-Cr-Zr alloy with pycalphad
and the MatCalc open aluminium database (mc_al), to check that the open route
works for the quaternary and to time it.

Default composition: Al-5Mn-0.8Cr-0.6Zr in wt.%, in the range of the Al-Mn-Cr-Zr
alloys developed for laser powder bed fusion.

Usage: python calphad_al_mn_cr_zr.py mc_al_clean.tdb -o results/calphad_al_mn_cr_zr.json
"""
import argparse
import json
import time
import warnings

warnings.filterwarnings("ignore")

import numpy as np
from pycalphad import Database, equilibrium
from pycalphad import variables as v

MASS = {"AL": 26.9815, "MN": 54.938, "CR": 51.996, "ZR": 91.224}


def mole_fractions(wt):
    wt = dict(wt)
    wt["AL"] = 100 - sum(wt.values())
    mol = {el: w / MASS[el] for el, w in wt.items()}
    tot = sum(mol.values())
    return {el: m / tot for el, m in mol.items()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tdb")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--wt", nargs="+", default=["MN=5", "CR=0.8", "ZR=0.6"])
    p.add_argument("--skip-scheil", action="store_true")
    args = p.parse_args()

    wt = {kv.split("=")[0].upper(): float(kv.split("=")[1]) for kv in args.wt}
    x = mole_fractions(wt)
    db = Database(args.tdb)
    comps = ["AL", "MN", "CR", "ZR", "VA"]
    # phases that can be built from these components: every sublattice holds at least one of them
    phases = sorted(
        name for name, ph in db.phases.items()
        if all({str(sp) for sp in sub} & set(comps) for sub in ph.constituents)
    )
    out = {"composition_wt_pct": wt, "composition_mole_fraction": x, "n_candidate_phases": len(phases), "candidate_phases": phases}
    print("mole fractions", {k: round(val, 5) for k, val in x.items()}, "| candidate phases:", len(phases), flush=True)

    conds = {v.X("MN"): x["MN"], v.X("CR"): x["CR"], v.X("ZR"): x["ZR"], v.P: 101325, v.N: 1}
    temps = np.arange(500, 1301, 25.0)
    t0 = time.time()
    eq = equilibrium(db, comps, phases, {**conds, v.T: temps})
    dt = time.time() - t0
    rows = []
    for i, t in enumerate(temps):
        names = [str(n) for n in np.asarray(eq.Phase.isel(T=i)).ravel()]
        fracs = np.asarray(eq.NP.isel(T=i)).ravel()
        rows.append({"T_K": float(t), "phases": {n: round(float(f), 5) for n, f in zip(names, fracs) if n}})
    out["equilibrium"] = {"seconds_total": round(dt, 1), "seconds_per_point": round(dt / len(temps), 2), "points": rows}
    print(f"equilibrium: {len(temps)} temperatures in {dt:.1f} s ({dt / len(temps):.2f} s per point)", flush=True)
    for r in rows:
        if r["T_K"] in (500, 600, 700, 800, 900, 925, 950, 1000, 1100, 1200):
            print(f"  {r['T_K']:6.0f} K  " + "  ".join(f"{k}:{val:.4f}" for k, val in sorted(r["phases"].items(), key=lambda kv: -kv[1])), flush=True)
    liquidus = next((r["T_K"] for r in rows if set(r["phases"]) == {"LIQUID"}), None)
    solidus = max((r["T_K"] for r in rows if "LIQUID" not in r["phases"]), default=None)
    out["equilibrium"]["liquidus_K_on_25K_grid"] = liquidus
    out["equilibrium"]["solidus_K_on_25K_grid"] = solidus

    if not args.skip_scheil:
        from scheil import simulate_scheil_solidification

        t0 = time.time()
        try:
            sol = simulate_scheil_solidification(
                db, comps, phases,
                {v.X("MN"): x["MN"], v.X("CR"): x["CR"], v.X("ZR"): x["ZR"]},
                start_temperature=(liquidus or 1300.0) + 10, step_temperature=2.0, verbose=False,
            )
            dt = time.time() - t0
            fs = np.array(sol.fraction_solid)
            ts = np.array(sol.temperatures)
            amounts = {ph: float(np.sum(a)) for ph, a in sol.phase_amounts.items() if np.sum(a) > 1e-6}
            def t_at(f):
                idx = np.where(fs >= f)[0]
                return float(ts[idx[0]]) if len(idx) else None
            out["scheil"] = {
                "seconds": round(dt, 1), "n_steps": len(ts),
                "T_start_solidification_K": t_at(1e-4), "T_at_fs_0.5_K": t_at(0.5), "T_at_fs_0.9_K": t_at(0.9), "T_at_fs_0.99_K": t_at(0.99),
                "T_end_K": float(ts[-1]), "final_fraction_solid": float(fs[-1]),
                "phase_amounts": {k: round(val, 5) for k, val in sorted(amounts.items(), key=lambda kv: -kv[1])},
                "converged": bool(getattr(sol, "converged", True)),
            }
            print("scheil:", out["scheil"], flush=True)
        except Exception as exc:
            out["scheil"] = {"error": f"{type(exc).__name__}: {exc}"[:400], "seconds": round(time.time() - t0, 1)}
            print("scheil failed:", out["scheil"]["error"], flush=True)

    with open(args.output, "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
