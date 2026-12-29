#!/usr/bin/env python3
"""What copper lies around each mounting hole, and what a screw head or washer would cover.

    python3 mounting_holes.py <dump.json> <out.json> [<out.png>]

For every footprint whose reference starts with MH: the pad's net, the smallest gap from the pad to other copper on
each layer (pours included), and every track, pad or via of another net on the outer layers that lies within the
reach of an M3 pan head (5.6 mm), a small washer (6 mm) and a standard washer (7 mm). The reach is the hardware's
radius plus 0.2 mm for the play of an M3 screw in a 3.2 mm hole and of the washer on the screw.
"""
import json
import sys

from shapely.geometry import LineString, Point, Polygon, box

SLOP = 0.2
HARDWARE = {"M3 pan head, 5.6 mm": 2.8, "small washer, 6 mm": 3.0, "standard washer, 7 mm": 3.5}
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]

b = json.load(open(sys.argv[1]))
cop = {l: [] for l in LAYERS}
for z in b["zones"]:
    if z.get("is_rule_area"):
        continue
    for l, polys in z["filled"].items():
        for p in polys:
            g = Polygon(p["outer"], p.get("holes") or [])
            cop[l].append((z["net"], g if g.is_valid else g.buffer(0), "pour"))
for t in b["tracks"]:
    cop[t["layer"]].append((t["net"], LineString([t["start"], t["end"]]).buffer(t["width"] / 2), "track"))
for v in b["vias"]:
    for l in LAYERS:
        cop[l].append((v["net"], Point(*v["pos"]).buffer(v["dia"] / 2), "via"))
for f in b["footprints"]:
    if f["ref"].startswith("MH"):
        continue
    for p in f["pads"]:
        for l in LAYERS:
            if l in p["layers"]:
                cop[l].append((p["net"], box(*p["bbox"]), "pad %s.%s" % (f["ref"], p["num"])))

out = []
for f in b["footprints"]:
    if not f["ref"].startswith("MH"):
        continue
    big = max(f["pads"], key=lambda p: p["size"][0])
    c = Point(*f["pos"])
    pad = c.buffer(big["size"][0] / 2, 64)
    row = {"ref": f["ref"], "pos": f["pos"], "net": big["net"], "pad_diameter": big["size"][0],
           "hole": big["drill"][0], "gap_to_other_copper": {}, "under_hardware": {}}
    for l in LAYERS:
        d, net, what = min(((pad.distance(g), net, what) for net, g, what in cop[l] if net != big["net"]),
                           key=lambda x: x[0])
        row["gap_to_other_copper"][l] = {"mm": round(d, 3), "net": net, "what": what}
    for name, r in HARDWARE.items():
        hits = []
        for l in ("F.Cu", "B.Cu"):
            for net, g, what in cop[l]:
                if net == big["net"] or what == "pour":
                    continue
                d = c.distance(g)
                if d < r + SLOP:
                    hits.append({"layer": l, "net": net, "what": what, "from_hole_center_mm": round(d, 3),
                                 "covered_by_mm": round(r + SLOP - d, 3)})
        row["under_hardware"][name] = hits
    out.append(row)
    print(f["ref"], f["pos"], big["net"] or "(no net)",
          "| gap per layer:", {l: (v["mm"], v["net"]) for l, v in row["gap_to_other_copper"].items()})
    for name, hits in row["under_hardware"].items():
        if hits:
            print("    under a", name + ":", [(h["layer"], h["net"], h["what"], h["covered_by_mm"]) for h in hits])
json.dump({"board": sys.argv[1].split("/")[-1], "play_mm": SLOP, "hardware_radius_mm": HARDWARE, "holes": out},
          open(sys.argv[2], "w"), indent=1)

if len(sys.argv) > 3:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon as MPoly

    fig, axes = plt.subplots(1, len(out), figsize=(4.6 * len(out), 5.0))
    for ax, row in zip(axes, out):
        cx, cy = row["pos"]
        h = 5.2
        view = box(cx - h, cy - h, cx + h, cy + h)
        for net, g, what in cop["F.Cu"]:
            if not g.intersects(view):
                continue
            g = g.intersection(view)
            col = "#e9c9c9" if what == "pour" else "#c83434"
            for part in getattr(g, "geoms", [g]):
                if part.geom_type != "Polygon" or part.is_empty:
                    continue
                ax.add_patch(MPoly(list(part.exterior.coords), closed=True, fc=col, ec="none", zorder=1 if what == "pour" else 3))
                for ring in part.interiors:
                    ax.add_patch(MPoly(list(ring.coords), closed=True, fc="white", ec="none", zorder=2))
            if what != "pour" and net != row["net"]:
                p = g.representative_point()
                ax.annotate(net, (p.x, p.y), fontsize=7, color="#7a1010", zorder=6,
                            xytext=(0, 5), textcoords="offset points", ha="center")
        ax.add_patch(Circle((cx, cy), row["pad_diameter"] / 2, fc="#d9a441", ec="none", zorder=4))
        ax.add_patch(Circle((cx, cy), row["hole"] / 2, fc="white", ec="#555555", lw=0.6, zorder=5))
        for (name, r), col, ls in zip(HARDWARE.items(), ("#1f6f3f", "#2a5db0", "#111111"), ("-", "--", "-")):
            ax.add_patch(Circle((cx, cy), r + SLOP, fc="none", ec=col, lw=1.2, ls=ls, zorder=7, label=name + " (with 0.2 mm play)"))
        ax.set_xlim(cx - h, cx + h)
        ax.set_ylim(cy + h, cy - h)
        ax.set_aspect("equal")
        ax.set_title("%s at (%g, %g), %s" % (row["ref"], cx, cy, row["net"] if not row["net"].startswith("unconnected") else "no net"), fontsize=10)
        ax.tick_params(labelsize=7)
        ax.set_xlabel("mm", fontsize=8)
    axes[0].legend(loc="lower left", fontsize=7, framealpha=0.9)
    fig.suptitle("Top-layer copper at the four mounting holes (pour pale, tracks and pads red, mounting pad gold)", fontsize=11)
    fig.tight_layout()
    fig.savefig(sys.argv[3], dpi=130)
