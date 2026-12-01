"""CALPHAD reference values from the MatCalc open aluminium database (mc_al).

Computes, with pycalphad:
  1. formation enthalpy at 298.15 K of every binary compound phase in the
     Al-Zr, Al-Sc, Al-Mn, Al-Cr and Mn-Zr systems (J/mol of atoms, relative to SER);
  2. G(L1_2 Al3Zr) - G(D0_23 Al3Zr) against temperature;
  3. the solvus of Zr, Sc, Mn and Cr in fcc Al against each one's precipitate,
     with a fit ln x = dS/k - dH/kT.

The database is not redistributed here. Download mc_al_v2.035.tdb from
https://www.matcalc.at/index.php/databases/open-databases and clean it with
clean_matcalc_tdb.py first.

Usage: python calphad_reference.py mc_al_clean.tdb -o results/calphad_reference.json
"""
import argparse
import json
import warnings

warnings.filterwarnings("ignore")

import numpy as np
from pycalphad import Database, calculate, equilibrium
from pycalphad import variables as v

KB = 8.617333e-5  # eV/K
J_PER_EV = 96485.332


def constituents(db, phase):
    return [sorted(str(s) for s in sub) for sub in db.phases[phase].constituents]


def formation_enthalpies(db, a, b):
    """HM at 298.15 K of each phase that can hold both elements, at its lowest-energy point."""
    out = {}
    comps = [a, b, "VA"]
    for phase in sorted(db.phases):
        subl = constituents(db, phase)
        flat = {s for sub in subl for s in sub}
        if not ({a, b} <= flat):
            continue
        if phase in ("LIQUID", "FCC_A1", "BCC_A2", "HCP_A3", "CBCC_A12", "CUB_A13", "HCP_ZN", "SIGMA", "H_SIGMA"):
            continue
        try:
            res = calculate(db, comps, phase, T=298.15, P=101325, output="HM", pdens=2000)
            gm = calculate(db, comps, phase, T=298.15, P=101325, output="GM", pdens=2000)
        except Exception as exc:
            out[phase] = {"error": f"{type(exc).__name__}: {exc}"[:200]}
            continue
        g = np.asarray(gm.GM).ravel()
        h = np.asarray(res.HM).ravel()
        x = np.asarray(res.X).reshape(-1, len(res.component))
        names = [str(c) for c in res.component.values]
        # report each distinct composition the phase can take (end members and the minimum of G)
        i = int(np.nanargmin(g))
        out[phase] = {
            "sublattices": subl,
            "site_ratios": [float(s) for s in db.phases[phase].sublattices],
            "x_at_min_G": {n: round(float(x[i, k]), 4) for k, n in enumerate(names)},
            "HM_J_per_mol_atoms": round(float(h[i]), 1),
            "HM_eV_per_atom": round(float(h[i]) / J_PER_EV, 4),
            "GM_J_per_mol_atoms": round(float(g[i]), 1),
        }
    return out


def gibbs_of(db, comps, phase, temps):
    out = []
    for t in temps:
        gm = calculate(db, comps, phase, T=float(t), P=101325, output="GM", pdens=2000)
        g = np.asarray(gm.GM).ravel()
        x = np.asarray(gm.X).reshape(-1, len(gm.component))
        names = [str(c) for c in gm.component.values]
        out.append((float(np.nanmin(g)), {n: float(x[int(np.nanargmin(g)), k]) for k, n in enumerate(names)}))
    return out


def solvus(db, solute, precipitate, temps, x_total=0.02):
    """Mole fraction of solute in FCC_A1 in equilibrium with the precipitate."""
    comps = ["AL", solute, "VA"]
    rows = []
    for t in temps:
        try:
            eq = equilibrium(db, comps, ["FCC_A1", precipitate], {v.X(solute): x_total, v.T: float(t), v.P: 101325, v.N: 1})
        except Exception as exc:
            rows.append({"T": float(t), "error": f"{type(exc).__name__}: {exc}"[:200]})
            continue
        phases = [str(p) for p in np.asarray(eq.Phase).ravel()]
        xs = np.asarray(eq.X.sel(component=solute)).ravel()
        fr = np.asarray(eq.NP).ravel()
        got = {p: (float(xv), float(f)) for p, xv, f in zip(phases, xs, fr) if p}
        if "FCC_A1" in got and precipitate in got:
            rows.append({"T": float(t), "x_fcc": got["FCC_A1"][0], "x_ppt": got[precipitate][0], "frac_ppt": got[precipitate][1]})
        else:
            rows.append({"T": float(t), "phases": sorted(got)})
    good = [r for r in rows if "x_fcc" in r and r["x_fcc"] > 0]
    fit = None
    if len(good) >= 3:
        inv_t = np.array([1 / r["T"] for r in good])
        lnx = np.log([r["x_fcc"] for r in good])
        slope, intercept = np.polyfit(inv_t, lnx, 1)
        fit = {
            "dH_eV": round(float(-slope * KB), 4),
            "dS_over_k": round(float(intercept), 3),
            "T_range_K": [good[0]["T"], good[-1]["T"]],
            "form": "ln x = dS/k - dH/(k T)",
        }
    return {"points": rows, "fit": fit}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tdb")
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()
    db = Database(args.tdb)
    out = {"database": "MatCalc mc_al_v2.035 (open), cleaned for pycalphad", "formation_enthalpy_298K": {}}
    for a, b in (("AL", "ZR"), ("AL", "SC"), ("AL", "MN"), ("AL", "CR"), ("MN", "ZR"), ("CR", "ZR")):
        out["formation_enthalpy_298K"][f"{a}-{b}"] = formation_enthalpies(db, a, b)
        print(a, b, {k: v_.get("HM_eV_per_atom") for k, v_ in out["formation_enthalpy_298K"][f"{a}-{b}"].items()}, flush=True)

    temps = np.arange(300, 1001, 50)
    g_l12 = gibbs_of(db, ["AL", "ZR", "VA"], "L12AL3ZR", temps)
    g_d023 = gibbs_of(db, ["AL", "ZR", "VA"], "AL3ZR", temps)
    out["Al3Zr_L12_minus_D023"] = {
        "T_K": temps.tolist(),
        "dG_J_per_mol_atoms": [round(a[0] - b[0], 1) for a, b in zip(g_l12, g_d023)],
        "dG_meV_per_atom": [round(1000 * (a[0] - b[0]) / J_PER_EV, 2) for a, b in zip(g_l12, g_d023)],
        "x_L12": g_l12[0][1],
        "x_D023": g_d023[0][1],
    }
    print("L12-D023 dG meV/atom:", out["Al3Zr_L12_minus_D023"]["dG_meV_per_atom"], flush=True)

    st = np.arange(500, 931, 20)
    out["solvus"] = {}
    for solute, ppt in (("ZR", "AL3ZR"), ("ZR", "L12AL3ZR"), ("SC", "AL3SC"), ("MN", "AL6MN"), ("MN", "AL12MN"), ("CR", "AL13CR2")):
        res = solvus(db, solute, ppt, st)
        out["solvus"][f"{solute}|{ppt}"] = res
        pts = [r for r in res["points"] if "x_fcc" in r]
        print(solute, ppt, "fit:", res["fit"], "x(900K)~", next((f"{r['x_fcc']:.2e}" for r in pts if abs(r["T"] - 900) < 1), None), flush=True)
    with open(args.output, "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
