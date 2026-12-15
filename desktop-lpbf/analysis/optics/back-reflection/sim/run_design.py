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
    cl_pool = {("none", False): clad["pool"]["any direction"]["cladding"]["max_W"],
               ("none", True): clad["pool"]["direction rule"]["cladding"]["max_W"],
               ("right way", False): clad["pool, head tilted 3 deg the right way"]["any direction"]["cladding"]["max_W"],
               ("right way", True): clad["pool, head tilted 3 deg the right way"]["direction rule"]["cladding"]["max_W"]}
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
            finishes, (False, True), (False, True), ("none", "right way", "wrong way"), ("uncoated", "V-coated")):
        f_mean, f_burst, f_cost, f_stray, f_clad = finishes[fin]
        mech = {"plate": f_mean, "plate (1 % of spots)": f_burst,
                "pool": pool_rule if dirrule else pool_any,
                "keyhole": kh_moving if speed else kh_parked}
        # the cladding: the wrong-way head tilt wasn't traced (its core return already rules it out): None
        cmech = {"plate": f_clad, "keyhole": cl_kh_moving if speed else cl_kh_parked,
                 "pool": cl_pool.get(("right way" if head == "right way" else "none", dirrule))
                 if head != "wrong way" else None}
        pk = "worst_with_direction_rule_W" if dirrule else "worst_W"
        if head == "wrong way":
            hp = head_plate.get(("polished", -3.0), 0.0) if fin == "polished" else f_mean
            mech["pool"] = tilt_pool["head tilted 3 deg the wrong way"][pk]
            mech["head tilt (plate)"] = hp
        elif head == "right way":
            mech["pool"] = tilt_pool["head tilted 3 deg the right way"][pk]
        k = 1.0 if slide == "uncoated" else vgain
        mech = {m: v * k for m, v in mech.items()}
        cmech = {m: (v * k if v is not None else None) for m, v in cmech.items()}
        worst_core = max(mech.values())
        cvals = {m: v for m, v in cmech.items() if v is not None}
        worst_clad = max(cvals.values()) if head != "wrong way" else None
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
                    pool_W=tilt_pool[f"head tilted 3 deg the {h}"]["worst_W"],
                    pool_with_direction_rule_W=tilt_pool[f"head tilted 3 deg the {h}"]["worst_with_direction_rule_W"])
            for h, d in (("wrong way", -3.0), ("right way", 3.0))}
    ladder = {k_: dict(v, pool_with_direction_rule_W=tilt_pool[f"ladder plate 10 deg, normal {k_}"][
        "worst_with_direction_rule_W"]) for k_, v in ladder.items()}
    out = dict(steps=steps, ladder=ladder, head=head, tilt_pool=tilt_pool, plate_mean=plate, plate_burst=burst,
               pool_any_direction_W=pool_any,
               pool_direction_rule_W=pool_rule, keyhole_parked_W=kh_parked, keyhole_parked_rippled_W=kh_parked_rippled,
               keyhole_moving_W=kh_moving, slide_ghost_Wcm2={f"{a} {b} deg": v for (a, b), v in slide_opts.items()},
               window_ghost_Wcm2=win_peak, n_designs=len(rows), best=best, baseline=baseline, top=rows[:12])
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


if __name__ == "__main__":
    main()
