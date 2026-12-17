#!/usr/bin/env python
"""Side by side in time: the dose chamber's stroke over the hopper's, on the same strip (issue 422).

Reads dose_spread.py's dumps of two cases with the same number of frames (pl_df2 and h_df2 by default: 90 frames
each, the same stroke, the same solid dosed) and stacks the two side views, one over the other, frame by frame, in an
mp4. Grains are drawn at their true size, colored by where they came from (blue: raised from the chamber; orange: the
hopper's pile; gray: the plate's rough floor), every grain across the 0.40 mm strip projected onto x-z.

    python video_pair.py [--top pl_df2] [--bottom h_df2]      # out/dem/dose_spread_pair.mp4 and .gif
"""
import argparse
import json
import subprocess

import dose_spread as DS

dem = DS.dem


def panel(ax, name, k):
    import matplotlib.pyplot as plt  # noqa: F401
    from matplotlib.collections import PatchCollection
    from matplotlib.patches import Circle, Rectangle
    c = DS.CASES[name]
    g = DS.GEOM[c["geom"]]
    s1 = DS.WORK / name / "s1"
    m = json.loads((s1 / "meta.json").read_text())
    frames = sorted((s1 / "dump").glob("d.*.txt"), key=lambda p: int(p.name.split(".")[1]))
    fr = frames[min(k, len(frames) - 1)]
    d = dem.read_dump(str(fr))
    step = int(fr.name.split(".")[1])
    t = step * m["dt"] - m["settle"]
    xcd = m["x_cord"] + DS.V * min(max(t, 0.0), (m["x_end"] - m["x_start"]) / DS.V)
    col = {DS.T_CH: "#257de0", DS.T_PILE: "#f47230", DS.T_BUMP: "#9a9a9a", DS.T_CH2: "#00b894"}
    typ = d["type"].astype(int)
    pats = [Circle((x * 1e3, z * 1e3), r * 1e3) for x, z, r in zip(d["x"], d["z"], d["radius"])]
    ax.add_collection(PatchCollection(pats, facecolors=[col.get(int(t_), "#000") for t_ in typ], edgecolors="none",
                                      alpha=0.55))
    zlo = -0.45
    hop = c["feed"] == "hopper"

    def blk(a, b, top):
        ax.add_patch(Rectangle((a * 1e3, zlo), (b - a) * 1e3, top * 1e3 - zlo, color="#dcd7cf", zorder=0))
    if hop:
        blk(0, g["x_p0"], 0.0)
    else:
        blk(0, g["x_c0"], 0.0)
        blk(g["x_c0"], g["x_c1"], m["z_piston"])
        blk(g["x_c1"], g["x_p0"], 0.0)
    blk(g["x_p0"], g["x_p1"], -DS.T_L)
    blk(g["x_p1"], g["x_ovf"], 0.0)
    ax.add_patch(Circle((xcd * 1e3, (DS.C_CORD + DS.R) * 1e3), DS.R * 1e3, color="#c0392b", alpha=0.30, zorder=3))
    ax.set_xlim(0, g["lx"] * 1e3)
    ax.set_ylim(zlo, 0.75)
    ax.set_aspect("equal")
    ax.tick_params(labelsize=8, colors="#666666")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    lab = ("FT-1's hopper: a loose pile of the same solid, in front of the cord" if hop else
           f"dose chamber, {c['fill']} fill, raised {m['delta_um']:.0f} µm (dose factor {c['df']:g})")
    ax.set_title(lab, fontsize=10, loc="left", color="#191919")
    ax.text(g["x_c0"] * 1e3 + 0.05, zlo + 0.04, "" if hop else "chamber", fontsize=8, color="#666666")
    ax.text(g["x_p0"] * 1e3 + 1.6, zlo + 0.04, "plate, one layer (30 µm) down", fontsize=8, color="#666666")
    ax.text(g["x_ovf"] * 1e3 + 0.05, zlo + 0.04, "overflow", fontsize=8, color="#666666")
    return t, len(frames)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", default="pl_df2")
    ap.add_argument("--bottom", default="h_df2")
    ap.add_argument("--fps", type=int, default=15)
    a = ap.parse_args()
    fdir = DS.WORK / "pair_frames"
    fdir.mkdir(parents=True, exist_ok=True)
    for f in fdir.glob("*.png"):
        f.unlink()
    n = None
    k = 0
    while n is None or k < n:
        fig, axs = plt.subplots(2, 1, figsize=(12.8, 5.6), dpi=100)
        t, n1 = panel(axs[0], a.top, k)
        _, n2 = panel(axs[1], a.bottom, k)
        n = max(n1, n2)
        axs[1].set_xlabel("x along the stroke (mm); 0.40 mm strip, periodic across", fontsize=8, color="#666666")
        fig.suptitle(f"The same stroke at 40 mm/s, the same nominal dose: t = {max(t, 0) * 1e3:5.1f} ms "
                     "(LAMMPS DEM, AlSi10Mg 20-75 µm, 3 mm silicone cord, 40 µm gap over the plate)",
                     fontsize=9, color="#191919", x=0.01, ha="left")
        fig.tight_layout()
        fig.savefig(fdir / f"f{k:04d}.png")
        plt.close(fig)
        k += 1
    out = DS.OUT / "dose_spread_pair.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(fdir / "f%04d.png"),
                    "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "28",
                    str(out)], check=True)
    gif = DS.OUT / "dose_spread_pair.gif"                      # small, for the README to show inline
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(fdir / "f%04d.png"), "-vf",
                    "scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];"
                    "[b][p]paletteuse=dither=bayer:bayer_scale=4", str(gif)], check=True)
    print("wrote", out, gif)


if __name__ == "__main__":
    main()
