"""Re-run PR 355's DEM (LAMMPS) with another powder density, without touching PR 355's files.

Two kinds of case: the hopper slice (hopper_dem.py) and the spreading strip at real particle size (spread_dem.py).
It imports desktop-lpbf/analysis/powder/deposit/{dem,hopper_dem,spread_dem,motor_mujoco}.py as they are and changes,
in memory only:

  dem.RHO          the particle density (316L: 7,900 kg/m3 against AlSi10Mg's 2,680)
  dem.eta0         x sqrt(2680 / rho): LAMMPS's viscoelastic damping force is eta0 * a * m_eff * v, so the damping ratio
                   goes as eta0 * R^2 * sqrt(rho / E); scaling eta0 holds the restitution at the calibrated ~0.6
  motor_mujoco.GEOM[hopper]["powder_full"]   x rho / 2680: the same hopper volume at the same packing weighs more,
                   which lowers the arm's modes (the walls' motion in the hopper DEM comes from this MuJoCo model)
  dem.OUT, dem.WORK    scratch folders under /tmp/cfg-powder, so nothing lands in PR 355's committed output folder
  dem.timestep     x --dt-scale (0.5 = the time-step check)

The work of adhesion stays at the base lot's 1 mJ/m2 unless the case name overrides it (__gamma_w=...), so a run
changes the density and nothing else. The seeds are the ones PR 355's scripts fix. Hopper: diameters 21, packing 4,
refill 1000 + chunk number, refill diameters 91. Spread: diameters 17, packing 8, floor bumps 1.

    python powder_rerun_dem.py --case "t3_off__l=6__t_end=0.4__z_top=0.007" --rho 7900 --label 316L
    python powder_rerun_dem.py --case "t3_off__l=6__t_end=0.4__z_top=0.007" --rho 7900 --label 316L_dt0.5 --dt-scale 0.5
    python powder_rerun_dem.py --kind spread --case cord_g40 --rho 7900 --label 316L

One core, well under 2 GB. Results: analysis/out/configurations/powder/dem/<kind>_<label>__<case>.json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent                    # .../fast-track/analysis/configurations
FT = HERE.parents[1]
DEPOSIT = FT.parent / "analysis" / "powder" / "deposit"           # PR 355's scripts
RES = FT / "analysis" / "out" / "configurations" / "powder" / "dem"
SCRATCH = pathlib.Path(os.environ.get("CFG_POWDER_SCRATCH", "/tmp/cfg-powder"))
RHO_BASE = 2680.0
SRC = ("desktop-lpbf/analysis/powder/deposit/{dem,hopper_dem,spread_dem,motor_mujoco}.py, run through "
       "fast-track/analysis/configurations/powder_rerun_dem.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["hopper", "spread"], default="hopper")
    ap.add_argument("--case", required=True)
    ap.add_argument("--rho", type=float, default=7900.0)
    ap.add_argument("--label", default="316L")
    ap.add_argument("--dt-scale", type=float, default=1.0)
    ap.add_argument("--timeout", type=float, default=None, help="seconds; LAMMPS is killed after this")
    a = ap.parse_args()

    os.environ["DEPOSIT_WORK"] = str(SCRATCH / "work" / a.label)
    sys.path.insert(0, str(DEPOSIT))
    import dem
    import motor_mujoco as mm

    k = a.rho / RHO_BASE
    dem.RHO = a.rho
    dem.OUT = str(SCRATCH / "out" / a.label)
    dem.WORK = str(SCRATCH / "work" / a.label)
    os.makedirs(dem.OUT, exist_ok=True)
    eta0_base = dem.eta0
    dem.eta0 = lambda E, l=1.0: eta0_base(E, l) / math.sqrt(k)
    ts_base = dem.timestep
    dem.timestep = lambda E, l=1.0, frac=0.15: ts_base(E, l, frac) * a.dt_scale
    for h in mm.GEOM.values():
        h["powder_full"] = h["powder_full"] * k

    common = dict(material_label=a.label, rho_kg_m3=a.rho, eta0_scale=1 / math.sqrt(k), dt_scale=a.dt_scale,
                  source_scripts=SRC)
    RES.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if a.kind == "hopper":
        import hopper_dem
        cdir, meta = hopper_dem.setup(a.case)
        print("hopper", a.case, "label", a.label, "rho", a.rho, "n0", meta["n0"], "dt", meta["dt"], flush=True)
        try:
            rc, wall = dem.run_lammps(cdir, np_=1, timeout=a.timeout)
        except Exception as e:                                     # timeout: post-process what was written
            rc, wall = -9, time.time() - t0
            print("LAMMPS stopped:", type(e).__name__, flush=True)
        res = hopper_dem.post(a.case, figure=False)
        res.update(common, dt_s=meta["dt"], n0=meta["n0"], lammps_returncode=rc, wall_min=wall / 60,
                   powder_full_kg=mm.GEOM[meta["hopper"]]["powder_full"], motor_info=meta.get("motor_info"),
                   seeds=dict(diameters=21, packing=4, refill="1000 + chunk number", refill_diameters=91))
        # keep the JSON small: the discharge against time and the last height profile
        s = res.pop("series", {})
        res["series"] = dict(tf=s.get("tf"), discharged_mg_per_mm=s.get("discharged_mg_per_mm"),
                             pile_mg_per_mm=s.get("pile_mg_per_mm"), prof_x_mm=s.get("prof_x_mm"),
                             prof_last_mm=(s.get("prof_mm") or [None])[-1],
                             prof_last_t=(s.get("prof_t") or [None])[-1])
        out = RES / f"hopper_{a.label}__{hopper_dem.tag(a.case)}.json"
    else:
        import spread_dem
        cdir, meta = spread_dem.setup(a.case)
        print("spread", a.case, "label", a.label, "rho", a.rho, "n_powder", meta["n_powder"], "dt", meta["dt"],
              "steps", meta["n_spread"], flush=True)
        rc, wall = dem.run_lammps(cdir, np_=1, timeout=a.timeout)
        res = spread_dem.post(a.case)
        res.update(common, dt_s=meta["dt"], lammps_returncode=rc, wall_min=wall / 60,
                   blade_speed_mm_s=spread_dem.V * 1e3, travel_mm=spread_dem.TRAVEL * 1e3,
                   strip_width_mm=spread_dem.W * 1e3, seeds=dict(diameters=17, packing=8, floor_bumps=1))
        out = RES / f"spread_{a.label}__{spread_dem.tag(a.case)}.json"
    with open(out, "w") as f:
        json.dump(res, f, indent=1, default=float)
    print("wall min %.2f rc %s -> %s" % (wall / 60, rc, out), flush=True)
    print({kk: v for kk, v in res.items() if kk not in ("series", "motor_info", "profile_um")}, flush=True)


if __name__ == "__main__":
    main()
