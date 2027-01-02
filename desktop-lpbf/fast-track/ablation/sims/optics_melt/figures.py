#!/usr/bin/env python3
"""Three figures for results/optics_melt (issue 558). python figures.py --factorial csv --et json --cone json --out dir"""
import argparse
import csv
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

C = dict(blue="#2a6fbb", orange="#e08a1e", gray="#777777", red="#c23b3b", green="#3a9a5b")


def fig_factorial(rows, out):
    def g(t, s, w, ring, ko, surf="pool", scan="t3"):
        for r in rows:
            if (int(r["tilt_deg"]), int(r["slide"]), int(r["wedge_deg"]), int(r["ring"]), int(r["keepout"]), r["scan"], r["surface"]) == (t, s, w, ring, ko, scan, surf):
                return r
    cells = [(t, s, w) for t in (0, 1) for s in (1, 0) for w in (0, 2)]
    lab = [f"tilt {t}°\n{'slide' if s else 'no slide'}\nwedge {w}°" for t, s, w in cells]
    x = np.arange(len(cells))
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), dpi=110)
    for i, (key, name, col) in enumerate((("core_W_rule", "fiber core", C["blue"]), ("cladding_W_rule", "cladding", C["orange"]))):
        ax[0].bar(x + (i - 0.5) * 0.38, [float(g(*c, 0, 1)[key]) for c in cells], 0.38, color=col, label=name)
    ax[0].axhline(1.0, color=C["red"], lw=1, ls="--")
    ax[0].text(len(cells) - 0.5, 1.1, "1 W core limit", color=C["red"], ha="right", fontsize=8)
    ax[0].set_yscale("log"); ax[0].set_xticks(x); ax[0].set_xticklabels(lab, fontsize=7)
    ax[0].set_ylabel("W, worst scan point (melt pool, 400 W)"); ax[0].legend(fontsize=8, loc="upper right")
    ax[0].set_title("Return into the fiber, keep-out on, hatch rule on", fontsize=9)
    for i, (ring, name, col) in enumerate(((0, "no ring", C["gray"]), (1, "Ø12 return ring", C["green"]))):
        ax[1].bar(x + (i - 0.5) * 0.38, [float(g(*c, ring, 1)["housing_W_rule"]) for c in cells], 0.38, color=col, label=name)
    ax[1].set_yscale("log"); ax[1].set_xticks(x); ax[1].set_xticklabels(lab, fontsize=7)
    ax[1].set_ylabel("W on collimator housing"); ax[1].legend(fontsize=8)
    ax[1].set_title("Collimator housing, with and without the ring", fontsize=9)
    fig.tight_layout(); fig.savefig(out / "fig1_backreflection_factorial.png"); plt.close(fig)


def fig_maps(et, out):
    P, v = np.array(et["grid"]["P"]), np.array(et["grid"]["v"])
    fig, axs = plt.subplots(2, 2, figsize=(9, 6.6), dpi=110, sharex=True, sharey=True)
    for ax, A in zip(axs.ravel(), [(0.14, 25), (0.14, 200), (0.199, 25), (0.199, 200)]):
        k = f"A{A[0]}_T{A[1]}"
        lof = np.array(et["grid"]["arrays"][k]["lof"]); kh = np.array(et["grid"]["arrays"][k]["keyhole"])
        ok = ~lof & ~kh
        ax.pcolormesh(v, P, ok.astype(float), cmap=matplotlib.colors.ListedColormap(["#e7d3cf", "#cfe6d4"]), shading="nearest")
        ax.contour(v, P, lof.astype(float), [0.5], colors=C["red"], linewidths=1.2)
        ax.contour(v, P, kh.astype(float), [0.5], colors=C["blue"], linewidths=1.2)
        ax.plot(1.25, 255, "ko", ms=5)
        ax.plot(1.25, 255 * 0.980 / 0.915, "k^", ms=5)
        m = et["maps"][k]
        ax.set_title(f"A = {A[0]}, plate {A[1]} °C: window {m['window_area_Wms']:.0f} W·m/s\n(calibrated to laserbeamFoam: {m['calibrated']['window_area_Wms']:.0f})", fontsize=8)
    for ax in axs[1]: ax.set_xlabel("scan speed (m/s)")
    for ax in axs[:, 0]: ax.set_ylabel("power at the bed (W)")
    axs[0, 0].plot([], [], "ko", label="255 W, 1.25 m/s"); axs[0, 0].plot([], [], "k^", label="same laser, slide removed")
    axs[0, 0].plot([], [], color=C["red"], label="Tang = 1"); axs[0, 0].plot([], [], color=C["blue"], label="King = 30")
    axs[0, 0].legend(fontsize=6.5, loc="upper right")
    fig.tight_layout(); fig.savefig(out / "fig2_process_window.png"); plt.close(fig)


def fig_cone(cone, out):
    fig, ax = plt.subplots(figsize=(5.8, 4.2), dpi=110)
    for key, col in (("T3 plate 112 x 51", C["orange"]), ("O40 bed", C["blue"])):
        for k, ls in ((0.58, "-"), (0.86, "--")):
            rows = cone[f"{key}, k {k}"]["rows"]
            ax.plot([r["z_mm"] for r in rows], [r["needed_diameter_mm"] for r in rows], ls, color=col, label=f"{key}, k {k}")
    ax.axhline(50.8, color=C["red"], lw=1.2); ax.text(25, 53, "Ø50.8 mm window", color=C["red"], fontsize=8)
    ax.axvline(152.025, color=C["gray"], lw=0.8, ls=":"); ax.text(150, 5, "T3 window", rotation=90, fontsize=7, ha="right", color=C["gray"])
    ax.set_xlabel("height above the bed (mm)"); ax.set_ylabel("clear diameter needed (mm)"); ax.set_ylim(0, 125)
    ax.legend(fontsize=7, loc="center left"); ax.set_title("Scan cone vs. window height (chief rays + 2 w)", fontsize=9)
    fig.tight_layout(); fig.savefig(out / "fig3_window_cone.png"); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    for k in ("factorial", "et", "cone", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    fig_factorial(list(csv.DictReader(open(a.factorial))), out)
    fig_maps(json.load(open(a.et)), out)
    fig_cone(json.load(open(a.cone)), out)


if __name__ == "__main__":
    main()
