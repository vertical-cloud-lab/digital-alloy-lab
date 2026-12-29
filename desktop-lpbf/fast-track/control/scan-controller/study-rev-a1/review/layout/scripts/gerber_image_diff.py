#!/usr/bin/env python3
"""Compare two sets of order Gerbers picture by picture, and tie every differing spot to a listed board change.

    python3 gerber_image_diff.py <gerbers A> <prefix A> <gerbers B> <prefix B> <compare_boards JSON> <work dir> <out JSON>
                                 [um per pixel, default 20] [png for the picture] [dump of board B, for pad sizes]

Set REUSE=1 to keep pictures already rendered in the work dir.

gerbv renders each of the 11 Gerber layers of both sets on the same window. Pixels that differ are grouped into spots
(8-connected, after closing gaps of 0.2 mm). A spot is "explained" when it lies within REACH mm of something
compare_boards.py listed for that layer: a via that moved, was added or removed, a track that was added or removed, a
pad that changed (anywhere on the pad), or the title text. Copper pours pull back from every new via and track, so on
the copper layers the reach is wider. A spot smaller than NOISE mm2 is counted as outline rounding: gerbv rounds the
same pour outline to different pixels when the outline's points come in another order, and re-rendering such spots at
2 um per pixel shrinks them to single pixels along the outline (the smallest real feature, a 0.2 mm track end, is
0.03 mm2). Whatever is left is printed, to be looked at by eye. "spots_reaching_far" are explained spots with pixels
far from any change: pour strips that lost their connection and were dropped as islands.

This is a second way of getting the difference list: compare_boards.py reads the two board files, and this reads only
the files the factory gets.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
ga, pa, gb, pb, cmpfile, work, outfile = sys.argv[1:8]
UM = float(sys.argv[8]) if len(sys.argv) > 8 else 20.0
PIC = sys.argv[9] if len(sys.argv) > 9 else None
DUMP = json.load(open(sys.argv[10])) if len(sys.argv) > 10 else None
NOISE = 0.01                        # mm2
PX = UM / 1000.0
W_MM, H_MM = 168.0, 102.0          # window: the 166 x 100 mm board plus 1 mm all round
X0, Y0 = -1.0, -1.0
LAYERS = [("F.Cu", "F_Cu.gtl"), ("In1.Cu", "In1_Cu.g1"), ("In2.Cu", "In2_Cu.g2"), ("B.Cu", "B_Cu.gbl"),
          ("F.Mask", "F_Mask.gts"), ("B.Mask", "B_Mask.gbs"), ("F.Paste", "F_Paste.gtp"), ("B.Paste", "B_Paste.gbp"),
          ("F.Silkscreen", "F_Silkscreen.gto"), ("B.Silkscreen", "B_Silkscreen.gbo"), ("Edge.Cuts", "Edge_Cuts.gm1")]
COPPER = {"F.Cu", "In1.Cu", "In2.Cu", "B.Cu"}
REACH = {True: 2.5, False: 1.0}     # mm, copper layers (pours pull back and thermal spokes move) and the others
dpi = 25400.0 / UM
C = json.load(open(cmpfile))


def render(gdir, prefix, ext, tag):
    png = f"{work}/{tag}-{ext}.png"
    if os.environ.get("REUSE") and os.path.exists(png):
        return np.array(Image.open(png).convert("L")) > 127
    # KiCad plots y downward-negative: the board spans y = -100..0 mm in Gerber coordinates
    subprocess.run(["gerbv", "-x", "png", "-D", f"{dpi:.4f}", "-O", f"{X0 / 25.4:.6f}x{(-H_MM - Y0) / 25.4:.6f}",
                    "-W", f"{W_MM / 25.4:.6f}x{H_MM / 25.4:.6f}", "-B", "0", "-b", "#000000", "-f", "#FFFFFF", "-o", png,
                    f"{gdir}/{prefix}-{ext}"], check=True, capture_output=True)
    return np.array(Image.open(png).convert("L")) > 127


def to_px(x, y):
    return (x - X0) / PX, (y - Y0) / PX          # image row 0 is the top of the board (board y grows downward)


def changes(layer):
    """Points (x, y, what) of the listed changes that can show on this Gerber layer."""
    pts = []
    side = "F" if layer.startswith("F.") else "B" if layer.startswith("B.") else None
    cu = layer in COPPER
    if cu or layer.endswith("Mask"):
        for v in C["vias"]["moved"]:
            pts += [(*v["from"], "via moved (old place)"), (*v["to"], "via moved (new place)")]
        for v in C["vias"]["removed"]:
            pts.append((*v["from"], "via removed"))
        for v in C["vias"]["added"]:
            pts.append((*v["at"], "via added"))
    if cu:
        for key, what in (("added_list", "track added"), ("removed_list", "track removed")):
            for t in C["tracks"][key]:
                if t["layer"] != layer:
                    continue
                (x1, y1), (x2, y2) = t["s"], t["e"]
                n = max(1, int(np.hypot(x2 - x1, y2 - y1) / 0.25))
                for i in range(n + 1):
                    pts.append((x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, what))
    sizes = {}
    if DUMP:
        for f in DUMP["footprints"]:
            for q in f["pads"]:
                sizes[(f["ref"], q["num"], round(q["pos"][0], 2), round(q["pos"][1], 2))] = q["size"]
    for p in C["pad_diffs"]:
        w, h = sizes.get((p["ref"], p["pad"], round(p["at"][0], 2), round(p["at"][1], 2)), [0.0, 0.0])
        m = max(w, h) / 2 + 0.3          # the pad may be rotated: cover a square of its longer side
        for dx in np.arange(-m, m + 0.01, 0.2) if m > 0.3 else [0.0]:
            for dy in np.arange(-m, m + 0.01, 0.2) if m > 0.3 else [0.0]:
                pts.append((p["at"][0] + dx, p["at"][1] + dy, f"pad {p['ref']}.{p['pad']} {p['what']}"))
    if layer == "F.Silkscreen":
        for d in C["drawings"]["only_a"] + C["drawings"]["only_b"]:
            for dx in np.arange(-30, 30.01, 0.5):
                pts.append((d["pos"][0] + dx, d["pos"][1], "title text"))
    return pts


report = {"um_per_pixel": UM, "window_mm": [X0, Y0, X0 + W_MM, Y0 + H_MM], "reach_mm": {"copper": REACH[True], "other": REACH[False]}, "layers": {}}
pics = []
for lname, ext in LAYERS:
    a = render(ga, pa, ext, "a")
    b = render(gb, pb, ext, "b")
    if a.shape != b.shape:
        raise SystemExit(f"{lname}: pictures differ in size {a.shape} {b.shape}")
    diff = a ^ b
    n_diff = int(diff.sum())
    entry = {"pixels_set_a": int(a.sum()), "pixels_set_b": int(b.sum()), "differing_pixels": n_diff,
             "differing_mm2": round(n_diff * PX * PX, 3), "only_in_a_mm2": round(int((a & ~b).sum()) * PX * PX, 3),
             "only_in_b_mm2": round(int((b & ~a).sum()) * PX * PX, 3)}
    spots = []
    if n_diff:
        closed = ndimage.binary_dilation(diff, iterations=int(round(0.1 / PX)))     # joins bits within 0.2 mm
        lab, n = ndimage.label(closed, structure=np.ones((3, 3)))
        pts = changes(lname)
        reach = REACH[lname in COPPER]
        # distance from every pixel to the nearest listed change
        mark = np.ones(diff.shape, bool)
        for x, y, _ in pts:
            c, r = to_px(x, y)
            r, c = int(round(r)), int(round(c))
            if 0 <= r < mark.shape[0] and 0 <= c < mark.shape[1]:
                mark[r, c] = False
        dist = ndimage.distance_transform_edt(mark) * PX if pts else np.full(diff.shape, 1e9)
        idx = np.arange(1, n + 1)
        far = ndimage.maximum(np.where(diff, dist, 0), lab, idx)          # the differing pixel farthest from any change
        near = ndimage.minimum(np.where(diff, dist, 1e9), lab, idx)
        area = ndimage.sum(diff, lab, idx) * PX * PX
        com = ndimage.center_of_mass(diff, lab, idx)
        sl = ndimage.find_objects(lab)
        for i in range(n):
            if area[i] <= 0:
                continue
            ys, xs = sl[i]
            spots.append({"at": [round(com[i][1] * PX + X0, 2), round(com[i][0] * PX + Y0, 2)], "mm2": round(float(area[i]), 4),
                          "bbox": [round(xs.start * PX + X0, 2), round(ys.start * PX + Y0, 2), round(xs.stop * PX + X0, 2), round(ys.stop * PX + Y0, 2)],
                          "nearest_change_mm": round(float(near[i]), 2), "farthest_pixel_from_a_change_mm": round(float(far[i]), 2),
                          "explained": bool(near[i] <= reach)})
        entry["spots"] = len(spots)
        entry["spots_explained"] = sum(s["explained"] for s in spots)
        noise = [s for s in spots if not s["explained"] and s["mm2"] < NOISE]
        entry["outline_rounding_spots"] = len(noise)
        entry["outline_rounding_mm2"] = round(sum(s["mm2"] for s in noise), 4)
        entry["outline_rounding_largest_mm2"] = max((s["mm2"] for s in noise), default=0)
        un = sorted((s for s in spots if not s["explained"] and s["mm2"] >= NOISE), key=lambda s: -s["mm2"])
        entry["unexplained"] = un
        entry["spots_reaching_far"] = sorted((s for s in spots if s["explained"] and s["farthest_pixel_from_a_change_mm"] > 2 * reach),
                                             key=lambda s: -s["farthest_pixel_from_a_change_mm"])[:40]
    else:
        entry["spots"] = entry["spots_explained"] = entry["outline_rounding_spots"] = 0
        entry["unexplained"] = []
        entry["spots_reaching_far"] = []
    report["layers"][lname] = entry
    pics.append((lname, a, b))
    print(f"{lname:13s} differing {entry['differing_mm2']:9.3f} mm2 in {entry['spots']:4d} spots, explained {entry['spots_explained']:4d}, "
          f"outline rounding {entry['outline_rounding_spots']:3d}, unexplained {len(entry['unexplained'])}, reaching far {len(entry['spots_reaching_far'])}")
    for s in entry["unexplained"][:12]:
        print("     unexplained", s)

json.dump(report, open(outfile, "w"), indent=1)

if PIC:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(4, 3, figsize=(16.5, 14))
    for ax, (lname, a, b) in zip(axes.ravel(), pics):
        k = max(1, int(round(0.2 / PX)))                      # show at 0.2 mm per pixel
        h, w = (a.shape[0] // k) * k, (a.shape[1] // k) * k
        def down(m):
            return m[:h, :w].reshape(h // k, k, w // k, k).any(axis=(1, 3))
        both, oa, ob = down(a & b), down(a & ~b), down(b & ~a)
        img = np.full(both.shape + (3,), 255, np.uint8)
        img[both] = (205, 205, 205)
        img[oa] = (33, 102, 172)          # only in A: blue
        img[ob] = (214, 96, 77)           # only in B: red
        ax.imshow(img, extent=[X0, X0 + w * PX, Y0 + h * PX, Y0], interpolation="nearest")
        e = report["layers"][lname]
        ax.set_title(f"{lname}: {e['differing_mm2']} mm² differ in {e['spots']} spots; {len(e['unexplained'])} not tied to a listed change", fontsize=9)
        ax.set_xticks([]); ax.set_yticks([])
    axes.ravel()[-1].axis("off")
    axes.ravel()[-1].text(0.05, 0.6, "gray: same in both\nblue: only in rev A\nred: only in round 2\n(drawn at 0.2 mm per pixel; a pixel is\ncolored if anything in it differs)", fontsize=11, va="center")
    fig.suptitle("Order Gerbers, rev A against round 2, layer by layer", fontsize=12)
    fig.tight_layout()
    fig.savefig(PIC, dpi=110)
    print("wrote", PIC)
