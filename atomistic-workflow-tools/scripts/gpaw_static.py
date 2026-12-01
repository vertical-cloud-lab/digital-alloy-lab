"""One static DFT (PBE) total-energy calculation with GPAW, plane-wave mode.

Runs in the GPAW environment, normally under mpiexec. Called by dft_al3zr_gap.py.
Usage: python gpaw_static.py structure.json ECUT_eV KPT_DENSITY out.json
"""
import json
import re
import sys
import time

from ase.io import read
from gpaw import GPAW, PW
from gpaw.mpi import world

path, ecut, kdens, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
atoms = read(path)
t0 = time.time()
atoms.calc = GPAW(
    mode=PW(ecut),
    xc="PBE",
    kpts={"density": kdens, "gamma": True},
    occupations={"name": "marzari-vanderbilt", "width": 0.1},
    convergence={"energy": 1e-6},
    txt=out.replace(".json", ".txt"),
)
energy = atoms.get_potential_energy()  # extrapolated to zero smearing
if world.rank == 0:
    # k-point counts are read back from GPAW's own text output
    log = open(out.replace(".json", ".txt")).read()

    def grab(pattern):
        m = re.search(pattern, log)
        return int(m.group(1)) if m else None

    json.dump(
        {
            "energy_eV": float(energy),
            "natoms": len(atoms),
            "energy_per_atom_eV": float(energy) / len(atoms),
            "formula": atoms.get_chemical_formula(),
            "ecut_eV": ecut,
            "kpt_density": kdens,
            "n_bz_kpts": grab(r"Number of BZ points:\s+(\d+)"),
            "n_irreducible_kpts": grab(r"Number of IBZ points:\s+(\d+)"),
            "seconds": round(time.time() - t0, 1),
            "mpi_processes": world.size,
        },
        open(out, "w"),
    )
