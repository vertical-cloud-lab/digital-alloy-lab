"""Print the markdown tables of README.md from the result files.

Usage: python make_tables.py --results ../results > tables.md
"""
import argparse
import json
import pathlib

import numpy as np

J_PER_EV = 96485.332

# compound -> (label, Materials Project id, CALPHAD system key, CALPHAD phase, experiment in meV/atom or None)
KEY_COMPOUNDS = [
    ("Al3Zr, D0_23 (stable)", "mp-395", "AL-ZR", "AL3ZR", None),
    ("Al3Zr, L1_2 (metastable)", "mp-569775", "AL-ZR", "L12AL3ZR", None),
    ("Al2Zr", "mp-2772", "AL-ZR", "AL2ZR", None),
    ("Al3Sc, L1_2", "mp-2121", "AL-SC", "AL3SC", -451),
    ("Al12Mn", "mp-1104165", "AL-MN", "AL12MN", None),
    ("Al6Mn", "mp-173", "AL-MN", "AL6MN", None),
    ("Al11Mn4", "mp-2856", "AL-MN", "AL11MN4", None),
    ("Al45Cr7 (Al7Cr)", "mp-31019", "AL-CR", "AL13CR2", None),
    ("Mn2Zr, C15", "mp-2116", "MN-ZR", "MN2ZR", None),
    ("Cr2Zr, C15", "mp-903", "CR-ZR", None, -153),
]


def fmt(x, nd=0, sign=False):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def table(header, rows, align=None):
    align = align or ["---"] + ["---:"] * (len(header) - 1)
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(align) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results", required=True)
    args = p.parse_args()
    res = pathlib.Path(args.results)
    load = lambda name: json.load(open(res / name)) if (res / name).exists() else None

    summ = load("formation_energy_summary.json")
    per = load("formation_energy_per_entry.json")
    cal = load("calphad_reference.json")
    props = load("phase_properties.json")
    sol = load("solutes_summary.json")
    swap = load("calphad_with_computed_compounds.json")
    part = {p_.stem.replace("partitioning_", ""): json.load(open(p_)) for p_ in res.glob("partitioning_*.json")}

    if summ:
        models = sorted((m for m in summ if not m.startswith("_")), key=lambda m: summ[m]["formation_energy_vs_pbe"]["all_compounds"]["mae_meV"])
        print("### benchmark summary\n")
        rows = []
        for m in models:
            s = summ[m]; f = s["formation_energy_vs_pbe"]; sp = s["stable_phases"]
            rows.append([m, f["all_compounds"]["n"], f["all_compounds"]["mae_meV"], f["without_Mn_Cr"]["mae_meV"], f["with_Mn_or_Cr"]["mae_meV"],
                         f["all_compounds"]["max_abs_meV"], s["hull_distance_vs_pbe"]["all"]["mae_meV"], f"{sp['both']} of {sp['pbe']}", sp["model"] - sp["both"],
                         s["n_symmetry_changed"], s["mean_volume_change_pct"]])
        r = summ["_r2SCAN_vs_PBE_formation_energy"]
        rows.append(["r2SCAN against PBE (DFT against DFT)", r["all_compounds"]["n"], r["all_compounds"]["mae_meV"], r["without_Mn_Cr"]["mae_meV"], r["with_Mn_or_Cr"]["mae_meV"], r["all_compounds"]["max_abs_meV"], "", "", "", "", ""])
        print(table(["Potential", "Compounds", "MAE", "MAE, no Mn or Cr", "MAE, with Mn or Cr", "Largest error", "Hull-distance MAE", "PBE-stable phases found", "Extra phases called stable", "Symmetry changed", "Mean volume change, %"], rows))
        print()

    if per and cal:
        print("### key compounds, formation energy in meV/atom\n")
        models = sorted(per)
        any_model = per[models[0]]
        ref = {r["mp_id"]: r for r in any_model}
        rows = []
        for label, mp_id, sysk, phase, expt in KEY_COMPOUNDS:
            c = cal["formation_enthalpy_298K"].get(sysk, {}).get(phase) if phase else None
            row = [label, fmt(1000 * c["HM_eV_per_atom"]) if c and c.get("HM_eV_per_atom") is not None else "none",
                   fmt(expt) if expt is not None else "", fmt(1000 * ref[mp_id]["ef_pbe"]),
                   fmt(1000 * ref[mp_id]["ef_r2scan"]) if ref[mp_id]["ef_r2scan"] is not None else "n/a"]
            for m in models:
                ids = {r["mp_id"]: r for r in per[m]}
                row.append(fmt(1000 * ids[mp_id]["ef_model"]) if mp_id in ids else "n/a")
            rows.append(row)
        print(table(["Compound", "CALPHAD (MatCalc, 298 K)", "Experiment", "DFT PBE", "DFT r2SCAN"] + models, rows))
        print()
        print("### Al3Zr polymorphs, energy above D0_23 in meV/atom\n")
        rows = [["DFT PBE (Materials Project)", fmt(1000 * (ref["mp-569775"]["ef_pbe"] - ref["mp-395"]["ef_pbe"]), 1, True), fmt(1000 * (ref["mp-1065309"]["ef_pbe"] - ref["mp-395"]["ef_pbe"]), 1, True)],
                ["DFT r2SCAN (Materials Project)", fmt(1000 * (ref["mp-569775"]["ef_r2scan"] - ref["mp-395"]["ef_r2scan"]), 1, True), fmt(1000 * (ref["mp-1065309"]["ef_r2scan"] - ref["mp-395"]["ef_r2scan"]), 1, True)]]
        for m in models:
            ids = {r["mp_id"]: r for r in per[m]}
            rows.append([m, fmt(1000 * (ids["mp-569775"]["ef_model"] - ids["mp-395"]["ef_model"]), 1, True), fmt(1000 * (ids["mp-1065309"]["ef_model"] - ids["mp-395"]["ef_model"]), 1, True)])
        print(table(["Source", "L1_2", "D0_22"], rows))
        print()

    if props:
        print("### thermophysical at 300 K (quasi-harmonic)\n")
        rows = []
        for m, phases in props["thermophysical_300K"].items():
            for label, r in phases.items():
                rows.append([m, label, r["atoms_in_phonon_supercell"], fmt(r["volume_A3_per_atom_300K"], 2), fmt(r["volumetric_thermal_expansion_1e-6_per_K_300K"], 0),
                             fmt(r["bulk_modulus_GPa_300K"], 0), fmt(r["Cp_J_per_mol_atom_K_300K"], 1), fmt(r["S_J_per_mol_atom_K_300K"], 1)])
        print(table(["Potential", "Phase", "Supercell atoms", "V, A3/atom", "Thermal expansion, 1e-6/K", "B, GPa", "Cp, J/mol/K", "S, J/mol/K"], rows, ["---", "---"] + ["---:"] * 6))
        print()
        print("### formation quantities from QHA\n")
        rows = []
        for m, form in props["formation"].items():
            for label, f in form.items():
                t = f["T_K"]
                g = lambda arr, temp: float(np.interp(temp, t, arr))
                rows.append([m, label, fmt(f["dG_form_meV_per_atom"][0], 1), fmt(g(f["dH_form_J_per_mol_atom"], 300) / 1000, 2), fmt(g(f["dS_form_J_per_mol_atom_K"], 300), 2, True),
                             fmt(g(f["dS_form_J_per_mol_atom_K"], 900), 2, True), fmt(g(f["dG_form_meV_per_atom"], 900), 1)])
        print(table(["Potential", "Phase", "dG_f at 0 K incl. zero point, meV/atom", "dH_f at 300 K, kJ/mol", "dS_f at 300 K, J/mol/K", "dS_f at 900 K, J/mol/K", "dG_f at 900 K, meV/atom"], rows, ["---", "---"] + ["---:"] * 5))
        print()
        print("### L1_2 minus D0_23 Gibbs energy, meV/atom\n")
        temps = [0, 300, 600, 900]
        rows = [["CALPHAD (MatCalc)"] + [fmt(float(np.interp(tt, cal["Al3Zr_L12_minus_D023"]["T_K"], cal["Al3Zr_L12_minus_D023"]["dG_meV_per_atom"])), 1, True) if tt >= 300 else "" for tt in temps]]
        for m, d in props["Al3Zr_L12_minus_D023_meV_per_atom"].items():
            rows.append([m + ", quasi-harmonic"] + [fmt(float(np.interp(tt, d["T_K"], d["dG"])), 1, True) for tt in temps])
        print(table(["Source"] + [f"{tt} K" for tt in temps], rows))
        print()
        print("### elastic constants, GPa\n")
        rows = []
        for m, el in props["elastic"].items():
            for label, e in el.items():
                rows.append([m, label, fmt(e["C11"]), fmt(e["C12"]), fmt(e["C13"]), fmt(e["C33"]), fmt(e["C44"]), fmt(e["C66"]), fmt(e["K_VRH"]), fmt(e["G_VRH"])])
        print(table(["Potential", "Phase", "C11", "C12", "C13", "C33", "C44", "C66", "K", "G"], rows, ["---", "---"] + ["---:"] * 8))
        print()
        if props.get("failures"):
            print("failures:", json.dumps(props["failures"])[:1500], "\n")

    if sol:
        print("### impurity enthalpy in fcc Al, eV per solute atom\n")
        models = list(sol["dH_imp_eV"])
        els = ["Zr", "Sc", "Ti", "Hf", "Er", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", "Mg", "Si"]
        rows = [[el] + [fmt(sol["dH_imp_eV"][m].get(el), 2, True) for m in models] for el in els if any(el in sol["dH_imp_eV"][m] for m in models)]
        print(table(["Solute"] + models, rows))
        print()
        print("### dissolution energy against the precipitate, eV per solute atom\n")
        keys = []
        for m in sol["dissolution"]:
            for k in sol["dissolution"][m]:
                if k not in keys:
                    keys.append(k)
        rows = []
        for k in keys:
            first = next(sol["dissolution"][m][k] for m in sol["dissolution"] if k in sol["dissolution"][m])
            rows.append([k.replace(" | ", " against "), fmt(first["calphad_dH_eV"], 2), fmt(first["calphad_dS_over_k"], 1)] + [fmt(sol["dissolution"][m].get(k, {}).get("dE_sol_eV"), 2) for m in sol["dissolution"]])
        print(table(["Solute and precipitate", "CALPHAD solvus slope dH", "CALPHAD dS/k"] + list(sol["dissolution"]), rows))
        print()
        if sol.get("first_principles_solvus"):
            print("### solvus from energies and phonons\n")
            rows = []
            ckeys = {"Zr|Al3Zr_D023": "ZR|AL3ZR", "Zr|Al3Zr_L12": "ZR|L12AL3ZR", "Sc|Al3Sc_L12": "SC|AL3SC"}
            for m, r in sol["first_principles_solvus"].items():
                for k, v in r.items():
                    c = sol["calphad_solvus_fit"].get(ckeys.get(k, ""), {})
                    rows.append([m, k.replace("|", " against ").replace("_", " "), fmt(v["dE_eV"], 3), fmt(v["dS_vib_kB_at_900K"], 2, True), f"{100 * v['x_static_900K']:.2g}", f"{100 * v['x_with_vibrations_900K']:.2g}",
                                 f"{100 * c.get('x_at_900K', float('nan')):.2g}", f"{100 * v['x_with_vibrations_700K']:.2g}", f"{100 * c.get('x_at_700K', float('nan')):.2g}"])
            print(table(["Potential", "Solute and precipitate", "dE, eV", "dS_vib at 900 K, kB", "x at 900 K, energies only, at.%", "x at 900 K, with phonons, at.%", "CALPHAD x at 900 K, at.%", "x at 700 K, with phonons, at.%", "CALPHAD x at 700 K, at.%"], rows, ["---", "---"] + ["---:"] * 7))
            print()
            print("phase checks:", json.dumps(sol.get("solvus_phase_checks", {}))[:1200], "\n")

    if swap:
        print("### compound energies swapped into the assessed database\n")
        rows = []
        for name, r in swap.items():
            a = r["parameters_J_per_mol_atom"]
            d, l = r["solvus_D023"], r["solvus_L12"]
            rows.append([name, fmt(a["AL3ZR"]["a_J_per_mol_atom"] / 1000, 1), fmt(a["AL3ZR"]["b_J_per_mol_atom_K"], 1, True),
                         fmt((a["L12AL3ZR"]["a_J_per_mol_atom"] - a["AL3ZR"]["a_J_per_mol_atom"]) / 1000, 2, True),
                         f"{100 * d.get('x_at_900K', float('nan')):.2g}", f"{100 * l.get('x_at_900K', float('nan')):.2g}",
                         fmt(l.get("x_at_700K", float("nan")) / d.get("x_at_700K", float("nan")), 1) if d.get("x_at_700K") else "n/a",
                         fmt(r["first_liquid_at_Al3Zr_K"]) if r["first_liquid_at_Al3Zr_K"] else "above 2300"])
        print(table(["Compound energies from", "Al3Zr a, kJ/mol", "b, J/mol/K", "L1_2 above D0_23, kJ/mol", "Zr in Al at 900 K, stable, at.%", "metastable, at.%", "metastable/stable at 700 K", "Liquid first appears at Al3Zr, K"], rows))
        print()

    for m, d in part.items():
        print(f"### partitioning into L1_2 Al3Zr, {m}\n")
        rows = [[k.replace("_on_", " on the ") + " site", fmt(v["dE_partition_eV"], 2, True)] for k, v in d["sites"].items()]
        print(table(["Solute and site", "dE, eV"], rows))
        print()


if __name__ == "__main__":
    main()
