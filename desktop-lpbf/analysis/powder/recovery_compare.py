"""Powder recovery at the end of a build: four ways compared on the model's own floor (issue #260, PR 266, 2026-12-06).

  V  the ATEX vacuum's wand, as analysis/robot/ops.py job_vacuum ran it until now (three lanes): the baseline
  A  a brush cartridge on the recoater (cad/lpbf_low.py BRUSH; drawn with LPBF_BRUSH=1): the choice
  B  byu-vcl's pad under a build-plate blank, held by the plate fingers (byu-vcl PR 488, lpbf-videos/lpbfvid/brush.py)
  C  a wiper held by the robot through the door (a 183 mm elastomer blade on a grip fin; not drawn)
  A+V the brush pass, then the vacuum's front band (job_vacuum's first lane since 2026-12-06)

For each: which part of the floor it reaches (a 1 mm grid over the chamber floor, x -140..140, y -95..95), how much powder is left
on the floor, and how much of this alloy's powder can end up in the next alloy's powder (carry-over, mg).

METHOD (also printed in the report). Nothing here is measured. Each number is a range: the low end takes every assumption at its
favorable end, the high end at its unfavorable end.
  1. Load on the floor after the last layer, by zone (g): the film the blade leaves in its lane, the ridges that spill round the
     blade's ends, what lies under the dose chute and behind the parked blade, what is pushed past the slot, and fallout everywhere.
  2. Reach: rectangles from the model and from each tool's geometry. Inside its reach a tool removes a share of the loose powder
     and leaves a film; outside, everything stays.
  3. Carry-over = (loose powder left in the next build's blade lane)
               + f_pick x (film left in that lane)                 [adhered fines the next powder picks up over ~500 strokes]
               + f_mob  x (powder left outside the lane)           [moved by gas flow, vibration, the door]
               + what the tool itself brings back, if it is shared between alloys
               + what the fixed powder path holds (the slot's walls; with the funnel block, its pocket).
Run:  /tmp/venv/bin/python desktop-lpbf/analysis/powder/recovery_compare.py
Writes analysis/out/powder/recovery.json and recovery.md.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "cad"))
sys.path.insert(0, str(HERE.parent / "robot"))
import lpbf_low as L  # noqa: E402

OUT = HERE.parent / "out" / "powder"
P, MP, B, BR = L.P, L.MP, L.BIN, L.BRUSH

# ---------------------------------------------------------------- inputs that are not in the model (each a named assumption)
RHO, PACK = 2.68, 0.50                       # AlSi10Mg; 50 % packing (requirements_budgets.py; the model's 1.35 g/cm3)
LAYER_UM, DOSE_FACTOR, BUILD_MM = 30.0, 1.8, 15.0
D_FINE_UM = 20.0                             # the fines that stay stuck after a sweep (D10 is 22.7 um; powder-spreading.md)
FILM_PACK = (0.3, 0.5)                       # packing of the film that passes under the blade's 50 um gap
SIDE_SPILL = (0.01, 0.03)                    # share of everything dosed that ends in the two ridges beside the blade's ends
DOSE_STRIP_G = (0.05, 0.20)                  # extra under the dose chute (the last dose's remainder), g
PARK_G = (0.10, 0.50)                        # behind the parked blade (dragged back on return strokes), g
PAST_SLOT_G = (0.05, 0.20)                   # pushed over the slot's far edge, g
FALLOUT_G = (0.20, 0.60)                     # spatter, condensate and settled dust over the whole floor, g
MONO = (0.01, 0.10)                          # share of a monolayer of fines left where a brush, pad or wiper has passed
VAC_FILM_LEFT = (0.01, 0.05)                 # share of the film the vacuum's nozzle leaves under its footprint
ETA = dict(V=(0.995, 0.98), A=(0.995, 0.97), B=(0.98, 0.90), C=(0.99, 0.95))    # share of loose powder removed in reach (best, worst)
F_PICK = (0.1, 0.5)                          # share of a stuck film the next alloy's powder picks up over a build
F_PICK_LOOSE_FILM = (0.5, 1.0)               # the same for a film nobody swept (still loose)
F_MOB = (0.01, 0.10)                         # share of powder outside the blade's lane that reaches the next powder
WALL_FILM = (0.3, 3.0)                       # mg/cm2 on a vertical machined wall (5-50 % of a monolayer of 35 um particles)
F_DISLODGE = (0.1, 0.5)                      # share of a wall film the next powder knocks off as it falls past
VAC_MARGIN = 5.0                             # mm round the crevice slot within which the inflow still lifts powder
BRISTLE_HOLD = (0.01, 0.05)                  # share of a bristle pack's free volume still holding powder after it is shaken out
BRISTLE_FILL = 0.3                           # bristles' share of the pack's volume
REPOSE_DEG = 40.0                            # for the funnel's stagnant wedge (analysis/mech/overflow_bin.py gives 30-45)

# ---------------------------------------------------------------- the floor, from the model
IX, IY = P["ix"], P["iy"]                    # 140, 95
x = np.arange(-IX + 0.5, IX, 1.0)
y = np.arange(-IY + 0.5, IY, 1.0)
X, Y = np.meshgrid(x, y, indexing="ij")
CELL = 0.01                                  # cm2 per 1 mm cell
X_FACE = P["x_park"] + 10.5                  # the parked blade's front face, x -95.5
X_END = P["x_end"] + 10.5                    # the blade's face at the end of its stroke, x 110.5
YB = P["dose_y"] + 2.0                       # blade half-length, 52
XD = P["x_dose"]
slot = (X > P["ovf_x0"]) & (X < P["ovf_x1"]) & (Y > MP.OVF_Y[0]) & (Y < MP.OVF_Y[1])


def rect(x0, x1, y0, y1):
    return (X > x0) & (X < x1) & (Y > y0) & (Y < y1)


def loads(module, hi):
    """(loose g per cell, film g per cell, zone masks) for one module, low (hi=0) or high (hi=1) end of every load."""
    bore = MP.MODULES[module]["bore"]
    port = X ** 2 + Y ** 2 < (bore / 2) ** 2
    floor = ~slot & ~port
    lane = rect(X_FACE, P["ovf_x0"], -YB, YB) & floor
    ridge = rect(X_FACE, P["ovf_x0"], -YB - 6, YB + 6) & ~rect(-1e3, 1e3, -YB, YB) & floor
    dose = rect(XD - 7.0, XD + 6.0, -P["dose_y"], P["dose_y"]) & floor
    park = rect(-125.0, X_FACE, -YB - 6, YB + 6) & floor
    past = rect(P["ovf_x1"], 125.0, -YB - 6, YB + 6) & floor
    a_bed = math.pi * (bore / 20.0) ** 2
    dosed_g = a_bed * BUILD_MM / 10.0 * RHO * PACK * DOSE_FACTOR
    film = np.zeros_like(X)
    film[lane] = P["blade_gap"] / 10.0 * RHO * FILM_PACK[hi] * CELL                    # g per cell: gap (cm) x density x packing x area
    loose = np.zeros_like(X)
    for mask, g in ((ridge, SIDE_SPILL[hi] * dosed_g), (dose, DOSE_STRIP_G[hi]), (park, PARK_G[hi]), (past, PAST_SLOT_G[hi]), (floor, FALLOUT_G[hi])):
        loose[mask] += g / mask.sum()
    zones = dict(lane=lane, ridge=ridge, dose=dose, park=park, past=past, floor=floor)
    return loose, film, zones, dict(dosed_g=dosed_g, bed_g=dosed_g / DOSE_FACTOR, overflow_g=dosed_g * (1 - 1 / DOSE_FACTOR), bed_cm3=a_bed * BUILD_MM / 10.0)


# ---------------------------------------------------------------- reach of each tool
def reach_vacuum(front_band=False, old=True):
    """job_vacuum's lanes: the crevice slot (34 x 11, long side across the lane) at the lane's y, swept along x."""
    import eoat as E
    w = E.WAND["slot"][0] / 2 + VAC_MARGIN
    e = E.WAND["slot"][1] / 2 + VAC_MARGIN
    m = np.zeros_like(X, bool)
    lanes = [(-55.0, (-60.0, 70.0)), (0.0, (-60.0, 70.0)), (50.0, (-60.0, 70.0))] if old else []
    if front_band:
        lanes = [(-80.0, (-85.0, 85.0))] + lanes
    for ly, (x0, x1) in lanes:
        m |= rect(x0 - e, x1 + e, ly - w, ly + w)
    return m


def reach_brush():
    """The cartridge's two strips over the recoater's stroke: the back strip's bristles start at x_park - 13.5, the front strip's end
    at x_end + 13.5, both y0..y1. Everything in between is pushed toward the slot (the back strip's front face stops 0.5 mm past
    the slot's near edge)."""
    return rect(P["x_park"] - 9.0 - BR["chan_w"] / 2 - BR["bristle_w"] / 2, P["x_end"] + 9.0 + BR["chan_w"] / 2 + BR["bristle_w"] / 2, BR["y0"], BR["y1"])


def reach_pad():
    """byu-vcl's four lanes (brush.py and video4b_print.py at ad7a2a1): a Ø47 pad, lane centers y -70, -23, 23, 58, starting at
    x -62, -62, -55, -45 and ending at x 92."""
    m = np.zeros_like(X, bool)
    for yc, x0 in ((-70.0, -62.0), (-23.0, -62.0), (23.0, -55.0), (58.0, -45.0)):
        m |= rect(x0 - 23.5, 92.0 + 23.5, yc - 23.5, yc + 23.5)
    return m


def reach_wiper():
    """A straight 183 mm wiper through the door, the recoater sent to the right end first: from x -100 (its handle against the door
    opening's left side, x -110) to the slot; y -93 (behind the sill) to 90 (under the ball screw)."""
    return rect(-100.0, P["ovf_x1"], -93.0, 90.0)


def sweep(loose, film, reach, eta, film_left_mg_cm2=None, film_left_share=None):
    """Powder left after a tool with this reach: (loose g per cell, film g per cell, stuck flag)."""
    lo = loose * np.where(reach, 1.0 - eta, 1.0)
    if film_left_share is not None:
        fi = film * np.where(reach, film_left_share, 1.0)
        stuck = np.zeros_like(X, bool)
    else:
        fi = np.where(reach & (film > 0), np.minimum(film, film_left_mg_cm2 / 1000.0 * CELL), film)
        # loose powder a brush removes leaves the same stuck film behind it
        fi = np.where(reach & (film == 0) & (loose > 0), np.minimum(loose, film_left_mg_cm2 / 1000.0 * CELL), fi)
        stuck = reach.copy()
    return lo, fi, stuck


def mono_mg_cm2(share):
    return share * (2.0 / 3.0) * D_FINE_UM * 1e-4 * RHO * 1000.0


def main():
    R = dict(method=__doc__.split("METHOD")[1].split("Run:")[0].strip(), modules={})
    slot_wall_cm2 = 2 * ((P["ovf_x1"] - P["ovf_x0"]) + (MP.OVF_Y[1] - MP.OVF_Y[0])) * P["floor"] / 100.0
    # tools' own hold-up (mg), if one tool served two alloys
    import eoat as E
    brush_pack_cm3 = 2 * (BR["y1"] - BR["y0"]) * BR["bristle_w"] * (BR["chan_z"][0] - P["blade_gap"]) / 1000.0
    pad_pack_cm3 = math.pi * 23.5 ** 2 * 12.0 / 1000.0
    nozzle_cm2 = math.pi * 2.4 * 4.0 + math.pi * 3.8 * 23.0          # the Ø24 x 40 nozzle and the Ø38 x 230 wand, inside
    tool = dict(A=[1000 * brush_pack_cm3 * (1 - BRISTLE_FILL) * h * RHO * PACK for h in BRISTLE_HOLD],
                B=[1000 * pad_pack_cm3 * (1 - BRISTLE_FILL) * h * RHO * PACK for h in BRISTLE_HOLD],
                C=[20.0, 100.0],                                      # an elastomer edge 183 x 3 mm wiped on a cloth: 1-5 mg/cm of edge
                V=[nozzle_cm2 * WALL_FILM[0] * 0.05, nozzle_cm2 * WALL_FILM[1] * 0.30])   # nozzle and wand film, 5-30 % shed
    R["tool_borne_mg_if_shared"] = {k: [round(v[0], 0), round(v[1], 0)] for k, v in tool.items()}
    R["slot_walls"] = dict(area_cm2=round(slot_wall_cm2, 1), film_mg=[round(slot_wall_cm2 * w, 0) for w in WALL_FILM],
                           to_next_alloy_mg=[round(slot_wall_cm2 * WALL_FILM[i] * F_DISLODGE[i], 0) for i in (0, 1)])
    for module in ("M50", "L75"):
        rows = {}
        for hi in (0, 1):
            loose, film, Z, bal = loads(module, hi)
            lane_next = rect(X_FACE, X_END, -YB, YB) & Z["floor"]
            methods = {
                "none": [],
                "V": [("V", reach_vacuum())],
                "A": [("A", reach_brush())],
                "B": [("B", reach_pad())],
                "C": [("C", reach_wiper())],
                "A+V": [("A", reach_brush()), ("V", reach_vacuum(front_band=True, old=False))],
            }
            for name, steps in methods.items():
                lo, fi, stuck = loose.copy(), film.copy(), np.zeros_like(X, bool)
                reach_all = np.zeros_like(X, bool)
                for kind, rc in steps:
                    rc = rc & Z["floor"]
                    reach_all |= rc
                    if kind == "V":
                        lo, fi, _ = sweep(lo, fi, rc, ETA["V"][hi], film_left_share=VAC_FILM_LEFT[hi])
                    else:
                        lo, fi, st = sweep(lo, fi, rc, ETA[kind][hi], film_left_mg_cm2=mono_mg_cm2(MONO[hi]))
                        stuck |= st
                left = float(lo.sum() + fi.sum())
                in_lane = float(lo[lane_next].sum() + fi[lane_next].sum())
                carry = float(lo[lane_next].sum()
                              + (fi[lane_next & stuck].sum() * F_PICK[hi]) + (fi[lane_next & ~stuck].sum() * F_PICK_LOOSE_FILM[hi])
                              + F_MOB[hi] * (lo[~lane_next].sum() + fi[~lane_next].sum()))
                load_tot = float(loose.sum() + film.sum())
                reached_load = float(loose[reach_all].sum() + film[reach_all].sum())
                r = rows.setdefault(name, dict(floor_reached_pct=round(100.0 * reach_all.sum() / Z["floor"].sum(), 0)))
                r.setdefault("load_reached_pct", []).append(round(100.0 * reached_load / load_tot, 0))
                r.setdefault("left_g", []).append(round(left, 2))
                r.setdefault("left_in_lane_g", []).append(round(in_lane, 3))
                r.setdefault("carry_floor_mg", []).append(round(1000.0 * carry, 1))
                r.setdefault("zones_reached_pct", {})
                for zn in ("lane", "ridge", "dose", "park", "past"):
                    r["zones_reached_pct"][zn] = round(100.0 * (reach_all & Z[zn]).sum() / Z[zn].sum(), 0)
            rows.setdefault("_load", {}).setdefault("total_g", []).append(round(float(loose.sum() + film.sum()), 2))
            for zn in ("lane", "ridge", "dose", "park", "past"):
                rows["_load"].setdefault(zn + "_g", []).append(round(float(loose[Z[zn]].sum() + film[Z[zn]].sum()), 2))
            rows["_load"]["balance"] = {k: round(v, 1) for k, v in bal.items()}
        R["modules"][module] = rows

    # ---- the fixed powder path: funnel block against the bin
    run, drop, width = 79.0, 18.0, 20.0
    k_f, k_r = drop / run, math.tan(math.radians(REPOSE_DEG))
    y_hit = 20.0 / k_r
    wedge_cm3 = ((k_r - k_f) * y_hit ** 2 / 2 + 20.0 * (run - y_hit) - k_f * (run ** 2 - y_hit ** 2) / 2) * width / 1000.0
    wedge_top_cm2 = (math.hypot(y_hit, 20.0) + (run - y_hit)) * width / 100.0
    old_wall_cm2 = 2 * (20.0 + 104.0) * P["floor"] / 100.0
    pocket_wall_cm2 = (2 * 132.0 * 11.0 + 20.0 * 132.0) / 100.0       # the pocket's two long walls (mean 11 mm deep) and its floor
    R["overflow"] = dict(
        funnel=dict(stagnant_wedge_g=round(wedge_cm3 * RHO * PACK, 0), wedge_surface_cm2=round(wedge_top_cm2, 0),
                    mixes_into_next_mg=[round(wedge_top_cm2 * 3.1, 0), round(wedge_top_cm2 * 31.0, 0)],     # 1 to 10 particle layers of its surface
                    walls_cm2=round(old_wall_cm2 + pocket_wall_cm2, 0),
                    walls_to_next_mg=[round((old_wall_cm2 + pocket_wall_cm2) * WALL_FILM[i] * F_DISLODGE[i], 0) for i in (0, 1)],
                    if_vibrated_mg=round(1000 * wedge_cm3 * RHO * PACK, 0)),
        bin=dict(stagnant_wedge_g=0.0, walls_cm2=round(slot_wall_cm2, 1), walls_to_next_mg=R["slot_walls"]["to_next_alloy_mg"]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "recovery.json").write_text(json.dumps(R, indent=1))
    write_md(R)
    print((OUT / "recovery.md").read_text())


NAMES = {"none": "Nothing (for scale)", "V": "V: vacuum wand, three lanes (the baseline)", "A": "A: brush cartridge on the recoater",
         "B": "B: byu-vcl's pad under a plate blank", "C": "C: wiper held by the robot", "A+V": "A+V: brush cartridge, then the vacuum's front band"}


def rng(v, unit="", nd=None):
    a, b = v
    f = (lambda q: f"{q:.{nd}f}") if nd is not None else (lambda q: f"{q:g}")
    return f"{f(a)}–{f(b)}{unit}"


def write_md(R):
    T = ["# Powder recovery at the end of a build: four ways on the model's floor", "",
         "Generated by `analysis/powder/recovery_compare.py`. **Nothing here is measured.** Each range runs from every assumption at its "
         "favorable end to every assumption at its unfavorable end. The assumptions and the bench check that replaces each are at the end.", "",
         "## Method", "", "```", R["method"], "```", ""]
    for module, rows in R["modules"].items():
        ld = rows["_load"]
        T += [f"## {module}, a {BUILD_MM:.0f} mm AlSi10Mg build", "",
              f"Dosed {ld['balance']['dosed_g']:.0f} g; {ld['balance']['bed_g']:.0f} g stays in the bed ({ld['balance']['bed_cm3']:.0f} cm³), "
              f"{ld['balance']['overflow_g']:.0f} g goes to the overflow. On the floor after the last layer: {rng(ld['total_g'], ' g')} "
              f"(the blade's lane {rng(ld['lane_g'], ' g')}, the ridges beside it {rng(ld['ridge_g'], ' g')}, under the dose chute {rng(ld['dose_g'], ' g')}, "
              f"behind the parked blade {rng(ld['park_g'], ' g')}, past the slot {rng(ld['past_g'], ' g')}; the rest is fallout).", "",
              "| Way | Floor reached | Of the powder on the floor, reached | Lane / ridges / dose strip / park pocket reached | Left on the floor | Of that, in the next build's blade lane | "
              "Carry-over from the floor |", "|---|---|---|---|---|---|---|"]
        for k in ("none", "V", "A", "B", "C", "A+V"):
            r = rows[k]
            z = r["zones_reached_pct"]
            T.append(f"| {NAMES[k]} | {r['floor_reached_pct']:.0f} % | {rng(sorted(r['load_reached_pct']), ' %')} | {z['lane']:.0f} / {z['ridge']:.0f} / {z['dose']:.0f} / {z['park']:.0f} % | "
                     f"{rng(r['left_g'], ' g')} | {rng(r['left_in_lane_g'], ' g')} | {rng(r['carry_floor_mg'], ' mg')} |")
        T.append("")
    tb, sw, ov = R["tool_borne_mg_if_shared"], R["slot_walls"], R["overflow"]
    T += ["## What the tool itself carries, if one tool served two alloys", "",
          "| Tool | Carried to the next alloy | With one tool per alloy |", "|---|---|---|",
          f"| Vacuum wand and nozzle (film inside, part of it shed when the vacuum is off over the open chamber) | {rng(tb['V'], ' mg')} | not practical: the hose, cyclone and filter are shared too |",
          f"| Brush cartridge's two strips | {rng(tb['A'], ' mg')} | 0 (it is a cartridge per alloy) |",
          f"| byu-vcl's pad | {rng(tb['B'], ' mg')} | 0 (a pad per alloy) |",
          f"| Wiper's edge | {rng(tb['C'], ' mg')} | 0 (a blade per alloy) |", "",
          "## The fixed powder path: funnel block against the bin", "",
          "| | Funnel block, port and jar (until 2026-12-06) | Slot-length bin |", "|---|---|---|",
          f"| Powder that never reaches the container | {ov['funnel']['stagnant_wedge_g']:.0f} g in the 13° pocket (repose {REPOSE_DEG:.0f}°) | 0 |",
          f"| Of it, mixed into the next alloy's overflow | {rng(ov['funnel']['mixes_into_next_mg'], ' mg')} from its surface; all {ov['funnel']['if_vibrated_mg']:.0f} mg if a vibrator or a gas pulse "
          "clears it | 0 |",
          f"| Fixed walls the powder falls past | {ov['funnel']['walls_cm2']:.0f} cm² (slot and pocket) | {ov['bin']['walls_cm2']} cm² (the slot through the floor) |",
          f"| From those walls into the next alloy's overflow | {rng(ov['funnel']['walls_to_next_mg'], ' mg')} | {rng(ov['bin']['walls_to_next_mg'], ' mg')} |", "",
          "Powder from the fixed path lands in the next alloy's overflow container, not in its bed; it matters when that overflow is sieved "
          "and reused.", "",
          "## Assumptions, and the bench check that replaces each", "",
          "| Assumption | Value | Replaced by |", "|---|---|---|",
          f"| Film under the blade's 50 µm gap | packing {FILM_PACK[0]}–{FILM_PACK[1]} | weigh a tared foil taped in the lane after 20 layers |",
          f"| Side spill into the ridges | {100 * SIDE_SPILL[0]:.0f}–{100 * SIDE_SPILL[1]:.0f} % of the dose | brush each ridge onto a balance after a build |",
          f"| Dose strip, park pocket, past the slot, fallout | {DOSE_STRIP_G[0]}–{DOSE_STRIP_G[1]}, {PARK_G[0]}–{PARK_G[1]}, {PAST_SLOT_G[0]}–{PAST_SLOT_G[1]}, {FALLOUT_G[0]}–{FALLOUT_G[1]} g | the same, zone by zone |",
          f"| Loose powder removed inside a tool's reach | vacuum {ETA['V'][1]}–{ETA['V'][0]}, brush {ETA['A'][1]}–{ETA['A'][0]}, pad {ETA['B'][1]}–{ETA['B'][0]}, wiper {ETA['C'][1]}–{ETA['C'][0]} | "
          "sweep a dosed plate, weigh what is left (tack cloth, 0.1 mg balance) |",
          f"| Film left where a brush, pad or wiper has passed | {100 * MONO[0]:.0f}–{100 * MONO[1]:.0f} % of a monolayer of {D_FINE_UM:.0f} µm particles "
          f"({mono_mg_cm2(MONO[0]):.3f}–{mono_mg_cm2(MONO[1]):.2f} mg/cm²) | wash a swept coupon into a filter and weigh it; count particles under a microscope |",
          f"| Share of a stuck film the next powder picks up | {F_PICK[0]}–{F_PICK[1]} | tracer run: 17-4 PH first, then AlSi10Mg; pull the carried-over steel out of the first "
          "20 layers' powder and of the overflow with a magnet and weigh it (about 1 mg resolves) |",
          f"| Share of powder outside the lane that reaches the next powder | {F_MOB[0]}–{F_MOB[1]} | the same tracer run with the lane swept and the rest left |",
          f"| Film on a vertical wall | {WALL_FILM[0]}–{WALL_FILM[1]} mg/cm², {F_DISLODGE[0]}–{F_DISLODGE[1]} of it knocked off | swab the slot's walls after a build and weigh |",
          f"| Powder a bristle pack keeps after shaking | {100 * BRISTLE_HOLD[0]:.0f}–{100 * BRISTLE_HOLD[1]:.0f} % of its free volume | weigh the cartridge before and after |",
          f"| Vacuum's capture round the crevice slot | {VAC_MARGIN:.0f} mm | pass the nozzle over a dosed plate at 3 mm and measure the cleared stripe |"]
    (OUT / "recovery.md").write_text("\n".join(T) + "\n")


if __name__ == "__main__":
    main()
