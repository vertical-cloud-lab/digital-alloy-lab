"""Turn computed Al-Zr compound energies into CALPHAD parameters with ESPEI.

Input: a JSON table of formation data per phase, e.g.
  {"AL3ZR": {"site_ratios": [3, 1], "HM_FORM": -46990.0,              # J/mol of atoms
             "T": [300, 400, ...], "HM_FORM_T": [...], "SM_FORM_T": [...]},   # optional
   ...}
`HM_FORM` alone gives a temperature-independent parameter. With the optional
temperature series (from the quasi-harmonic runs) ESPEI also fits the entropy term.

ESPEI's parameter generation step is used (no MCMC): each line compound gets
G = a + b*T + (site-weighted SGTE91 reference energies).

Usage: python espei_alzr.py formation_table.json --out-tdb out.tdb --workdir DIR
"""
import argparse
import json
import pathlib
import warnings

warnings.filterwarnings("ignore")

from espei import run_espei


def dataset(phase, ratios, output, temps, values, comment):
    return {
        "components": ["AL", "ZR"],
        "phases": [phase],
        "solver": {
            "mode": "manual",
            "sublattice_site_ratios": ratios,
            "sublattice_configurations": [["AL", "ZR"]],
        },
        "conditions": {"P": 101325, "T": temps},
        "output": output,
        "values": [[[float(v)] for v in values]],
        "reference": comment,
        "comment": comment,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("table")
    p.add_argument("--out-tdb", required=True)
    p.add_argument("--workdir", required=True)
    p.add_argument("--label", default="computed")
    args = p.parse_args()

    table = json.load(open(args.table))
    work = pathlib.Path(args.workdir)
    data_dir = work / "input-data"
    data_dir.mkdir(parents=True, exist_ok=True)
    for old in data_dir.glob("*.json"):
        old.unlink()

    phases = {}
    for phase, d in table.items():
        ratios = d["site_ratios"]
        phases[phase] = {"sublattice_model": [["AL"], ["ZR"]], "sublattice_site_ratios": ratios}
        if "HM_FORM_T" in d:
            ds = dataset(phase, ratios, "HM_FORM", d["T"], d["HM_FORM_T"], args.label)
            (data_dir / f"{phase}-HM_FORM.json").write_text(json.dumps(ds, indent=1))
            ds = dataset(phase, ratios, "SM_FORM", d["T"], d["SM_FORM_T"], args.label)
            (data_dir / f"{phase}-SM_FORM.json").write_text(json.dumps(ds, indent=1))
        else:
            ds = dataset(phase, ratios, "HM_FORM", [298.15], [d["HM_FORM"]], args.label)
            (data_dir / f"{phase}-HM_FORM.json").write_text(json.dumps(ds, indent=1))
    (work / "phases.json").write_text(json.dumps({"components": ["AL", "ZR"], "phases": phases}, indent=1))

    settings = {
        "system": {"phase_models": str(work / "phases.json"), "datasets": str(data_dir)},
        "generate_parameters": {"excess_model": "linear", "ref_state": "SGTE91"},
        "output": {"output_db": args.out_tdb, "verbosity": 0},
    }
    dbf = run_espei(settings)
    print("phases:", sorted(dbf.phases))
    for row in sorted(dbf._parameters.all(), key=lambda r: r["phase_name"]):
        if row["parameter_type"] == "G":
            print(f"  {row['phase_name']:10s} G = {str(row['parameter'])[:150]}")


if __name__ == "__main__":
    main()
