"""The Pareto front over the bed-and-recoater combinations (issue 388).

Safety is a gate, not an objective: a combination with any component that fails safety is off the front. Function
gates (a dose per stroke of 1.2-6 layers' worth, a spreading result for the tool, a piston load margin of at least
1.25, parts in hand within the 6-week threshold) also take a combination off. Among the rest the objectives are:

  more E8 bars per build (then more density cubes), lower single-stroke layer CV over 0.1 x 0.1 mm cells at a 40 um
  gap (it does not depend on the DEM strip's width; the CV along the stroke does), fewer days to a ready bed,
  lower expected cost, shorter build of the first coupons at 300 W.
"""
from __future__ import annotations

import numpy as np


def objectives(f):
    cv = f["layer_cv_2d_0.1mm_cells"]
    return [-(f["e8_bars_per_build"] + 0.1 * f["density_cubes_per_build"]), cv if cv is not None else 9.9,
            f["ready_days_exp"], f["cost_exp_usd"], f["build_h_first_coupons_300W_A0.45"]]


def pareto(combos):
    ok = [c for c in combos if c["ok"]]
    if not ok:
        return []
    M = np.array([objectives(c["flat"]) for c in ok])
    keep = np.ones(len(ok), bool)
    for i in range(len(ok)):
        if not keep[i]:
            continue
        dom = np.all(M <= M[i], axis=1) & np.any(M < M[i], axis=1)
        if dom.any():
            keep[i] = False
    return [c for c, k in zip(ok, keep) if k]


def write_front(combos, path):
    front = pareto(combos)
    for c in combos:
        c["flat"]["on_front"] = c in front
    n_ok = sum(c["ok"] for c in combos)
    L = [f"# Bed-and-recoater front ({len(front)} of {n_ok} passing combinations, {len(combos)} enumerated)", "",
         "Objectives: E8 bars a build (then cubes), single-stroke layer CV over 0.1 mm cells, days to a ready bed (parts + BYU hours), "
         "expected cost, build hours of the first coupons at 300 W (A = 0.45). Gates: safety, a dose of 1.2-6 layers a "
         "stroke, a spreading result, piston margin >= 1.25, parts within 42 days. Written by `bed_recoater.py`.", "",
         "| option_id | bars | cubes | cell CV | dose (layers) | margin | build h | days | BYU h | cost $ |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for c in sorted(front, key=lambda c: (-c["flat"]["e8_bars_per_build"], -c["flat"]["density_cubes_per_build"],
                                          c["flat"]["cost_exp_usd"])):
        f = c["flat"]
        L.append(f"| {f['option_id']} | {f['e8_bars_per_build']} | {f['density_cubes_per_build']} | "
                 f"{f['layer_cv_2d_0.1mm_cells']} | {f['dose_per_stroke_layers_30um']} | {f['stage_load_margin']} | "
                 f"{f['build_h_first_coupons_300W_A0.45']} | {f['ready_days_exp']} | {f['byu_hours']} | "
                 f"{f['cost_exp_usd']:.0f} |")
    from collections import Counter
    why = Counter()
    for c in combos:
        if not c["ok"]:
            for n in (c["flat"]["gate_notes"] or "safety").split("; "):
                if n:
                    why[n.split(" (")[0]] += 1
    L += ["", "## Why the rest are off", "", "| reason | combinations |", "|---|---|"]
    for k, v in why.most_common():
        L.append(f"| {k} | {v} |")
    path.write_text("\n".join(L) + "\n")
    return front


LIVE_PISTONS = {"BR-Z-VSR20E", "BR-Z-VSR20", "BR-Z-VSR40", "BR-Z-MTS50", "BR-Z-MLJ250"}
LIVE_STAGES = {"BR-RS-LSM150", "BR-RS-LSM100"}


def picks(combos, path):
    """Per plate: the fastest and the cheapest passing combination, (a) on stages read live and quoted made pieces
    only, (b) allowing the estimated options (MISUMI LX, the bought clamp, the fixed-plate concept)."""
    ok = [c for c in combos if c["ok"]]
    L = ["| plate | basis | pick | piston | recoater stage | delivery | heat | days to ready | BYU h | cost $ | "
         "build h (A 0.45) | cell CV | margin |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    out = {}
    for pid in ("D25", "D40", "B1", "B2", "T3"):
        for basis, test in (("read live", lambda f: f["piston"] in LIVE_PISTONS and f["stage"] in LIVE_STAGES
                             and f["route"] in ("least", "mid", "fast")), ("with estimates", lambda f: True)):
            cs = [c for c in ok if c["flat"]["plate"] == pid and test(c["flat"])]
            if not cs:
                continue
            bh = "build_h_first_coupons_300W_A0.45"
            for name, key in (("fastest", lambda c: (round(c["flat"]["ready_days_exp"], 1), c["flat"]["cost_exp_usd"],
                                                     c["flat"][bh])),
                              ("cheapest", lambda c: (round(c["flat"]["cost_exp_usd"], -1), c["flat"]["ready_days_exp"],
                                                      c["flat"][bh]))):
                c = min(cs, key=key)
                f = c["flat"]
                out.setdefault(pid, {})[f"{basis}/{name}"] = f["option_id"]
                L.append(f"| {pid} | {basis} | {name} ({f['route']}) | {f['piston'][5:]} | {f['stage'][6:]} | "
                         f"{f['delivery'][5:]}{' + shutter' if f['shutter'] else ''} | {f['heat']} | "
                         f"{f['ready_days_exp']} | {f['byu_hours']} | {f['cost_exp_usd']:.0f} | "
                         f"{f['build_h_first_coupons_300W_A0.45']} | {f['layer_cv_2d_0.1mm_cells']} | "
                         f"{f['stage_load_margin']} |")
    path.write_text("\n".join(L) + "\n")
    return out
