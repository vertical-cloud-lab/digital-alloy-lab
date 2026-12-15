#!/usr/bin/env python
"""Issue #323, task 5: run kawin's documented binary precipitation example (Al3Zr in Al, 450 C,
example 01_Binary_Precipitation in the kawin docs; parameters as in kawin/tests/test_precipitation.py)
to show the KWN precipitation solver works. Uses the Al-Zr TDB bundled with kawin (kawin.tests.databases).
Writes kawin_example_results.json next to this script.
"""
import json
import time
from pathlib import Path

import numpy as np
from kawin.precipitation import (MatrixParameters, PrecipitateModel, PrecipitateParameters, TemperatureParameters,
                                 VolumeParameter)
from kawin.tests.databases import ALZR_TDB
from kawin.thermo import BinaryThermodynamics

HERE = Path(__file__).resolve().parent


def main():
    therm = BinaryThermodynamics(ALZR_TDB, ["AL", "ZR"], ["FCC_A1", "AL3ZR"], drivingForceMethod="tangent")
    therm.setDiffusivity(lambda T: 0.0768 * np.exp(-242000 / (8.314 * T)), "FCC_A1")
    T = 450 + 273.15
    a = 0.405e-9
    matrix = MatrixParameters(["ZR"])
    matrix.initComposition = 4e-3
    matrix.volume.setVolume(a ** 3, VolumeParameter.ATOMIC_VOLUME, 4)
    matrix.nucleationSites.setNucleationDensity(grainSize=1, dislocationDensity=1e15)
    prec = PrecipitateParameters("AL3ZR")
    prec.gamma = 0.1
    prec.volume.setVolume(a ** 3, VolumeParameter.ATOMIC_VOLUME, 4)
    prec.nucleation.setNucleationType("dislocations")
    model = PrecipitateModel(matrix, [prec], therm, TemperatureParameters(T))
    t0 = time.time()
    model.solve(25 * 3600, verbose=False)
    dt = time.time() - t0
    d = model.data
    out = {"example": "kawin 01_Binary_Precipitation (Al3Zr, Al-0.4at%Zr, 450 C, 25 h)", "solve_s": round(dt, 1)}
    for key in ("time", "Ravg", "precipitateDensity", "volFrac"):
        try:
            arr = np.asarray(getattr(d, key)).squeeze()
            out[key + "_final"] = float(arr[-1])
        except Exception as e:  # attribute names differ between kawin versions
            out[key + "_final"] = "unavailable: %r" % e
    (HERE / "kawin_example_results.json").write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == "__main__":
    main()
