"""Relax reference structures with one universal potential through atomate2.

Each structure is one atomate2 `ForceFieldRelaxMaker` job (cell and positions,
FIRE, fmax 0.02 eV/A) run with jobflow's `run_locally`. One JSON line per
structure is appended to the output, so an interrupted run resumes where it
stopped.

Usage:
  python a2_relax_benchmark.py MODEL --ref mp_reference.json --out relax_MODEL.jsonl
         [--max-sites 60] [--systems Al-Zr Al ...] [--limit N]
"""
import argparse
import json
import logging
import os
import pathlib
import sys
import time
import warnings

warnings.filterwarnings("ignore")
logging.disable(logging.INFO)

from jobflow import run_locally  # noqa: E402
from pymatgen.core import Lattice, Structure  # noqa: E402
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer  # noqa: E402

from atomate2.forcefields.jobs import ForceFieldRelaxMaker  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mlip_calculators import atomate2_spec, cache_atomate2_calculators  # noqa: E402


def spacegroup(structure: Structure) -> str:
    try:
        sga = SpacegroupAnalyzer(structure, symprec=0.01)
        return f"{sga.get_space_group_symbol()} ({sga.get_space_group_number()})"
    except Exception:
        return "?"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("--ref", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--max-sites", type=int, default=60)
    p.add_argument("--systems", nargs="*")
    p.add_argument("--limit", type=int)
    p.add_argument("--fmax", type=float, default=0.02)
    p.add_argument("--steps", type=int, default=500)
    args = p.parse_args()

    entries = json.load(open(args.ref))
    entries = [e for e in entries if e["nsites"] <= args.max_sites]
    if args.systems:
        entries = [e for e in entries if e["system"] in args.systems]
    entries.sort(key=lambda e: e["nsites"])
    if args.limit:
        entries = entries[: args.limit]

    out = pathlib.Path(args.out)
    done = set()
    if out.exists():
        done = {json.loads(line)["mp_id"] for line in out.read_text().splitlines() if line.strip()}

    cache_atomate2_calculators()
    ff_name, calc_kwargs = atomate2_spec(args.model)
    maker = ForceFieldRelaxMaker(
        force_field_name=ff_name,
        calculator_kwargs=calc_kwargs,
        relax_cell=True,
        steps=args.steps,
        relax_kwargs={"fmax": args.fmax},
    )

    scratch = pathlib.Path(os.environ.get("A2_SCRATCH", "/tmp/explore/work/a2_scratch")) / args.model
    scratch.mkdir(parents=True, exist_ok=True)
    os.chdir(scratch)

    t_start = time.time()
    for i, e in enumerate(entries):
        if e["mp_id"] in done:
            continue
        structure = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
        row = {
            "mp_id": e["mp_id"],
            "model": args.model,
            "system": e["system"],
            "formula": structure.composition.reduced_formula,
            "nsites": len(structure),
            "spacegroup_in": spacegroup(structure),
            "volume_in": structure.volume,
        }
        t0 = time.time()
        try:
            job = maker.make(structure)
            responses = run_locally(job, create_folders=False, ensure_success=True, log=False)
            doc = responses[job.uuid][1].output
            final = doc.output.structure
            row.update(
                energy=float(doc.output.energy),
                energy_per_atom=float(doc.output.energy) / len(structure),
                n_steps=int(doc.output.n_steps),
                converged=bool(doc.is_force_converged),
                spacegroup_out=spacegroup(final),
                volume_out=final.volume,
                structure_out=final.as_dict(),
            )
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"[:400]
        row["seconds"] = round(time.time() - t0, 2)
        with out.open("a") as fh:
            # CHGNet attaches float32 magnetic moments to the structure
            fh.write(json.dumps(row, default=lambda o: o.item() if hasattr(o, "item") else str(o)) + "\n")
        print(
            f"[{i + 1}/{len(entries)}] {row['mp_id']:12s} {row['formula']:10s} n={row['nsites']:3d} "
            f"steps={row.get('n_steps', '-')} E/atom={row.get('energy_per_atom', float('nan')):.4f} "
            f"{row['seconds']:.1f}s {row.get('error', '')}",
            flush=True,
        )
    print(f"finished {args.model} in {time.time() - t_start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
