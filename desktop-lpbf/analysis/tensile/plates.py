"""Tensile specimens on the desktop LPBF plates (issue #338): what fits, what it costs in powder and time, and sketches.

Design study only: nothing in the model changes. Every number here is a named assumption; tensile-bars.md gives the
sources. Run: /tmp/venv/bin/python desktop-lpbf/analysis/tensile/plates.py
Writes analysis/out/tensile/plates.json, plates.md, plates.png (top views of every candidate plate with its bars, the
scan limits and the lid-stack reach) and specimens.png (the specimens and their blanks to scale).

Conventions: x is the recoat direction (FT-1 and the full machine alike), the cross-flow runs along y, z is up.
A bar "flat" lies in the XY plane with its length along x (ISO/ASTM 52921: XYZ); "on edge" has its width along z (XZY);
"upright" has its length along z (ZXY or ZYX).
"""
from __future__ import annotations

import json
import math
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[0] / "out" / "tensile"

# ---------------------------------------------------------------------------------------------------------------------
# Specimens (ASTM E8/E8M; the dimensions and their sources are in tensile-bars.md section 1)
# ---------------------------------------------------------------------------------------------------------------------
# Machining allowance: 1 mm a side on faces that are machined (tensile-bars.md 1.3), 2 mm on the length, and a 3 mm
# sacrificial base under every part for the cut off the plate (band saw or wire EDM).
STOCK, STOCK_L, BASE = 1.0, 2.0, 3.0
SPEC = {
    # name: overall length L, grip width C (or grip diameter), thickness T (flat) or None (round), reduced section,
    # and the gauge length; blank = what is printed
    "E8 sub-size flat, T 6": dict(L=100.0, C=10.0, T=6.0, W=6.0, G=25.0, A=32.0, R=6.0, B=30.0, kind="flat"),
    "E8 sub-size flat, T 3": dict(L=100.0, C=10.0, T=3.0, W=6.0, G=25.0, A=32.0, R=6.0, B=30.0, kind="flat"),
    "E8M round, D 6 (G 30)": dict(L=72.0, C=10.0, T=None, W=6.0, G=30.0, A=36.0, R=6.0, kind="round"),
    "E8M round, D 4 (G 20)": dict(L=54.0, C=8.0, T=None, W=4.0, G=20.0, A=24.0, R=4.0, kind="round"),
    "E8M round, D 2.5 (G 12.5)": dict(L=40.0, C=6.0, T=None, W=2.5, G=12.5, A=20.0, R=2.0, kind="round"),
}


def blank(s):
    """Printed blank (length x width x height when laid flat), with machining stock on every face."""
    L = s["L"] + 2 * STOCK_L
    if s["kind"] == "flat":
        return L, s["C"] + 2 * 2 * STOCK, s["T"] + 2 * STOCK      # the profile is milled from a rectangle: 2 mm a side on the width
    d = s["C"] + 2 * STOCK
    return L, d, d                                                  # a square bar that is turned to the round


def footprints(s):
    L, w, h = blank(s)
    return {
        "flat (XYZ)": dict(fx=L, fy=w, height=h + BASE),
        "on edge (XZY)": dict(fx=L, fy=h, height=w + BASE),
        "upright (ZXY)": dict(fx=w, fy=h, height=L + BASE),
    }


# ---------------------------------------------------------------------------------------------------------------------
# Plates: today's and the candidates. scan = per-axis half-field (mm) the galvo and lens reach; lid = the radius the lid
# stack passes with < 0.1 % clipped at the low end of k (optics_reach.py); stroke = build height
# ---------------------------------------------------------------------------------------------------------------------
PLATES = {
    # full machine (PR #266): f = 160 mm, basiCube 20 (+/-0.35 rad -> +/-56 mm), FTH160-1064 field 110.6 mm square
    "Full: L75 today": dict(machine="full", shape="round", d=75.8, stroke=40.0, scan_half=55.3, lid_r=(22.5, 33.5),
                            note="largest module today; the Ø36 field stop limits the reach to 22-34 mm"),
    "Full A: Ø120 round module": dict(machine="full", shape="round", d=119.6, stroke=40.0, scan_half=55.3, lid_r=(55.0, 55.0),
                                      note="lid stack rebuilt for r 55 (Ø4 in. window); chamber 44 mm deeper"),
    "Full B: 112 x 34 rectangular module": dict(machine="full", shape="rect", w=112.0, h=34.0, stroke=40.0, scan_half=55.3,
                                                lid_r=(55.0, 55.0), note="along x in today's chamber; lid stack rebuilt for r 55"),
    "Full C: L75, 110 mm stroke": dict(machine="full", shape="round", d=75.8, stroke=110.0, scan_half=55.3, lid_r=(22.5, 33.5),
                                       note="upright bars; the lid stack as drawn passes r 22-34"),
    # FT-1 (PR 294): f = 254 mm lens and hurrySCAN 25: filled in from the fast-track study (tensile-bars.md section 4)
    "FT-1: Ø40 today": dict(machine="ft1", shape="round", d=40.0, stroke=15.0, scan_half=78.0, lid_r=(None, None),
                            note="as designed in PR 294"),
    "FT-1 A: Ø120 round plate": dict(machine="ft1", shape="round", d=120.0, stroke=15.0, scan_half=78.0, lid_r=(None, None),
                                     note="new plate, heater and Z stage"),
    "FT-1 B: 112 x 34 rectangular plate": dict(machine="ft1", shape="rect", w=112.0, h=34.0, stroke=15.0, scan_half=78.0,
                                               lid_r=(None, None), note="new plate, heater and walls on the same Z stage"),
}

# powder and time (requirements_budgets.py and analysis/optics/beam_path.py): AlSi10Mg, 50 % bed packing, 1.8 dose factor
RHO_SOLID, PACK_BED, DOSE = 2.68, 0.50, 1.8
G_PER_CM3_BED = RHO_SOLID * PACK_BED * DOSE        # 2.41 g of powder dosed per cm3 of bed
LAYER = 0.030                                      # mm
V_SCAN, HATCH = 1100.0, 0.182                      # mm/s and mm: 96 um spot, the EOS hatch/spot ratio (beam_path.py)
RECOAT_S, JUMP_S = 8.0, 0.2                        # s a layer


def plate_area_cm2(p):
    return (math.pi * (p["d"] / 2) ** 2 if p["shape"] == "round" else p["w"] * p["h"]) / 100.0


def fits(p, rects, margin=3.0):
    """Every rectangle (x0, x1, y0, y1) inside the plate less a margin, and inside the scan's per-axis reach."""
    for x0, x1, y0, y1 in rects:
        for (x, y) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
            if p["shape"] == "round" and math.hypot(x, y) > p["d"] / 2 - margin:
                return False
            if p["shape"] == "rect" and (abs(x) > p["w"] / 2 - margin or abs(y) > p["h"] / 2 - margin):
                return False
            if max(abs(x), abs(y)) > p["scan_half"]:
                return False
    return True


def layout_flat(p, fx, fy, gap=3.0):
    """As many blanks (fx along x, fy along y) as fit in one column, centred."""
    best = []
    for n in range(1, 12):
        ytot = n * fy + (n - 1) * gap
        rects = [(-fx / 2, fx / 2, -ytot / 2 + i * (fy + gap), -ytot / 2 + i * (fy + gap) + fy) for i in range(n)]
        if fits(p, rects):
            best = rects
    return best


def layout_grid(p, fx, fy, gap=3.0):
    """Upright blanks on a centred grid."""
    best = []
    for nx in range(1, 12):
        for ny in range(1, 12):
            xt, yt = nx * fx + (nx - 1) * gap, ny * fy + (ny - 1) * gap
            rects = [(-xt / 2 + i * (fx + gap), -xt / 2 + i * (fx + gap) + fx, -yt / 2 + j * (fy + gap), -yt / 2 + j * (fy + gap) + fy)
                     for i in range(nx) for j in range(ny)]
            if len(rects) > len(best) and fits(p, rects):
                best = rects
    return best


def build_numbers(p, rects, height):
    area_scan = sum((r[1] - r[0]) * (r[3] - r[2]) for r in rects)
    layers = height / LAYER
    t_layer = area_scan / (V_SCAN * HATCH) + JUMP_S + RECOAT_S
    return dict(n=len(rects), height_mm=height, powder_g=plate_area_cm2(p) * height / 10.0 * G_PER_CM3_BED,
                build_h=layers * t_layer / 3600.0, fits_stroke=height <= p["stroke"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"assumptions": dict(stock_mm=STOCK, stock_length_mm=STOCK_L, base_mm=BASE, g_per_cm3_bed=G_PER_CM3_BED, layer_mm=LAYER,
                               scan_mm_s=V_SCAN, hatch_mm=HATCH, recoat_s=RECOAT_S),
           "specimens": {}, "plates": {}}
    for sn, s in SPEC.items():
        res["specimens"][sn] = dict(net=s, blank_lwh=blank(s), footprints=footprints(s))
    flat_bar = footprints(SPEC["E8 sub-size flat, T 6"])
    round6 = footprints(SPEC["E8M round, D 6 (G 30)"])
    round4 = footprints(SPEC["E8M round, D 4 (G 20)"])
    for pn, p in PLATES.items():
        out = dict(p)
        f = flat_bar["flat (XYZ)"]
        r = layout_flat(p, f["fx"], f["fy"])
        out["flat_bars"] = build_numbers(p, r, f["height"]) | dict(rects=r)
        u = flat_bar["upright (ZXY)"]
        r = layout_grid(p, u["fx"], u["fy"])
        out["upright_bars"] = build_numbers(p, r, u["height"]) | dict(rects=r)
        for lab, fp in (("round6_flat", round6["flat (XYZ)"]), ("round4_flat", round4["flat (XYZ)"])):
            r = layout_flat(p, fp["fx"], fp["fy"])
            out[lab] = build_numbers(p, r, fp["height"]) | dict(rects=r)
        for lab, fp in (("round6_upright", round6["upright (ZXY)"]), ("round4_upright", round4["upright (ZXY)"])):
            r = layout_grid(p, fp["fx"], fp["fy"])
            out[lab] = build_numbers(p, r, fp["height"]) | dict(rects=r)
        out["area_cm2"] = plate_area_cm2(p)
        out["powder_15mm_g"] = plate_area_cm2(p) * 1.5 * G_PER_CM3_BED
        res["plates"][pn] = out
    (OUT / "plates.json").write_text(json.dumps(res, indent=1))

    # markdown
    L = ["# Tensile specimens on the candidate plates", "", "Written by `analysis/tensile/plates.py` (issue #338).", "",
         f"Blanks carry {STOCK:g} mm of stock a side ({2 * STOCK:g} mm on the flat bar's width), {STOCK_L:g} mm on each end, and a "
         f"{BASE:g} mm base for the cut off the plate. Powder: {G_PER_CM3_BED:.2f} g dosed per cm³ of bed (AlSi10Mg, 50 % packing, "
         f"1.8 dose factor). Time: {V_SCAN / 1000:.1f} m/s, {HATCH * 1000:.0f} µm hatch, {LAYER * 1000:.0f} µm layers, {RECOAT_S:g} s "
         "recoat a layer.", "", "## Specimens and blanks", "",
         "| Specimen | Net L × grip × T (mm) | Blank (mm) | Flat: footprint, height | On edge | Upright: footprint, height |",
         "|---|---|---|---|---|---|"]
    for sn, s in res["specimens"].items():
        n = s["net"]
        b = s["blank_lwh"]
        fp = s["footprints"]
        L.append(f"| {sn} | {n['L']:g} × {n['C']:g} × {n['T'] if n['T'] else 'Ø'} | {b[0]:g} × {b[1]:g} × {b[2]:g} | "
                 + " | ".join(f"{v['fx']:g} × {v['fy']:g}, {v['height']:g}" for v in fp.values()) + " |")
    L += ["", "## What fits", "",
          "| Plate | Area (cm²) | Stroke (mm) | Flat sub-size bars | powder, time | Upright sub-size bars | powder, time | Ø6 rounds flat / upright | Ø4 rounds flat / upright |",
          "|---|---|---|---|---|---|---|---|---|"]

    def cell(b):
        if not b["n"]:
            return "0", "–"
        s = "" if b["fits_stroke"] else f" (needs {b['height_mm']:.0f} mm of stroke)"
        return f"{b['n']}{s}", f"{b['powder_g']:.0f} g, {b['build_h']:.1f} h"
    for pn, p in res["plates"].items():
        a, b = cell(p["flat_bars"])
        c, d = cell(p["upright_bars"])
        L.append(f"| {pn} | {p['area_cm2']:.0f} | {p['stroke']:g} | {a} | {b} | {c} | {d} | "
                 f"{p['round6_flat']['n']} / {p['round6_upright']['n']} | {p['round4_flat']['n']} / {p['round4_upright']['n']} |")
    (OUT / "plates.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))

    # sketches: top views
    names = list(PLATES)
    ncol = 4
    nrow = math.ceil(len(names) / ncol)
    fig, axs = plt.subplots(nrow, ncol, figsize=(4.1 * ncol, 4.1 * nrow), squeeze=False)
    for ax in axs.ravel():
        ax.set_visible(False)
    for ax, pn in zip(axs.ravel(), names):
        ax.set_visible(True)
        p = res["plates"][pn]
        ax.set_aspect("equal")
        lim = 75
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        if p["shape"] == "round":
            ax.add_patch(Circle((0, 0), p["d"] / 2, fc="#e8e6e1", ec="#52514e", lw=1.2))
        else:
            ax.add_patch(FancyBboxPatch((-p["w"] / 2, -p["h"] / 2), p["w"], p["h"], boxstyle="round,pad=0,rounding_size=5",
                                        fc="#e8e6e1", ec="#52514e", lw=1.2))
        s = p["scan_half"]
        ax.add_patch(Rectangle((-s, -s), 2 * s, 2 * s, fill=False, ec="#2a78d6", lw=1.0, ls="--"))
        lo, hi = p["lid_r"]
        if lo:
            ax.add_patch(Circle((0, 0), lo, fill=False, ec="#d6a32a", lw=1.0, ls=":"))
        if hi and hi != lo:
            ax.add_patch(Circle((0, 0), hi, fill=False, ec="#d6a32a", lw=1.0, ls=":"))
        for x0, x1, y0, y1 in p["flat_bars"]["rects"]:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#eb6834", ec="#9c3d17", alpha=0.85, lw=0.8))
        if not p["flat_bars"]["rects"]:
            for x0, x1, y0, y1 in p["upright_bars"]["rects"]:
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#1baf7a", ec="#0d6b4a", alpha=0.85, lw=0.6))
        # a 100 mm bar for scale, where it doesn't fit
        if not p["flat_bars"]["rects"]:
            ax.add_patch(Rectangle((-52, -7), 104, 14, fill=False, ec="#eb6834", lw=1.0, ls="--"))
        fb, ub = p["flat_bars"], p["upright_bars"]
        ax.set_title(f"{pn}\nflat bars {fb['n']} · upright {ub['n']} · stroke {p['stroke']:g} mm", fontsize=8.5)
        ax.tick_params(labelsize=7)
    fig.text(0.5, 0.005, "Orange: 104 × 14 mm blanks of the sub-size flat bar, laid flat (dashed where none fits). Green: upright blanks "
             "(14 × 8 mm) where no flat bar fits. Blue dashed: per-axis scan reach. Gold dotted: the radius today's lid stack passes "
             "(full machine, k 0.33–0.62). x is the recoat direction; the gas flows along −y.", ha="center", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "plates.png", dpi=130)
    print("wrote", OUT / "plates.png")


if __name__ == "__main__":
    main()
