"""FDTD check of the plane-wave shielding of the conductive-filament walls: Meep, 1D (issue 551).

A plane wave crosses a 3 mm slab of conductive print at normal incidence; the transmitted flux with the slab over the
flux without it gives SE = -10 log10(T) from 100 MHz to 1 GHz. Units: 1 Meep length unit = 1 mm. The slab's
conductivity enters as D_conductivity = sigma a / (eps0 c eps_r), with eps_r = 1 as in shielding.py's sheet model
(the filament's own permittivity, ~3 for PLA, moves the answer by < 0.5 dB here). Resolution 10 cells/mm: the skin
depth stays above 1.2 mm for both filaments up to 1 GHz, so the slab is resolved. Electrifi is left out: its wall
SE is > 100 dB from 100 MHz up (model), where an FDTD transmission is noise and the openings decide anyway.

    python3 meep_check.py            # out/meep_check.json
"""
from __future__ import annotations

import json
import math
import pathlib
import time

import meep as mp
import numpy as np

import shielding as SH

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
A = 1e-3                    # m per Meep unit
RES = 10                    # cells per mm
T_MM = 3.0
F_LO, F_HI, NF = 1e8, 1e9, 37
DPML = 1600.0               # mm (half a wavelength at 94 MHz)
GAP = 150.0


def f_meep(f_hz):
    return f_hz * A / SH.C0


def run(sigma):
    mp.verbosity(0)
    fmin, fmax = f_meep(F_LO * 0.9), f_meep(F_HI * 1.1)
    fcen, df = (fmin + fmax) / 2, fmax - fmin
    Lz = 2 * DPML + 4 * GAP + T_MM
    src_z = -Lz / 2 + DPML + GAP / 2
    mon_z = T_MM / 2 + GAP
    geo = []
    if sigma > 0:
        sd = sigma * A / (SH.EPS0 * SH.C0)
        geo = [mp.Block(center=mp.Vector3(), size=mp.Vector3(mp.inf, mp.inf, T_MM),
                        material=mp.Medium(epsilon=1.0, D_conductivity=sd))]
    sim = mp.Simulation(cell_size=mp.Vector3(0, 0, Lz), resolution=RES, dimensions=1,
                        boundary_layers=[mp.PML(DPML)], geometry=geo,
                        sources=[mp.Source(mp.GaussianSource(fcen, fwidth=df), component=mp.Ex,
                                           center=mp.Vector3(0, 0, src_z))])
    fl = sim.add_flux(f_meep((F_LO + F_HI) / 2), f_meep(F_HI - F_LO), NF,
                      mp.FluxRegion(center=mp.Vector3(0, 0, mon_z)))
    sim.run(until_after_sources=mp.stop_when_fields_decayed(500, mp.Ex, mp.Vector3(0, 0, mon_z), 1e-8))
    freqs = np.array(mp.get_flux_freqs(fl)) * SH.C0 / A
    return freqs, np.array(mp.get_fluxes(fl))


def main():
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    f, p0 = run(0.0)
    print(f"normalization run {time.time() - t0:.0f} s", flush=True)
    res = dict(what="Meep 1D FDTD check of the plane-wave SE of 3 mm conductive-print walls (simulated vs model)",
               setup=f"normal incidence, slab {T_MM} mm, eps_r 1, resolution {RES} cells/mm, PML {DPML} mm, "
                     f"{F_LO / 1e6:.0f} MHz to {F_HI / 1e9:.0f} GHz",
               materials={})
    for key in ("pla_protopasta", "pla_graphene"):
        m = SH.MATERIALS[key]
        t1 = time.time()
        _, p1 = run(m["sigma"])
        se_fdtd = -10 * np.log10(np.maximum(p1 / p0, 1e-30))
        se_model = np.array([SH.se_sheet(x, m["sigma"], 1.0, m["t"], SH.ETA0) for x in f])
        res["materials"][key] = dict(sigma_S_per_m=m["sigma"], rho_ohm_cm=m.get("rho_ohm_cm"),
                                     f_Hz=[round(x) for x in f], SE_fdtd_dB_simulated=[round(x, 2) for x in se_fdtd],
                                     SE_sheet_dB_model=[round(x, 2) for x in se_model],
                                     max_abs_diff_dB=round(float(np.max(np.abs(se_fdtd - se_model))), 2),
                                     seconds=round(time.time() - t1, 1))
        print(key, f"FDTD {se_fdtd[0]:.2f}..{se_fdtd[-1]:.2f} dB, model {se_model[0]:.2f}..{se_model[-1]:.2f} dB, "
                   f"max diff {res['materials'][key]['max_abs_diff_dB']} dB ({time.time() - t1:.0f} s)", flush=True)
    (OUT / "meep_check.json").write_text(json.dumps(res, indent=1))
    print("wrote out/meep_check.json")


if __name__ == "__main__":
    main()
