"""STUDY: before and after pictures. First dump windows with look.py, then: python figure.py <dir with the JSON dumps>"""
import json, pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
C = {"F.Cu": "#c0392b", "In2.Cu": "#2e86c1", "B.Cu": "#27ae60"}
WIN = {"u57": ("U57, the final laser gate", (90.5, 34, 100.5, 42.5)), "pico": ("Pico 2, pins 8 to 12", (132, 1, 149, 11))}
d = pathlib.Path(sys.argv[1])
for key, (name, (x0, y0, x1, y1)) in WIN.items():
    f, ax = plt.subplots(1, 2, figsize=(16, 16 * (y1 - y0) / (x1 - x0) / 2 + 1.6))
    for a, which, title in ((ax[0], "rel", "Released board (the one ordered)"), (ax[1], "study", "STUDY, not for ordering")):
        o = json.load(open(d / f"{key}_{which}.json"))
        a.set_xlim(x0, x1); a.set_ylim(y1, y0); a.set_aspect("equal"); a.set_xticks([]); a.set_yticks([])
        f.tight_layout(rect=(0, 0.06, 1, 0.94)); f.canvas.draw()
        s = (a.transData.transform((1, 0)) - a.transData.transform((0, 0)))[0] * 72 / f.dpi
        for outline, _ref, _net, cu in o["p"]:
            if cu:
                a.add_patch(Polygon(outline, fc="#f5b7b1", ec="#7b241c", lw=1.2, zorder=3))
        for t in o["t"]:
            a.plot([t[0], t[2]], [t[1], t[3]], color=C.get(t[5], "#888"), lw=t[4] * s, alpha=.5, solid_capstyle="round", zorder=2)
        for v in o["v"]:
            a.add_patch(Circle(v[:2], v[2] / 2, fc="#f4d03f", ec="k", lw=.8, zorder=4))
            a.add_patch(Circle(v[:2], v[3] / 2, fc="k", zorder=5))
        a.set_title(title, fontsize=19)
    f.suptitle(name, fontsize=21)
    f.text(.5, .02, "pink: solder pads    yellow with black hole: vias    red, blue, green: top, inner, bottom tracks", ha="center", fontsize=15)
    f.savefig(pathlib.Path(__file__).parent / "out" / f"before-after-{key}.png", dpi=90)
