"""Still renders: full-vehicle half section and exploded view coloured by metal-AM verdict, and close-ups.

    xvfb-run -a -s "-screen 0 2400x1200x24" python viz/render.py
    writes img/rocket_am_cutaway.png, img/rocket_exploded.png, img/aft_section_am.png, img/engine_cutaway.png
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import P, am_color, legend_entries, load, mat_color, plotter, side_camera  # noqa: E402

CALLOUTS = {
    "chamber": "regen chamber + nozzle\nGRCop-42 LPBF",
    "injector": "injector\nIN718 LPBF",
    "igniter": "torch igniter\nIN718 LPBF",
    "thrust_structure": "thrust structure\nAlSi10Mg LPBF",
    "fin_brackets": "fin brackets\n(trade study)",
    "mov": "main LOX valve\n316L (trade study)",
    "mfv": "main fuel valve\n316L (trade study)",
    "fuel_aft_bulkhead": "fuel bulkheads\n(trade study)",
    "lox_aft_bulkhead": "LOX bulkhead + baffle\n(trade study)",
    "press_manifold": "pressurant manifold\n316L LPBF",
    "copv_cradles": "COPV cradles\n(trade study)",
    "avionics_bulkheads": "avionics bulkheads\n(trade study)",
    "nose_tip": "nose tip\nTi-6Al-4V (trade study)",
}


def spread(xs, sep, lo, hi):
    """Move sorted label x positions apart to at least `sep`, staying inside [lo, hi]."""
    pos = [max(x, lo) for x in xs]
    for i in range(1, len(pos)):
        pos[i] = max(pos[i], pos[i - 1] + sep)
    if pos and pos[-1] > hi:
        pos[-1] = hi
        for i in range(len(pos) - 2, -1, -1):
            pos[i] = min(pos[i], pos[i + 1] - sep)
    return pos


def callout(img, meta, sc, zc, W, H, path):
    """Put the render in a matplotlib figure and label the AM parts with leader lines."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P.mpl_style()
    pad = 150
    fig = plt.figure(figsize=(W / 200, (H + 2 * pad) / 200), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(img, extent=(0, W, H + pad, pad))
    ax.set_xlim(0, W)
    ax.set_ylim(H + 2 * pad, 0)
    ax.axis("off")
    byk = {m["key"]: m for m in meta}
    items = []
    for k, lab in CALLOUTS.items():
        if k not in byk:
            continue
        c = np.array(byk[k]["half"].center)
        px, py = W / 2 + (c[2] - zc) * sc, pad + H / 2 + c[0] * sc
        items.append((px, py, lab, byk[k]["verdict"]))
    items.sort()
    rows = {True: [it for i, it in enumerate(items) if i % 2 == 0], False: [it for i, it in enumerate(items) if i % 2]}
    for up, row in rows.items():
        xs = spread([it[0] for it in row], 300.0, 150.0, W - 150.0)
        ty = pad * 0.45 if up else H + pad * 1.55
        for (px, py, lab, v), tx in zip(row, xs):
            ax.annotate(lab, (px, py), xytext=(tx, ty), ha="center", va="center", fontsize=7.5, color=P.INK,
                        arrowprops=dict(arrowstyle="-", color=P.INK2, lw=0.6, shrinkA=2, shrinkB=0),
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=P.AM_COLORS[v], lw=1.0))
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=P.AM_COLORS[k], label=t) for k, t in (
        ("strong", "strong metal-AM candidate"), ("possible", "AM trade study"), ("no", "conventional"))],
        loc="lower right", fontsize=7.5, frameon=False, ncol=3, bbox_to_anchor=(0.995, 0.0))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    meta = load()
    zmax = max(m["bbox_mm"][5] for m in meta)

    # 1. full vehicle, half section, AM colours: orthographic side view, callouts drawn with matplotlib
    W, H, z0, z1 = 3200, 640, -80.0, zmax + 80.0
    sc = W / (z1 - z0)                                  # px per mm
    zc = 0.5 * (z0 + z1)
    pl = plotter((W, H))
    for m in meta:
        ghost = m["verdict"] == "no" and m["subsystem"] in ("airframe", "fuel tank", "LOX tank", "recovery",
                                                              "avionics", "nose")
        pl.add_mesh(m["half"], color=am_color(m), opacity=0.3 if ghost else 1.0, smooth_shading=False, specular=0.2)
    pl.enable_parallel_projection()
    pl.camera.position = (0, -6000, zc)
    pl.camera.focal_point = (0, 0, zc)
    pl.camera.up = (-1, 0, 0)
    pl.camera.parallel_scale = (H / 2) / sc
    img = pl.screenshot(return_img=True)
    pl.close()
    callout(img, meta, sc, zc, W, H, P.IMG / "rocket_am_cutaway.png")

    # 2. exploded along the axis by assembly step (same offsets as the animation), orthographic
    W2, H2 = 3200, 900
    z0e, z1e = -900.0, zmax + 1500.0
    sc2 = W2 / (z1e - z0e)
    pl = plotter((W2, H2))
    for m in meta:
        u = np.array(m["insert"], float)
        off = -u * m["explode"] * 1.2 if m["explode"] > 0 else np.zeros(3)
        off = off + np.array([0, 0, (m["step"] - 5) * 130.0])
        ghost = m["verdict"] == "no" and m["subsystem"] in ("airframe", "fuel tank", "LOX tank", "recovery",
                                                              "avionics", "nose")
        pl.add_mesh(m["half"].translate(off, inplace=False), color=am_color(m), smooth_shading=False,
                    specular=0.2, opacity=0.3 if ghost else 1.0)
    pl.enable_parallel_projection()
    pl.camera.position = (-2500, -6000, 0.5 * (z0e + z1e))
    pl.camera.focal_point = (0, 0, 0.5 * (z0e + z1e))
    pl.camera.up = (-1, 0, 0)
    pl.camera.parallel_scale = (H2 / 2) / sc2
    pl.add_legend(legend_entries(), bcolor="white", border=False, size=(0.17, 0.14), loc="lower right", face="r")
    pl.screenshot(str(P.IMG / "rocket_exploded.png"))
    pl.close()

    # 3. aft section (engine bay, engine, fin can) half section, AM colours, oblique
    keep = {"engine", "structure", "feed system", "fasteners", "airframe", "fuel tank"}
    z_hi = next(m for m in meta if m["key"] == "fuel_aft_bulkhead")["bbox_mm"][5] + 40
    pl = plotter((1600, 1100))
    for m in meta:
        if m["subsystem"] not in keep or m["bbox_mm"][2] > z_hi:
            continue
        mesh = m["half"].clip(normal=(0, 0, 1), origin=(0, 0, z_hi), invert=True)
        if not mesh.n_points:
            continue
        pl.add_mesh(mesh, color=am_color(m), smooth_shading=False, specular=0.3,
                    opacity=0.3 if m["subsystem"] == "airframe" else 1.0)
    pl.add_legend(legend_entries(), bcolor="white", border=False, size=(0.3, 0.13), loc="upper left", face="r")
    pl.camera.position = (-420, -1900, 760)
    pl.camera.focal_point = (0, 0, 360)
    pl.camera.up = (0, 0, 1)
    pl.camera.zoom(1.1)
    pl.screenshot(str(P.IMG / "aft_section_am.png"))
    pl.close()

    # 4. engine module close-up, material colours, quarter section to show channels and manifolds
    pl = plotter((1500, 1200))
    for m in meta:
        if m["key"] not in ("chamber", "injector", "igniter", "engine_bolts", "thrust_structure", "lox_feed",
                            "fuel_feed"):
            continue
        mesh = m["mesh"].clip_box([0, 250, -250, 0, -50, 900], invert=True)    # remove the +x/-y quadrant
        pl.add_mesh(mesh, color=mat_color(m), smooth_shading=False, specular=0.4, specular_power=20)
    pl.camera.position = (650, -800, 520)
    pl.camera.focal_point = (0, 0, 230)
    pl.camera.up = (0, 0, 1)
    pl.camera.zoom(1.05)
    pl.add_text("Engine module, quarter section: 48 printed coolant channels, inlet manifold and elbow (GRCop-42),\n"
                "injector with LOX dome and fuel ring (IN718), torch igniter, AlSi10Mg thrust structure",
                position="lower_left", font_size=11, color="black")
    pl.screenshot(str(P.IMG / "engine_cutaway.png"))
    pl.close()
    print("renders written")


if __name__ == "__main__":
    main()
