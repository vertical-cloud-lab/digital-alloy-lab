"""Tensile specimens on the desktop LPBF plates (issue #338): what fits, what it costs in powder and time, and sketches.

Design study only: nothing in the model changes. Every number here is a named assumption; tensile-bars.md gives the
sources. Run: /tmp/venv/bin/python desktop-lpbf/analysis/tensile/plates.py
Writes analysis/out/tensile/plates.json, plates.md, plates.png (top views of every candidate plate with its bars, the
scan limits and the lid-stack reach).

Conventions: x is the recoat direction (FT-1 and the full machine alike), the cross-flow runs along y, z is up.
A bar "flat" (XY) lies in the XY plane with its length along x; "on edge" (XZ) has its width along z; "upright" (ZX)
has its length along z. The axis along the bar's length comes first, then its width's (ISO/ASTM 52900:2021, which took
over ISO/ASTM 52921's coordinate terms; 52921's three-letter form writes these XYZ, XZY and ZXY)."""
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
# Machining allowance: 1 mm a side on faces that are machined (tensile-bars.md 1.3), 1.5 mm a side on the flat bar's width
# (its whole profile is milled), 2 mm on the length, and a 3 mm sacrificial base under every part for the cut off the plate
# (band saw or wire EDM). Parts sit 3 mm in from the plate's edge and 2 mm apart (GAP).
STOCK, STOCK_W, STOCK_L, BASE, MARGIN, GAP = 1.0, 1.5, 2.0, 3.0, 3.0, 2.0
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
        return L, s["C"] + 2 * STOCK_W, s["T"] + 2 * STOCK        # the profile is milled from a rectangle
    d = s["C"] + 2 * STOCK
    return L, d, d                                                  # a square bar that is turned to the round


def footprints(s):
    L, w, h = blank(s)
    return {
        "flat (XY)": dict(fx=L, fy=w, height=h + BASE),
        "on edge (XZ)": dict(fx=L, fy=h, height=w + BASE),
        "upright (ZX)": dict(fx=w, fy=h, height=L + BASE),
    }


# ---------------------------------------------------------------------------------------------------------------------
# Plates: today's and the candidates. scan = per-axis half-field (mm) the galvo and lens reach; lid = the radius the lid
# stack passes with < 0.1 % clipped at the low end of k (optics_reach.py); stroke = build height
# ---------------------------------------------------------------------------------------------------------------------
FULL_SCAN = dict(axis=(0.0, 0.0), x_half=55.3, y_half=55.3, keep_off=0.0)   # FTH160-1064: 110.6 mm square field (galvo +/-56)
FT1_SCAN = dict(axis=(0.0, -30.0), x_half=66.1, y_half=78.5, keep_off=16.0)  # galvo 1 +/-0.26 rad x 254.4; lens +/-78.5;
#                                                                             PR 294's rule: parts >= 16 mm off the lens axis (R3.1)
PLATES = {
    # full machine (PR #266): f = 160 mm, basiCube 20 (+/-0.35 rad -> +/-56 mm), FTH160-1064 field 110.6 mm square
    "Full: L75 today": dict(machine="full", shape="round", d=75.8, stroke=40.0, scan=FULL_SCAN, lid_r=(22.5, 33.5),
                            note="largest module today; the Ø36 field stop limits the reach to 22-34 mm"),
    "Full A: Ø120 round module": dict(machine="full", shape="round", d=119.6, stroke=40.0, scan=FULL_SCAN, lid_r=(56.5, 56.5),
                                      note="lid stack rebuilt for r 56.5 (Ø4 in. window); chamber 44 mm deeper"),
    "Full B: 112 x 34 rectangular module": dict(machine="full", shape="rect", w=112.0, h=34.0, stroke=40.0, scan=FULL_SCAN,
                                                lid_r=(55.0, 55.0), note="along x in today's chamber; lid stack rebuilt for r 55"),
    "Full C: L75, 110 mm stroke": dict(machine="full", shape="round", d=75.8, stroke=110.0, scan=FULL_SCAN, lid_r=(22.5, 33.5),
                                       note="upright bars; the lid stack as drawn passes r 22-34"),
    # FT-1 (PR 294): f = 254.4 mm LINOS and hurrySCAN 25, lens axis 30 mm toward -y; X-VSR20A piston stage (15 mm builds)
    "FT-1: Ø40 today": dict(machine="ft1", shape="round", d=40.0, stroke=15.0, scan=FT1_SCAN, lid_r=(None, None),
                            note="as designed in PR 294 (its build area is Ø30)"),
    "FT-1 A: Ø126 round plate": dict(machine="ft1", shape="round", d=126.0, stroke=15.0, scan=dict(FT1_SCAN, axis=(0.0, 0.0)),
                                     lid_r=(None, None), note="lens axis on the plate center; bars kept 16 mm off it"),
    "FT-1 B: 112 x 34 rectangular plate": dict(machine="ft1", shape="rect", w=112.0, h=34.0, stroke=15.0, scan=FT1_SCAN,
                                               lid_r=(None, None), note="new well block and plate on the same X-VSR20A"),
    "FT-1 C: Ø40, 110 mm stroke": dict(machine="ft1", shape="round", d=40.0, stroke=110.0, scan=FT1_SCAN, lid_r=(None, None),
                                       note="upright bars; a longer piston stage and a 120 mm deep heated well"),
}

# powder and time (requirements_budgets.py and analysis/optics/beam_path.py): AlSi10Mg, 50 % bed packing, 1.8 dose factor
RHO_SOLID, PACK_BED, DOSE = 2.68, 0.50, 1.8
G_PER_CM3_BED = RHO_SOLID * PACK_BED * DOSE        # 2.41 g of powder dosed per cm3 of bed
LAYER = 0.030                                      # mm
V_SCAN, HATCH = 1100.0, 0.182                      # mm/s and mm: 96 um spot, the EOS hatch/spot ratio (beam_path.py)
RECOAT_S, JUMP_S = 8.0, 0.2                        # s a layer
# FT-1 (PR 294 process/README.md): the starting set 255 W, 1.25 m/s, 0.10 mm hatch, 30 um layers; its heat dwell is not counted
PROC = {"full": (V_SCAN, HATCH), "ft1": (1250.0, 0.100)}


def plate_area_cm2(p):
    return (math.pi * (p["d"] / 2) ** 2 if p["shape"] == "round" else p["w"] * p["h"]) / 100.0


def _rect_dist(px, py, r):
    """Distance from a point to a rectangle (0 inside)."""
    x0, x1, y0, y1 = r
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    return math.hypot(dx, dy)


def fits(p, rects, margin=MARGIN):
    """Every rectangle (x0, x1, y0, y1) inside the plate less a margin, inside the scan's per-axis reach about the lens
    axis, and (FT-1) kept off the lens axis."""
    sc = p["scan"]
    ax, ay = sc["axis"]
    for r in rects:
        x0, x1, y0, y1 = r
        for (x, y) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
            if p["shape"] == "round" and math.hypot(x, y) > p["d"] / 2 - margin:
                return False
            if p["shape"] == "rect" and (abs(x) > p["w"] / 2 - margin or abs(y) > p["h"] / 2 - margin):
                return False
            if abs(x - ax) > sc["x_half"] or abs(y - ay) > sc["y_half"]:
                return False
        if sc["keep_off"] and _rect_dist(ax, ay, r) < sc["keep_off"]:
            return False
        lid = p["lid_r"][0]     # the full machine's lid stack: the radius it passes at the low end of k
        if lid and max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1)) > lid:
            return False
    return True


def layout_flat(p, fx, fy, gap=GAP):
    """As many blanks (fx along x, fy along y) as fit in one column, centered; with the lens axis on the plate (FT-1 A), a
    column on each side of the keep-off band."""
    best = []
    for n in range(1, 12):
        ytot = n * fy + (n - 1) * gap
        rects = [(-fx / 2, fx / 2, -ytot / 2 + i * (fy + gap), -ytot / 2 + i * (fy + gap) + fy) for i in range(n)]
        if fits(p, rects):
            best = rects
    ko = p["scan"]["keep_off"]
    if ko and p["scan"]["axis"] == (0.0, 0.0):
        for n in range(1, 6):
            rects = []
            for side in (1, -1):
                for i in range(n):
                    a = ko + i * (fy + gap)
                    rects.append((-fx / 2, fx / 2, a, a + fy) if side > 0 else (-fx / 2, fx / 2, -a - fy, -a))
            if len(rects) > len(best) and fits(p, rects):
                best = rects
    return best


def layout_grid(p, fx, fy, gap=GAP):
    """Upright blanks on a centered grid."""
    best = []
    for nx in range(1, 12):
        for ny in range(1, 12):
            xt, yt = nx * fx + (nx - 1) * gap, ny * fy + (ny - 1) * gap
            rects = [(-xt / 2 + i * (fx + gap), -xt / 2 + i * (fx + gap) + fx, -yt / 2 + j * (fy + gap), -yt / 2 + j * (fy + gap) + fy)
                     for i in range(nx) for j in range(ny)]
            sc = p["scan"]
            if sc["keep_off"]:   # drop the blanks that fall in the keep-off round the lens axis
                rects = [r for r in rects if _rect_dist(*sc["axis"], r) >= sc["keep_off"]]
            if len(rects) > len(best) and fits(p, rects):
                best = rects
    return best


def build_numbers(p, rects, height):
    area_scan = sum((r[1] - r[0]) * (r[3] - r[2]) for r in rects)
    layers = height / LAYER
    v, h = PROC[p["machine"]]
    t_layer = area_scan / (v * h) + JUMP_S + RECOAT_S
    return dict(n=len(rects), height_mm=height, powder_g=plate_area_cm2(p) * height / 10.0 * G_PER_CM3_BED,
                build_h=layers * t_layer / 3600.0, fits_stroke=height <= p["stroke"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"assumptions": dict(stock_mm=STOCK, stock_width_mm=STOCK_W, stock_length_mm=STOCK_L, base_mm=BASE, margin_mm=MARGIN,
                               gap_mm=GAP, g_per_cm3_bed=G_PER_CM3_BED, layer_mm=LAYER, scan_mm_s=V_SCAN, hatch_mm=HATCH,
                               recoat_s=RECOAT_S),
           "specimens": {}, "plates": {}}
    for sn, s in SPEC.items():
        res["specimens"][sn] = dict(net=s, blank_lwh=blank(s), footprints=footprints(s))
    flat_bar = footprints(SPEC["E8 sub-size flat, T 6"])
    round6 = footprints(SPEC["E8M round, D 6 (G 30)"])
    round4 = footprints(SPEC["E8M round, D 4 (G 20)"])
    for pn, p in PLATES.items():
        out = dict(p)
        f = flat_bar["flat (XY)"]
        r = layout_flat(p, f["fx"], f["fy"])
        out["flat_bars"] = build_numbers(p, r, f["height"]) | dict(rects=r)
        u = flat_bar["upright (ZX)"]
        r = layout_grid(p, u["fx"], u["fy"])
        out["upright_bars"] = build_numbers(p, r, u["height"]) | dict(rects=r)
        for lab, fp in (("round6_flat", round6["flat (XY)"]), ("round4_flat", round4["flat (XY)"])):
            r = layout_flat(p, fp["fx"], fp["fy"])
            out[lab] = build_numbers(p, r, fp["height"]) | dict(rects=r)
        for lab, fp in (("round6_upright", round6["upright (ZX)"]), ("round4_upright", round4["upright (ZX)"])):
            r = layout_grid(p, fp["fx"], fp["fy"])
            out[lab] = build_numbers(p, r, fp["height"]) | dict(rects=r)
        out["area_cm2"] = plate_area_cm2(p)
        out["powder_15mm_g"] = plate_area_cm2(p) * 1.5 * G_PER_CM3_BED
        res["plates"][pn] = out
    (OUT / "plates.json").write_text(json.dumps(res, indent=1))

    # markdown
    L = ["# Tensile specimens on the candidate plates", "", "Written by `analysis/tensile/plates.py` (issue #338).", "",
         f"Blanks carry {STOCK:g} mm of stock a side ({STOCK_W:g} mm on the flat bar's width), {STOCK_L:g} mm on each end, and a "
         f"{BASE:g} mm base for the cut off the plate; they sit {MARGIN:g} mm in from the plate's edge and {GAP:g} mm apart, inside "
         f"the scan's reach, and on FT-1 16 mm or more from the lens axis. Powder: {G_PER_CM3_BED:.2f} g dosed per cm³ of bed (AlSi10Mg, 50 % packing, "
         f"1.8 dose factor). Time: {V_SCAN / 1000:.1f} m/s and {HATCH * 1000:.0f} µm hatch on the full machine, 1.25 m/s and 100 µm on "
         f"FT-1 (no heat dwell counted), {LAYER * 1000:.0f} µm layers, {RECOAT_S:g} s recoat a layer.", "", "## Specimens and blanks", "",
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
        sc = p["scan"]
        (cx, cy), xh, yh = sc["axis"], sc["x_half"], sc["y_half"]
        ax.add_patch(Rectangle((cx - xh, cy - yh), 2 * xh, 2 * yh, fill=False, ec="#2a78d6", lw=1.0, ls="--"))
        ax.plot([cx], [cy], marker="+", color="#2a78d6", ms=8)
        if sc["keep_off"]:
            ax.add_patch(Circle((cx, cy), sc["keep_off"], fill=False, ec="#c0392b", lw=0.9, ls=":"))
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
            ax.add_patch(Rectangle((-52, -6.5), 104, 13, fill=False, ec="#eb6834", lw=1.0, ls="--"))
        fb, ub = p["flat_bars"], p["upright_bars"]
        ax.set_title(f"{pn}\nflat bars {fb['n']} · upright {ub['n']} · stroke {p['stroke']:g} mm", fontsize=8.5)
        ax.tick_params(labelsize=7)
    fig.text(0.5, 0.005, "Orange: 104 × 13 mm blanks of the sub-size flat bar, laid flat (dashed where none fits). Green: upright blanks "
             "(13 × 8 mm) where no flat bar fits. Blue dashed: the scan's per-axis reach about the lens axis (+). Gold dotted: the radius "
             "the lid stack passes (full machine; as drawn 22.5 mm at k 0.33 and 33.5 mm at k 0.62, parts kept inside the smaller; options "
             f"A and B rebuilt for 56.5 and 55 mm). Red dotted: FT-1's {FT1_SCAN['keep_off']:g} mm keep-off round the lens axis. x is the "
             "recoat direction; the gas crosses along y.", ha="center", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "plates.png", dpi=130)
    print("wrote", OUT / "plates.png")


if __name__ == "__main__":
    main()
