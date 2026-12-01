"""Replace the Al-Zr compound Gibbs energies in the MatCalc open database with
computed ones (through ESPEI) and see how the phase boundaries move.

For each source of formation energies (DFT-PBE from Materials Project, or a
universal potential) this:
  1. writes ESPEI datasets (HM_FORM, and SM_FORM where quasi-harmonic results exist);
  2. runs ESPEI parameter generation to get G = a + b*T per compound;
  3. swaps those parameters into a copy of the assessed database, leaving the
     liquid and solid-solution descriptions as assessed;
  4. recomputes the solvus of Zr in fcc Al (stable D0_23 and metastable L1_2) and
     the temperature at which liquid first appears at the Al3Zr composition.

Only the compound energies change, so this shows the sensitivity of the phase
boundaries to them. It is not a re-assessment: the solution phases were fitted
together with the original compound energies.

Usage: python calphad_with_computed_compounds.py mc_al_clean.tdb
           --per-entry formation_energy_per_entry.json [--finite-t phase_properties.json]
           --workdir DIR -o results/calphad_with_computed_compounds.json
"""
import argparse
import copy
import json
import pathlib
import subprocess
import sys
import warnings

warnings.filterwarnings("ignore")

import numpy as np
from pycalphad import Database, equilibrium
from pycalphad import variables as v
from symengine import Piecewise, Symbol
from tinydb import where

J_PER_EV = 96485.332
KB = 8.617333e-5

# CALPHAD phase name -> (Materials Project entry with that structure, formula-unit site ratios)
PHASES = {
    "AL3ZR": ("mp-395", [3, 1]),        # D0_23
    "L12AL3ZR": ("mp-569775", [3, 1]),  # L1_2 (metastable)
    "AL2ZR": ("mp-2772", [2, 1]),
    "AL3ZR2": ("mp-1482", [3, 2]),
    "ALZR": ("mp-11233", [1, 1]),
    "AL4ZR5": ("mp-570774", [4, 5]),
    "AL3ZR4": ("mp-12752", [3, 4]),
    "AL2ZR3": ("mp-13470", [2, 3]),
    "AL3ZR5": ("mp-16724", [3, 5]),
    "ALZR2": ("mp-2557", [1, 2]),
    "ALZR3": ("mp-1471", [1, 3]),
}
QHA_LABEL = {"AL3ZR": "Al3Zr_D023", "L12AL3ZR": "Al3Zr_L12"}


def first_branch(expr):
    """The expression of the first temperature range of a TDB parameter."""
    return expr.args[0] if isinstance(expr, Piecewise) else expr


def assessed_parameters(db):
    """a and b (J/mol of atoms) of G = a + b*T + refs for each Al-Zr compound in the database."""
    out = {}
    for phase in PHASES:
        for row in db._parameters.search((where("phase_name") == phase) & (where("parameter_type") == "G")):
            names = [sorted(str(s) for s in sub) for sub in row["constituent_array"]]
            if names == [["AL"], ["ZR"]]:
                expr = first_branch(row["parameter"])
                n = float(sum(db.phases[phase].sublattices))
                t = v.T
                rest = expr.subs({Symbol("GHSERAL"): 0, Symbol("GHSERZR"): 0})
                a = float(rest.subs({t: 0}))
                b = float(rest.subs({t: 1})) - a
                out[phase] = {"a_J_per_mol_atom": a / n, "b_J_per_mol_atom_K": b / n}
    return out


def swap(db, params):
    """Return a copy of db with the Al:Zr end-member of each compound replaced."""
    new = copy.deepcopy(db)
    for phase, ab in params.items():
        ratios = [float(r) for r in new.phases[phase].sublattices]
        n = sum(ratios)
        ids = []
        for row in new._parameters.search((where("phase_name") == phase) & (where("parameter_type") == "G")):
            names = [sorted(str(s) for s in sub) for sub in row["constituent_array"]]
            if names == [["AL"], ["ZR"]]:
                ids.append(row.doc_id)
        new._parameters.remove(doc_ids=ids)
        expr = n * (ab["a_J_per_mol_atom"] + ab["b_J_per_mol_atom_K"] * v.T) + ratios[0] * Symbol("GHSERAL") + ratios[1] * Symbol("GHSERZR")
        new.add_parameter("G", phase, [["AL"], ["ZR"]], 0, expr)
    return new


def solvus(db, precipitate, temps):
    """Zr dissolved in FCC_A1 in equilibrium with the precipitate, by direct minimization.

    Reliable down to a mole fraction of about 1e-7; below that the solver's
    composition tolerance takes over (the points stop following exp(-dH/kT)).
    """
    rows = []
    for t in temps:
        eq = equilibrium(db, ["AL", "ZR", "VA"], ["FCC_A1", precipitate], {v.X("ZR"): 0.02, v.T: float(t), v.P: 101325, v.N: 1})
        phases = [str(p) for p in np.asarray(eq.Phase).ravel()]
        xs = np.asarray(eq.X.sel(component="ZR")).ravel()
        got = {p: float(x) for p, x in zip(phases, xs) if p}
        if "FCC_A1" in got and precipitate in got and got["FCC_A1"] > 0:
            rows.append((float(t), got["FCC_A1"]))
    return rows


def shifted_solvus(assessed_points, old, new):
    """Solvus after changing only the compound's Gibbs energy, in the dilute limit.

    With the solution phase unchanged and Henry's law holding, a change dG (per
    mole of atoms) in the Gibbs energy of Al3Zr multiplies the solubility by
    exp(4 dG / RT): four atoms of compound per Zr atom dissolved.
    """
    out = []
    for t, x in assessed_points:
        dg = (new["a_J_per_mol_atom"] - old["a_J_per_mol_atom"]) + (new["b_J_per_mol_atom_K"] - old["b_J_per_mol_atom_K"]) * t
        out.append((t, x * float(np.exp(4 * dg / (8.314462 * t)))))
    return out


def summarize(points):
    d = {round(t): x for t, x in points}
    inv_t = np.array([1 / t for t, _ in points])
    lnx = np.log([x for _, x in points])
    slope, intercept = np.polyfit(inv_t, lnx, 1)
    return {
        "points": points,
        "fit": {"dH_eV": round(float(-slope * KB), 4), "dS_over_k": round(float(intercept), 3)},
        "x_at_700K": d[700],
        "x_at_900K": d[900],
    }


def first_liquid(db, x_zr, temps, phases):
    """Lowest temperature on the grid at which LIQUID is present at composition x_zr."""
    eq = equilibrium(db, ["AL", "ZR", "VA"], phases, {v.X("ZR"): x_zr, v.T: temps, v.P: 101325, v.N: 1})
    ph = np.asarray(eq.Phase).reshape(len(temps), -1)
    for t, row in zip(temps, ph):
        if "LIQUID" in [str(p) for p in row]:
            return float(t)
    return None


def stable_compounds(db, temp, phases):
    """Compound phases present anywhere across the composition range at one temperature."""
    xs = np.linspace(0.02, 0.98, 49)
    eq = equilibrium(db, ["AL", "ZR", "VA"], phases, {v.X("ZR"): xs, v.T: temp, v.P: 101325, v.N: 1})
    found = sorted({str(p) for p in np.asarray(eq.Phase).ravel() if str(p)} - {"FCC_A1", "HCP_A3", "BCC_A2", "LIQUID"})
    return found


def run_espei(table, workdir, script_dir):
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "table.json").write_text(json.dumps(table, indent=1))
    tdb = workdir / "espei.tdb"
    subprocess.run(
        [sys.executable, str(script_dir / "espei_alzr.py"), str(workdir / "table.json"), "--out-tdb", str(tdb), "--workdir", str(workdir)],
        check=True, capture_output=True,
    )
    edb = Database(str(tdb))
    params = {}
    for phase, d in table.items():
        row = edb._parameters.search((where("phase_name") == phase) & (where("parameter_type") == "G"))[0]
        expr = first_branch(row["parameter"])
        rest = expr.subs({Symbol("GHSERAL"): 0, Symbol("GHSERZR"): 0})
        # ESPEI stores fitted values as functions VV0000...; substitute them
        subs = {Symbol(name): float(first_branch(val)) for name, val in edb.symbols.items() if name.startswith("VV")}
        rest = rest.subs(subs)
        a = float(rest.subs({v.T: 0}))
        b = float(rest.subs({v.T: 1})) - a
        n = sum(d["site_ratios"])
        params[phase] = {"a_J_per_mol_atom": a / n, "b_J_per_mol_atom_K": b / n}
    return params


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tdb")
    p.add_argument("--per-entry", required=True)
    p.add_argument("--finite-t")
    p.add_argument("--workdir", required=True)
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()

    db = Database(args.tdb)
    script_dir = pathlib.Path(__file__).resolve().parent
    per_entry = json.load(open(args.per_entry))
    finite = json.load(open(args.finite_t)) if args.finite_t else {}
    alzr_phases = ["LIQUID", "FCC_A1", "HCP_A3", "BCC_A2"] + [ph for ph in PHASES if ph != "L12AL3ZR"]

    sources = {}
    any_model = next(iter(per_entry.values()))
    by_id = {r["mp_id"]: r for r in any_model}
    sources["DFT-PBE (Materials Project)"] = {ph: {"site_ratios": r, "HM_FORM": by_id[m]["ef_pbe"] * J_PER_EV} for ph, (m, r) in PHASES.items()}
    for model, records in per_entry.items():
        ids = {r["mp_id"]: r for r in records}
        sources[f"{model}, 0 K"] = {ph: {"site_ratios": r, "HM_FORM": ids[m]["ef_model"] * J_PER_EV} for ph, (m, r) in PHASES.items()}
        form = finite.get("formation", {}).get(model, {})
        if all(lbl in form for lbl in QHA_LABEL.values()):
            table = copy.deepcopy(sources[f"{model}, 0 K"])
            for ph, lbl in QHA_LABEL.items():
                f = form[lbl]
                keep = [i for i, t in enumerate(f["T_K"]) if 300 <= t <= 900]
                table[ph].update(
                    T=[f["T_K"][i] for i in keep],
                    HM_FORM_T=[f["dH_form_J_per_mol_atom"][i] for i in keep],
                    SM_FORM_T=[f["dS_form_J_per_mol_atom_K"][i] for i in keep],
                )
            sources[f"{model}, with quasi-harmonic entropy for Al3Zr"] = table

    temps = np.arange(500, 931, 20)
    melt_grid = np.arange(1500, 2301, 10.0)
    results = {}

    assessed = assessed_parameters(db)
    base = {"AL3ZR": solvus(db, "AL3ZR", temps), "L12AL3ZR": solvus(db, "L12AL3ZR", temps)}

    def evaluate(name, database, params):
        r = {"parameters_J_per_mol_atom": params}
        for key, phase in (("solvus_D023", "AL3ZR"), ("solvus_L12", "L12AL3ZR")):
            r[key] = summarize(shifted_solvus(base[phase], assessed[phase], params[phase]))
            direct = dict((round(t), x) for t, x in solvus(database, phase, [700.0, 900.0]))
            r[key]["direct_minimization"] = {"x_at_700K": direct.get(700), "x_at_900K": direct.get(900)}
        r["first_liquid_at_Al3Zr_K"] = first_liquid(database, 0.25, melt_grid, alzr_phases)
        r["stable_compounds_800K"] = stable_compounds(database, 800.0, alzr_phases)
        results[name] = r
        s1, s2 = r["solvus_D023"], r["solvus_L12"]
        print(f"{name:62s} Al3Zr a={params['AL3ZR']['a_J_per_mol_atom'] / 1000:7.2f} b={params['AL3ZR']['b_J_per_mol_atom_K']:+.2f} | "
              f"x(900K) D023 {s1['x_at_900K']:.2e} (direct {s1['direct_minimization']['x_at_900K']:.2e}) L12 {s2['x_at_900K']:.2e} (direct {s2['direct_minimization']['x_at_900K']:.2e}) | "
              f"x(700K) D023 {s1['x_at_700K']:.2e} L12 {s2['x_at_700K']:.2e} | liquid at {r['first_liquid_at_Al3Zr_K']} K", flush=True)

    evaluate("MatCalc mc_al as assessed", db, assessed_parameters(db))
    for name, table in sources.items():
        params = run_espei(table, pathlib.Path(args.workdir) / name.replace(" ", "_").replace(",", "").replace("(", "").replace(")", ""), script_dir)
        evaluate(name, swap(db, params), params)

    # Offset variant: keep every assessed parameter, and describe the metastable L1_2
    # phase as the assessed D0_23 phase plus a computed L1_2 - D0_23 difference.
    offsets = {"DFT-PBE (Materials Project)": (by_id["mp-569775"]["ef_pbe"] - by_id["mp-395"]["ef_pbe"]) * J_PER_EV}
    for model, records in per_entry.items():
        ids = {r["mp_id"]: r for r in records}
        offsets[f"{model}, 0 K"] = (ids["mp-569775"]["ef_model"] - ids["mp-395"]["ef_model"]) * J_PER_EV
    for name, d_a in offsets.items():
        params = copy.deepcopy(assessed)
        params["L12AL3ZR"] = {
            "a_J_per_mol_atom": assessed["AL3ZR"]["a_J_per_mol_atom"] + d_a,
            "b_J_per_mol_atom_K": assessed["AL3ZR"]["b_J_per_mol_atom_K"],
        }
        evaluate(f"assessed D0_23 + L1_2 offset from {name}", swap(db, params), params)
    for model, d in finite.get("Al3Zr_L12_minus_D023_meV_per_atom", {}).items():
        t = np.array(d["T_K"]); dg = np.array(d["dG"]) * J_PER_EV / 1000.0
        keep = (t >= 300) & (t <= 900)
        slope, intercept = np.polyfit(t[keep], dg[keep], 1)  # dG = intercept + slope*T, J/mol of atoms
        params = copy.deepcopy(assessed)
        params["L12AL3ZR"] = {
            "a_J_per_mol_atom": assessed["AL3ZR"]["a_J_per_mol_atom"] + float(intercept),
            "b_J_per_mol_atom_K": assessed["AL3ZR"]["b_J_per_mol_atom_K"] + float(slope),
        }
        evaluate(f"assessed D0_23 + L1_2 offset from {model}, quasi-harmonic", swap(db, params), params)

    with open(args.output, "w") as fh:
        json.dump(results, fh, indent=1)


if __name__ == "__main__":
    main()
