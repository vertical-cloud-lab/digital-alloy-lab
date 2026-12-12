"""The Ø40 hopper's dose fix (issue 388): PR 355's hopper slice (hopper_dem.py) run on new cases, without touching
PR 355's files. dem.OUT and dem.WORK point at this folder's out/ and /tmp, so nothing lands in
analysis/out/powder/deposit/.

As drawn, the Ø40's MK-08 (3.0 mm slot, lips 2.0 mm above the powder plane) keeps flowing after the vibrator brakes
(PR 355: 32.7 mg per mm of slot braked at 0.15 s, 78 mg/mm/s after the brake; 90 layers' worth a stroke). The fix
tried here uses only what is already drawn and quoted: MK-08 re-cut by the same sheet shop with the T3 hopper's
1.5 mm slit and 1.0 mm lips (hopper_dem's d40 walls take any slit and lip height), and the vibrator run as ftctl
already can (pulsed and braked; or run with the stage still, then the stroke with the motor off).

    PYTHONPATH=/tmp/venv/lib/python3.14/site-packages python hopper_fix.py run --case "d40_12V__slit=0.0015__z_lip=0.001__l=6__t_end=0.5__t_off=0.15__z_top=0.007"
Seeds as PR 355 (diameters 21, packing 4). One core.
"""
import argparse
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEPOSIT = HERE.parents[3] / "analysis" / "powder" / "deposit"
sys.path.insert(0, str(DEPOSIT))
os.environ.setdefault("DEPOSIT_WORK", "/tmp/pareto-dem")
import dem  # noqa: E402

dem.OUT = str(HERE / "out")
dem.WORK = os.environ["DEPOSIT_WORK"]
import hopper_dem as hd  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "run", "post"])
    ap.add_argument("--case", required=True)
    a = ap.parse_args()
    if a.cmd in ("setup", "run"):
        cdir, meta = hd.setup(a.case)
        print(a.case, "n0", meta["n0"], "dt", meta["dt"], flush=True)
        if a.cmd == "run":
            rc, wall = dem.run_lammps(cdir)
            print(a.case, "rc", rc, "wall min", wall / 60, flush=True)
            r = hd.post(a.case)
            r["wall_min"] = wall / 60
            r["source"] = "desktop-lpbf/pareto/bed-recoater/sim/dem/hopper_fix.py on PR 355's hopper_dem.py"
            json.dump(r, open(os.path.join(dem.OUT, f"hopper_{hd.tag(a.case)}.json"), "w"), indent=1, default=float)
            print({k: v for k, v in r.items() if k != "series"})
    else:
        r = hd.post(a.case)
        print({k: v for k, v in r.items() if k != "series"})
