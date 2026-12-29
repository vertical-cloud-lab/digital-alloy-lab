#!/usr/bin/env python3
"""Close-ups of the parts worth a look: our pads, JLC's library pads as placed from the CPL row, pin 1, silkscreen.

    python3 closeups.py r2.json bom.csv cpl.csv <EasyEDA dir> out_dir [REF ...]

Gray: our copper pads with their numbers (pad 1 darker). Red outlines and numbers: JLC's library pads, placed at the
CPL's Mid X / Mid Y and turned by its Rotation. Red dot: JLC's own pin-1 mark (its library's polarity layer).
Green: our silkscreen. Blue circles: our drilled holes. Coordinates are the Gerbers' (x right, y up, mm).
"""
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
import landing as LD  # noqa: E402

U = 0.254
DEFAULT = ["A1", "A1:usb-end", "C1", "D4", "D5", "D6", "D9", "J1", "J2:pin-1-end", "J3", "J4", "PS1", "SW2", "U1", "U22", "U25", "U30"]
ZOOM = {"A1:usb-end": (150.5, 166.5, -26.5, -4.5), "J2:pin-1-end": (40.0, 65.0, -93.5, -85.0)}


def lib_mark(path):
    d = json.load(open(path))["result"]["packageDetail"]["dataStr"]
    ox, oy = float(d["head"]["x"]), float(d["head"]["y"])
    for s in d["shape"]:
        f = s.split("~")
        if f[0] == "CIRCLE" and f[5] == "101":
            return ((float(f[1]) - ox) * U, -(float(f[2]) - oy) * U)
    return None


def main():
    board = json.load(open(sys.argv[1]))
    bom = {}
    for r in csv.DictReader(open(sys.argv[2], newline="")):
        for ref in r["Designator"].split(","):
            bom[ref.strip()] = r
    cpl = {r["Designator"]: r for r in csv.DictReader(open(sys.argv[3], newline=""))}
    lib_dir, out_dir = Path(sys.argv[4]), Path(sys.argv[5])
    refs = sys.argv[6:] or DEFAULT
    fps = {f["ref"]: f for f in board["footprints"]}
    out_dir.mkdir(parents=True, exist_ok=True)
    for view in refs:
        ref = view.split(":")[0]
        fp, r, b = fps[ref], cpl[ref], bom[ref]
        x, y, deg = float(r["Mid X"].replace("mm", "")), float(r["Mid Y"].replace("mm", "")), float(r["Rotation"])
        lcsc = b["LCSC Part #"]
        lib = LD.lib_part(lib_dir / f"{lcsc}.json")
        fig, ax = plt.subplots(figsize=(7.2, 6.2), dpi=130)
        xs, ys = [], []
        for f2 in board["footprints"]:
            near = abs(f2["pos"][0] - fp["pos"][0]) < 40 and abs(f2["pos"][1] - fp["pos"][1]) < 40
            if not near:
                continue
            for p in f2["pads"]:
                if "F.Cu" not in p["layers"] and "*.Cu" not in p["layers"] and p["drill"][0] == 0:
                    continue
                bx = p["bbox"]
                mine = f2["ref"] == ref
                ax.add_patch(Rectangle((bx[0], -bx[3]), bx[2] - bx[0], bx[3] - bx[1], facecolor=("#555555" if mine and p["num"] == "1" else "#bdbdbd" if mine else "#ececec"),
                                       edgecolor=("black" if mine else "#cccccc"), linewidth=0.6, zorder=1))
                if p["drill"][0] > 0:
                    ax.add_patch(Circle((p["pos"][0], -p["pos"][1]), p["drill"][0] / 2, facecolor="white", edgecolor="#1f5fbf", linewidth=0.8, zorder=2))
                if mine:
                    xs += [bx[0], bx[2]]
                    ys += [-bx[3], -bx[1]]
                    if p["num"]:
                        ax.text(p["pos"][0], -p["pos"][1], p["num"], ha="center", va="center", fontsize=6.5,
                                color=("white" if p["num"] == "1" and p["drill"][0] == 0 else "black"), zorder=5, clip_on=True)
        for g in fp["graphics"]:
            if g["layer"] == "F.Silkscreen" and g["cls"] == "PCB_SHAPE":
                if g.get("poly"):
                    q = g["poly"] + [g["poly"][0]]
                    ax.fill([a[0] for a in q], [-a[1] for a in q], color="#1a8f3a", zorder=3)
                elif g["shape"] == 1:
                    ax.add_patch(Rectangle((min(g["start"][0], g["end"][0]), -max(g["start"][1], g["end"][1])), abs(g["end"][0] - g["start"][0]),
                                           abs(g["end"][1] - g["start"][1]), fill=False, edgecolor="#1a8f3a", linewidth=1.0, zorder=3))
                else:
                    ax.plot([g["start"][0], g["end"][0]], [-g["start"][1], -g["end"][1]], color="#1a8f3a", linewidth=1.0, zorder=3)
        for p in lib["pads"]:
            box = LD.place_box(LD.lib_box(p), x, y, deg)
            ax.add_patch(Rectangle((box[0], box[1]), box[2] - box[0], box[3] - box[1], fill=False, edgecolor="#d62728", linewidth=1.1, zorder=4))
            dx, dy = LD.rot(p["x"], p["y"], deg)
            ax.text(box[2], box[1], p["num"], ha="left", va="top", fontsize=6.5, color="#d62728", zorder=6, clip_on=True)
            if p["hole_d"] > 0:
                ax.add_patch(Circle((x + dx, y + dy), p["hole_d"] / 2, fill=False, edgecolor="#d62728", linewidth=0.8, linestyle="--", zorder=4))
            xs += [box[0], box[2]]
            ys += [box[1], box[3]]
        m = lib_mark(lib_dir / f"{lcsc}.json")
        if m:
            dx, dy = LD.rot(m[0], m[1], deg)
            ax.plot([x + dx], [y + dy], "o", color="#d62728", markersize=5, zorder=7)
        ax.plot([x], [y], "+", color="#d62728", markersize=9, zorder=7)
        if view in ZOOM:
            x0, x1, y0, y1 = ZOOM[view]
        else:
            pad = 1.2 if max(xs) - min(xs) < 12 else 2.5
            x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect("equal")
        ax.set_xlabel("x, mm")
        ax.set_ylabel("y, mm (Gerber frame)")
        ax.set_title(f"{ref}  {b['Comment']}  {lcsc}\nJLC package {lib['package']}; CPL rotation {int(deg)}, board rotation {int(fp['rot'] % 360)}\n"
                     "gray: our pads (pad 1 dark), red: JLC's pads from the CPL, red dot: JLC's pin-1 mark, green: silkscreen", fontsize=7.5)
        ax.grid(True, linewidth=0.3, color="#dddddd")
        fig.subplots_adjust(left=0.1, right=0.97, top=0.9, bottom=0.08)
        name = view.replace(":", "_")
        fig.savefig(out_dir / f"{name}.png")
        plt.close(fig)
        print("wrote", name)


if __name__ == "__main__":
    main()
