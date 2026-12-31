"""Step 4/5: silkscreen polarity marks near each polarized part, and the figures.

- out/silk_marks.csv : per polarized part, silk ink (not on a mask opening, since JLC clips silk there) near our
  pin-1 / cathode / + pad versus near the other pads.
- fig/part_<REF>.png : Gerber copper + silk, JLC's footprint as placed (pads, numbers and pin names, body outline,
  layer-101 marking dot), our pin-1 / cathode pad highlighted.
- fig/contact_*.png : the same, small, for every polarized part.
- fig/overview.png : whole board.
"""
import csv
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plib  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon as MPoly, Circle as MCircle  # noqa: E402
from shapely import wkt as swkt  # noqa: E402
from shapely.geometry import Point, Polygon, LineString, box, MultiPolygon, GeometryCollection  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from shapely.strtree import STRtree  # noqa: E402
from shapely import affinity  # noqa: E402

OUT = plib.OUT
pads = json.load(open(OUT + "/out/pads.json"))
for p in pads:
    p["poly"] = swkt.loads(p["wkt"])
land = json.load(open(OUT + "/out/landing_ccw_head.json"))
bom = plib.read_bom()
sch = json.load(open("/tmp/review/schematic.json"))["components"]

silk_geoms = plib.gerber_ink(plib.GERB + "/scan-controller-F_Silkscreen.gto")
silk_tree = STRtree(silk_geoms)
mask = plib.gerber_flashes(plib.GERB + "/scan-controller-F_Mask.gts")
mask_u = unary_union([m["poly"] for m in mask])
edge = plib.gerber_ink(plib.GERB + "/scan-controller-Edge_Cuts.gm1")

DIODES = ["D1", "D2", "D3", "D10", "D11", "D51", "D52", "D53", "D54"]
LEDS = ["D4", "D5", "D6", "D7", "D8", "D9", "D41", "D42", "D43", "D60", "D61", "D62"]
TVS3 = ["D20", "D21", "D22", "D23", "D25"]
ICS = ["U1", "U10", "U11", "U12", "U13", "U20", "U21", "U22", "U23", "U24", "U25", "U26", "U27", "U30", "U31",
       "U32", "U33", "U34", "U35", "U36", "U38", "U41", "U42", "U43", "U44", "U50", "U51", "U52", "U53", "U54",
       "U55", "U56", "U57", "PS1", "PS2", "A1", "Q1", "Q2"]
CONN = ["J1", "J2", "J3", "J4", "J9", "JP1", "JP2", "SW2", "F1", "L1", "C1"]
POL = DIODES + LEDS + TVS3 + ["C1"] + ICS + [c for c in CONN if c != "C1"]


def our_mark_pad(ref):
    """Which of our pads carries the polarity: cathode for diodes/LEDs, + for C1, pin 1 otherwise."""
    pins = sch[ref]["pins"]
    if ref in DIODES + LEDS:
        return [k for k, v in pins.items() if v["function"] == "K"][0]
    return "1"


# ----------------------------------------------------------------------------- JLC footprint extras
def jlc_extras(lcsc):
    r = plib.load_easyeda(lcsc)
    ds = r["packageDetail"]["dataStr"]
    hx, hy = float(ds["head"]["x"]), float(ds["head"]["y"])

    def conv(x, y):
        return (x - hx) * plib.MIL10, -(y - hy) * plib.MIL10
    body, mark, silk = [], [], []
    for s in ds["shape"]:
        t = s.split("~")
        if t[0] == "SOLIDREGION" and t[1] in ("99", "101", "3"):
            pts = plib._svgpath_points(t[3], conv)
            if len(pts) >= 3:
                g = Polygon(pts).buffer(0)
                {"99": body, "101": mark, "3": silk}[t[1]].append(g)
        elif t[0] == "CIRCLE" and t[5] in ("101", "3", "99"):
            c = conv(float(t[1]), float(t[2]))
            rr = float(t[3]) * plib.MIL10
            g = Point(c).buffer(max(rr, 0.15), 16)
            {"99": body, "101": mark, "3": silk}[t[5]].append(g)
        elif t[0] == "TRACK" and t[2] in ("3", "99", "101"):
            v = [float(q) for q in t[4].split()]
            pts = [conv(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)]
            if len(pts) >= 2:
                g = LineString(pts).buffer(max(float(t[1]) * plib.MIL10 / 2, 0.05), 4)
                {"99": body, "101": mark, "3": silk}[t[2]].append(g)
    return body, mark, silk


def place_g(g, row):
    return plib.place_poly(g, row["x"], row["y"], row["rot"], +1)


# ----------------------------------------------------------------------------- silk marks
def silk_near(poly, r):
    zone = poly.buffer(r)
    ink = [silk_geoms[i] for i in silk_tree.query(zone)]
    if not ink:
        return 0.0
    u = unary_union(ink).intersection(zone).difference(mask_u)
    return u.area


rows = []
for ref in POL:
    mp = our_mark_pad(ref)
    own = [p for p in pads if p["ref"] == ref]
    markp = [p for p in own if p["pad"] == mp]
    others = [p for p in own if p["pad"] != mp and p["pad"] not in ("", "0")]
    if not markp:
        continue
    pitch = min([markp[0]["poly"].centroid.distance(o["poly"].centroid) for o in others] or [1.0])
    r = max(0.35, min(0.8, 0.45 * pitch))
    a_mark = silk_near(markp[0]["poly"], r)
    a_oth = [silk_near(o["poly"], r) for o in others]
    a_oth_max = max(a_oth) if a_oth else 0.0
    rows.append(dict(ref=ref, mark_pad=mp, radius_mm=round(r, 2), ink_mark=round(a_mark, 3),
                     ink_other_max=round(a_oth_max, 3), ratio=round(a_mark / max(a_oth_max, 1e-3), 2)))
with open(OUT + "/out/silk_marks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print("silk ink near our polarity pad vs the most-inked other pad (ratio > 1 = mark on the right pad):")
for r_ in rows:
    print(f"  {r_['ref']:5s} pad {r_['mark_pad']:3s} r={r_['radius_mm']:.2f}  mark {r_['ink_mark']:.3f}  other max {r_['ink_other_max']:.3f}  ratio {r_['ratio']}")


# ----------------------------------------------------------------------------- drawing
def draw_geom(ax, g, **kw):
    if g.is_empty:
        return
    if isinstance(g, (MultiPolygon, GeometryCollection)):
        for gg in g.geoms:
            draw_geom(ax, gg, **kw)
        return
    if g.geom_type == "Polygon":
        # draw with holes (a closed silk outline is a ring, not a filled body)
        from matplotlib.path import Path
        from matplotlib.patches import PathPatch
        verts, codes = [], []
        for ring in [g.exterior] + list(g.interiors):
            cs = list(ring.coords)
            verts += cs
            codes += [Path.MOVETO] + [Path.LINETO] * (len(cs) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), **kw))
    elif g.geom_type in ("LineString",):
        xs, ys = g.xy
        ax.plot(xs, ys, color=kw.get("edgecolor", "k"), lw=kw.get("lw", 0.5))


def panel(ax, ref, big=False):
    v = land[ref]
    row = v["row"]
    lcsc = bom[ref]["lcsc"]
    fp = plib.easyeda_footprint(lcsc)
    pins = dict()
    for num, name in plib.easyeda_symbol_pins(lcsc):
        pins.setdefault(num, name)
    body, mark, jsilk = jlc_extras(lcsc)
    own = [p for p in pads if p["ref"] == ref]
    jp = [place_g(p["poly"], row) for p in fp["pads"] if p["layer"] in ("1", "11")]
    allg = unary_union([p["poly"] for p in own] + jp + [place_g(b, row) for b in body])
    minx, miny, maxx, maxy = allg.bounds
    m = 0.8
    win = box(minx - m, miny - m, maxx + m, maxy + m)
    # other parts' pads in the window (light), our silk in the window
    for p in pads:
        if p["ref"] != ref and p["poly"].intersects(win):
            draw_geom(ax, p["poly"], facecolor="#eeeeee", edgecolor="#cccccc", lw=0.3)
    ink = [silk_geoms[i] for i in silk_tree.query(win)]
    if ink:
        draw_geom(ax, unary_union(ink).intersection(win), facecolor="#222222", edgecolor="none", alpha=0.85)
    mp = our_mark_pad(ref)
    for p in own:
        col = "#7fc97f" if p["pad"] == mp else "#bdbdbd"
        draw_geom(ax, p["poly"], facecolor=col, edgecolor="#555555", lw=0.4, alpha=0.9)
        c = p["poly"].representative_point()
        lab = f"{p['pad']}" + (f"\n{(p['function'] or '')[:8]}" if big else "")
        ax.text(c.x, c.y, lab, ha="center", va="center", fontsize=6 if big else 4, color="#000000")
    for b in body:
        g = place_g(b, row)
        draw_geom(ax, g, facecolor="none", edgecolor="#1f78b4", lw=0.6, linestyle="--")
    for p in fp["pads"]:
        if p["layer"] not in ("1", "11"):
            continue
        g = place_g(p["poly"], row)
        draw_geom(ax, g, facecolor="none", edgecolor="#e31a1c", lw=0.7)
        X, Y = plib.place(p["cx"], p["cy"], row["x"], row["y"], row["rot"], +1)
        nm = pins.get(p["num"], "")
        if big:
            ax.text(X, Y - 0.0, f"\n\nJ{p['num']}" + (f":{nm[:6]}" if nm and nm != p["num"] else ""),
                    ha="center", va="center", fontsize=5, color="#b30000")
    for mk in mark:
        g = place_g(mk, row)
        draw_geom(ax, g, facecolor="#ff00ff", edgecolor="#ff00ff", lw=0.5)
    ax.plot([row["x"]], [row["y"]], marker="+", color="#ff7f00", ms=6 if big else 4)
    ax.set_xlim(win.bounds[0], win.bounds[2])
    ax.set_ylim(win.bounds[1], win.bounds[3])
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(f"{ref} {lcsc} rot {int(row['rot'])} (CPL line {row['row']})", fontsize=7 if big else 5)


LEGEND = ("gray/green fill: our copper pads from the released F_Cu (green = our pin 1 / cathode / + pad); black: our "
          "F_Silkscreen; red outline: JLC library pads as placed by the CPL (CCW, EasyEDA origin); dashed blue: JLC "
          "body outline (layer 99); magenta: JLC marking dot (layer 101); orange +: CPL Mid X/Mid Y. Gerber frame, mm.")

os.makedirs(OUT + "/fig", exist_ok=True)
for ref in ["A1", "PS1", "PS2", "J2", "U22", "U30", "SW2", "C1", "D2", "D5", "D6", "D9", "D4"]:
    fig, ax = plt.subplots(figsize=(7, 6) if ref not in ("A1", "J2") else (10, 6), dpi=150)
    panel(ax, ref, big=True)
    fig.text(0.01, 0.01, LEGEND, fontsize=5, wrap=True)
    fig.savefig(OUT + f"/fig/part_{ref}.png")
    plt.close(fig)

# contact sheets
groups = [("diodes_leds", DIODES + LEDS + TVS3 + ["C1"]), ("ics", ICS), ("conn_misc", [c for c in CONN if c != "C1"])]
for name, refs in groups:
    n = len(refs)
    cols = 6
    rws = math.ceil(n / cols)
    fig, axs = plt.subplots(rws, cols, figsize=(cols * 2.6, rws * 2.4), dpi=130)
    for i, ax in enumerate(axs.flat):
        if i < n:
            panel(ax, refs[i], big=False)
        else:
            ax.axis("off")
    fig.text(0.01, 0.003, LEGEND, fontsize=6, wrap=True)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(OUT + f"/fig/contact_{name}.png")
    plt.close(fig)

# overview
fig, ax = plt.subplots(figsize=(16.6, 10.6), dpi=110)
for e in edge:
    draw_geom(ax, e, facecolor="#000000", edgecolor="#000000", lw=0.3)
for p in pads:
    draw_geom(ax, p["poly"], facecolor="#cccccc", edgecolor="none")
ok = fail = 0
for ref, v in land.items():
    row = v["row"]
    fp = plib.easyeda_footprint(bom[ref]["lcsc"])
    good = v["all_own"]
    for p in fp["pads"]:
        if p["layer"] in ("1", "11"):
            draw_geom(ax, place_g(p["poly"], row), facecolor="none", edgecolor="#1a9850" if good else "#d73027", lw=0.35)
    ax.plot([row["x"]], [row["y"]], ".", color="#ff7f00", ms=1.5)
    if ref in POL:
        ax.text(row["x"], row["y"] + 0.9, ref, fontsize=4.5, ha="center", color="#08306b")
ax.set_aspect("equal")
ax.set_xlim(-1, 167)
ax.set_ylim(-101, 1)
ax.set_title("Released CPL (190 rows) with JLC's library footprints placed CCW about their EasyEDA origin, over the "
             "released F_Cu pads (gray). Green = every JLC pad on its own part's pad.", fontsize=8)
fig.tight_layout()
fig.savefig(OUT + "/fig/overview.png")
plt.close(fig)
print("figures written")
