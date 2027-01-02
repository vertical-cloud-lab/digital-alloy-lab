"""MK-25, the T3 heater plate: the shop's STEP and drawing from ../../fab/parts.py's mk25(), and the checks behind
README.md (Jan 1 2027: the limit thermocouple's hole, audit 4 H-1).

    python3 desktop-lpbf/fast-track/shop/mk-25/mk25.py
        -> shop/mk-25/MK-25.step, shop/mk-25/MK-25.pdf (also fab/drawings/MK-25.pdf), shop/mk-25/checks.json

Builds only MK-25 (parts.py's build_all() would rewrite every piece's outputs). The drawing is fab/drawings.py's sheet,
from the same solid. The old STEP (fab/out/xometry/step/current/MK-25.step, the one shop-exchange has) is compared
with the new solid, so the check shows that nothing changed but the new hole and its groove.
"""
from __future__ import annotations

import json
import math
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT / "fab"))
import cadquery as cq  # noqa: E402
import parts  # noqa: E402

T3, P = parts.T3, parts.P


def dist_pt_seg(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def walls():
    """plate-local walls (mm) from the limit thermocouple's Ø2 hole and its groove to everything near them"""
    hx, hy = parts.HP_TC_LIMIT
    r = 1.0
    sock = T3["socket"]
    gw = P["lead_groove"][0]
    hd_max = P["heater_hole"][0] + parts.HP_HEATER_TOL
    out = {}
    out["to_loop_tc_hole"] = round(math.hypot(hx - T3["hp_tc"][0], hy - T3["hp_tc"][1]) - 2 * r, 2)
    out["to_nearest_heater_hole_at_6.20"] = round(min(math.hypot(hx - a, hy - b) for a, b in T3["hp_heaters"])
                                                  - r - hd_max / 2, 2)
    out["to_socket_wall"] = round(math.hypot(hx - sock[0], hy - sock[1]) - r - (parts.SOCKET_D + 0.05) / 2, 2)
    out["to_m3_cbore"] = round(min(math.hypot(hx - a, hy - b) for a, b in T3["sub_screws"]) - r - 6.5 / 2, 2)
    out["to_dowel_hole"] = round(min(math.hypot(hx - a, hy - b) for a, b in T3["dowels"]) - r - 2.0, 2)
    # the five grooves already there: 7 wide from the socket's center line to each hole
    others = list(T3["hp_heaters"]) + [T3["hp_tc"]]
    out["to_nearest_other_groove"] = round(min(dist_pt_seg((hx, hy), sock, q) for q in others) - r - gw / 2, 2)
    # its own groove against the other holes it passes
    out["own_groove_to_loop_tc_hole"] = round(dist_pt_seg(T3["hp_tc"], sock, (hx, hy)) - gw / 2 - r, 2)
    out["own_groove_to_nearest_heater_hole"] = round(min(dist_pt_seg(q, sock, (hx, hy)) for q in T3["hp_heaters"])
                                                     - gw / 2 - hd_max / 2, 2)
    pl, pw = T3["plate"]
    out["to_back_face"] = round(pw / 2 - hy - r, 2)
    out["to_rope_groove_inside_z17_20"] = round(pw / 2 - P["rope"] - hy - r, 2)
    out["top_web_at_21_deep"] = round(T3["hp_t"] - P["heater_hole"][1], 2)
    out["top_web_under_a_118deg_point"] = round(T3["hp_t"] - P["heater_hole"][1] - r / math.tan(math.radians(59)), 2)
    # the rod: MK-06c's notches (rod frame = plate angle - 270); each 7.0 notch spans +-asin(3.5 / 6.35) at the OD
    ang = lambda q: math.degrees(math.atan2(q[1] - sock[1], q[0] - sock[0]))  # noqa: E731
    half = math.degrees(math.asin((gw / 2) / (P["rod_od"] / 2)))
    rod = sorted((ang(q) - 270.0) % 360.0 for q in others)
    new = (ang((hx, hy)) - 270.0) % 360.0
    out["groove_angle_plate_deg"] = round(ang((hx, hy)), 2)
    out["rod_window_deg"] = [round(rod[0] - half, 1), round(rod[-1] + half, 1)]
    out["new_groove_on_the_rod_deg"] = [round(new - half, 1), round(new + half, 1)]
    out["inside_the_rod_window"] = rod[0] - half <= new - half and new + half <= rod[-1] + half
    return out


def compare(solid, old_path):
    old = cq.importers.importStep(str(old_path)).val()
    d = [x for x in (solid.cut(old), old.cut(solid)) if x.Volume() > 1e-6]
    res = dict(old_volume_mm3=round(old.Volume(), 1), new_volume_mm3=round(solid.Volume(), 1),
               only_in_one_mm3=round(sum(x.Volume() for x in d), 2))
    for i, x in enumerate(d):
        bb = x.BoundingBox()
        res["%s_bbox" % ("removed_now" if i == 0 and solid.cut(old).Volume() <= 1e-6 else "diff_%d" % i)] = [
            round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]
    return res


def main():
    pc = parts.mk25()
    solid = pc.solid
    assert solid.isValid()
    step = HERE / "MK-25.step"
    cq.exporters.export(cq.Workplane().add(solid), str(step))
    # the drawing: fab/drawings.py's sheet, fed this one record
    scr = parts.SCRATCH
    (scr / "pieces").mkdir(parents=True, exist_ok=True)
    (scr / "drawings").mkdir(parents=True, exist_ok=True)
    solid.exportBrep(str(scr / "pieces" / "MK-25_draw.brep"))
    (pc.cam_solid or solid).exportBrep(str(scr / "pieces" / "MK-25.brep"))
    rec = pc.record()
    import drawings  # noqa: E402  (../../fab/drawings.py)
    pdf = FT / "fab" / "drawings" / "MK-25.pdf"
    drawings.sheet(rec, pdf)
    shutil.copyfile(pdf, HERE / "MK-25.pdf")
    back = cq.importers.importStep(str(step)).val()
    bb = back.BoundingBox()
    chk = dict(made_by="shop/mk-25/mk25.py from fab/parts.py mk25()",
               step=dict(file="MK-25.step", bytes=step.stat().st_size, valid=back.isValid(),
                         bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                         volume_mm3=round(back.Volume(), 1), mass_g=round(back.Volume() * 2.70e-3, 1)),
               drawing=dict(file="MK-25.pdf (= fab/drawings/MK-25.pdf)", bytes=(HERE / "MK-25.pdf").stat().st_size),
               holes={h["id"]: dict(n=h["n"], callout=h["callout"]) for h in rec["holes"]},
               limit_tc_plate_local=list(parts.HP_TC_LIMIT),
               limit_tc_part_xy=[T3["c"][0] + parts.HP_TC_LIMIT[0], T3["c"][1] + parts.HP_TC_LIMIT[1]],
               walls_mm=walls(),
               against_the_old_step=compare(solid, FT / "fab" / "out" / "xometry" / "step" / "current" / "MK-25.step"),
               setups=[dict(axis=s.get("axis"), label=s.get("label")) for s in rec.get("setups", [])],
               manual=[m[0] for m in pc.manual], tol=pc.tol)
    (HERE / "checks.json").write_text(json.dumps(chk, indent=1) + "\n")
    print(json.dumps(dict(step=chk["step"], walls=chk["walls_mm"], old=chk["against_the_old_step"]), indent=1))
    return rec


if __name__ == "__main__":
    main()
