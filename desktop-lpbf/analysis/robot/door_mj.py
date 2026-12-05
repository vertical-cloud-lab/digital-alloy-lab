"""The chamber door's own motion in MuJoCo, for the robot cell (robot-ops.md): what the door does once the robot lets go.

Since 2026-12-05 (decisions.md item 11) two torsion springs balance the door and a friction pack holds it (lpbf_low.DOOR_BALANCE;
analysis/door/door_hold.py has the design, the other ways compared and the fault cases). Until then this script sized a one-way
damper for a door that fell open once the robot pulled it past its balance angle. Now it runs what the robot's door jobs rely on,
with the door's mass properties from the CAD (every part of the "door" motion group) and the friction at the bottom of its set band:
  1. the robot lets go at 20 deg (job_chamber_door_open): the door stays there;
  2. the door drive takes it from 20 to 95 deg, and closes it from 95 to shut (job_chamber_door_powered), at the flow controls'
     speed (95 deg in 2 s) with the CRQ2's torque at 0.6 MPa;
  3. the same with the air lost half way: the door stops where it is.
Writes analysis/out/robot/door_mj.json.

Run: python desktop-lpbf/analysis/robot/door_mj.py
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad"))
sys.path.insert(0, str(HERE.parent / "door"))
OUT = HERE.parent / "out" / "robot"


def main():
    import lpbf_low as M
    import door_hold as DH
    d = DH.door_props(monitoring=False)
    db = M.DOOR_BALANCE
    k = db["n_springs"] * M.door_spring_rate(db)
    f_lo, f_hi = db["friction_Nm"] - DH.FRICTION_SET_TOL, db["friction_Nm"] + DH.FRICTION_SET_TOL
    T = DH.ACT_NM_PER_MPA * DH.ACT_P_MPA
    res = dict(door=dict(mass_kg=round(d["mass_kg"], 3), cog_mm=[round(x, 1) for x in d["cog_mm"]], I_hinge_kg_m2=round(d["I_hinge"], 5),
                         com_in_front_of_hinge_mm=round(d["com_in_front_of_hinge_mm"], 1), max_gravity_torque_Nm=round(d["T_max_Nm"], 3)),
               balance=dict(springs_Nm_per_rad=round(k, 4), preload_deg=db["preload_deg"], friction_Nm=[round(f_lo, 2), round(f_hi, 2)]))
    res["let_go_at_20deg"] = DH.release(d, 20.0, k, db["preload_deg"], f_lo)
    res["drive_open_from_shut"] = DH.drive_run(d, k, db["preload_deg"], f_hi, T, close=False)
    res["drive_close_from_95"] = DH.drive_run(d, k, db["preload_deg"], f_hi, T, close=True)
    res["drive_close_air_lost_at_50"] = DH.drive_run(d, k, db["preload_deg"], f_lo, T, close=True, lose_air_at=50.0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "door_mj.json").write_text(json.dumps(res, indent=1))
    for key, v in res.items():
        print(key, v)


if __name__ == "__main__":
    main()
