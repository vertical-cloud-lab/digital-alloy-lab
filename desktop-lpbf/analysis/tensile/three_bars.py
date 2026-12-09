"""Three sub-size E8 bars a build, for replicates (issue #338, Sterling's question of 2026-12-09). Design study only.

For FT-1T, the full machine's flat module (B) and upright bars under C, against the two-bar layouts of tensile-bars.md:
  1. the plate for three 104 x 13 x 8 mm blanks laid flat (XY), and for C three upright (ZX) blanks;
  2. powder per build and build time (plates.py's constants), and the smallest powder load that runs the build;
  3. scan angles and the beam's footprint at every opening of the lid or window stack (optics_reach.py's methods);
  4. the smallest powder load for the small plates (the full machine's S25 and M50, FT-1's Ø40 and a Ø25 sleeve) for a
     build of density cubes;
  5. top views of the layouts.
The cross-flow is in three_bars_cfd.py (the full machine) and ft1_cfd/ft1_three_bars.py (FT-1).

Layout rules: blanks 3 mm from the plate's edge as before, and 3 mm apart (2 mm in the two-bar layouts). Spatter travels
mainly downstream, so blanks one behind another in the gas trade it whatever the gap; the gap is not what controls it. The
exposure order is: the downstream blank first, moving against the gas. The gap only has to keep neighbors from bridging,
and the CFD shows the gas indifferent to it between 2 and 5 mm (three_bars_cfd.md), so 3 mm. On FT-1 the blanks also stay
16 mm or more from the lens axis (PR 294's back-reflection rule), so FT-1T3's plate grows toward +y only (downstream, away
from the nozzle), its center 8.5 mm behind the Ø40's.

The smallest powder load = the powder dosed for the build (the repo's 1.8 x the bed volume at 50 % packing, 2.41 g per cm3
of bed) + 0.5 mm of levelling doses before the first layer + the heel that stays in the dosing path when the last dose has
gone (estimated from the CAD's dimensions: see HEEL). Density cubes: a 10 mm build.

Run: /tmp/venv/bin/python desktop-lpbf/analysis/tensile/three_bars.py
Writes analysis/out/tensile/three_bars.json, three_bars.md and three_bars.png.
"""
from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[0] / "out" / "tensile"


def _load(name):
    spec = importlib.util.spec_from_file_location(f"tensile_{name}", HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


PL = _load("plates")
OR = _load("optics_reach")
import matplotlib.pyplot as plt  # noqa: E402  (plates.py has set the Agg backend)
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

G_MM = PL.G_PER_CM3_BED / 10.0          # g dosed per cm2 of plate per mm of build
BULK = 2.68 * 0.50                      # g/cm3, loose powder in a hopper (the repo's 50 % packing)
LEVEL_MM = 0.5                          # levelling doses before the first layer
CUBES_MM = 10.0                         # a build of density cubes
GAP3 = 3.0                              # gap between blanks in the three-bar layouts

# ---- heels: powder left in the dosing path when the last dose has gone (estimates from the CAD's dimensions) -----------
# Full machine (module_params.py, lpbf_low.py): each reservoir's 8 mm outlet slot through its 4 mm gate, plus the metering
# base's 12 x 100 x 10 mm dose opening under the slot, which powder fills under the slot and ~10 mm past each end, plus
# ~1 cm3 in the fluted roller. An insert that shortens a slot leaves a stagnant wedge at each blocked end (45 deg repose
# across the reservoir's depth). FT-1: the moving hopper's V bottom (geom.py: 20 mm wide at 4 mm up, 3 mm at the slot) and
# ~1 cm3 on the walls, per 46 mm of hopper.
def heel_full(slot, insert_from=None, depth_x=None):
    v = 8.0 * slot * 4.0 + 12.0 * (slot + 20.0) * 10.0 + 1000.0           # mm3
    if insert_from:                                                          # stagnant ends where the insert blocks the slot
        blocked = (insert_from - slot) / 2.0
        v += 2 * 0.5 * blocked * blocked * depth_x
    return v / 1000.0 * BULK


def heel_ft1(hopper_len):
    return ((3.0 + 20.0) / 2 * 4.0 * hopper_len + 1000.0 * hopper_len / 46.0) / 1000.0 * BULK


RES = {"S": dict(slot=45.0, cm3=38.0), "M": dict(slot=70.0, cm3=97.0), "L": dict(slot=95.0, cm3=233.0)}   # modules.md §3
for r in RES.values():
    r["fill80_g"] = 0.8 * r["cm3"] * BULK

# ---- layouts --------------------------------------------------------------------------------------------------------------
# rects (x0, x1, y0, y1). Full machine: origin on the module's and the lens's axis, gas in -y. FT-1: origin on the Ø40
# plate's center, the lens axis at (0, -30), gas in +y.
def flat_bars(n, gap, y_first):
    return [(-52.0, 52.0, y_first + i * (13.0 + gap), y_first + i * (13.0 + gap) + 13.0) for i in range(n)]


def edge_bars(n, gap, y_first):
    return [(-52.0, 52.0, y_first + i * (8.0 + gap), y_first + i * (8.0 + gap) + 8.0) for i in range(n)]


def upright_row(n, gap, along="x"):
    """n upright blanks (13 x 8 mm section) side by side across the gas (along x), 8 mm along x and 13 along y."""
    w = n * 8.0 + (n - 1) * gap
    return [(-w / 2 + i * (8.0 + gap), -w / 2 + i * (8.0 + gap) + 8.0, -6.5, 6.5) for i in range(n)]


def upright_grid(nx, ny, gap):
    wx, wy = nx * 8.0 + (nx - 1) * gap, ny * 13.0 + (ny - 1) * gap
    return [(-wx / 2 + i * (8.0 + gap), -wx / 2 + i * (8.0 + gap) + 8.0, -wy / 2 + j * (13.0 + gap), -wy / 2 + j * (13.0 + gap) + 13.0)
            for i in range(nx) for j in range(ny)]


M50_D, L75_D, S25_D = 50.5, 75.8, 25.2          # module_params.py: plate diameters (bore less the cold clearance)
LAYOUTS = {
    # full machine
    "Full B (two bars, as studied)": dict(machine="full", shape="rect", plate=(-56, 56, -17, 17), bars=flat_bars(2, 2.0, -14.0),
                                          height=11.0, orient="XY", reservoir=("M", 70.0, 45.0)),
    "Full B3 (three bars)": dict(machine="full", shape="rect", plate=(-56, 56, -25.5, 25.5), bars=flat_bars(3, GAP3, -22.5),
                                 height=11.0, orient="XY", reservoir=("L", 95.0, 70.0)),
    "Full B, three bars on edge": dict(machine="full", shape="rect", plate=(-56, 56, -17, 17), bars=edge_bars(3, 2.0, -14.0),
                                       height=16.0, orient="XZ", reservoir=("L", 95.0, 45.0)),
    "Full C on the L75 (six upright, as studied)": dict(machine="full", shape="round", d=L75_D, bars=upright_grid(3, 2, 2.0),
                                                        height=107.0, orient="ZX", reservoir=("side", None, None)),
    "Full C on the M50 (three upright, one row)": dict(machine="full", shape="round", d=M50_D, bars=upright_row(3, GAP3),
                                                       height=107.0, orient="ZX", reservoir=("side", None, None)),
    "Full C on the M50 (six upright)": dict(machine="full", shape="round", d=M50_D, bars=upright_grid(3, 2, GAP3),
                                            height=107.0, orient="ZX", reservoir=("side", None, None)),
    # FT-1
    "FT-1T (two bars, as studied)": dict(machine="ft1", shape="rect", plate=(-56, 56, -17, 17), bars=flat_bars(2, 2.0, -14.0),
                                         height=11.0, orient="XY", hopper=46.0),
    "FT-1T3 (three bars)": dict(machine="ft1", shape="rect", plate=(-56, 56, -17, 34), bars=flat_bars(3, GAP3, -14.0),
                                height=11.0, orient="XY", hopper=57.0),
    "FT-1T, three bars on edge": dict(machine="ft1", shape="rect", plate=(-56, 56, -17, 17), bars=edge_bars(3, 2.0, -14.0),
                                      height=15.0, orient="XZ", hopper=46.0, note="2 mm base (wire EDM), so 15 mm fits the X-VSR20A"),
}
# the small plates: (machine, plate diameter, the dosing path that serves it)
SMALL = {
    "Full S25 (Ø25.2)": dict(machine="full", d=S25_D, heel=("S", 45.0)),
    "Full M50 (Ø50.5)": dict(machine="full", d=M50_D, heel=("M", 70.0)),
    "Full L75 (Ø75.8)": dict(machine="full", d=L75_D, heel=("L", 95.0)),
    "FT-1 Ø40 (Ø39.8, as designed)": dict(machine="ft1", d=39.8, heel=("hopper", 46.0)),
    "FT-1 Ø25 sleeve in the Ø40 well (Ø24.8)": dict(machine="ft1", d=24.8, heel=("hopper", 30.0)),
}


def plate_area_cm2(L):
    if L["shape"] == "round":
        return math.pi * (L["d"] / 2) ** 2 / 100.0
    x0, x1, y0, y1 = L["plate"]
    return (x1 - x0) * (y1 - y0) / 100.0


def heel_of(L):
    if L["machine"] == "ft1":
        return heel_ft1(L["hopper"])
    kind, full_slot, slot = L["reservoir"]
    if kind == "side":
        return None
    depth = {"S": 26.0, "M": 26.0, "L": 48.0}[kind]
    return heel_full(slot, insert_from=full_slot if slot < full_slot else None, depth_x=depth)


def build(L):
    a = plate_area_cm2(L)
    area_scan = sum((r[1] - r[0]) * (r[3] - r[2]) for r in L["bars"])
    v, h = PL.PROC[L["machine"]]
    t_layer = area_scan / (v * h) + PL.JUMP_S + PL.RECOAT_S
    layers = L["height"] / PL.LAYER
    dosed = a * L["height"] * G_MM
    heel = heel_of(L)
    out = dict(n=len(L["bars"]), area_cm2=a, g_per_mm=a * G_MM, dosed_g=dosed, levelling_g=a * LEVEL_MM * G_MM, heel_g=heel,
               min_load_g=None if heel is None else dosed + a * LEVEL_MM * G_MM + heel,
               hopper_cm3=(dosed + a * LEVEL_MM * G_MM + (heel or 0.0)) / BULK,
               scan_mm2_layer=area_scan, scan_s_layer=area_scan / (v * h), layer_s=t_layer, layers=layers,
               build_h=layers * t_layer / 3600.0, scanned_share=area_scan / (a * 100.0))
    # the laser's average heat into the plate scales with the share of each layer the laser is on
    out["laser_on_share"] = out["scan_s_layer"] / t_layer
    return out


def checks(name, L):
    """Fit, scan angles and the beam at the lid or window stack."""
    bars = L["bars"]
    res = {}
    if L["machine"] == "full":
        far = max(math.hypot(x, y) for r in bars for x in r[:2] for y in r[2:])
        res["far_corner_r_mm"] = far
        res["scan_x_rad"] = max(abs(x) for r in bars for x in r[:2]) / 160.0
        res["scan_y_rad"] = max(abs(y) for r in bars for y in r[2:]) / 160.0
        res["inside_galvo"] = max(res["scan_x_rad"], res["scan_y_rad"]) <= 0.35
        res["inside_lens_field"] = max(max(abs(x) for r in bars for x in r[:2]), max(abs(y) for r in bars for y in r[2:])) <= 55.3
        if L["shape"] == "rect":
            fp = OR.full_footprints(bars)
            res["lid_stack"] = {k: dict(drawn_d=v["drawn_d"], x_by_y=v["worst_x_by_y"], round_d=v["worst_round_d"]) for k, v in fp.items()}
        else:
            r_edge = L["d"] / 2 - PL.MARGIN
            res["fits_plate"] = far <= r_edge
            res["inside_lid_as_drawn_k033"] = far <= 22.5
    else:
        pts = OR._outline_rects(bars)
        a = OR.ft1_apertures(pts, (0.0, -30.0), (0.0, -11.0))
        res["scan_x_rad"], res["scan_y_rad"] = a["scan_x_rad"], a["scan_y_rad"]
        res["nearest_to_lens_axis_mm"] = a["nearest_to_axis_mm"]
        res["farthest_from_lens_axis_mm"] = a["scan_r_max_mm"]
        res["inside_galvos"] = a["within_galvos"]
        res["inside_lens_field"] = a["within_lens_field"]
        res["stack"] = {k: dict(drawn_d=v["drawn_d"], margin_mm=v["worst_margin_mm"], needed_d_own_center=v["worst_needed_d_own"],
                                footprint=v["worst_footprint"], own_center=v["per_k"][max(v["per_k"])]["own_center"])
                        for k, v in a["apertures"].items()}
    return res


def small_plate(name, s):
    a = math.pi * (s["d"] / 2) ** 2 / 100.0
    kind, slot = s["heel"]
    heel = heel_ft1(slot) if kind == "hopper" else heel_full(slot)
    dose = a * CUBES_MM * G_MM
    lev = a * LEVEL_MM * G_MM
    fill = RES[kind]["fill80_g"] if kind in RES else None
    return dict(machine=s["machine"], d=s["d"], area_cm2=a, g_per_mm=a * G_MM, cubes_mm=CUBES_MM, dosed_g=dose, levelling_g=lev,
                heel_g=heel, min_load_g=dose + lev + heel, reservoir=kind, reservoir_fill80_g=fill,
                max_build_mm_one_fill=None if fill is None else (fill - heel - lev) / (a * G_MM))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = dict(assumptions=dict(gap_three_bars_mm=GAP3, edge_mm=PL.MARGIN, g_per_cm3_bed=PL.G_PER_CM3_BED, bulk_g_cm3=BULK,
                                levelling_mm=LEVEL_MM, density_cube_build_mm=CUBES_MM, layer_mm=PL.LAYER, recoat_s=PL.RECOAT_S,
                                process=PL.PROC, reservoirs=RES),
               layouts={}, small_plates={})
    for name, L in LAYOUTS.items():
        res["layouts"][name] = dict(layout=L, build=build(L), checks=checks(name, L))
    for name, s in SMALL.items():
        res["small_plates"][name] = small_plate(name, s)
    (OUT / "three_bars.json").write_text(json.dumps(res, indent=1, default=float))

    T = ["# Three sub-size E8 bars a build: layouts, powder, time, optics and the smallest loads", "",
         "Written by `analysis/tensile/three_bars.py` (issue #338, 2026-12-09). Blanks 104 × 13 × 8 mm (flat, XY), 104 × 8 × 13 "
         f"(on edge, XZ) or 13 × 8 × 104 (upright, ZX); {PL.MARGIN:g} mm from the plate's edge; three-bar layouts {GAP3:g} mm apart "
         f"(two-bar layouts 2 mm). Powder: {PL.G_PER_CM3_BED:.2f} g dosed per cm³ of bed. Smallest load = dosed + {LEVEL_MM:g} mm of "
         "levelling doses + the heel left in the dosing path (estimated from the CAD). Time: the full machine at 1.1 m/s and 182 µm "
         "hatch, FT-1 at 1.25 m/s and 100 µm with no heat dwell, 30 µm layers, 8 s recoat.", "",
         "## Layouts", "",
         "| Layout | Bars | Plate | Build height | Dosed | Smallest load (heel) | Hopper or reservoir it needs | Build time | Laser on, share of each layer |",
         "|---|---|---|---|---|---|---|---|---|"]
    for name, r in res["layouts"].items():
        L, b = r["layout"], r["build"]
        plate = f"Ø{L['d']:g}" if L["shape"] == "round" else f"{L['plate'][1] - L['plate'][0]:g} × {L['plate'][3] - L['plate'][2]:g}"
        load = "–" if b["min_load_g"] is None else f"{b['min_load_g']:.0f} g ({b['heel_g']:.0f} g)"
        need = (f"{b['hopper_cm3']:.0f} cm³ hopper" if L["machine"] == "ft1" else
                ("side reservoir with an auger" if L["reservoir"][0] == "side" else
                 f"{L['reservoir'][0]}, outlet {L['reservoir'][2]:g} mm ({RES[L['reservoir'][0]]['fill80_g']:.0f} g at 80 %)"))
        T.append(f"| {name} | {b['n']} {L['orient']} | {plate} | {L['height']:g} mm | {b['dosed_g']:.0f} g | {load} | {need} | "
                 f"{b['build_h']:.1f} h | {100 * b['laser_on_share']:.0f} % |")
    T += ["", "## Scan angles and the beam at the lid or window stack", "",
          "Full machine (f = 160, basiCube 20 ±0.35 rad, lens field ±55.3 mm a side). The beam's x × y footprint and the round "
          "opening that would pass it, the largest over k 0.33–0.62, < 0.1 % clipped:", "",
          "| Opening | Drawn Ø | " + " | ".join(n for n, r in res["layouts"].items() if "lid_stack" in r["checks"]) + " |",
          "|---|---|" + "---|" * sum(1 for r in res["layouts"].values() if "lid_stack" in r["checks"])]
    names_full = [n for n, r in res["layouts"].items() if "lid_stack" in r["checks"]]
    for op in res["layouts"][names_full[0]]["checks"]["lid_stack"]:
        row = [op, f"{res['layouts'][names_full[0]]['checks']['lid_stack'][op]['drawn_d']:g}"]
        for n in names_full:
            v = res["layouts"][n]["checks"]["lid_stack"][op]
            row.append(f"{v['x_by_y'][0]:.0f} × {v['x_by_y'][1]:.0f}; Ø{v['round_d']:.0f}")
        T.append("| " + " | ".join(row) + " |")
    T += ["", "| Layout | Scan x / y (rad) | Far corner r (mm) | Inside the galvos and the lens field | Fits / inside the lid stack as drawn (r 22.5, k 0.33) |",
          "|---|---|---|---|---|"]
    for n, r in res["layouts"].items():
        c = r["checks"]
        if r["layout"]["machine"] != "full":
            continue
        fit = ("–" if "fits_plate" not in c else f"{'yes' if c['fits_plate'] else 'NO'} / {'yes' if c['inside_lid_as_drawn_k033'] else 'NO'}")
        T.append(f"| {n} | {c['scan_x_rad']:.3f} / {c['scan_y_rad']:.3f} | {c['far_corner_r_mm']:.1f} | "
                 f"{'yes' if c['inside_galvo'] and c['inside_lens_field'] else 'NO'} | {fit} |")
    T += ["", "FT-1 (f = 254.4, galvo 1 ±0.26 rad on x, galvo 2 ±0.40 on y, LINOS field 157 × 157 mm; the lens axis 30 mm in "
          "front of the Ø40's center; PR 294's model, k 0.58–0.86, the beam to 2w). Margin against the stack as drawn "
          "(negative: clipped) and the diameter each opening needs if centered on the beam:", "",
          "| Layout | Scan x / y (rad) | Nearest / farthest from the lens axis (mm) | Cover-slide holder Ø44 | Window CA Ø45.72 | Beam tube Ø54 (z est.) | Beam at the window, x × y; its center |",
          "|---|---|---|---|---|---|---|"]
    for n, r in res["layouts"].items():
        c = r["checks"]
        if r["layout"]["machine"] != "ft1":
            continue
        s = c["stack"]
        cells = [f"{v['margin_mm']:+.1f}; Ø{v['needed_d_own_center']:.0f}" for v in s.values()]
        w = s["window clear aperture"]
        T.append(f"| {n} | {c['scan_x_rad']:.3f} / {c['scan_y_rad']:.3f} | {c['nearest_to_lens_axis_mm']:.0f} / "
                 f"{c['farthest_from_lens_axis_mm']:.0f} | " + " | ".join(cells)
                 + f" | {w['footprint'][0]:.0f} × {w['footprint'][1]:.0f}; y {w['own_center'][1]:+.1f} |")
    T += ["", "## The small plates: the smallest powder load for a build of density cubes", "",
          f"A {CUBES_MM:g} mm build, plus {LEVEL_MM:g} mm of levelling doses and the dosing path's heel.", "",
          "| Plate | g per mm of build | Dosed, 10 mm | Heel (est.) | Smallest load | Reservoir or hopper | Its 80 % fill | Build one fill covers |",
          "|---|---|---|---|---|---|---|---|"]
    for n, s in res["small_plates"].items():
        fill = "–" if s["reservoir_fill80_g"] is None else f"{s['reservoir_fill80_g']:.0f} g"
        cov = "–" if s["max_build_mm_one_fill"] is None else f"{s['max_build_mm_one_fill']:.0f} mm"
        T.append(f"| {n} | {s['g_per_mm']:.2f} | {s['dosed_g']:.0f} g | {s['heel_g']:.0f} g | **{s['min_load_g']:.0f} g** | "
                 f"{s['reservoir']} | {fill} | {cov} |")
    (OUT / "three_bars.md").write_text("\n".join(T) + "\n")
    print("\n".join(T))

    # top views
    names = list(LAYOUTS)
    fig, axs = plt.subplots(2, 5, figsize=(20, 9.2))
    for ax in axs.ravel():
        ax.set_visible(False)
    order = [n for n in names if LAYOUTS[n]["machine"] == "full"] + [n for n in names if LAYOUTS[n]["machine"] == "ft1"]
    slots = list(axs[0]) + list(axs[1])
    for ax, n in zip(slots[:6] + slots[6:], order):
        L = LAYOUTS[n]
        ax.set_visible(True)
        ax.set_aspect("equal")
        lim = 70
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim + (8 if L["machine"] == "ft1" else 0), lim + (8 if L["machine"] == "ft1" else 0))
        if L["shape"] == "round":
            ax.add_patch(Circle((0, 0), L["d"] / 2, fc="#e8e6e1", ec="#52514e", lw=1.2))
            ax.add_patch(Circle((0, 0), 22.5, fill=False, ec="#d6a32a", lw=1.0, ls=":"))
        else:
            x0, x1, y0, y1 = L["plate"]
            ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=5", fc="#e8e6e1", ec="#52514e", lw=1.2))
        col = {"XY": ("#eb6834", "#9c3d17"), "XZ": ("#2a78d6", "#1a4c8a"), "ZX": ("#1baf7a", "#0d6b4a")}[L["orient"]]
        for x0, x1, y0, y1 in L["bars"]:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col[0], ec=col[1], alpha=0.85, lw=0.8))
        if L["machine"] == "ft1":
            ax.plot([0], [-30], marker="+", color="#2a78d6", ms=9)
            ax.add_patch(Circle((0, -30), 16.0, fill=False, ec="#c0392b", lw=0.9, ls=":"))
            ax.annotate("", xy=(-62, 30), xytext=(-62, -10), arrowprops=dict(arrowstyle="->", color="#52514e"))
            ax.text(-60, 10, "gas", fontsize=7, color="#52514e")
        else:
            ax.plot([0], [0], marker="+", color="#2a78d6", ms=9)
            ax.annotate("", xy=(-62, -30), xytext=(-62, 10), arrowprops=dict(arrowstyle="->", color="#52514e"))
            ax.text(-60, -10, "gas", fontsize=7, color="#52514e")
        b = res["layouts"][n]["build"]
        ax.set_title(f"{n}\n{b['n']} {L['orient']} · {L['height']:g} mm tall · {b['dosed_g']:.0f} g dosed · {b['build_h']:.1f} h", fontsize=8)
        ax.tick_params(labelsize=7)
    fig.text(0.5, 0.01, "Orange: blanks laid flat (XY, 104 × 13). Blue: on edge (XZ, 104 × 8). Green: upright (ZX, 13 × 8 sections). "
             "Blue +: the lens axis. Gold dotted: the radius today's lid stack passes at k 0.33 (full machine). Red dotted: FT-1's 16 mm "
             "keep-off round its lens axis. Arrows: the cross-flow (−y on the full machine, +y on FT-1). x is the recoat direction.",
             ha="center", fontsize=8.5, wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 1), h_pad=2.5)
    fig.savefig(OUT / "three_bars.png", dpi=120)
    print("wrote", OUT / "three_bars.png")


if __name__ == "__main__":
    main()
