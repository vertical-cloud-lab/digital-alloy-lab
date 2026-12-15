#!/usr/bin/env python3
"""Search over the design choices (issue 451, second pass): the worst power into the fiber core and the worst ghost
irradiance for every combination, with its cost, from the tables the other scripts wrote.

Mechanisms (watts into the core at 400 W, T3 plate, k 0.58-0.86, worst over the blanks):
  plate   the solid surface (returns.json offset_scan at the drawn gap, and core_by_surface's 1 % bursts);
  pool    a smooth melt pool (pool_direction.json: worst over shapes, by scan direction from outward);
  keyhole a parked beam's symmetric keyhole, or a moving one (pool.json keyhole rows);
  tilt    a wrong-sign head tilt or a ladder plate tilted toward the axis: computed here for the plate AND for the melt
          pool, which is a mirror on any finish (Kirchhoff, as run_pool.py).
Cladding (run_cladding.py, out/cladding.json): the same mechanisms' power into the fiber's cladding (everything
through the collimator's aperture but the core's share): the plate by finish, the melt pool by direction rule and head
tilt, the keyhole parked or moving.
Stray: the slide's ghost on the beam tube and lens nose (stray.json ghosts), the specular beam on the stack.
Head tilts: none, 1 or 3 deg the right way, 1 or 3 deg the wrong way. The 3 deg pools are computed here; the 1 deg
ones come from run_wedge.py's design basis (out/wedge.json design_basis: this script's grid and shapes for the core,
run_cladding.py's points for the cladding), whose level and 3 deg core rows repeat this script's (checked when it
runs; it has no level or 3 deg cladding rows to check, as those come from out/cladding.json).
A wrong-way tilt is a setup error, not a design, so each right-way row also records the same design with the sign
wrong, and a second ranking (top_with_sign_error) orders the designs by the worse of the two signs.
Costs are estimates unless the repo has a price (parts.csv). -> out/design.json
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import beamline as B  # noqa: E402
import returns as RT  # noqa: E402
import run_pool as RP  # noqa: E402
import surfaces as S  # noqa: E402

OUT = HERE.parent / "out"


def pool_under_tilt(quick=False):
    """Worst core watts from a smooth melt pool over the T3 blanks, when the optics or the plate are tilted."""
    g = S.Grid(1024, 0.5)
    xs, ys, xy = RT.plate_grid(1.0 if not quick else 4.0)            # 1 mm: the blanks' front edge is at r 16.0
    xy = xy[RT.in_blanks(xy)]
    Ts = RT.stack_T(B.Config())
    scale = RT.P_LASER * RT.T_LENS * Ts * RP.R_LIQ * Ts * RT.T_LENS
    t3 = math.radians(3.0)
    t10 = math.radians(10.0)
    # plate_tilt / head_tilt: the plate normal's lean (rad, tx, ty); +y leans away from the axis (the axis is at -y)
    cases = {"level": dict(),
             "head tilted 3 deg the wrong way": dict(head_tilt=(0.0, -t3)),
             "head tilted 3 deg the right way": dict(head_tilt=(0.0, t3)),
             "ladder plate 10 deg, normal toward the axis": dict(plate_tilt=(0.0, -t10)),
             "ladder plate 10 deg, normal away from the axis": dict(plate_tilt=(0.0, t10)),
             "ladder plate 10 deg, normal along +x": dict(plate_tilt=(t10, 0.0))}
    geos = {(c, k): RT.geometry(B.Config(k2=k, **kw), xy)["alpha"] for c, kw in cases.items() for k in (0.58, 0.86)}
    rel = xy - np.array(B.Config().axis)
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    worst = {c: 0.0 for c in cases}
    worst_rule = {c: 0.0 for c in cases}
    where = {}
    shapes = [(d, w, L) for d in (1.0, 2.0, 5.0, 10.0, 20.0) for w in (40.0, 60.0) for L in (0.0, 10.0, 20.0, 40.0)]
    if quick:
        shapes = shapes[::4]
    for d, w, L in shapes:
        for sd in range(0, 360, 45):
            a, eta = S.core_map(g, S.pool_surface(g, d, w, L, sd))
            inward = np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0     # passes ftctl's direction rule
            for (c, k), al in geos.items():
                W = scale * S.eta_at(a, eta, al[:, 0], al[:, 1])
                if inward.any():
                    worst_rule[c] = max(worst_rule[c], float(W[inward].max()))
                i = int(np.argmax(W))
                if W[i] > worst[c]:
                    worst[c] = float(W[i])
                    where[c] = dict(at=xy[i].tolist(), k=k, depth_um=d, width_um=w, lag_um=L, scan_deg=sd)
    return {c: dict(worst_W=worst[c], worst_with_direction_rule_W=worst_rule[c], **where.get(c, {})) for c in cases}


def main():
    quick = "--quick" in sys.argv
    ret = json.loads((OUT / "returns.json").read_text())
    pdir = json.loads((OUT / "pool_direction.json").read_text())
    pool = json.loads((OUT / "pool.json").read_text())
    stray = json.loads((OUT / "stray.json").read_text())
    clad = json.loads((OUT / "cladding.json").read_text())

    def cl_plate(key):
        return max(v["cladding"]["max_W"] for k_, v in clad["plates"].items() if k_.rsplit(" k ", 1)[0] == key)
    wedge = json.loads((OUT / "wedge.json").read_text())["design_basis"]
    heads = ("none", "1 deg the right way", "3 deg the right way", "1 deg the wrong way", "3 deg the wrong way")
    cl_pool = {("none", False): clad["pool"]["any direction"]["cladding"]["max_W"],
               ("none", True): clad["pool"]["direction rule"]["cladding"]["max_W"],
               ("3 deg the right way", False):
                   clad["pool, head tilted 3 deg the right way"]["any direction"]["cladding"]["max_W"],
               ("3 deg the right way", True):
                   clad["pool, head tilted 3 deg the right way"]["direction rule"]["cladding"]["max_W"]}
    # the 1 deg tilts' cladding at run_cladding.py's points (run_wedge.py); 3 deg the wrong way wasn't traced
    for h in ("1 deg the right way", "1 deg the wrong way"):
        fr = wedge["front"][f"head tilted {h}"]
        cl_pool[(h, False)] = fr["any direction"]["cladding"]["max_W"]
        cl_pool[(h, True)] = fr["direction rule"]["cladding"]["max_W"]
    kh = clad["keyhole"]
    cl_kh_parked = max(e["any direction"]["cladding"]["max_W"] for lab, e in kh.items() if lab.startswith("parked"))
    cl_kh_moving = max(e["any direction"]["cladding"]["max_W"] for lab, e in kh.items() if lab.startswith("moving"))

    # plate: worst over k (galvo y) at the drawn gap, and the 1 % bursts from core_by_surface
    plate = {}
    for row in ret["offset_scan"]["rows"]:
        if row["galvo"] != "y":
            continue
        g = row["gap_mm"]
        w = row["worst_W"][g.index(12.5)]
        plate[row["surface"]] = max(plate.get(row["surface"], 0.0), w)
    burst = {}
    for c in ret["core_by_surface"]:
        if c["slide"] == "uncoated":
            burst[c["surface"]] = max(burst.get(c["surface"], 0.0), c["worst_p99_W"])
    # pool: T3 bands, by direction
    angs = np.array(pdir["angle_from_outward_deg"])
    Wd = np.array(pdir["worst_W"])
    pool_any = float(Wd.max())
    pool_rule = float(Wd[:, angs >= 90].max())
    # keyhole
    kh = pool["keyhole"]["rows"]
    kh_parked = max(r["core_cavity_W"] for r in kh if r["lean_deg"] == 0 and r["wall_slope_rms"] == 0)
    kh_parked_rippled = max(r["core_cavity_W"] for r in kh if r["lean_deg"] == 0 and r["wall_slope_rms"] > 0)
    kh_moving = max(r["core_cavity_W"] for r in kh if r["lean_deg"] >= 5)
    # tilts: the plate (returns.json) and the pool (here)
    tilt_pool = pool_under_tilt(quick)
    if not quick:     # run_wedge.py's design basis repeats this script's level and 3 deg rows: check, then add 1 deg
        for c in ("level", "head tilted 3 deg the right way"):
            for key in ("worst_W", "worst_with_direction_rule_W"):
                a, b = tilt_pool[c][key], wedge["core"][c][key]
                assert abs(a - b) <= 1e-6 * max(1.0, abs(a)), (c, key, a, b)
    for h in ("1 deg the right way", "1 deg the wrong way"):
        e = wedge["core"][f"head tilted {h}"]
        tilt_pool[f"head tilted {h}"] = dict(worst_W=e["worst_W"],          # where the rule's worst sits; the
                                             worst_with_direction_rule_W=e["worst_with_direction_rule_W"],  # other
                                             worst_with_rule_at=e["worst_with_rule_at"],     # rows' at: any direction
                                             source="out/wedge.json design_basis")
    # the level case two ways (T3 bands by angle on a 2 mm grid in run_pool.py, and per point on 1 mm here): keep the
    # larger
    pool_any = max(pool_any, tilt_pool["level"]["worst_W"])
    pool_rule = max(pool_rule, tilt_pool["level"]["worst_with_direction_rule_W"])
    head_plate = {}
    for r in ret["head_tilt"]["rows"]:
        head_plate[(r["surface"], r["head_tilt_deg"])] = max(head_plate.get((r["surface"], r["head_tilt_deg"]), 0.0),
                                                            r["worst_W"])
    ladder_plate = {}
    for r in ret["tilted_plate"]:
        if abs(r["tilt_deg"] - 10.0) < 1e-6:
            ladder_plate[(r["surface"], r["lean"])] = max(ladder_plate.get((r["surface"], r["lean"]), 0.0), r["worst_W"])
    # ghosts on the tube and nose (W/cm2), per slide option
    gh = stray["ghosts"]

    def ghost_peak(label):
        return max(r["worst_Wcm2"] for r in gh[label] if r["face"].startswith("slide"))

    win_peak = max(r["worst_Wcm2"] for r in gh["uncoated slide, level"] if r["face"].startswith("window"))
    near_optics = [p for p in stray["parts"] if not any(w in p for w in ("door", "walls", "nozzle", "collector",
                                                                          "hopper", "camera"))]
    stray_part = {}
    for key, e in stray["surfaces"].items():
        fam = key.rsplit(" k ", 1)[0]
        stray_part[fam] = max(stray_part.get(fam, 0.0), max(e["max_W"][p] for p in near_optics))
    slide_opts = {("uncoated", 0): ghost_peak("uncoated slide, level"),
                  ("V-coated", 0): ghost_peak("V-coated slide, level"),
                  ("uncoated", 2): ghost_peak("uncoated slide, normal tilted 2 deg toward -y (the axis)"),
                  ("V-coated", 2): ghost_peak("V-coated slide 2 deg toward -y, window 1 deg toward +y")}
    vgain = (0.975 / 0.915) ** 2                     # more light through a V-coated slide, both ways

    # the options: (label, values, cost estimate in $, drawback)
    finishes = {"polished": (plate["polished"], burst["polished"], 0, stray_part["polished"], cl_plate("polished")),
                "as-machined, marks along x": (plate["milled_x"], burst["milled_x"], 0, stray_part["milled_x"],
                                               cl_plate("milled_x")),
                "as-machined, marks along y": (plate["milled_y"], burst["milled_y"], 0, stray_part["milled_x"],
                                               cl_plate("milled_y")),     # no stray run for marks along y: x's
                "surface-ground, lay along x": (plate["ground_x"], burst["ground_x"], 0, stray_part["ground_x"],
                                                cl_plate("ground_x")),
                "glass-bead blasted": (plate["blasted"], burst["blasted"], 50, stray_part["blasted"],
                                       cl_plate("blasted"))}
    rows = []
    for fin, dirrule, speed, head, slide in itertools.product(
            finishes, (False, True), (False, True), heads, ("uncoated", "V-coated")):
        f_mean, f_burst, f_cost, f_stray, f_clad = finishes[fin]
        mech = {"plate": f_mean, "plate (1 % of spots)": f_burst,
                "pool": pool_rule if dirrule else pool_any,
                "keyhole": kh_moving if speed else kh_parked}
        # the cladding: the pool's under a wrong-way tilt is known at 1 deg (run_wedge.py), not at 3 deg (its core
        # return already rules it out), and the plate's under any tilt wasn't traced: so no worst cladding for a
        # wrong-way row, only the pool's where it is known
        cmech = {"plate": f_clad, "keyhole": cl_kh_moving if speed else cl_kh_parked,
                 "pool": cl_pool.get((head, dirrule))}
        pk = "worst_with_direction_rule_W" if dirrule else "worst_W"
        wrong = head.endswith("wrong way")
        if head != "none":
            mech["pool"] = tilt_pool[f"head tilted {head}"][pk]
        if wrong:      # a polished plate's own return under the tilt (returns.json head_tilt); the others as level
            deg = float(head.split()[0])
            mech["head tilt (plate)"] = head_plate.get(("polished", -deg), 0.0) if fin == "polished" else f_mean
        k = 1.0 if slide == "uncoated" else vgain
        mech = {m: v * k for m, v in mech.items()}
        cmech = {m: (v * k if v is not None else None) for m, v in cmech.items()}
        worst_core = max(mech.values())
        cvals = {m: v for m, v in cmech.items() if v is not None}
        worst_clad = max(cvals.values()) if not wrong else None
        cost = f_cost + (300 if slide == "V-coated" else 0)
        rows.append(dict(finish=fin, direction_rule=dirrule, min_speed=speed, head_tilt=head, slide=slide,
                         worst_core_W=worst_core, worst_mechanism=max(mech, key=mech.get), mechanisms=mech,
                         worst_cladding_W=worst_clad,
                         worst_cladding_mechanism=max(cvals, key=cvals.get) if worst_clad is not None else None,
                         cladding_mechanisms=cmech,
                         slide_ghost_Wcm2=slide_opts[(slide, 0)], window_ghost_Wcm2=win_peak,
                         stray_on_one_part_W=f_stray * (1.0 if slide == "uncoated" else 0.975 / 0.915), cost_usd=cost))
    # the search: lowest worst-core first (to 0.5 W), then the lowest worst-cladding (to 1 W), then the least on one
    # part near the optics, then the lowest ghost, then the lowest cost
    rows.sort(key=lambda r: (round(2 * r["worst_core_W"]) / 2,
                             round(r["worst_cladding_W"]) if r["worst_cladding_W"] is not None else 1e9,
                             round(r["stray_on_one_part_W"], -1), round(r["slide_ghost_Wcm2"], -3), r["cost_usd"]))
    best = rows[0]
    # the same design with the head tilted the wrong way (a sign error at setup): the worse of the two signs
    by_key = {(r["finish"], r["direction_rule"], r["min_speed"], r["head_tilt"], r["slide"]): r for r in rows}
    for r in rows:
        if r["head_tilt"].endswith("right way"):
            t = by_key[(r["finish"], r["direction_rule"], r["min_speed"],
                        r["head_tilt"].replace("right way", "wrong way"), r["slide"])]
            r["if_sign_wrong"] = dict(worst_core_W=t["worst_core_W"], worst_mechanism=t["worst_mechanism"],
                                      pool_cladding_W=t["cladding_mechanisms"]["pool"])
    designs = [r for r in rows if not r["head_tilt"].endswith("wrong way")]

    def worse_of_signs(r):
        e = r.get("if_sign_wrong")
        core = max(r["worst_core_W"], e["worst_core_W"]) if e else r["worst_core_W"]
        clad = r["worst_cladding_W"]
        if e:
            clad = max(clad, e["pool_cladding_W"]) if e["pool_cladding_W"] is not None else 1e9
        return core, clad
    robust = sorted(designs, key=lambda r: (round(2 * worse_of_signs(r)[0]) / 2, round(worse_of_signs(r)[1]),
                                            round(r["stray_on_one_part_W"], -1), round(r["slide_ghost_Wcm2"], -3),
                                            r["cost_usd"]))
    top_robust = [dict(finish=r["finish"], direction_rule=r["direction_rule"], min_speed=r["min_speed"],
                       head_tilt=r["head_tilt"], slide=r["slide"], worst_core_W=r["worst_core_W"],
                       worst_cladding_W=r["worst_cladding_W"],
                       worst_core_either_sign_W=worse_of_signs(r)[0],
                       worst_cladding_either_sign_W=(worse_of_signs(r)[1] if worse_of_signs(r)[1] < 1e9 else None),
                       cost_usd=r["cost_usd"]) for r in robust[:12]]
    # the best design (blasted plates, both rules) under each head option, both slides: the head tilt's trade
    head_options = []
    for h in heads:
        for sl in ("uncoated", "V-coated"):
            r = by_key[("glass-bead blasted", True, True, h, sl)]
            head_options.append(dict(head_tilt=h, slide=sl, worst_core_W=r["worst_core_W"],
                                     worst_mechanism=r["worst_mechanism"], worst_cladding_W=r["worst_cladding_W"],
                                     pool_cladding_W=r["cladding_mechanisms"]["pool"],
                                     if_sign_wrong=r.get("if_sign_wrong")))
    baseline = next(r for r in rows if r["finish"] == "as-machined, marks along x" and not r["direction_rule"]
                    and not r["min_speed"] and r["head_tilt"] == "none" and r["slide"] == "uncoated")
    # one change at a time from the baseline, and the cumulative path to the best
    steps = []
    cur = dict(finish=baseline["finish"], direction_rule=False, min_speed=False, head_tilt="none", slide="uncoated")

    def find(**kw):
        return next(r for r in rows if all(r[k] == v for k, v in kw.items()))
    for key, val in (("min_speed", True), ("direction_rule", True), ("finish", "glass-bead blasted"),
                     ("slide", "V-coated")):
        cur[key] = val
        r = find(**cur)
        steps.append(dict(change=f"{key} -> {val}", worst_core_W=r["worst_core_W"], worst_mechanism=r["worst_mechanism"],
                          worst_cladding_W=r["worst_cladding_W"],
                          worst_cladding_mechanism=r["worst_cladding_mechanism"],
                          slide_ghost_Wcm2=r["slide_ghost_Wcm2"], stray_on_one_part_W=r["stray_on_one_part_W"],
                          mechanisms=r["mechanisms"], cladding_mechanisms=r["cladding_mechanisms"]))
    ladder = {lean: dict(plate_polished_W=ladder_plate.get(("polished", lab), None),
                         pool_W=tilt_pool[f"ladder plate 10 deg, normal {lean}"]["worst_W"])
              for lean, lab in (("toward the axis", "toward the axis (-y)"), ("away from the axis", "away from the axis (+y)"),
                                ("along +x", "along +x"))}
    head = {h: dict(plate_polished_W=head_plate.get(("polished", d), None),
                    pool_W=tilt_pool[f"head tilted {h}"]["worst_W"],
                    pool_with_direction_rule_W=tilt_pool[f"head tilted {h}"]["worst_with_direction_rule_W"])
            for h, d in (("3 deg the wrong way", -3.0), ("3 deg the right way", 3.0), ("1 deg the wrong way", -1.0),
                         ("1 deg the right way", 1.0))}
    ladder = {k_: dict(v, pool_with_direction_rule_W=tilt_pool[f"ladder plate 10 deg, normal {k_}"][
        "worst_with_direction_rule_W"]) for k_, v in ladder.items()}
    out = dict(steps=steps, ladder=ladder, head=head, tilt_pool=tilt_pool, plate_mean=plate, plate_burst=burst,
               pool_any_direction_W=pool_any,
               pool_direction_rule_W=pool_rule, keyhole_parked_W=kh_parked, keyhole_parked_rippled_W=kh_parked_rippled,
               keyhole_moving_W=kh_moving, slide_ghost_Wcm2={f"{a} {b} deg": v for (a, b), v in slide_opts.items()},
               window_ghost_Wcm2=win_peak, n_designs=len(rows), best=best, baseline=baseline, top=rows[:12],
               head_options=head_options, top_with_sign_error=top_robust,
               note_sign_error="top_with_sign_error ranks the designs (no wrong-way rows) by the worse of the two "
                               "signs of their head tilt: the core, then the cladding (the pool's under the wrong "
                               "sign where traced; unknown at 3 deg, ranked last). Under a wrong sign the plate's "
                               "own core return is traced for a polished plate only (returns.json head_tilt); the "
                               "other finishes keep their level plate's core return, and every finish its level "
                               "plate's cladding, which wasn't traced under any tilt")
    (OUT / "design.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("tilt_pool", "pool_any_direction_W", "pool_direction_rule_W",
                                          "keyhole_parked_W", "keyhole_parked_rippled_W", "keyhole_moving_W",
                                          "slide_ghost_Wcm2", "window_ghost_Wcm2")}, indent=1))
    print("baseline", baseline["worst_core_W"], baseline["worst_mechanism"], baseline["worst_cladding_W"],
          baseline["worst_cladding_mechanism"])
    for st in steps:
        print(st["change"], round(st["worst_core_W"], 2), st["worst_mechanism"], round(st["worst_cladding_W"], 2),
              st["worst_cladding_mechanism"], round(st["slide_ghost_Wcm2"]), round(st["stray_on_one_part_W"]))
    print("ladder", json.dumps(ladder))
    print("head", json.dumps(head))
    for r in rows[:6]:
        print(round(r["worst_core_W"], 2), r["worst_mechanism"], round(r["worst_cladding_W"], 2),
              r["worst_cladding_mechanism"], r["finish"], r["direction_rule"], r["min_speed"], r["head_tilt"],
              r["slide"], round(r["slide_ghost_Wcm2"]), round(r["stray_on_one_part_W"]), r["cost_usd"])
    print("ranked by the worse of the two signs:")
    for r in top_robust[:6]:
        print(round(r["worst_core_either_sign_W"], 2), r["worst_cladding_either_sign_W"], r["finish"],
              r["direction_rule"], r["min_speed"], r["head_tilt"], r["slide"], r["cost_usd"])
    print("head options (blasted, both rules):")
    for h in head_options:
        print(h["head_tilt"], h["slide"], round(h["worst_core_W"], 2), h["worst_cladding_W"] and
              round(h["worst_cladding_W"], 2), h["if_sign_wrong"] and round(h["if_sign_wrong"]["worst_core_W"], 2))


if __name__ == "__main__":
    main()
