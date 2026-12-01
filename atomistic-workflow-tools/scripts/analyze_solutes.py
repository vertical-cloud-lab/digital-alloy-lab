"""Dilute solution energies and the solvus: potentials against assessed CALPHAD.

For each potential:
  dH_imp(X)            impurity enthalpy of one X in 107 Al, relative to the elements
  dE_sol(X | compound) energy to move one X from its equilibrium precipitate into
                       solution: dH_imp(X) - n * dH_f(compound), n atoms per X in it
The second is the 0 K counterpart of the slope of ln x against 1/T on the solvus,
which calphad_reference.py fitted from the MatCalc open database.

Usage: python analyze_solutes.py --solutes-dir DIR --per-entry formation_energy_per_entry.json
           --calphad calphad_reference.json [--solvus-dir DIR] -o results/solutes_summary.json
"""
import argparse
import glob
import json
import os

import numpy as np

# solute -> (precipitate label, Materials Project id, atoms per solute atom, CALPHAD solvus key)
PRECIPITATE = {
    "Zr": ("Al3Zr (D0_23)", "mp-395", 4.0, "ZR|AL3ZR"),
    "Sc": ("Al3Sc (L1_2)", "mp-2121", 4.0, "SC|AL3SC"),
    "Mn": ("Al6Mn", "mp-173", 7.0, "MN|AL6MN"),
    "Cr": ("Al45Cr7", "mp-31019", 52.0 / 7.0, "CR|AL13CR2"),
}
METASTABLE = {"Zr": ("Al3Zr (L1_2)", "mp-569775", 4.0, "ZR|L12AL3ZR")}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--solutes-dir", required=True)
    p.add_argument("--per-entry", required=True)
    p.add_argument("--calphad", required=True)
    p.add_argument("--solvus-dir")
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()

    per_entry = json.load(open(args.per_entry))
    calphad = json.load(open(args.calphad))
    out = {"dH_imp_eV": {}, "dissolution": {}, "calphad_solvus_fit": {}, "first_principles_solvus": {}}
    for key, d in calphad["solvus"].items():
        if d["fit"]:
            pts = [r for r in d["points"] if "x_fcc" in r]
            out["calphad_solvus_fit"][key] = {**d["fit"], "x_at_700K": float(np.exp(d["fit"]["dS_over_k"] - d["fit"]["dH_eV"] / (8.617333e-5 * 700))),
                                              "x_at_900K": float(np.exp(d["fit"]["dS_over_k"] - d["fit"]["dH_eV"] / (8.617333e-5 * 900)))}

    for path in sorted(glob.glob(os.path.join(args.solutes_dir, "solutes_*.json"))):
        d = json.load(open(path))
        model = d["model"]
        out["dH_imp_eV"][model] = {el: round(v["dH_imp_eV"], 3) for el, v in d["solutes"].items() if "dH_imp_eV" in v}
        out.setdefault("volume_change_A3", {})[model] = {el: round(v["volume_change_per_solute_A3"], 2) for el, v in d["solutes"].items() if "dH_imp_eV" in v}
        if model not in per_entry:
            continue
        ef = {r["mp_id"]: r for r in per_entry[model]}
        rows = {}
        for table in (PRECIPITATE, METASTABLE):
            for el, (label, mp_id, n, ckey) in table.items():
                if el not in out["dH_imp_eV"][model] or mp_id not in ef:
                    continue
                de = out["dH_imp_eV"][model][el] - n * ef[mp_id]["ef_model"]
                de_pbe_cmpd = out["dH_imp_eV"][model][el] - n * ef[mp_id]["ef_pbe"]
                rows[f"{el} | {label}"] = {
                    "dE_sol_eV": round(de, 3),
                    "dE_sol_eV_with_PBE_compound_energy": round(de_pbe_cmpd, 3),
                    "calphad_dH_eV": out["calphad_solvus_fit"].get(ckey, {}).get("dH_eV"),
                    "calphad_dS_over_k": out["calphad_solvus_fit"].get(ckey, {}).get("dS_over_k"),
                }
        out["dissolution"][model] = rows

    if args.solvus_dir:
        for path in sorted(glob.glob(os.path.join(args.solvus_dir, "solvus_*.json"))):
            d = json.load(open(path))
            res = {}
            for key, s in d.get("solvus", {}).items():
                t = np.array(s["T_K"])
                def at(arr, temp):
                    return float(np.interp(temp, t, np.array(arr)))
                res[key] = {
                    "dE_eV": round(s["dE_eV_per_solute"], 3),
                    "dS_vib_kB_at_700K": round(at(s["dS_vib_kB_per_solute"], 700), 2),
                    "dS_vib_kB_at_900K": round(at(s["dS_vib_kB_per_solute"], 900), 2),
                    "x_static_700K": at(s["x_static"], 700), "x_static_900K": at(s["x_static"], 900),
                    "x_with_vibrations_700K": at(s["x_with_vibrations"], 700), "x_with_vibrations_900K": at(s["x_with_vibrations"], 900),
                }
            out["first_principles_solvus"][d["model"]] = res
            out.setdefault("solvus_phase_checks", {})[d["model"]] = {k: {"imaginary": v.get("has_imaginary_modes"), "seconds": v.get("seconds"), "error": v.get("error")} for k, v in d["phases"].items()}

    with open(args.output, "w") as fh:
        json.dump(out, fh, indent=1)

    models = list(out["dH_imp_eV"])
    els = sorted({el for m in models for el in out["dH_imp_eV"][m]})
    print("dH_imp (eV per solute):  " + "  ".join(f"{m:>13s}" for m in models))
    for el in els:
        print(f"  {el:3s}                  " + "  ".join(f"{out['dH_imp_eV'][m].get(el, float('nan')):13.3f}" for m in models))
    for m, rows in out["dissolution"].items():
        for k, r in rows.items():
            print(f"  {m:13s} {k:22s} dE_sol={r['dE_sol_eV']:+.3f} eV (with PBE compound {r['dE_sol_eV_with_PBE_compound_energy']:+.3f}) | CALPHAD dH={r['calphad_dH_eV']} dS/k={r['calphad_dS_over_k']}")
    for m, res in out["first_principles_solvus"].items():
        for k, r in res.items():
            print(f"  solvus {m:13s} {k:18s} dE={r['dE_eV']:+.3f} dS_vib(900K)={r['dS_vib_kB_at_900K']:+.2f}kB x900 static={r['x_static_900K']:.2e} vib={r['x_with_vibrations_900K']:.2e}")
    for k, f in out["calphad_solvus_fit"].items():
        print(f"  CALPHAD {k:14s} dH={f['dH_eV']} dS/k={f['dS_over_k']} x700={f['x_at_700K']:.2e} x900={f['x_at_900K']:.2e}")


if __name__ == "__main__":
    main()
