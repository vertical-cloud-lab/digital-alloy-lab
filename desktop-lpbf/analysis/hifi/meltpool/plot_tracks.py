"""Track figure for the issue 503 laserbeamFoam runs (simulated): for each case, the track's mid plane (x along the
track, height above the substrate's top) while the beam is on and at the end, and the mid cross-section at the end.
Metal is dark, gas white; the red line is the liquid boundary (liquid fraction 0.5 inside the metal).

    python plot_tracks.py CASEDIR:t_on:label ... --out out/tracks.png
CASEDIR holds case_meta.json and postProcessing/planes-style time folders (mid.vtp, xsec.vtp).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from post_meltpool import vtp  # noqa: E402

TEXT, TEXT2 = "#191919", "#666666"
LIQ = "#ec4647"


def grid(c, f, ax0, ax1, d):
    a0, a1 = c[:, ax0], c[:, ax1]
    i0 = np.round((a0 - a0.min()) / d).astype(int); i1 = np.round((a1 - a1.min()) / d).astype(int)
    G = np.full((i1.max() + 1, i0.max() + 1), np.nan); G[i1, i0] = f
    return a0.min() + d * np.arange(i0.max() + 1), a1.min() + d * np.arange(i1.max() + 1), G


def panel(ax, path, meta, plane, title):
    d, ysub = meta["dx_m"], -meta["h_sub_m"]
    c, f = vtp(path / f"{plane}.vtp")
    ax0 = 0 if plane == "mid" else 2
    u, v, A = grid(c, f["alpha.metal"], ax0, 1, d)
    _, _, E = grid(c, f.get("epsilon1", np.zeros(len(c))), ax0, 1, d)
    x = u * 1e3 if plane == "mid" else (u - meta["domain_m"][1] / 2) * 1e6
    h = -(v - ysub) * 1e6
    ax.pcolormesh(x, h, A, cmap="Greys", vmin=0, vmax=1.15, shading="nearest", rasterized=True)
    L = np.where(A > 0.5, E, 0.0)
    if np.nanmax(L) > 0.5:
        ax.contour(x, h, L, levels=[0.5], colors=LIQ, linewidths=1.0)
    ax.set_ylim(-90, 90)
    ax.set_title(title, fontsize=8, color=TEXT, loc="left")
    ax.tick_params(labelsize=7, colors=TEXT2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="+", help="CASEDIR:t_on:label")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    n = len(a.cases)
    fig, axs = plt.subplots(n, 3, figsize=(12.5, 2.25 * n), gridspec_kw=dict(width_ratios=[2.2, 2.2, 1.0]))
    axs = np.atleast_2d(axs)
    for i, spec in enumerate(a.cases):
        cdir, t_on, label = spec.split(":", 2)
        cdir = pathlib.Path(cdir); meta = json.loads((cdir / "case_meta.json").read_text())
        times = sorted((p for p in cdir.iterdir() if p.is_dir()), key=lambda p: float(p.name))
        t_end = times[-1]
        panel(axs[i, 0], cdir / t_on, meta, "mid", f"{label}: mid plane, beam on (t = {float(t_on) * 1e3:.2f} ms)")
        panel(axs[i, 1], t_end, meta, "mid", f"mid plane at the end (t = {float(t_end.name) * 1e3:.2f} ms)")
        panel(axs[i, 2], t_end, meta, "xsec", "cross-section at mid-track, end")
        axs[i, 0].set_ylabel("height above\nsubstrate (µm)", fontsize=7, color=TEXT)
        for j in (0, 1):
            axs[i, j].set_xlim(0, meta["domain_m"][0] * 1e3)
        axs[i, 2].set_xlim(-150, 150); axs[i, 2].set_aspect("equal")
    for j, lab in enumerate(("x along the track (mm)", "x along the track (mm)", "across the track (µm)")):
        axs[-1, j].set_xlabel(lab, fontsize=8, color=TEXT)
    fig.text(0.01, 0.005, "Simulated (laserbeamFoam, 5 µm cells). Dark: metal; white: argon; red line: liquid boundary.",
             fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.015, 1, 1))
    fig.savefig(a.out, dpi=120)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
