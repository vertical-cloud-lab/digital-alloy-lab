"""Compare potential-relaxed energies with Materials Project DFT (PBE) values.

Inputs: the reference file from fetch_mp_optimade.py and one relax_<MODEL>.jsonl
per potential from a2_relax_benchmark.py.

For each potential:
  - formation energy per atom, referenced to that potential's own energy for the
    elemental structures MP has on its hull (fcc Al, hcp Zr, alpha-Mn, bcc Cr, ...);
  - energy above the potential's own convex hull (pymatgen PhaseDiagram);
  - errors against MP's `gga_gga+u` formation energy and hull distance;
  - which phases the potential and DFT disagree on being stable.

Usage: python analyze_formation_energies.py --ref mp_reference.json --relax-dir DIR -o results/
"""
import argparse
import collections
import glob
import json
import os
import pathlib

import numpy as np
from pymatgen.analysis.phase_diagram import PDEntry, PhaseDiagram
from pymatgen.core import Composition

STABLE_TOL = 1e-3  # eV/atom: on the hull
MAGNETIC = {"Mn", "Cr"}


def load(ref_path, relax_dir):
    ref = {e["mp_id"]: e for e in json.load(open(ref_path))}
    models = {}
    for path in sorted(glob.glob(os.path.join(relax_dir, "relax_*.jsonl"))):
        rows = [json.loads(line) for line in open(path) if line.strip()]
        if rows:
            models[rows[0]["model"]] = {r["mp_id"]: r for r in rows if "energy" in r}
    return ref, models


def analyse(ref, rows):
    """Return per-entry records for one potential."""
    comp = {}
    for mp_id, r in rows.items():
        species = ref[mp_id]["species"]
        comp[mp_id] = Composition(collections.Counter(species))
    # elemental chemical potentials: the potential's energy for MP's ground-state element
    mu = {}
    for mp_id, r in rows.items():
        e = ref[mp_id]
        gga = e["stability"].get("gga_gga+u", {})
        if len(comp[mp_id].elements) == 1 and (gga.get("energy_above_hull") or 0) < STABLE_TOL:
            mu[str(comp[mp_id].elements[0])] = r["energy_per_atom"]
    entries = {m: PDEntry(comp[m], rows[m]["energy"]) for m in rows}
    out = []
    systems = sorted({ref[m]["system"] for m in rows})
    hull_cache = {}
    for mp_id, r in rows.items():
        e = ref[mp_id]
        els = [str(x) for x in comp[mp_id].elements]
        if any(x not in mu for x in els):
            continue
        frac = comp[mp_id].fractional_composition
        ef = r["energy_per_atom"] - sum(frac[x] * mu[x] for x in els)
        key = "-".join(sorted(els))
        if key not in hull_cache:
            sub = [entries[m] for m in rows if set(str(x) for x in comp[m].elements) <= set(els)]
            hull_cache[key] = PhaseDiagram(sub)
        ehull = hull_cache[key].get_e_above_hull(entries[mp_id])
        gga = e["stability"].get("gga_gga+u", {})
        r2 = e["stability"].get("r2scan", {})
        out.append(
            {
                "mp_id": mp_id,
                "system": e["system"],
                "formula": r["formula"],
                "nsites": r["nsites"],
                "spacegroup_in": r.get("spacegroup_in"),
                "spacegroup_out": r.get("spacegroup_out"),
                "symmetry_changed": r.get("spacegroup_in") != r.get("spacegroup_out"),
                "n_steps": r.get("n_steps"),
                "converged": r.get("converged"),
                "volume_change_pct": 100 * (r["volume_out"] / r["volume_in"] - 1),
                "ef_model": ef,
                "ehull_model": ehull,
                "ef_pbe": gga.get("formation_energy_per_atom"),
                "ehull_pbe": gga.get("energy_above_hull"),
                "ef_r2scan": r2.get("formation_energy_per_atom"),
                "ehull_r2scan": r2.get("energy_above_hull"),
                "has_mn_cr": bool(MAGNETIC & set(els)),
                "nelements": len(els),
            }
        )
    return out, mu


def stats(records, key_model, key_ref, mask=lambda r: True):
    pairs = [(r[key_model], r[key_ref]) for r in records if r[key_ref] is not None and mask(r)]
    if not pairs:
        return None
    d = np.array([a - b for a, b in pairs])
    return {
        "n": len(d),
        "mae_meV": round(1000 * float(np.mean(np.abs(d))), 1),
        "rmse_meV": round(1000 * float(np.sqrt(np.mean(d**2))), 1),
        "bias_meV": round(1000 * float(np.mean(d)), 1),
        "max_abs_meV": round(1000 * float(np.max(np.abs(d))), 1),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ref", required=True)
    p.add_argument("--relax-dir", required=True)
    p.add_argument("-o", "--outdir", required=True)
    args = p.parse_args()
    ref, models = load(args.ref, args.relax_dir)
    outdir = pathlib.Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    summary = {}
    per_entry = {}
    for model, rows in models.items():
        records, mu = analyse(ref, rows)
        per_entry[model] = records
        compounds = [r for r in records if r["nelements"] > 1]
        stable_pbe = {r["mp_id"] for r in records if (r["ehull_pbe"] or 0) < STABLE_TOL}
        stable_model = {r["mp_id"] for r in records if r["ehull_model"] < STABLE_TOL}
        tp = len(stable_pbe & stable_model)
        summary[model] = {
            "n_relaxed": len(rows),
            "n_not_converged": sum(not r["converged"] for r in records),
            "n_symmetry_changed": sum(r["symmetry_changed"] for r in records),
            "elemental_reference_eV_per_atom": {k: round(v, 4) for k, v in sorted(mu.items())},
            "formation_energy_vs_pbe": {
                "all_compounds": stats(compounds, "ef_model", "ef_pbe"),
                "without_Mn_Cr": stats(compounds, "ef_model", "ef_pbe", lambda r: not r["has_mn_cr"]),
                "with_Mn_or_Cr": stats(compounds, "ef_model", "ef_pbe", lambda r: r["has_mn_cr"]),
                "Al-Zr": stats(compounds, "ef_model", "ef_pbe", lambda r: r["system"] == "Al-Zr"),
                "Al-Sc": stats(compounds, "ef_model", "ef_pbe", lambda r: r["system"] == "Al-Sc"),
                "Al-Mn": stats(compounds, "ef_model", "ef_pbe", lambda r: r["system"] == "Al-Mn"),
                "Al-Cr": stats(compounds, "ef_model", "ef_pbe", lambda r: r["system"] == "Al-Cr"),
            },
            "hull_distance_vs_pbe": {
                "all": stats(records, "ehull_model", "ehull_pbe"),
                "without_Mn_Cr": stats(records, "ehull_model", "ehull_pbe", lambda r: not r["has_mn_cr"]),
                "with_Mn_or_Cr": stats(records, "ehull_model", "ehull_pbe", lambda r: r["has_mn_cr"]),
            },
            "stable_phases": {
                "pbe": len(stable_pbe),
                "model": len(stable_model),
                "both": tp,
                "precision": round(tp / max(len(stable_model), 1), 2),
                "recall": round(tp / max(len(stable_pbe), 1), 2),
                "pbe_stable_missed_by_model": sorted(
                    f"{r['formula']} ({r['mp_id']}, +{1000 * r['ehull_model']:.0f} meV)"
                    for r in records
                    if r["mp_id"] in stable_pbe - stable_model
                ),
                "model_stable_not_pbe": sorted(
                    f"{r['formula']} ({r['mp_id']}, PBE +{1000 * (r['ehull_pbe'] or 0):.0f} meV)"
                    for r in records
                    if r["mp_id"] in stable_model - stable_pbe
                ),
            },
            # the same compounds the r2SCAN-against-PBE comparison uses, so the two are comparable
            "matched_r2scan_subset": {
                "vs_pbe": stats(compounds, "ef_model", "ef_pbe", lambda r: r["ef_r2scan"] is not None),
                "vs_r2scan": stats(compounds, "ef_model", "ef_r2scan"),
                "vs_pbe_with_Mn_or_Cr": stats(compounds, "ef_model", "ef_pbe", lambda r: r["ef_r2scan"] is not None and r["has_mn_cr"]),
            },
            "mean_abs_volume_change_pct": round(float(np.mean([abs(r["volume_change_pct"]) for r in records])), 2),
            "mean_volume_change_pct": round(float(np.mean([r["volume_change_pct"] for r in records])), 2),
        }
    # the DFT functional spread, for scale: r2SCAN against PBE on the same entries
    any_model = next(iter(per_entry.values()))
    compounds = [r for r in any_model if r["nelements"] > 1 and r["ef_r2scan"] is not None]
    summary["_r2SCAN_vs_PBE_formation_energy"] = {
        "all_compounds": stats(compounds, "ef_r2scan", "ef_pbe"),
        "without_Mn_Cr": stats(compounds, "ef_r2scan", "ef_pbe", lambda r: not r["has_mn_cr"]),
        "with_Mn_or_Cr": stats(compounds, "ef_r2scan", "ef_pbe", lambda r: r["has_mn_cr"]),
    }
    (outdir / "formation_energy_summary.json").write_text(json.dumps(summary, indent=1))
    (outdir / "formation_energy_per_entry.json").write_text(json.dumps(per_entry))

    # compact text table
    lines = ["model | n | Ef MAE all | no Mn/Cr | with Mn/Cr | Ehull MAE | stable P/R | sym changed | |dV| %"]
    for model, s in summary.items():
        if model.startswith("_"):
            continue
        f = s["formation_energy_vs_pbe"]
        lines.append(
            f"{model} | {f['all_compounds']['n']} | {f['all_compounds']['mae_meV']} | "
            f"{f['without_Mn_Cr']['mae_meV']} | {f['with_Mn_or_Cr']['mae_meV']} | "
            f"{s['hull_distance_vs_pbe']['all']['mae_meV']} | "
            f"{s['stable_phases']['precision']}/{s['stable_phases']['recall']} | "
            f"{s['n_symmetry_changed']} | {s['mean_abs_volume_change_pct']}"
        )
    r = summary["_r2SCAN_vs_PBE_formation_energy"]
    lines.append(f"r2SCAN vs PBE (DFT spread) | {r['all_compounds']['n']} | {r['all_compounds']['mae_meV']} | "
                 f"{r['without_Mn_Cr']['mae_meV']} | {r['with_Mn_or_Cr']['mae_meV']} | - | - | - | -")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
