"""Chamber overpressure from CuDED-1's exhaust train at the purge flows (issue 520).

The chamber is flow-purged: argon enters through the diffuser at Q and leaves through the exhaust port, the hose,
the spark arrestor, the HEPA unit and the check valve into the duct to the building exhaust. The chamber's pressure
over the room is the sum of the train's pressure drops at Q. The duct's far end is taken at room pressure (a
passive connection; a building exhaust that pulls lowers every number here by its suction). The result must stay
above zero (so air can't leak in), below the relief valve's setting, and tells how hard the chamber pushes on the
gloves and the door.

Run:  python custom-ded/cad/enclosure/exhaust_dp.py      # < 1 s; writes out/exhaust_dp.md and out/exhaust_dp.csv
"""
from __future__ import annotations

import csv
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"

# argon at 20 C and 101.325 kPa (NIST Chemistry WebBook, fluid properties, read 2026-12-17:
# https://webbook.nist.gov/cgi/fluid.cgi?ID=C7440371 isotherm at 20 C)
RHO = 1.6618       # kg/m3
MU = 22.307e-6     # Pa s
