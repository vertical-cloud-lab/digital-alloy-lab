#!/usr/bin/env python3
"""The collar's set and never-over torque from fe_model.json (Dec 30 re-check). Writes torque.json.

Rules (stated so they can be argued with):
- set: the smallest torque, in 0.25 N m steps, at which the loosest bore (barrel + 0.05) still presses 333 N a
  finger on the barrel (a 50 N snag on the fiber, safety 2, friction 0.15) with a dry screw (K 0.25, the least
  preload) and the torque tool reading 6 % high (ISO 6789's limit for a torque screwdriver).
- never over: the largest torque, in 0.25 N m steps, at which the finger's body stays at or under 140 MPa (half of
  6061-T6's yield) with an oiled screw (K 0.15, the most preload) and the tool reading 6 % low, in both the
  tightest bore (barrel + 0.03) and with no collimator in the bore at all (someone tightening an empty sleeve).
"""
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
runs = json.loads((HERE / "fe_model.json").read_text())
D, NEED, BODY_LIMIT, TOOL = 6.0, 333.3, 140.0, 0.06


def series(barrel, clr, key):
    pts = sorted((r["fb"], r[key]) for r in runs if r.get("case") == "sweep" and r["barrel"] == barrel
                 and abs(r["clr"] - clr) < 1e-9)
    return pts


def interp(pts, fb):
    if fb <= pts[0][0]:
        (x0, y0), (x1, y1) = pts[0], pts[1]
    elif fb >= pts[-1][0]:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
    else:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= fb <= x1:
                break
    return y0 + (y1 - y0) * (fb - x0) / (x1 - x0)


def fb_of(t_nm, k):
    return t_nm * 1000.0 / (k * D)


out = []
for barrel in (25.6, 27.0, 29.5):
    nb = [r for r in runs if r.get("case") == "no barrel" and r["barrel"] == barrel][0]
    vm_per_N_free = nb["body_vm_max_MPa"] / nb["fb"]                     # linear: no contact with the barrel
    force = series(barrel, 0.05, "barrel_per_finger_N")
    vm_tight = series(barrel, 0.03, "body_vm_max_MPa")
    # set
    t = 0.25
    while max(0.0, interp(force, fb_of(t * (1 - TOOL), 0.25))) < NEED and t < 5:
        t += 0.25
    t_set = t
    # never over
    t = 0.25
    while t < 6:
        fb = fb_of((t + 0.25) * (1 + TOOL), 0.15)
        if interp(vm_tight, fb) > BODY_LIMIT or vm_per_N_free * fb > BODY_LIMIT:
            break
        t += 0.25
    t_never = t
    row = dict(barrel_mm=barrel, set_Nm=t_set, never_over_Nm=t_never,
               at_set=dict(barrel_N_dry_low=round(interp(force, fb_of(t_set * (1 - TOOL), 0.25))),
                           barrel_N_K020=round(interp(force, fb_of(t_set, 0.20))),
                           body_MPa_oiled_high_tight=round(interp(vm_tight, fb_of(t_set * (1 + TOOL), 0.15)))),
               at_never=dict(body_MPa_tight=round(interp(vm_tight, fb_of(t_never * (1 + TOOL), 0.15))),
                             body_MPa_no_barrel=round(vm_per_N_free * fb_of(t_never * (1 + TOOL), 0.15))),
               body_MPa_per_kN_squeeze_no_barrel=round(vm_per_N_free * 1000 / 2, 1),
               readme_dec30=None)
    # the torques the README (Dec 30) gives, checked against this model
    readme = {25.6: (1.00, 1.50), 27.0: (1.00, 1.25), 29.5: (0.75, 1.00)}[barrel]
    row["readme_dec30"] = dict(set_Nm=readme[0], never_over_Nm=readme[1],
                               barrel_N_at_set_dry_low=round(max(0, interp(force, fb_of(readme[0] * (1 - TOOL), 0.25)))),
                               barrel_N_at_set_K020=round(max(0, interp(force, fb_of(readme[0], 0.20)))),
                               body_MPa_no_barrel_at_never_oiled=round(vm_per_N_free * fb_of(readme[1] * 1.06, 0.15)))
    out.append(row)
    print(json.dumps(row))
(HERE / "torque.json").write_text(json.dumps(dict(rules=__doc__.split("Rules")[1].strip(), by_barrel=out), indent=1) + "\n")
