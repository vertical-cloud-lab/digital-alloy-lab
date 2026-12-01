"""Finite-temperature and elastic properties of selected phases through atomate2.

For each phase and potential this runs two atomate2 flows with jobflow's
`run_locally`:
  - `ForceFieldQhaMaker`: relax, equation of state, harmonic phonons at each
    volume, quasi-harmonic Gibbs energy, thermal expansion, bulk modulus, C_p;
  - `ElasticMaker`: strain-stress fit of the elastic tensor.
and stores a compact JSON per (phase, potential).

Usage:
  python a2_phase_properties.py MODEL --ref mp_reference.json --out-dir DIR
         --phases Al:mp-134 Al3Zr_D023:mp-395 ...  [--skip-elastic] [--skip-qha]
"""
import argparse
import json
import logging
import os
import pathlib
import sys
import time
import traceback
import warnings

warnings.filterwarnings("ignore")
logging.disable(logging.INFO)

import numpy as np  # noqa: E402
from jobflow import run_locally  # noqa: E402
from pymatgen.core import Lattice, Structure  # noqa: E402
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer  # noqa: E402

from atomate2.forcefields.flows.elastic import ElasticMaker  # noqa: E402
from atomate2.forcefields.flows.qha import ForceFieldQhaMaker  # noqa: E402
from atomate2.forcefields.jobs import ForceFieldRelaxMaker  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mlip_calculators import atomate2_spec, cache_atomate2_calculators  # noqa: E402


def last_output(responses, flow):
    """The output of the last job that ran in a (possibly dynamic) flow."""
    out = None
    for uuid in responses:
        for _idx, resp in sorted(responses[uuid].items()):
            out = resp.output if resp.output is not None else out
    return out


def find_output(responses, cls_name):
    for uuid in responses:
        for _idx, resp in sorted(responses[uuid].items()):
            if type(resp.output).__name__ == cls_name:
                return resp.output
    return None


def run_qha(structure, ff_name, calc_kwargs, workdir, t_max, min_length, frames, strain, tol_imag):
    maker = ForceFieldQhaMaker.from_force_field_name(
        ff_name,
        calculator_kwargs=calc_kwargs,
        min_length=min_length,
        number_of_frames=frames,
        linear_strain=(-strain, strain),
        t_max=t_max,
    )
    # atomate2 rejects a volume when any band frequency is below -1e-3 THz. The
    # acoustic modes at Gamma carry numerical noise of about -0.001 THz with a
    # float64 potential and -0.005 to -0.014 THz with a float32 one, so the
    # default rejects every volume. 0.05 THz still catches real instabilities.
    maker.phonon_maker.generate_frequencies_eigenvectors_kwargs = {
        **maker.phonon_maker.generate_frequencies_eigenvectors_kwargs,
        "tol_imaginary_modes": tol_imag,
    }
    flow = maker.make(structure)
    workdir.mkdir(parents=True, exist_ok=True)
    responses = run_locally(flow, create_folders=True, root_dir=str(workdir), ensure_success=True, log=False)
    doc = find_output(responses, "PhononQHADoc")
    return {
        "formula_units": doc.formula_units,
        "nsites": doc.nsites,
        "supercell_matrix": np.array(doc.supercell_matrix).tolist() if doc.supercell_matrix is not None else None,
        "temperatures_K": list(doc.temperatures),
        "gibbs_temperature": list(doc.gibbs_temperature) if doc.gibbs_temperature is not None else None,
        "volume_temperature": list(doc.volume_temperature) if doc.volume_temperature is not None else None,
        "thermal_expansion": list(doc.thermal_expansion) if doc.thermal_expansion is not None else None,
        "bulk_modulus_temperature": list(doc.bulk_modulus_temperature) if doc.bulk_modulus_temperature is not None else None,
        "heat_capacity_p_numerical": list(doc.heat_capacity_p_numerical) if doc.heat_capacity_p_numerical is not None else None,
        "bulk_modulus": doc.bulk_modulus,
        "volumes": list(doc.volumes),
        "free_energies": np.array(doc.free_energies).tolist(),
        "entropies": np.array(doc.entropies).tolist(),
        "heat_capacities": np.array(doc.heat_capacities).tolist(),
        "helmholtz_volume": np.array(doc.helmholtz_volume).tolist() if doc.helmholtz_volume is not None else None,
    }


def run_elastic(structure, ff_name, calc_kwargs, workdir):
    maker = ElasticMaker(
        bulk_relax_maker=ForceFieldRelaxMaker(
            force_field_name=ff_name, calculator_kwargs=calc_kwargs, relax_cell=True,
            steps=2000, relax_kwargs={"fmax": 1e-4},
        ),
        elastic_relax_maker=ForceFieldRelaxMaker(
            force_field_name=ff_name, calculator_kwargs=calc_kwargs, relax_cell=False,
            steps=2000, relax_kwargs={"fmax": 1e-4},
        ),
    )
    flow = maker.make(structure)
    workdir.mkdir(parents=True, exist_ok=True)
    responses = run_locally(flow, create_folders=True, root_dir=str(workdir), ensure_success=True, log=False)
    doc = find_output(responses, "ElasticDocument")
    return {
        "elastic_tensor_ieee_GPa": np.array(doc.elastic_tensor.ieee_format).round(2).tolist(),
        "elastic_tensor_raw_GPa": np.array(doc.elastic_tensor.raw).round(2).tolist(),
        "derived": json.loads(doc.derived_properties.model_dump_json()),
        "fitting_method": doc.fitting_method,
        "warnings": doc.warnings,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("--ref", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--phases", nargs="+", required=True, help="label:mp-id pairs")
    p.add_argument("--t-max", type=float, default=1000.0)
    p.add_argument("--min-length", type=float, default=12.0)
    p.add_argument("--frames", type=int, default=7)
    p.add_argument("--strain", type=float, default=0.04)
    p.add_argument("--tol-imag", type=float, default=0.05, help="THz; see run_qha")
    p.add_argument("--skip-elastic", action="store_true")
    p.add_argument("--skip-qha", action="store_true")
    args = p.parse_args()

    ref = {e["mp_id"]: e for e in json.load(open(args.ref))}
    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch = pathlib.Path(os.environ.get("A2_SCRATCH", "/tmp/explore/work/a2_scratch")) / "props" / args.model
    cache_atomate2_calculators()
    ff_name, calc_kwargs = atomate2_spec(args.model)

    for item in args.phases:
        label, mp_id = item.split(":")
        out = out_dir / f"{label}__{args.model}.json"
        result = json.loads(out.read_text()) if out.exists() else {"label": label, "mp_id": mp_id, "model": args.model}
        e = ref[mp_id]
        s = Structure(Lattice(e["lattice"]), e["species"], e["cart_coords"], coords_are_cartesian=True)
        s = SpacegroupAnalyzer(s, symprec=0.01).get_primitive_standard_structure()
        result["spacegroup"] = SpacegroupAnalyzer(s, symprec=0.01).get_space_group_symbol()
        result["formula"] = s.composition.reduced_formula
        for name, skip, fn in (
            ("qha", args.skip_qha, lambda: run_qha(s, ff_name, calc_kwargs, scratch / label / "qha", args.t_max, args.min_length, args.frames, args.strain, args.tol_imag)),
            ("elastic", args.skip_elastic, lambda: run_elastic(s, ff_name, calc_kwargs, scratch / label / "elastic")),
        ):
            if skip or (name in result and "error" not in result[name]):
                continue
            t0 = time.time()
            try:
                result[name] = fn()
            except Exception as exc:
                result[name] = {"error": f"{type(exc).__name__}: {exc}"[:500], "traceback": traceback.format_exc()[-1500:]}
            result[name]["seconds"] = round(time.time() - t0, 1)
            out.write_text(json.dumps(result))
            status = "ERROR " + result[name]["error"][:150] if "error" in result[name] else "ok"
            print(f"{label:14s} {args.model:14s} {name:8s} {result[name]['seconds']:7.1f}s {status}", flush=True)


if __name__ == "__main__":
    main()
