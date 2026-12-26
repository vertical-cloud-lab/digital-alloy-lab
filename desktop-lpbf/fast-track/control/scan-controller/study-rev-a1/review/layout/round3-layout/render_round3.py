#!/usr/bin/env python3
"""Pictures of round3.kicad_pcb, into img/.

    python3 render_round3.py

- round3_top.png: KiCad's own top-side render of the board (kicad-cli pcb render).
- round3_new_copper.png: the whole board's signal copper, with everything round 3 adds or re-nets drawn bright and
  round 2's untouched copper dim, and a box around each close-up.
- closeup_*.png: the same drawing around each group of new parts, with pad nets and net names.

Colors: F.Cu red, In2.Cu green, B.Cu blue; ground pours and the In1.Cu planes are not drawn. A white edge marks copper
that is new in round 3, a yellow edge marks round 2 copper that only changed its net. New parts have cyan names.
Needs KiCad 9's pcbnew and kicad-cli, shapely and matplotlib.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import matplotlib                                   # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
from matplotlib.collections import PolyCollection   # noqa: E402
from matplotlib.patches import Rectangle            # noqa: E402
from shapely.geometry import box                    # noqa: E402
import check_round3 as C                            # noqa: E402

IMG = HERE / "img"
COLOR = {"F.Cu": "#d9453a", "In2.Cu": "#3aa655", "B.Cu": "#3b6fd9"}
ORDER = ["B.Cu", "In2.Cu", "F.Cu"]
VIEWS = {   # name: (x0, y0, x1, y1, title)
    "pico_readback": (131.5, 21.5, 150.5, 35.5, "R73-R76: 100 k read-back resistors at the Pico's GP22, GP26, GP27, GP28 pads"),
    "u60_inputs": (104.5, 35.5, 133.0, 48.5, "U60 (channel B's NOR) with R77-R84 and C73, next to the optocouplers' outputs"),
    "u58_u61_permit": (99.0, 24.5, 115.5, 34.5, "U58 (channel B's permit AND) and U61 (channel B's latch) with C74, C77"),
    "u59_gate": (82.0, 13.5, 105.5, 26.5, "U59 (channel B's gate) with R70, R71, C75; GATE_B and ARM go under TP15 and TP17 on B.Cu"),
    "laser_clamp": (83.5, 65.5, 95.5, 77.0, "D12, R72, C76: the clamp's gate network at Q1 on the laser island"),
    "u50_end": (60.5, 26.5, 72.5, 41.5, "U50: nothing placed here; round 2's runs to pins 1 and 2 are IN1_A and IN2_A now"),
}


def draw(ax, b3, old, window, new_refs, renetted_pads, labels=True, lw=0.9):
    x0, y0, x1, y1 = window
    win = box(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
    ax.set_facecolor("#10131a")
    for layer in ORDER:
        dim, new, ren = [], [], []
        for i in b3.items:
            if layer not in i.layers or i.kind not in ("track", "via") or not i.geom.intersects(win):
                continue
            o = old.get(i.uuid)
            (new if o is None else ren if o.net != i.net else dim).append(list(i.geom.exterior.coords))
        ax.add_collection(PolyCollection(dim, facecolors=COLOR[layer], edgecolors="none", alpha=0.33, zorder=2))
        ax.add_collection(PolyCollection(ren, facecolors=COLOR[layer], edgecolors="#ffd400", linewidths=lw, alpha=0.9,
                                         zorder=4))
        ax.add_collection(PolyCollection(new, facecolors=COLOR[layer], edgecolors="white", linewidths=lw, alpha=0.95,
                                         zorder=5))
    holes = [list(i.hole.exterior.coords) for i in b3.items if i.kind == "via" and i.geom.intersects(win)]
    ax.add_collection(PolyCollection(holes, facecolors="#10131a", edgecolors="none", zorder=6))
    for ref, fp in b3.fps.items():
        pads = [p for p in fp["pads"] if p.geom is not None and p.geom.intersects(win)]
        if not pads:
            continue
        is_new = ref in new_refs
        for p in pads:
            hot = is_new or p.label in renetted_pads
            col = "#e8c9a0" if "F.Cu" in p.layers else "#8fa8d8"
            ax.add_collection(PolyCollection([list(p.geom.exterior.coords)], facecolors=col,
                                             edgecolors="white" if is_new else "#ffd400" if hot else "none",
                                             linewidths=lw, alpha=0.95 if hot else 0.45, zorder=7))
            if p.hole is not None:
                ax.add_collection(PolyCollection([list(p.hole.exterior.coords)], facecolors="#10131a", zorder=8))
            if labels and hot and p.net and x0 < p.pos[0] < x1 and y0 < p.pos[1] < y1:
                ax.text(p.pos[0], p.pos[1], f"{p.pad}\n{p.net}", ha="center", va="center", fontsize=4.2, color="black",
                        zorder=9, linespacing=0.9, clip_on=True)
        if labels or is_new:
            g = fp["pads"][0].geom
            for p in fp["pads"][1:]:
                if p.geom is not None:
                    g = g.union(p.geom)
            bx0, by0, bx1, by1 = g.bounds
            if x0 + 0.3 < bx0 and bx0 < x1 - 1 and y0 + 0.9 < by0 < y1:
                if labels:
                    ax.add_patch(Rectangle((bx0 - 0.2, by0 - 0.2), bx1 - bx0 + 0.4, by1 - by0 + 0.4, fill=False,
                                           edgecolor="#00e5ff" if is_new else "#7a7f8a", linewidth=0.7, zorder=8))
                    ax.text(bx0 - 0.2, by0 - 0.3, ref, ha="left", va="bottom", fontsize=7.5 if is_new else 5.5,
                            color="#00e5ff" if is_new else "#b9bec9", weight="bold" if is_new else "normal", zorder=10,
                            clip_on=True)
    if labels:      # net names on the new and re-netted tracks: one per net and layer, on its longest piece
        best = {}
        for i in b3.items:
            if i.kind != "track" or not i.geom.intersects(box(x0, y0, x1, y1)):
                continue
            o = old.get(i.uuid)
            if o is not None and o.net == i.net:
                continue
            (ax0, ay0), (ax1, ay1) = i.ends
            ln = ((ax1 - ax0) ** 2 + (ay1 - ay0) ** 2) ** 0.5
            k = (i.net, sorted(i.layers)[0])
            mx, my = (ax0 + ax1) / 2, (ay0 + ay1) / 2
            if x0 < mx < x1 and y0 < my < y1 and ln > best.get(k, (0,))[0]:
                best[k] = (ln, mx, my)
        for (net, layer), (ln, mx, my) in best.items():
            if ln > 0.8:
                ax.text(mx, my, net, ha="center", va="center", fontsize=4.6, color="white", zorder=11,
                        bbox=dict(boxstyle="round,pad=0.12", facecolor=COLOR[layer], edgecolor="none", alpha=0.85))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal")
    ax.tick_params(labelsize=6, colors="#444")
    ax.grid(color="#2a2f3a", linewidth=0.3)


def main():
    IMG.mkdir(exist_ok=True)
    subprocess.run(["kicad-cli", "pcb", "render", "--side", "top", "--width", "3200", "--height", "2000", "--zoom", "1.5",
                    "--quality", "basic", "--background", "opaque", "-o", str(IMG / "round3_top.png"),
                    str(HERE / "round3.kicad_pcb")], check=True, capture_output=True)
    with tempfile.TemporaryDirectory() as td:
        for e in ("kicad_pcb", "kicad_pro", "kicad_dru"):
            shutil.copy(C.STUDY / "round2" / f"round2.{e}", Path(td) / f"round2.{e}")
        b2 = C.Board(Path(td) / "round2.kicad_pcb")
    b3 = C.Board(HERE / "round3.kicad_pcb")
    old = {i.uuid: i for i in b2.items}
    new_refs = set(C.PARTS3) - set(C.PARTS2)
    renetted = {f"{r}.{q.pad}" for r, f in b2.fps.items() for q in f["pads"]
                if q.net != next(p for p in b3.fps[r]["pads"] if p.uuid == q.uuid).net}
    # the whole board
    xs = [c for z in b3.zones for p in z["outline"] for c in (p.bounds[0], p.bounds[2])]
    ys = [c for z in b3.zones for p in z["outline"] for c in (p.bounds[1], p.bounds[3])]
    win = (min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1)
    fig, ax = plt.subplots(figsize=(16, 16 * (win[3] - win[1]) / (win[2] - win[0]) + 0.6), dpi=200)
    draw(ax, b3, old, win, new_refs, renetted, labels=False, lw=0.5)
    for name, (x0, y0, x1, y1, _) in VIEWS.items():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="#00e5ff", linewidth=1.0, zorder=12))
        ax.text(x0, y0 - 0.5, name, color="#00e5ff", fontsize=8, ha="left", va="bottom", zorder=12)
    ax.set_title("Round 3 on round 2, signal copper (pours not drawn): white edge = new in round 3, yellow edge = round 2 "
                 "copper with a new net, dim = round 2 unchanged", fontsize=9)
    fig.savefig(IMG / "round3_new_copper.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    for name, (x0, y0, x1, y1, title) in VIEWS.items():
        w = 12.0
        fig, ax = plt.subplots(figsize=(w, w * (y1 - y0) / (x1 - x0) + 0.5), dpi=220)
        draw(ax, b3, old, (x0, y0, x1, y1), new_refs, renetted)
        ax.set_title(title + "  (mm; F.Cu red, In2.Cu green, B.Cu blue)", fontsize=8)
        fig.savefig(IMG / f"closeup_{name}.png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        print("wrote", f"img/closeup_{name}.png", flush=True)


if __name__ == "__main__":
    main()
