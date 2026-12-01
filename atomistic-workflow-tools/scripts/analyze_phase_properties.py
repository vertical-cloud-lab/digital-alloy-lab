"""Summarize the atomate2 QHA and elastic results for the key phases.

Reads the JSON files written by a2_phase_properties.py and produces:
  - thermophysical properties at 300 K per phase and potential;
  - formation Gibbs energy, enthalpy and entropy of Al3Zr (L1_2, D0_23, D0_22)
    and Al3Sc against temperature, from the quasi-harmonic Gibbs energies;
  - the L1_2 - D0_23 free-energy difference of Al3Zr against temperature;
  - elastic constants.

Usage: python analyze_phase_properties.py --props-dir DIR -o results/phase_properties.json
"""
import argparse
import glob
import json
import os

import numpy as np

EV_TO_J_PER_MOL = 96485.332
ELEMENTS_OF = {
    "Al3Zr_L12": {"Al": 3, "Zr": 1},
    "Al3Zr_D023": {"Al": 3, "Zr": 1},
    "Al3Zr_D022": {"Al": 3, "Zr": 1},
    "Al3Sc_L12": {"Al": 3, "Sc": 1},
    "Al3Sc_D022": {"Al": 3, "Sc": 1},
}


def atoms_per_formula_unit(q):
    """atomate2's QHA document reports volumes, Gibbs energies and heat capacities
    per formula unit, not per cell (D0_23 Al3Zr: 8 sites, 2 formula units)."""
    return q["nsites"] / q["formula_units"]


def per_atom_gibbs(d):
    """Quasi-harmonic G(T) in eV per atom, with its temperature grid."""
    q = d["qha"]
    g = np.array(q["gibbs_temperature"], dtype=float)
    t = np.array(q["temperatures_K"], dtype=float)[: len(g)]
    return t, g / atoms_per_formula_unit(q)


def at(t, y, temp):
    return float(np.interp(temp, t[: len(y)], np.asarray(y, dtype=float)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--props-dir", required=True)
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()

    data = {}
    for path in sorted(glob.glob(os.path.join(args.props_dir, "*.json"))):
        d = json.load(open(path))
        data.setdefault(d["model"], {})[d["label"]] = d

    out = {"thermophysical_300K": {}, "formation": {}, "Al3Zr_L12_minus_D023_meV_per_atom": {}, "elastic": {}, "failures": {}}
    for model, phases in data.items():
        thermo = {}
        for label, d in phases.items():
            q = d.get("qha", {})
            if "gibbs_temperature" not in q:
                out["failures"].setdefault(model, {})[label] = q.get("error", "no QHA result")
                continue
            t = np.array(q["temperatures_K"], dtype=float)
            n = atoms_per_formula_unit(q)
            v = np.array(q["volume_temperature"], dtype=float)
            thermo[label] = {
                "atoms_in_phonon_supercell": int(round(abs(np.linalg.det(np.array(q["supercell_matrix"]))) * q["nsites"])),
                "volume_A3_per_atom_0K": round(at(t, v, 0) / n, 4),
                "volume_A3_per_atom_300K": round(at(t, v, 300) / n, 4),
                "volumetric_thermal_expansion_1e-6_per_K_300K": round(1e6 * at(t, q["thermal_expansion"], 300), 2),
                "bulk_modulus_GPa_300K": round(at(t, q["bulk_modulus_temperature"], 300), 1),
                "Cp_J_per_mol_atom_K_300K": round(at(t, q["heat_capacity_p_numerical"], 300) / n, 2),
                "n_volumes": len(q["volumes"]),
                "seconds": q.get("seconds"),
            }
            tg, g = per_atom_gibbs(d)
            s = -np.gradient(g, tg) * EV_TO_J_PER_MOL  # J/(mol atom K)
            thermo[label]["S_J_per_mol_atom_K_300K"] = round(at(tg, s, 300), 2)
        out["thermophysical_300K"][model] = thermo

        form = {}
        for label, comp in ELEMENTS_OF.items():
            if label not in phases or "gibbs_temperature" not in phases[label].get("qha", {}):
                continue
            if any(el not in phases or "gibbs_temperature" not in phases[el].get("qha", {}) for el in comp):
                continue
            tg, g = per_atom_gibbs(phases[label])
            temps = np.arange(0, min(tg[-1], *(per_atom_gibbs(phases[el])[0][-1] for el in comp)) + 1, 50.0)
            natoms = sum(comp.values())
            g_c = np.interp(temps, tg, g)
            g_ref = sum(nel * np.interp(temps, *per_atom_gibbs(phases[el])) for el, nel in comp.items()) / natoms
            dg = g_c - g_ref  # eV/atom
            # finer grid for the derivative
            tf = np.arange(0, temps[-1] + 1, 10.0)
            dgf = np.interp(tf, tg, g) - sum(nel * np.interp(tf, *per_atom_gibbs(phases[el])) for el, nel in comp.items()) / natoms
            ds = -np.gradient(dgf, tf)  # eV/atom/K
            dh = dgf + tf * ds
            form[label] = {
                "T_K": temps.tolist(),
                "dG_form_meV_per_atom": (1000 * dg).round(2).tolist(),
                "dH_form_J_per_mol_atom": (np.interp(temps, tf, dh) * EV_TO_J_PER_MOL).round(1).tolist(),
                "dS_form_J_per_mol_atom_K": (np.interp(temps, tf, ds) * EV_TO_J_PER_MOL).round(3).tolist(),
            }
        out["formation"][model] = form
        ok = lambda lbl: lbl in phases and "gibbs_temperature" in phases[lbl].get("qha", {})
        if ok("Al3Zr_L12") and ok("Al3Zr_D023"):
            # both phases are Al3Zr, so the difference needs no elemental reference
            t1, g1 = per_atom_gibbs(phases["Al3Zr_L12"])
            t2, g2 = per_atom_gibbs(phases["Al3Zr_D023"])
            temps = np.arange(0, min(t1[-1], t2[-1]) + 1, 50.0)
            dg = 1000 * (np.interp(temps, t1, g1) - np.interp(temps, t2, g2))
            out["Al3Zr_L12_minus_D023_meV_per_atom"][model] = {"T_K": temps.tolist(), "dG": dg.round(2).tolist()}

        el = {}
        for label, d in phases.items():
            e = d.get("elastic", {})
            if "elastic_tensor_ieee_GPa" not in e:
                continue
            c = np.array(e["elastic_tensor_ieee_GPa"])
            el[label] = {
                "C11": c[0, 0], "C12": c[0, 1], "C13": c[0, 2], "C33": c[2, 2], "C44": c[3, 3], "C66": c[5, 5],
                "K_VRH": round(e["derived"]["k_vrh"], 1), "G_VRH": round(e["derived"]["g_vrh"], 1),
                "min_eigenvalue": round(float(np.linalg.eigvalsh(c).min()), 1),
            }
        out["elastic"][model] = el

    with open(args.output, "w") as fh:
        json.dump(out, fh, indent=1)

    for model in out["thermophysical_300K"]:
        print("==", model)
        for label, r in out["thermophysical_300K"][model].items():
            print(f"  {label:11s} V300={r['volume_A3_per_atom_300K']:.3f} A3/at  alphaV={r['volumetric_thermal_expansion_1e-6_per_K_300K']:6.1f}e-6/K  "
                  f"B={r['bulk_modulus_GPa_300K']:6.1f} GPa  Cp={r['Cp_J_per_mol_atom_K_300K']:.2f}  S={r['S_J_per_mol_atom_K_300K']:.2f} J/mol/K  sc={r['atoms_in_phonon_supercell']} atoms")
        for label, f in out["formation"].get(model, {}).items():
            i300 = f["T_K"].index(300.0) if 300.0 in f["T_K"] else 0
            print(f"  formation {label:11s} dG(0K)={f['dG_form_meV_per_atom'][0]:8.1f} meV/at  dH(300K)={f['dH_form_J_per_mol_atom'][i300] / 1000:7.2f} kJ/mol  "
                  f"dS(300K)={f['dS_form_J_per_mol_atom_K'][i300]:+.2f} J/mol/K  dG(900K)={np.interp(900, f['T_K'], f['dG_form_meV_per_atom']):8.1f}")
        d = out["Al3Zr_L12_minus_D023_meV_per_atom"].get(model)
        if d:
            print("  L12-D023 dG (meV/atom) at 0/300/600/900 K:", [round(float(np.interp(t, d["T_K"], d["dG"])), 1) for t in (0, 300, 600, 900)])
        for label, e in out["elastic"].get(model, {}).items():
            print(f"  elastic {label:11s} C11={e['C11']:6.1f} C12={e['C12']:6.1f} C13={e['C13']:6.1f} C33={e['C33']:6.1f} C44={e['C44']:6.1f} C66={e['C66']:6.1f} K={e['K_VRH']} G={e['G_VRH']}")
        for label, err in out["failures"].get(model, {}).items():
            print(f"  FAILED {label}: {err[:100]}")


if __name__ == "__main__":
    main()
