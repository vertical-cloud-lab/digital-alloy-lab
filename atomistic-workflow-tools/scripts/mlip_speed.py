"""Time one energy+forces+stress evaluation per potential on rattled fcc Al cells.

Usage: python mlip_speed.py MODEL [MODEL ...] -o results/mlip_speed_<env>.json
Run each environment's models separately; peak memory is per process, so pass
one model per invocation to get a per-model figure.
"""
import argparse
import json
import resource
import time

import torch
from ase.build import bulk

from mlip_calculators import make_calculator

p = argparse.ArgumentParser()
p.add_argument("models", nargs="+")
p.add_argument("-o", "--output", required=True)
p.add_argument("--sizes", type=int, nargs="+", default=[2, 3, 4])
args = p.parse_args()

rows = []
for label in args.models:
    t0 = time.time()
    try:
        calc = make_calculator(label)
    except Exception as exc:  # report and move on: a missing checkpoint is a finding too
        rows.append({"model": label, "error": f"{type(exc).__name__}: {exc}"[:300]})
        print(rows[-1], flush=True)
        continue
    load_s = time.time() - t0
    for n in args.sizes:
        atoms = bulk("Al", "fcc", a=4.04, cubic=True).repeat((n, n, n))
        atoms.rattle(0.05, seed=0)
        atoms.calc = calc
        try:
            atoms.get_potential_energy()  # warm-up (graph building, JIT)
            atoms.rattle(0.01, seed=1)
            t1 = time.time()
            e = atoms.get_potential_energy()
            atoms.get_forces()
            atoms.get_stress()
            dt = time.time() - t1
        except Exception as exc:
            rows.append({"model": label, "natoms": len(atoms), "error": f"{type(exc).__name__}: {exc}"[:300]})
            print(rows[-1], flush=True)
            continue
        rows.append(
            {
                "model": label,
                "natoms": len(atoms),
                "seconds_per_eval": round(dt, 3),
                "ms_per_atom": round(1000 * dt / len(atoms), 2),
                "energy_per_atom_eV": round(e / len(atoms), 4),
                "load_seconds": round(load_s, 1),
                "peak_rss_GB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2),
                "torch_threads": torch.get_num_threads(),
            }
        )
        print(rows[-1], flush=True)
with open(args.output, "w") as fh:
    json.dump(rows, fh, indent=1)
