"""Energy of L1_2 and D0_22 Al3Zr above D0_23 for each potential, from relax_*.jsonl files.

No elemental reference is needed: all three structures are Al3Zr.
Usage: python polymorph_gap.py relax_dir [relax_dir ...] -o results/al3zr_polymorph_gap.json
"""
import argparse
import glob
import json
import os

IDS = {"D0_23": "mp-395", "L1_2": "mp-569775", "D0_22": "mp-1065309"}

p = argparse.ArgumentParser()
p.add_argument("dirs", nargs="+")
p.add_argument("-o", "--output", required=True)
args = p.parse_args()
out = {}
for d in args.dirs:
    for path in sorted(glob.glob(os.path.join(d, "relax_*.jsonl"))):
        rows = {}
        for line in open(path):
            r = json.loads(line)
            if "energy_per_atom" in r:
                rows[r["mp_id"]] = r
        if not all(v in rows for v in IDS.values()):
            continue
        model = next(iter(rows.values()))["model"]
        e = {k: rows[v]["energy_per_atom"] for k, v in IDS.items()}
        out[model] = {
            "L1_2_minus_D0_23_meV_per_atom": round(1000 * (e["L1_2"] - e["D0_23"]), 1),
            "D0_22_minus_D0_23_meV_per_atom": round(1000 * (e["D0_22"] - e["D0_23"]), 1),
            "spacegroups_after_relaxation": {k: rows[v].get("spacegroup_out") for k, v in IDS.items()},
        }
json.dump(out, open(args.output, "w"), indent=1)
for m, v in sorted(out.items(), key=lambda kv: -kv[1]["L1_2_minus_D0_23_meV_per_atom"]):
    print(f"{m:18s} L1_2 {v['L1_2_minus_D0_23_meV_per_atom']:+6.1f}  D0_22 {v['D0_22_minus_D0_23_meV_per_atom']:+6.1f}  {v['spacegroups_after_relaxation']}")
