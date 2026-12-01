"""The copper deck with byu-vcl#348's under-deck stir modules: four in a column, and where six fit.

Ben asked on #264 (2026-12-01) to remake the stirrer deck for the new stir module of byu-vcl PR #348
(2026-11-19 to 11-24): the fan, the magnets and the Hall sensor hang under the deck, and the deck itself
is the spacer. He also asked whether six modules would fit. This replaces the deck of 2026-11-06, which
had four of byu-vcl#269's compact modules standing on the deck at x 76, y 45 / 90 / 135 / 180.

The module, from byu-vcl hardware/vial-stirrer-cubxl/under-deck/ (branch claude/issue-133-20261116-2143,
at 467ced4; the v2 frame of 2026-11-24):
- the vial stands on the deck, midway between two slot columns and two slot rows, so on this deck's slot
  grid (../bom/cad/deck_keys.py: slots at X = 12.5 + 25 n, Y = 45 m) its axis is at x = 25 n, y = 22.5 + 45 m;
- on the deck, a floorless collar, 37 x 44 mm, whose spring fingers rise 17 mm; under the deck, the frame
  and the compact base, 49 x 44 mm, hanging 23.8 mm below the underside, cable out of the base's -X wall;
- it uses the half of each of the four slots round its vial nearest the vial (keys from the top, bosses
  from below, two M3 x 12 clamp screws), so modules 45 mm apart in Y share slots;
- the vial's rim comes down 18 mm below the 9-vial holder's (byu-vcl's under-deck README, Heights);
- the head limits X: the pipette is 55 mm +X and 11 mm +Y of the capper. While the capper decaps a vial,
  the tipped pipette hangs over vial + (55, 11) lower than anywhere else on the deck (byu-vcl: tip end about
  20 mm above the deck plate); while the pipette draws deep, the capper hangs over vial - (55, 11) at about
  the rim. So columns run along Y, with at least one free slot column (75 mm) between columns, and byu-vcl
  found 75 mm too close if the capper is 10 mm in radius (checked here).

Five checks, in plan, in the CubOS deck frame of Ben's 2026-10-02 calibration (origin front-left-bottom,
+X right, +Y away from the operator, mm). Every position is a proposal to teach, not a measurement.

1. The rigid-head rule of ../plot_deck_layout.py, through ../copper/deck_cu.py, with the modules added:
   for every tool-down event, what the other tool lands on.
2. Slots: each module's four, against the deck keys of the corrosion parts (../bom/cad/deck_keys.json) and
   of Ben's tip rack 1, and against the other modules (no half-slot used twice).
3. Footprints: each collar against every item on the deck, and each frame, under the deck, against the
   keys' latches, which reach 5 mm below it.
4. The two low-head spots of every stirred vial, above: nothing may stand within the tool's radius plus
   2 mm there, at any height. Checked in plan only, because the vial heights here are taught CubOS values
   and the printed parts' heights are measured from the deck top, and byu-vcl's height table puts those
   two datums about 19 mm apart.
5. Travel: how far above a capped stirred vial the tipped pipette passes at travel height, against the
   9-vial holder's caps and the old on-deck module. This is what made the 2026-11-06 deck need a staging
   move before every draw (Ben, byu-vcl#269, 2026-11-05).

    python deck_stir.py      # writes deck-stir-check.json (four modules, six as a variant, and the most
                             # that fit, from every grid place) and deck-stir.png
"""

from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Patch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("deck_cu", HERE.parent / "copper" / "deck_cu.py")
cu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cu)
base = cu.base
_PRISTINE = (base.obstacles, base.events)  # deck_cu.apply() wraps these, so restore them before each layout

# --- the deck's slot grid (../bom/cad/deck_keys.py) ---------------------------------------------------
PITCH_X, PITCH_Y = 25.0, 45.0
GRID_X0, GRID_Y0 = 12.5, 0.0
SLOT_W, SLOT_L = 10.5, 25.0          # as Ben measured them (#354): pills, long axis along Y
DECK_KEYS = HERE.parent / "bom" / "cad" / "deck_keys.json"
KEY_SHIFT = (0.0, 0.0)               # ../bom/cad/tip_rack_1.py moves every keyed part onto rack 1's grid
# Ben's tip rack 1 (Cubware TipRack.stl): two pockets 90 mm apart, 3.86 mm from its A1 column toward A2
# (deck_keys.py's GRID_EVIDENCE), so in the slots at x 287.5, y 90 and 180.
OTHER_KEYS = {"tip rack 1 (Ben's)": [(287.5, 90.0), (287.5, 180.0)]}

# --- the under-deck module (byu-vcl#348) --------------------------------------------------------------
COLLAR = (37.0, 44.0)                # on the deck: two 12 mm bars over the slot columns, and the ring
COLLAR_TOP = 17.1                    # the spring fingers, above the deck top
CUP_R = 16.7                         # the collar's ring
FRAME = (49.0, 44.0)                 # under the deck: frame and compact base
DRIVE_BELOW = 23.8                   # how far the base hangs below the deck's underside
SLOT_DX, SLOT_DY = 12.5, 22.5        # its four slots, from the vial's axis
VIAL_DROP = 18.0                     # rim below the 9-vial holder's (byu-vcl: vial bottom 18 mm up there, 0 here)
STIR_RIM = base.VIAL_RIM - VIAL_DROP           # 38 in CubOS Z, to teach
STIR_CAP_TOP = base.VIAL_CAP_TOP - VIAL_DROP   # 53
STIR_DRAW_DEPTH = 30.0               # 15 mL leaves the surface about 23 mm under the rim, the bar's top about 49
STIR_DRAW_Z = STIR_RIM - STIR_DRAW_DEPTH
OLD_ONDECK_CAP_TOP = 63.0 + 4.6 + 15.0  # the 2026-11-06 deck: seated rim 63, the 4.6 mm spacer, the cap

# The column of four, where the left tip rack was once planned: x 75 (between the slot columns at 62.5 and
# 87.5), from the front row to the last row clear of the cup block (base at y 216-275, keys at y 225 and 270).
FOUR = {"A": (75.0, 22.5), "B": (75.0, 67.5), "C": (75.0, 112.5), "D": (75.0, 157.5)}
# Six: two more in a second column 100 mm to the right, where the deck is empty between the tube rack,
# the tray and tip rack 2. 75 mm (x 150) puts the capper on the first column's caps whenever the pipette
# draws deep; y 22.5 and 67.5 at x 175 overlap the tube rack, and y 202.5 the tray.
SIX = {**FOUR, "E": (175.0, 112.5), "F": (175.0, 157.5)}
CONTENTS = {
    "A": "ASW (D1141, no heavy metals)",
    "B": "ASW + 0.1 mg/L S",
    "C": "ASW + 10 mg/L S",
    "D": "spare: FeSO4 on non-sulfide nights, or a fourth electrolyte",
    "E": "spare (six-module variant)",
    "F": "spare (six-module variant)",
}
# The 2026-11-06 deck, which the build video (../build-animation/render_build.py, 9 November) still draws.
OLD_ONDECK = {"names": ["A", "B", "C", "D"], "x": 76.0, "y": [45.0, 90.0, 135.0, 180.0], "rim": 63.0 + 4.6}
CABLE = {"A": "-Y"}  # A is the module built on 2026-11-24, on a 10-28/10-30 base: notch in -Y, so it goes in front
TIP_KEEPOUT = 24.0   # capped_vial_keepout.py's plan keep-out: 14 mm vial radius + 10 mm

# The same stocks as the 2026-11-06 deck: only DI water and acid stay in the 9-position holder, at its front.
HOLDER_STOCKS = {"DI water": (cu.HOLDER_X, cu.HOLDER_Y[0]), "1 M HNO3, trace metal": (cu.HOLDER_X, cu.HOLDER_Y[1])}
TIP_RACK_2 = {"a1": (291.332 - 25.0, 89.0), "a2": (282.832 - 25.0, 89.0), "pickup_z": 59.0}
CUP_BLOCK = (14.0, 216.0, 106.0, 275.0)   # its 3.2 mm base (../bom/cad/cad_build_parts.py)
PIP = base.PIP_OFF


# --- geometry helpers ----------------------------------------------------------------------------------
def rect_at(c, size):
    (x, y), (w, h) = c, size
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


def rect_rect_gap(a, b):
    """Plan gap between two rects (negative: they overlap by that much in the tighter direction)."""
    dx = max(b[0] - a[2], a[0] - b[2])
    dy = max(b[1] - a[3], a[1] - b[3])
    if dx < 0 and dy < 0:
        return max(dx, dy)
    return math.hypot(max(dx, 0.0), max(dy, 0.0))


def point_shape_gap(p, kind, geom):
    """Plan distance from point p to a rect or circle (0 or less: inside)."""
    px, py = p
    if kind == "rect":
        x0, y0, x1, y1 = geom
        if x0 <= px <= x1 and y0 <= py <= y1:
            return -min(px - x0, x1 - px, py - y0, y1 - py)
        return math.hypot(max(x0 - px, 0.0, px - x1), max(y0 - py, 0.0, py - y1))
    gx, gy, gr = geom
    return math.hypot(px - gx, py - gy) - gr


def slot_rect(x, y):
    return (x - SLOT_W / 2, y - SLOT_L / 2, x + SLOT_W / 2, y + SLOT_L / 2)


def module_slots(c):
    """Its four slots, each with the half it uses: '+' is the slot's +Y half (the slot is in front of the vial)."""
    x, y = c
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(((x + sx * SLOT_DX, y + sy * SLOT_DY), "-" if sy > 0 else "+"))
    return out


def on_grid(x, y, tol=1e-6):
    nx, ny = (x - GRID_X0) / PITCH_X, (y - GRID_Y0) / PITCH_Y
    return abs(nx - round(nx)) < tol and abs(ny - round(ny)) < tol


def corrosion_keys():
    d = json.loads(DECK_KEYS.read_text())
    keys = {name: [(p["x"], p["y"]) for p in part["pockets"]] for name, part in d["parts"].items()}
    keys.update(OTHER_KEYS)
    dx, dy = KEY_SHIFT
    return {name: [(x + dx, y + dy) for x, y in pts] for name, pts in keys.items()}


# --- check 1: the rigid-head rule ---------------------------------------------------------------------
def apply_layout(mods):
    base.obstacles, base.events = _PRISTINE
    cu.STOCKS = dict(HOLDER_STOCKS)
    cu.SPARE = {}
    cu.apply()
    base.TIP_RACK_2 = dict(TIP_RACK_2)
    cu_obstacles, cu_events = base.obstacles, base.events

    def obstacles():
        obs = list(cu_obstacles())
        for n, c in mods.items():
            obs.append((f"collar {n}", "rect", rect_at(c, COLLAR), COLLAR_TOP))
            obs.append((f"stirred vial {n}", "circle", (c[0], c[1], base.VIAL_R), STIR_CAP_TOP))
        return obs

    def events():
        ev = list(cu_events())
        for n, (x, y) in mods.items():
            tg = {f"stirred vial {n}", f"collar {n}"}
            ev.append((f"pipette draws stirred vial {n}", "pipette", (x, y), STIR_DRAW_Z, tg, "capper", base.ALL_CAPS))
            ev.append((f"capper decaps stirred vial {n}, tip on", "capper", (x, y), STIR_CAP_TOP, tg, "pipette", base.ALL_CAPS))
            ev.append((f"capper decaps stirred vial {n}, bare", "capper", (x, y), STIR_CAP_TOP, tg, "pipette_bare", base.ALL_CAPS))
        return ev

    base.obstacles, base.events = obstacles, events
    return cu_obstacles


# --- checks 2-5 ---------------------------------------------------------------------------------------
def slot_check(mods):
    keys = corrosion_keys()
    keyed = {(round(x, 3), round(y, 3)): name for name, pts in keys.items() for x, y in pts}
    used, problems, rows = {}, [], []
    for n, c in mods.items():
        for (sx, sy), half in module_slots(c):
            k = (round(sx, 3), round(sy, 3))
            if not on_grid(sx, sy):
                problems.append(f"{n}: slot ({sx:g}, {sy:g}) is not on the grid")
            if k in keyed:
                problems.append(f"{n}: slot ({sx:g}, {sy:g}) holds {keyed[k]}'s deck key")
            if (k, half) in used:
                problems.append(f"{n}: the {half}Y half of slot ({sx:g}, {sy:g}) is already {used[(k, half)]}'s")
            used[(k, half)] = n
            rows.append({"module": n, "slot": [sx, sy], "half_used": f"{half}Y"})
    shared = sorted({(s, tuple(sorted(v for (kk, _), v in used.items() if kk == s))) for (s, _), _ in used.items()
                     if sum(1 for (kk, _) in used if kk == s) > 1})
    front_row = sorted({r["slot"][1] for r in rows})[0]
    return {"slots": rows, "shared_by_neighbours": [{"slot": list(s), "modules": list(m)} for s, m in shared],
            "lowest_slot_row_y": front_row, "problems": problems}


def footprint_check(mods, cu_obstacles):
    items = [(name, kind, geom) for name, kind, geom, _ in cu_obstacles() if not name.startswith("electrode cap")]
    items.append(("cup block's base", "rect", CUP_BLOCK))
    items.append(("9-position holder", "rect", cu.HOLDER_RECT))
    out, problems = {}, []
    for n, c in mods.items():
        col = rect_at(c, COLLAR)
        gaps = []
        for name, kind, geom in items:
            if kind == "rect":
                g = rect_rect_gap(col, geom)
            else:
                gx, gy, gr = geom
                g = point_shape_gap((gx, gy), "rect", col) - gr
            gaps.append((g, name))
        for m, d in mods.items():
            if m != n:
                gaps.append((rect_rect_gap(col, rect_at(d, COLLAR)), f"collar {m}"))
        g, near = min(gaps)
        if g < 0.5:
            problems.append(f"collar {n} is {g:.1f} mm from {near}")
        # under the deck: the frame against every deck key's slot, and the other frames
        fr = rect_at(c, FRAME)
        ugaps = [(rect_rect_gap(fr, slot_rect(x, y)), f"{name}'s key at ({x:g}, {y:g})")
                 for name, pts in corrosion_keys().items() for x, y in pts]
        ugaps += [(rect_rect_gap(fr, rect_at(d, FRAME)), f"frame {m}") for m, d in mods.items() if m != n]
        ug, unear = min(ugaps)
        if ug < 0.5:
            problems.append(f"frame {n} is {ug:.1f} mm from {unear}, under the deck")
        out[n] = {"collar_rect": [round(v, 2) for v in col], "collar_nearest": {"mm": round(g, 1), "what": near},
                  "frame_rect": [round(v, 2) for v in fr], "frame_nearest_under_deck": {"mm": round(ug, 1), "what": unear}}
    return out, problems


def low_head_check(mods, all_obstacles):
    """Where the head comes lowest: nothing may stand within the tool's radius + 2 mm, at any height."""
    out, problems = {}, []
    for n, (x, y) in mods.items():
        spots = {
            "pipette tip while the capper decaps": ((x + PIP[0], y + PIP[1]), base.RADIUS["pipette"]),
            "capper while the pipette draws deep": ((x - PIP[0], y - PIP[1]), base.RADIUS["capper"]),
        }
        out[n] = {}
        for what, (p, r) in spots.items():
            gaps = [(point_shape_gap(p, kind, geom) - r, name) for name, kind, geom, _ in all_obstacles
                    if name not in (f"collar {n}", f"stirred vial {n}") and not name.startswith("electrode cap")]
            gaps.append((point_shape_gap(p, "rect", CUP_BLOCK) - r, "cup block's base"))
            g, near = min(gaps)
            gx, gy = (x, y) if what.startswith("pipette tip") else (x - PIP[0], y - PIP[1])
            inside = base.GANTRY["x"][0] <= gx <= base.GANTRY["x"][1] and base.GANTRY["y"][0] <= gy <= base.GANTRY["y"][1]
            if g < 2.0:
                problems.append(f"{n}, {what} at ({p[0]:g}, {p[1]:g}): {g:.1f} mm from {near}")
            if not inside:
                problems.append(f"{n}, {what}: the gantry at ({gx:g}, {gy:g}) is outside its range")
            out[n][what] = {"xy": [round(p[0], 1), round(p[1], 1)], "tool_radius_mm": r,
                            "nearest_mm": round(g, 1), "nearest": near}
    return out, problems


def travel_check():
    tip_end = base.TRAVEL_Z - base.HANG["pipette"]
    return {
        "tip_end_at_travel_z": tip_end,
        "over_a_stirred_cap_mm": round(tip_end - STIR_CAP_TOP, 1),
        "over_a_holder_cap_mm": round(tip_end - base.VIAL_CAP_TOP, 1),
        "over_the_old_on_deck_cap_mm": round(tip_end - OLD_ONDECK_CAP_TOP, 1),
        "note": "model heights. The old on-deck module's 4.4 mm proved too little on 2026-11-05 (the tip didn't "
                "clear its cap), hence that deck's staging move. A stirred cap now sits 18 mm below the holder's.",
    }


def run(mods, after_layout=None):
    """All five checks on one set of modules. after_layout() runs once the deck is laid out, before the
    checks (../bom/cad/tip_rack_1.py uses it to move the keyed parts onto rack 1's grid)."""
    cu_obstacles = apply_layout(mods)
    if after_layout:
        after_layout()
    summary = base.check()
    obs = base.obstacles()
    slots = slot_check(mods)
    feet, feet_problems = footprint_check(mods, cu_obstacles)
    low, low_problems = low_head_check(mods, obs)
    rigid_problems = [r for r in summary["events"] if r["problems"]]
    return {
        "modules": {n: {"vial_xy": list(c), "holds": CONTENTS.get(n, ""), "cable_leaves": CABLE.get(n, "-X")} for n, c in mods.items()},
        "rigid_head_check": {k: v for k, v in summary.items() if k != "events"},
        "rigid_head_problems": rigid_problems,
        "slot_check": slots,
        "footprint_check": feet,
        "footprint_problems": feet_problems,
        "low_head_check": low,
        "low_head_problems": low_problems,
        "problems": len(rigid_problems) + len(slots["problems"]) + len(feet_problems) + len(low_problems),
    }


def most_that_fit():
    """Every place a module could go (x 75-350, where both tools reach its vial; y 22.5-247.5), checked alone
    and in pairs with the same five checks, then the largest sets that pass together."""
    names = [f"M{i}" for i in range(24)]

    def ok(spots):
        return run(dict(zip(names, spots)))["problems"] == 0

    cands = [(25.0 * n, 22.5 + 45.0 * m) for n in range(3, 15) for m in range(6)]
    alone = [c for c in cands if ok([c])]
    adj = {c: set() for c in alone}
    for i, a in enumerate(alone):
        for b in alone[i + 1:]:
            if ok([a, b]):
                adj[a].add(b)
                adj[b].add(a)
    sets = []

    def grow(chosen, maybe, seen):  # Bron-Kerbosch: every maximal set of mutually compatible places
        if not maybe and not seen:
            sets.append(sorted(chosen))
        for v in list(maybe):
            grow(chosen + [v], maybe & adj[v], seen & adj[v])
            maybe, seen = maybe - {v}, seen | {v}

    grow([], set(alone), set())
    most = max(len(s) for s in sets)
    best = [s for s in sets if len(s) == most]
    return {"candidates": len(cands), "pass_alone": [list(c) for c in alone], "most": most,
            "largest_sets": [{"vials": [list(c) for c in s], "all_checks_pass": ok(s)} for s in best]}


# --- figure ---------------------------------------------------------------------------------------------
INK, INK2, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
BLUE, ORANGE, AQUA, RED = "#2a78d6", "#eb6834", "#1baf7a", "#c0392b"
SLOT_FC, KEY_FC = "#f1f0ec", "#b9b6ae"


def pill(ax, x, y, **kw):
    ax.add_patch(FancyBboxPatch((x - SLOT_W / 2 + 5.2, y - SLOT_L / 2 + 5.2), SLOT_W - 10.4, SLOT_L - 10.4,
                                boxstyle="round,pad=5.2", **kw))


def draw_panel(ax, mods, title):
    ax.set_facecolor(SURFACE)
    keyed = {(x, y) for pts in corrosion_keys().values() for x, y in pts}
    for n in range(16):
        for m in range(7):
            x, y = GRID_X0 + PITCH_X * n, GRID_Y0 + PITCH_Y * m
            pill(ax, x, y, fc=KEY_FC if (x, y) in keyed else SLOT_FC, ec="#d3d1ca", lw=0.5, zorder=1)
    ax.add_patch(Rectangle((base.GANTRY["x"][0], base.GANTRY["y"][0]), base.GANTRY["x"][1], base.GANTRY["y"][1],
                           fill=False, ec=MUTED, lw=0.8, ls=(0, (4, 3)), zorder=2))
    # corrosion parts and Ben's items
    x0, y0, x1, y1 = base.TRAY["rect"]
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#f6dccf", ec=ORANGE, lw=1, alpha=0.9, zorder=3))
    for i, sx in enumerate(base.STATION_X, start=1):
        ax.add_patch(Circle((sx, base.STATION_Y), 8, fc="white", ec=ORANGE, lw=0.9, zorder=4))
        ax.text(sx, base.STATION_Y, f"S{i}", ha="center", va="center", fontsize=6, color=INK, zorder=5)
    ax.text((x0 + x1) / 2, y1 - 6, "coupon tray", ha="center", va="center", fontsize=6.5, color=INK2, zorder=5)
    x0, y0, x1, y1 = CUP_BLOCK
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#ececea", ec=MUTED, lw=0.9, alpha=0.9, zorder=3))
    for cx, cy in cu.CUPS.values():
        ax.add_patch(Circle((cx, cy), 13, fc="white", ec=MUTED, lw=0.9, zorder=4))
    ax.text((x0 + x1) / 2, y1 - 6, "cup block", ha="center", va="center", fontsize=6.5, color=INK2, zorder=5)
    for rack, lab in ((base.TIP_RACK_1, "tip rack 1"), (TIP_RACK_2, "tip rack 2")):
        x0, y0, x1, y1 = base.rack_rect(rack)
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#dfe9f7", ec=BLUE, lw=0.9, alpha=0.9, zorder=3))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, lab, ha="center", va="center", fontsize=6.5, color=INK2, rotation=90, zorder=5)
    x0, y0, x1, y1 = base.TUBE_RACK["rect"]
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#ececea", ec=MUTED, lw=0.9, alpha=0.9, zorder=3))
    ax.text((x0 + x1) / 2, (y0 + y1) / 2, "tube rack", ha="center", va="center", fontsize=6.5, color=INK2, zorder=5)
    x0, y0, x1, y1 = cu.HOLDER_RECT
    ax.add_patch(Rectangle((x0, y0), x1 - x0, min(y1, 300) - y0, fc="#ececea", ec=MUTED, lw=0.9, alpha=0.9, zorder=3))
    for name, (hx, hy) in HOLDER_STOCKS.items():
        ax.add_patch(Circle((hx, hy), base.VIAL_R, fc="white", ec=BLUE, lw=0.9, zorder=4))
        ax.text(hx, hy, "DI" if name.startswith("DI") else "acid", ha="center", va="center", fontsize=5.8, color=INK, zorder=5)
    ax.text(cu.HOLDER_X, 200, "9-position\nholder", ha="center", va="center", fontsize=6.2, color=INK2, rotation=90, zorder=5)
    tw = cu.TIP_WASTE["c"]
    ax.add_patch(Circle(tw, 15, fc="white", ec=MUTED, lw=0.9, zorder=4))
    ax.text(tw[0], tw[1], "tip\nwaste", ha="center", va="center", fontsize=5.8, color=INK2, zorder=5)
    # the modules
    for n, (x, y) in mods.items():
        fx0, fy0, fx1, fy1 = rect_at((x, y), FRAME)
        ax.add_patch(Rectangle((fx0, fy0), fx1 - fx0, fy1 - fy0, fill=False, ec=INK2, lw=0.8, ls=(0, (3, 2)), zorder=6))
        cx0, cy0, cx1, cy1 = rect_at((x, y), COLLAR)
        ax.add_patch(Rectangle((cx0, cy0), cx1 - cx0, cy1 - cy0, fc="#d3f0e3", ec=AQUA, lw=1.1, zorder=7))
        for (sx, sy), half in module_slots((x, y)):
            ax.plot([sx], [sy + (6.25 if half == "+" else -6.25)], marker="o", ms=2.4, color=AQUA, zorder=8)
        ax.add_patch(Circle((x, y), CUP_R, fc="none", ec=AQUA, lw=0.8, zorder=8))
        ax.add_patch(Circle((x, y), 13.75, fc="white", ec=INK2, lw=0.9, zorder=8))
        ax.text(x, y, n, ha="center", va="center", fontsize=8, weight="bold", color=INK, zorder=9)
        side = CABLE.get(n, "-X")
        a, b = ((fx0, y), (fx0 - 9, y)) if side == "-X" else ((x - 8, fy0), (x - 8, fy0 - 9))
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=AQUA, lw=1.1, shrinkA=0, shrinkB=0), zorder=9)
        # the two low-head spots
        p = (x + PIP[0], y + PIP[1])
        ax.add_patch(Circle(p, base.RADIUS["pipette"], fc="none", ec=RED, lw=0.8, ls=(0, (2, 1.5)), zorder=9))
        ax.plot(*p, marker="x", color=RED, ms=4.5, mew=1.2, zorder=10)
        q = (x - PIP[0], y - PIP[1])
        ax.add_patch(Circle(q, base.RADIUS["capper"], fc="none", ec=BLUE, lw=0.8, ls=(0, (2, 1.5)), zorder=9))
        ax.plot(*q, marker="+", color=BLUE, ms=5.5, mew=1.2, zorder=10)
    ax.set_xlim(-12, 412)
    ax.set_ylim(-18, 300)
    ax.set_aspect("equal")
    ax.set_xlabel("deck x, mm", fontsize=8, color=INK2)
    ax.set_ylabel("deck y, mm", fontsize=8, color=INK2)
    ax.tick_params(labelsize=7, colors=INK2)
    ax.set_title(title, fontsize=9.5, loc="left", color=INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def draw(path_png):
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 6.6), dpi=130)
    draw_panel(axes[0], FOUR, "Four under-deck stir modules, A-D, in a column at x 75 (the build)")
    draw_panel(axes[1], SIX, "Six: E and F in a second column at x 175, 100 mm to the right")
    handles = [
        Patch(fc="#d3f0e3", ec=AQUA, label="collar, on the deck (37 × 44 mm); dots: the half-slots it uses"),
        Patch(fc="none", ec=INK2, ls=(0, (3, 2)), label="frame and drive, under the deck (49 × 44 mm)"),
        Line2D([], [], color=AQUA, marker=r"$\rightarrow$", ls="none", ms=9, label="cable, under the deck"),
        Patch(fc=SLOT_FC, ec="#d3d1ca", label="deck slot (10.5 × 25 mm)"),
        Patch(fc=KEY_FC, ec="#d3d1ca", label="slot with a corrosion part's or tip rack 1's key"),
        Line2D([], [], color=RED, marker="x", ls="none", ms=6, mew=1.2, label="tipped pipette while the capper decaps (vial + 55, 11)"),
        Line2D([], [], color=BLUE, marker="+", ls="none", ms=7, mew=1.2, label="capper while the pipette draws deep (vial − 55, 11)"),
        Patch(fc="none", ec=MUTED, ls=(0, (4, 3)), label="capper's working range"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=7, frameon=False, bbox_to_anchor=(0.5, 0.035))
    fig.text(0.01, 0.008, "CubOS deck frame of Ben's 2026-10-02 calibration; slot grid from bom/cad/deck_keys.py (±2 mm). "
             "The module is byu-vcl#348's under-deck stirrer (v2 frame, 2026-11-24). Proposal: teach every position.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(path_png)
    plt.close(fig)


def main():
    four = run(FOUR)
    six = run(SIX)
    six["most_that_fit"] = most_that_fit()
    result = {
        "made_by": "deck_stir.py",
        "module": {
            "source": "byu-vcl PR #348, hardware/vial-stirrer-cubxl/under-deck/ (branch claude/issue-133-20261116-2143 at 467ced4)",
            "collar_mm": COLLAR, "collar_top_above_deck_mm": COLLAR_TOP, "frame_mm": FRAME,
            "drive_below_deck_underside_mm": DRIVE_BELOW, "slots_from_vial_mm": [SLOT_DX, SLOT_DY],
            "vial_rim_z": STIR_RIM, "cap_top_z": STIR_CAP_TOP, "draw_z": STIR_DRAW_Z,
            "vial_positions": "x = 25 n, y = 22.5 + 45 m: midway between two slot columns and two slot rows",
        },
        "travel_check": travel_check(),
        "four": four,
        "six": six,
        "keepout_note": f"capped_vial_keepout.py's {TIP_KEEPOUT:g} mm plan keep-out is height-blind: it was written for "
                        "the raised on-deck vial, and will still flag passes over the stirred vials that now clear by height.",
    }
    (HERE / "deck-stir-check.json").write_text(json.dumps(result, indent=1) + "\n")
    draw(HERE / "deck-stir.png")
    brief = {}
    for name, r in (("four", four), ("six", six)):
        brief[name] = {
            "rigid_head": {k: r["rigid_head_check"][k] for k in ("events_checked", "events_with_problems")},
            "problems": r["problems"],
            "rigid_head_problems": [(p["event"], p["problems"]) for p in r["rigid_head_problems"]],
            "slot_problems": r["slot_check"]["problems"],
            "footprint_problems": r["footprint_problems"],
            "low_head_problems": r["low_head_problems"],
            "tightest": r["rigid_head_check"]["tightest_pass_mm"],
        }
    brief["most_that_fit"] = {k: six["most_that_fit"][k] for k in ("candidates", "most")}
    brief["most_that_fit"]["largest_sets"] = len(six["most_that_fit"]["largest_sets"])
    print(json.dumps({"travel": result["travel_check"], **brief}, indent=1))


if __name__ == "__main__":
    main()
