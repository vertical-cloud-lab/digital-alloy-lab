#!/usr/bin/env python3
"""MK-22b: how wide may the saw cut be? (Jan 1: the shop cuts it on a bandsaw, whose blade sets the kerf.)

Runs fe_model.py's solve() (a quarter of the piece, the collar half a rigid body that moves and rocks, the barrel a
rigid cylinder, both contacts solved, frictionless) at kerfs from 1.0 to 3.0 mm, for the two cases that set the
torque rule (recheck-dec30-torque.md):

  grip    the loosest bore (0.05 over the barrel), a dry screw (K 0.25) and the tool 6 % low, at the SET torque:
          each finger must press 333 N on the barrel (50 N snag, safety 2, friction 0.15);
  stress  the tightest bore (0.03 over), an oiled screw (K 0.15) and the tool 6 % high, at the NEVER-OVER torque:
          the finger's body against the 140 MPa this folder allows.

Torques as on the drawing: set 1.00 / never over 1.25 N·m for a barrel of 25.8 or more, 1.25 / 1.50 under it.

    python3 kerf_sweep.py      # writes kerf_sweep.json beside this file (a few minutes)
"""
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fe_model import solve  # noqa: E402

D = 0.006                                   # M6, m
N_NEED = 50.0 * 2.0 / (2 * 0.15)            # 333 N a finger
KERFS = (1.0, 1.3, 1.6, 2.0, 2.5, 3.0)
MESH = dict(nth=10, nwall=2)                # fe_model.py's sweep mesh (its mesh check: within 2 % of 14 x 3)


def torques(barrel):
    return (1.00, 1.25) if barrel >= 25.8 else (1.25, 1.50)


def fb(torque, k_nut, tool):
    return torque * tool / (k_nut * D)      # N per screw


rows = []
t0 = time.time()
for barrel in (25.6, 27.0, 29.5):
    t_set, t_max = torques(barrel)
    for kerf in KERFS:
        g = solve(barrel=barrel, kerf=kerf, clr=0.05, dc=0.03, fb=fb(t_set, 0.25, 0.94), **MESH)
        s = solve(barrel=barrel, kerf=kerf, clr=0.03, dc=0.03, fb=fb(t_max, 0.15, 1.06), **MESH)
        row = dict(barrel=barrel, kerf=kerf, set_Nm=t_set, never_over_Nm=t_max,
                   grip_barrel_per_finger_N=g["barrel_per_finger_N"], grip_ok=g["barrel_per_finger_N"] >= N_NEED,
                   grip_patch_z_mm=g.get("barrel_patch_z_mm"),
                   stress_body_vm_max_MPa=s["body_vm_max_MPa"], stress_cut_end_vm_max_MPa=s["cut_end_vm_max_MPa"],
                   stress_ok=s["body_vm_max_MPa"] <= 140.0)
        rows.append(row)
        print("%4.1f k%.1f grip %6.1f N (%s)  body %5.1f MPa  cut end %5.1f MPa  (%.0f s)" % (
            barrel, kerf, row["grip_barrel_per_finger_N"], "ok" if row["grip_ok"] else "SHORT",
            row["stress_body_vm_max_MPa"], row["stress_cut_end_vm_max_MPa"], time.time() - t0), flush=True)

safe = [k for k in KERFS if all(r["grip_ok"] and r["stress_ok"] for r in rows if r["kerf"] == k)]
out = dict(need_N_per_finger=round(N_NEED, 1), body_limit_MPa=140.0, mesh=MESH, rows=rows,
           kerfs_that_pass_every_barrel=safe)
(HERE / "kerf_sweep.json").write_text(json.dumps(out, indent=1) + "\n")
print("pass at every barrel:", safe)
