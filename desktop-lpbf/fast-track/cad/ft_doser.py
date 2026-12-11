"""FT-1's planned upgrade (#363): the doser line on a fixed y bridge, from #354's study (desktop-lpbf/doser-line.md,
its concept CAD analysis/doser-line/cad/doser_line_cad.py). Drawn only with ft_model.build("FT-1", bed="t3",
doser=True); the default build, and every check and render that doesn't ask for it, keeps MK-28's hopper.

What it is: a stepped powder-doser tube (Ø10 metering section with a Ø2.5 exit, Ø32 reservoir, ~100-150 g) hanging
from a 1 kg single-point load cell on the carriage of a 120 mm lead-screw slide. The slide is fixed over the plate's -x
end, at 64-74 mm above the powder plane, and runs along y. With the recoater parked to dose (carriage centre at x -64,
the cord at -81), the doser lays a 52 mm line on the well block's margin at x -62, 19 mm ahead of the cord, weighs
itself before and after, and parks at the front (#354's y -82, world -73.5), out of the scanned beam and the carriage's
sweep. The hopper (MK-28a/b) and its vibration motor go; the carriage keeps only the cord, on a low arm under the
bridge (#354 draws the arm at z 24-34; MK-28c's clamp is cut down to hang under it).

#354's recommendation: for FT-1, this doser line (~$1,000 with a hobby slide and three tubes, doser-line.md section
4.3) once a bench day has proved the line tube; the hopper, pulsed and braked (#355), is the fallback and feeds the
first builds. parts.csv M5 (quantity 0 in every state: not in the fast track's cost).

Changed from #354's concept CAD, to fit the merged model:
  - the post: #354 stood it at the box's front wall (world y -103.5..-91.5), where the merged model has no deck (the
    deck plate starts at y -77.5) and the 3/8 in. argon feed tube runs along y -88 at z 3-13. Here it stands on the
    deck's front edge at x -82..-68, y -76..-64, beside the slide (x -64..-50), with a cross-arm to the slide at the
    slide's height, so the slide's carriage still runs under it to the front park;
  - the bridge's slide is #354's (x -64..-50, y -112..+34 in its plate frame, world -103.5..+42.5, z 64-74).
Not drawn: the two NEMA 11 drivers, the load cell's NAU7802 and their cables (a third hole in the back wall's M8 gland
insert, or a new gland), and the slide's own NEMA 11 at its front end (inside the slide's box here).
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np

from lpbf_model import box, comp, cyl  # noqa: E402

V = cq.Vector

# #354's numbers (doser_line_cad.py), in its plate frame: x as the world's, y from the T3 plate's centre, z above the
# powder plane
TILT = 22.5            # deg, tube axis above horizontal, rising toward +x
X_LINE = -62.0         # the line, on the well block's margin
H_EXIT = 5.0           # exit centre above the powder plane
L_METER = 56.0         # Ø10 metering section
R_METER = 5.5          # its outside, Ø11
LINE = 52.0            # line length, |y| <= 26
Y_PARK = -82.0         # the doser's park between lines
X_BR = (-64.0, -50.0)  # the bridge's slide in x
Z_BR = (64.0, 74.0)    # and in z
Y_BR = (-112.0, 34.0)  # and in y
POST = dict(x=(-82.0, -68.0), y=(-76.0, -64.0), foot=(-88.0, -62.0, -77.0, -60.0, 6.0))   # world x, y (see above)
LOW_ARM = (24.0, 32.0)  # z of the carriage's low arm above the powder plane (#354: 24-34)
PID = "M5"
COL = dict(bridge="#5b6f82", carriage="#40505f", cell="#f0ad4e", tube="#2b6cd2", gear="#1f3f73", motor="#333333",
           arm="#b9c0c7", clamp="#7d868e")

# the parts the upgrade takes off the carriage (MK-28's hopper and its vibrator); the cord, its clamp and the
# carriage's bracket screws stay
DROP = ("Hopper, ", "Hopper rivets", "Vibration motor", "Arm screws:", "Carriage bracket and arm (MK-28)",
        "Cord clamp (MK-28)", "Cord-clamp screws")


# designed contacts for ft_checks (JOINTS += ft_doser.JOINTS)
JOINTS = [
    ("Doser tube:", "Doser cradle", "the bearing hangers hold the tube (bearings drawn as the hangers' blocks)"),
    ("Doser tube's 44T gear", "Doser NEMA 11", "the 20T pinion meshes the 44T gear (both drawn as blocks)"),
]


def _cone(p0, d, length, r0, r1):
    return cq.Solid.makeCone(r0, r1, length, V(*p0), V(*d))


def _tube(p0, d, length, ro, ri=0.0):
    s = cq.Solid.makeCylinder(ro, length, V(*p0), V(*d))
    if ri > 0:
        s = s.cut(cq.Solid.makeCylinder(ri, length, V(*p0), V(*d)))
    return s


def doser_parts(zbed, yc3, deck_top, y_doser=Y_PARK):
    """(name, shape, colour key, moving group) for the bridge and the doser, world frame. yc3: the T3 plate's centre y
    (T3['c'][1]); y_doser: the doser's y in #354's plate frame (Y_PARK, or -26..26 while laying)."""
    out = []
    yw = y_doser + yc3
    z = lambda h: zbed + h  # noqa: E731
    # the bridge: post on the deck, cross-arm, and the slide (one machined part and the bought slide, drawn as one body)
    px, py = POST["x"], POST["y"]
    fx0, fx1, fy0, fy1, ft = POST["foot"]
    br = box(*px, *py, deck_top, z(Z_BR[1]))
    br = br.fuse(box(fx0, fx1, fy0, fy1, deck_top, deck_top + ft))
    br = br.fuse(box(px[0], X_BR[1], *py, z(Z_BR[0]), z(Z_BR[1])))
    br = br.fuse(box(*X_BR, Y_BR[0] + yc3, Y_BR[1] + yc3, z(Z_BR[0]), z(Z_BR[1])))
    out.append(("Doser bridge (planned upgrade, #354): post on the deck, cross-arm, 120 mm lead-screw y slide with its "
                "NEMA 11", br, "bridge", ""))
    out.append(("Doser bridge's slide carriage", box(X_BR[0] - 2, X_BR[1] + 2, yw - 12, yw + 12, z(Z_BR[0] - 6),
                                                     z(Z_BR[0])), "carriage", ""))
    out.append(("Doser load cell, 1 kg single point", box(X_BR[0] + 1, X_BR[1] - 1, yw - 6, yw + 6, z(42.0),
                                                           z(Z_BR[0] - 6)), "cell", ""))
    # the stepped tube along u from the exit
    a = math.radians(TILT)
    u = np.array([math.cos(a), 0.0, math.sin(a)])
    nrm = np.array([-math.sin(a), 0.0, math.cos(a)])
    outlet = np.array([X_LINE, yw, z(H_EXIT)])
    p = outlet.copy()
    tube = [_cone(p, u, 6.0, 2.2, R_METER)]
    p = p + 6.0 * u
    tube.append(_tube(p, u, L_METER, R_METER, 5.0))
    p = p + L_METER * u
    tube.append(_cone(p, u, 12.0, R_METER, 18.0))
    p = p + 12.0 * u
    tube.append(_tube(p, u, 100.0, 18.0, 16.0))
    gear_p = p + 30.0 * u
    cap_p = p + 100.0 * u
    out.append(("Doser tube: funnel and Ø2.5 exit, Ø10 metering section (2-start flight), cone, Ø32 reservoir",
                comp(tube), "tube", ""))
    out.append(("Doser tube's 44T gear and fill cap", comp([_tube(gear_p, u, 8.0, 24.0, 18.0),
                                                            _tube(cap_p, u, 6.0, 18.5)]), "gear", ""))
    out.append(("Doser NEMA 11 and 20T pinion", box(gear_p[0] - 14, gear_p[0] + 14, yw + 20, yw + 48, gear_p[2] - 20,
                                                    gear_p[2] + 8), "motor", ""))
    # the cradle: a strap over the tube, 23 above its axis, with two bearing hangers; the hanger from the load cell
    c0 = outlet + 21.0 * u + 23.0 * nrm
    c1 = cap_p + 23.0 * nrm
    L = float(np.linalg.norm(c1 - c0))
    ang = math.degrees(math.atan2(c1[2] - c0[2], c1[0] - c0[0]))
    strap = cq.Solid.makeBox(L, 20.0, 4.0, V(-L / 2, -10.0, -2.0)).rotate(V(0, 0, 0), V(0, 1, 0), -ang)
    strap = strap.translate(V(*((c0 + c1) / 2)))
    strap = strap.cut(_tube(gear_p - 1.0 * u, u, 10.0, 25.5))      # slotted where the 44T gear turns
    hang = []
    for s_ in (30.0, 6.0 + L_METER + 12.0 + 60.0):
        q = outlet + s_ * u
        r_ = R_METER if s_ < 6.0 + L_METER else 18.0
        top = q + 23.0 * nrm
        hang.append(box(q[0] - 4, q[0] + 4, yw - 6, yw + 6, q[2] + r_ - 1, top[2]))
    hang.append(box(X_BR[0] + 1, -46.0, yw - 5, yw + 5, z(40.0), z(42.0)))
    hang.append(box(-52.0, -46.0, yw - 5, yw + 5, c0[2] - 1, z(42.0)))
    out.append(("Doser cradle, bearing hangers and the hanger under the load cell", comp([strap] + hang), "bridge", ""))
    return out


def carriage_parts(hx, zbed, yc3, cord_y, car_top, yr):
    """The carriage without the hopper: the bracket's foot and a short upright, a low arm at z 24-32 under the bridge,
    and MK-28c's clamp cut down to hang from it (#354: the arm at z 24-34). hx: the carriage's centre; cord_y: the
    cord's y ends (world)."""
    foot = box(hx - 20, hx + 20, yr - 22, yr + 18, car_top, car_top + 6)
    upr = box(hx - 20, hx + 20, yr - 22, yr - 14, car_top + 6, zbed + LOW_ARM[1])
    arm = box(hx - 19, hx + 8, cord_y[0], yr - 14, zbed + LOW_ARM[0], zbed + LOW_ARM[1])
    clamp = box(hx - 19, hx - 15, cord_y[0], cord_y[1], zbed + 3.0, zbed + LOW_ARM[0])
    return [("Carriage bracket and arm, cut down to a low arm for the cord (doser upgrade: MK-28d/e, #354)",
             comp([foot, upr, arm]), "arm", "recoater"),
            ("Cord clamp, cut down to hang under the low arm (doser upgrade: MK-28c, #354)", clamp, "clamp",
             "recoater")]


def apply(parts, hx, zbed, deck_top, yc3, y_doser=Y_PARK):
    """FT-1T3's parts with the doser line in place of MK-28's hopper. parts: ft_model.Part records (after MP.upgrade
    and FE.apply); hx: the carriage's centre; yc3: T3['c'][1]."""
    import ft_model as M  # noqa: PLC0415
    old = {p.name: p for p in parts}
    br = old.get("Carriage bracket and arm (MK-28)")
    cord = next((p for p in parts if p.name.startswith("Silicone-cord blade")), None)
    keep = [p for p in parts if not p.name.startswith(DROP)]
    if br is None or cord is None:          # not FT-1T3's carriage: nothing to change
        return parts
    bb, cb = br.shape.BoundingBox(), cord.shape.BoundingBox()
    car_top, yr = bb.zmin, bb.ymax - 18.0
    for nm, sh, ck, grp in carriage_parts(hx, zbed, yc3, (cb.ymin, cb.ymax), car_top, yr):
        keep.append(M.Part(nm, sh, COL[ck], "MK-28", "recoater", grp))
    for nm, sh, ck, grp in doser_parts(zbed, yc3, deck_top, y_doser):
        keep.append(M.Part(nm, sh, COL[ck], PID, "recoater", grp))
    return keep
