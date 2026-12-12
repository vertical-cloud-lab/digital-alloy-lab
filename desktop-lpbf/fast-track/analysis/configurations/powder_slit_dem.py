"""The Ø40 hopper's re-cut slit (issue 413): PR 355's hopper slice for the powders PR 355 and issue 388 did not run.

Issue 388 (desktop-lpbf/pareto/bed-recoater/sim/dem/hopper_fix.py) ran MK-08 re-cut to a 1.5 mm slit with 1.0 mm lips,
the stage parked and the vibrator left on, for the base AlSi10Mg lot only. This script runs the same LAMMPS slice
(desktop-lpbf/analysis/powder/deposit/{dem,hopper_dem,motor_mujoco}.py, imported as they are) through the whole dosing
sequence the control now runs: park, pulse the vibrator for t_off, brake, wait for the heap to choke the slit, then the
stroke at 40 mm/s with the vibrator off. It changes, in memory only:

  --rho         particle density (316L: 7,900 kg/m3). As powder_rerun_dem.py: eta0 x sqrt(2680 / rho), so the
                restitution holds at ~0.6, and motor_mujoco.GEOM[hopper]["powder_full"] x rho / 2680, so a hopper of
                316L weighs what it should and the arm's shake follows.
  --psd-scale   every particle diameter of the lot x s (D50, D_LO, D_HI): a finer (s < 1) or coarser (s > 1) lot of the
                same shape. The case's l should be 6 / s, so the coarse grains are the base run's size and the
                run's cost and the coarse-grained slit-to-grain ratio stay the base case's; what changes is the bulk
                cohesion (Gamma / d), which is what arching in a slot depends on (dem.py's coarse-graining note).
  --label       a name for the powder in the file names.

The work of adhesion stays at the base lot's 1 mJ/m2 unless the case overrides it (__gamma_w=...). Seeds are PR 355's
(diameters 21, packing 4, refill 1000 + chunk number, refill diameters 91). One core, well under 2 GB.

    export PYTHONPATH=/tmp/venv/lib/python3.14/site-packages     # LAMMPS's embedded Python needs numpy
    python powder_slit_dem.py --label 316L --rho 7900 \\
        --case "d40_12V__slit=0.0015__z_lip=0.001__l=6__t_end=0.65__z_top=0.007__t_off=0.11__t_stage=0.35"
    python powder_slit_dem.py --label AlSi10Mg_fine --psd-scale 0.8 \\
        --case "d40_12V__slit=0.0015__z_lip=0.001__l=7.5__t_end=0.65__z_top=0.007__t_off=0.11__t_stage=0.35"

Results: analysis/out/configurations/powder/dem/hopper_<label>__<case tag>.json and .png.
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
RES = pathlib.Path(os.environ.get("CFG_POWDER_RES", FT / "analysis" / "out" / "configurations" / "powder" / "dem"))
SCRATCH = pathlib.Path(os.environ.get("CFG_POWDER_SCRATCH", "/tmp/cfg-powder"))
RHO_BASE = 2680.0
BULK_BASE = 1.40         # g/cm3, apparent density of the base AlSi10Mg lot (PR 355's budget.py); other lots x rho
OVERFLOW_CM3 = 7.0 * 44.0 * 40.0 / 1e3   # the Ø40's overflow slot (budget.py BEDS["d40"]), the Ø25's too
SRC = ("desktop-lpbf/analysis/powder/deposit/{dem,hopper_dem,motor_mujoco}.py (PR 355), run through "
       "fast-track/analysis/configurations/powder_slit_dem.py (issue 413)")


def bond_number(rho, d50, gamma_w=1.0e-3):
    """granular Bond number of a D50 particle, as powder_table.py's bond(): JKR pull-off between two of them
    (1.5 pi Gamma R*, R* = d/4) over one's weight, 9 Gamma / (4 rho g d^2)."""
    return 9 * gamma_w / (4 * rho * 9.81 * d50 ** 2)


def layer_g(rho, plate_d_mm, layer_um=30.0, packing=0.5):
    """one layer's powder over a round plate (the configurations table's basis: packing 0.5)"""
    return packing * rho * 1e-6 * math.pi / 4 * plate_d_mm ** 2 * layer_um * 1e-3


def _overflow(per_g, layer_g_, rho, overflow_cm3, bulk_g_cm3):
    """what a stroke sends to the overflow (all but one layer's worth) and the layers that fill it"""
    over = max(per_g - layer_g_, 0.0)
    bulk = bulk_g_cm3 if bulk_g_cm3 else BULK_BASE * rho / RHO_BASE
    return over, (overflow_cm3 * bulk / over if over > 0 and overflow_cm3 else None)


def dose_budget(r, pulse_s, outlet_mm, plate_d_mm, full_g, stroke_s, layer_um=30.0, packing=0.5,
                layers_per_build=(250, 333), overflow_cm3=OVERFLOW_CM3, bulk_g_cm3=None):
    """One run's result (a JSON this script wrote) read as a stroke of the parked sequence at another pulse length.
    dose: what the curve let out from the vibrator's start to pulse_s (at most the run's own pulse), plus the run's
    spin-down and choke (brake to the stage's start); leak: the stroke's, the run's 0.3 s of it plus its last 0.1 s's
    rate (clipped at 0) over the rest of stroke_s (the stroke and the return, vibrator off); runon is that last part,
    which is near 0 if the slit has choked again by the end of the DEM's stroke. Grams over the outlet's
    length, layers' worth over a round plate; what fell out while the fill settled (before the pulse) is left out and
    given as fill_dribble_g. Overflow: all but one layer's worth goes over the plate into the overflow slot
    (overflow_cm3, at the lot's apparent density: 1.40 g/cm3 for AlSi10Mg, x rho / 2680 for another alloy).
    ft_checks.py's hopper check and powder_table.py both read the runs through this."""
    import numpy as np  # noqa: PLC0415
    ph = r["phases"]
    tf = np.array(r["series"]["tf"]) - ph.get("t_settle_s", 0.04)
    q = np.array(r["series"]["discharged_mg_per_mm"])
    at = lambda tt: float(np.interp(tt, tf, q))   # noqa: E731
    q0, t_off = at(0.0), ph["t_pulse_s"]
    pulse = at(min(pulse_s, t_off)) - q0
    choke = ph["out_by_stage_start_mg_per_mm"] - ph["out_by_brake_mg_per_mm"]
    sim = ph.get("out_during_stroke_mg_per_mm", 0.0)
    rate = max(ph.get("stroke_rate_last_0.1s_mg_mm_s", 0.0), 0.0)
    rest = rate * max(stroke_s - (ph["t_end_s"] - ph["t_stage_s"]), 0.0)
    lg = layer_g(r["rho_kg_m3"], plate_d_mm, layer_um, packing)
    dose = (pulse + choke) * outlet_mm * 1e-3
    leak = (sim + rest) * outlet_mm * 1e-3
    per = dose + leak
    over, fill = _overflow(per, lg, r["rho_kg_m3"], overflow_cm3, bulk_g_cm3)
    return dict(pulse_s=pulse_s, in_dem=pulse_s <= t_off + 1e-9, out_pulse_mg_per_mm=pulse,
                out_choke_mg_per_mm=choke, out_stroke_mg_per_mm=sim, stroke_rate_mg_mm_s=rate,
                dose_g=dose, leak_g=leak, per_stroke_g=per, layer_g=lg, layers=per / lg, leak_layers=leak / lg,
                runon_g=rest * outlet_mm * 1e-3, runon_layers=rest * outlet_mm * 1e-3 / lg,
                fill_dribble_g=q0 * outlet_mm * 1e-3, full_g=full_g,
                strokes_per_fill=int(full_g // per) if per > 0 else None,
                refills=[max(math.ceil(n * per / full_g) - 1, 0) for n in layers_per_build],
                overflow_g=over, layers_to_fill_overflow=fill)


def stroke_alone(r, outlet_mm, plate_d_mm, stroke_s, layer_um=30.0, packing=0.5, overflow_cm3=OVERFLOW_CM3,
                 bulk_g_cm3=None):
    """A run with the vibrator off throughout (case d40_off, no t_off) read as a stroke with no pulse, as the bench
    calibration's zero-pulse strokes weigh it: what ran out with the hopper parked and still, once the fill had
    settled (the run's t 0 to the stage's start; a lot that runs free keeps going until its heap chokes the slit, and
    between strokes the hopper sits parked for minutes), which the stroke then drags off, plus the stroke's own (the
    DEM's 0.3 s of it, then its last rate, clipped at 0, over the rest of stroke_s). parked_still_rate_mg_mm_s is the
    rate over the last 0.05 s before the stage starts: near 0 means the slit had choked or arched by then."""
    import numpy as np  # noqa: PLC0415
    ph = r["phases"]
    tf = np.array(r["series"]["tf"]) - ph.get("t_settle_s", 0.04)
    q = np.array(r["series"]["discharged_mg_per_mm"])
    at = lambda tt: float(np.interp(tt, tf, q))   # noqa: E731
    q0, ts = at(0.0), ph["t_stage_s"]
    parked = ph["out_by_stage_start_mg_per_mm"] - q0
    still_rate = (at(ts) - at(ts - 0.05)) / 0.05
    sim = ph.get("out_during_stroke_mg_per_mm", 0.0)
    rate = max(ph.get("stroke_rate_last_0.1s_mg_mm_s", 0.0), 0.0)
    rest = rate * max(stroke_s - (ph["t_end_s"] - ts), 0.0)
    lg = layer_g(r["rho_kg_m3"], plate_d_mm, layer_um, packing)
    parked_g = parked * outlet_mm * 1e-3
    stroke_g = (sim + rest) * outlet_mm * 1e-3
    per = parked_g + stroke_g
    over, fill = _overflow(per, lg, r["rho_kg_m3"], overflow_cm3, bulk_g_cm3)
    return dict(parked_g=parked_g, stroke_g=stroke_g, per_stroke_g=per, layers=per / lg, layer_g=lg,
                stroke_layers=stroke_g / lg, out_parked_mg_per_mm=parked, parked_still_rate_mg_mm_s=still_rate,
                out_stroke_mg_per_mm=sim, stroke_rate_mg_mm_s=rate, fill_dribble_g=q0 * outlet_mm * 1e-3,
                overflow_g=over, layers_to_fill_overflow=fill)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", required=True)
    ap.add_argument("--rho", type=float, default=RHO_BASE)
    ap.add_argument("--psd-scale", type=float, default=1.0)
    ap.add_argument("--label", required=True)
    ap.add_argument("--timeout", type=float, default=None, help="seconds; LAMMPS is stopped after this")
    ap.add_argument("--post-only", action="store_true", help="post-process a run already in the scratch folder")
    a = ap.parse_args()

    os.environ["DEPOSIT_WORK"] = str(SCRATCH / "work" / a.label)
    sys.path.insert(0, str(DEPOSIT))
    import dem
    import motor_mujoco as mm

    k = a.rho / RHO_BASE
    s = a.psd_scale
    dem.RHO = a.rho
    dem.D50_V, dem.D_LO, dem.D_HI = dem.D50_V * s, dem.D_LO * s, dem.D_HI * s
    dem.OUT = str(SCRATCH / "out" / a.label)
    dem.WORK = str(SCRATCH / "work" / a.label)
    os.makedirs(dem.OUT, exist_ok=True)
    eta0_base = dem.eta0
    dem.eta0 = lambda E, l=1.0: eta0_base(E, l) / math.sqrt(k)
    for h in mm.GEOM.values():
        h["powder_full"] = h["powder_full"] * k

    import hopper_dem
    gw = hopper_dem.case_config(a.case).get("gamma_w", 1.0) * 1e-3
    common = dict(material_label=a.label, rho_kg_m3=a.rho, psd_scale=s, d50_um=dem.D50_V * 1e6,
                  d_lo_um=dem.D_LO * 1e6, d_hi_um=dem.D_HI * 1e6, bond_number_d50=bond_number(a.rho, dem.D50_V, gw),
                  eta0_scale=1 / math.sqrt(k), source_scripts=SRC)
    RES.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rc, wall = None, None
    if not a.post_only:
        cdir, meta = hopper_dem.setup(a.case)
        print("hopper", a.case, "label", a.label, "rho", a.rho, "psd x", s, "n0", meta["n0"], "dt", meta["dt"], flush=True)
        try:
            rc, wall = dem.run_lammps(cdir, np_=1, timeout=a.timeout)
        except Exception as e:                                       # timeout: post-process what was written
            rc, wall = -9, time.time() - t0
            print("LAMMPS stopped:", type(e).__name__, flush=True)
    cdir = os.path.join(dem.WORK, "hopper", a.case)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    res = hopper_dem.post(a.case, figure=True)
    if wall is None:                                                 # --post-only: a finished run, or one still going
        wj = os.path.join(cdir, "wall.json")                         # (CFG_POWDER_RES=/tmp/... to peek at it)
        w = json.load(open(wj)) if os.path.exists(wj) else dict(returncode=None, wall_s=0.0)
        rc, wall = w["returncode"], w["wall_s"]
    res.update(common, dt_s=meta["dt"], n0=meta["n0"], lammps_returncode=rc, wall_min=wall / 60,
               powder_full_kg=mm.GEOM[meta["hopper"]]["powder_full"],
               seeds=dict(diameters=21, packing=4, refill="1000 + chunk number", refill_diameters=91))
    # the dose split by phase: during the pulse (to the brake), the spin-down and wait (brake to stage start), and the
    # stroke (stage moving, vibrator off); and the outflow rate over the stroke's last 0.1 s
    ser = res["series"]
    import numpy as np
    tf = np.array(ser["tf"]) - meta["t_settle"]
    q = np.array(ser["discharged_mg_per_mm"])
    t_off, t_stage = meta.get("t_off"), meta.get("t_stage", 0.05)
    at = lambda tt: float(np.interp(tt, tf, q)) if len(tf) else 0.0
    ph = dict(t_settle_s=meta["t_settle"], t_pulse_s=t_off, t_stage_s=t_stage,
              t_end_s=float(tf[-1]) if len(tf) else 0.0)
    ph["out_by_pulse_start_mg_per_mm"] = at(0.0)            # what fell through while the fill settled, before the pulse
    if t_off is not None:
        ph["out_by_brake_mg_per_mm"] = at(t_off)
    ph["out_by_stage_start_mg_per_mm"] = at(t_stage)
    ph["out_at_end_mg_per_mm"] = at(tf[-1]) if len(tf) else 0.0
    if len(tf) and tf[-1] > t_stage:
        ph["out_during_stroke_mg_per_mm"] = ph["out_at_end_mg_per_mm"] - ph["out_by_stage_start_mg_per_mm"]
        sel = tf > tf[-1] - 0.1
        if sel.sum() > 2:
            ph["stroke_rate_last_0.1s_mg_mm_s"] = float(np.polyfit(tf[sel], q[sel], 1)[0])
        x_tr = np.array(ser["x_trav_mm"])
        ph["travel_mm"] = float(x_tr[-1]) if len(x_tr) else 0.0
    res["phases"] = ph
    # keep the JSON small: the discharge against time and the last height profile
    s_ = res.pop("series", {})
    res["series"] = dict(tf=s_.get("tf"), discharged_mg_per_mm=s_.get("discharged_mg_per_mm"),
                         pile_mg_per_mm=s_.get("pile_mg_per_mm"), x_trav_mm=s_.get("x_trav_mm"), t=s_.get("t"),
                         prof_x_mm=s_.get("prof_x_mm"), prof_mm=s_.get("prof_mm"), prof_t=s_.get("prof_t"))
    out = RES / f"hopper_{a.label}__{hopper_dem.tag(a.case)}.json"
    with open(out, "w") as f:
        json.dump(res, f, indent=1, default=float)
    png = pathlib.Path(dem.OUT) / f"hopper_{hopper_dem.tag(a.case)}.png"
    if png.exists():
        (RES / f"hopper_{a.label}__{hopper_dem.tag(a.case)}.png").write_bytes(png.read_bytes())
    print("wall min %.2f rc %s -> %s" % (wall / 60, rc, out), flush=True)
    print({kk: v for kk, v in res.items() if kk not in ("series", "motor_info")}, flush=True)


if __name__ == "__main__":
    main()
