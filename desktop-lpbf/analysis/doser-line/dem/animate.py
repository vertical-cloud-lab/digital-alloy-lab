"""Animation of the cord pushing a laid line across FT-1T3's plate (issue #347, extension E4), from heap_push.py's
24 frames: a top view of every parcel, colored by where along the line (y) it was laid, so the sideways mixing that
evens the line out, and that would blur two powders laid side by side, shows as the colors smearing into each other.
Below it, the heap's mass per mm along the cord, frame by frame.

    /tmp/venv/bin/python animate.py H2_micro          # writes ../out/anim_H2_micro.gif
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import doser_dem as dd  # noqa: E402
import heap_push as hp  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "out"))


def main(name, fps=6):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    wd = os.path.join(hp.WORK, name)
    meta = json.load(open(os.path.join(wd, "meta.json")))
    files = sorted(os.listdir(os.path.join(wd, "dump")), key=lambda s: int(s.split("_")[1].split(".")[0]))
    I = hp.initial(wd)                                  # every parcel as placed, by id (the run may lose some)
    n_settle, n_push = hp.push_steps(wd)
    frames = []
    x0 = meta["x_cord0"]
    x_line = float(np.median(I["x"]))                   # the line at x -62: the plate starts 6 mm on, the blanks 10
    for k, fn in enumerate(files):
        D = dd.read_dump(os.path.join(wd, "dump", fn))
        x, y = D["x"] * 1e3, D["y"] * 1e3
        y0 = I["y"][np.searchsorted(I["id"], D["id"].astype(int))]
        step = int(fn.split("_")[1].split(".")[0])
        xc = x0 + meta["v"] * max(0, min(step - n_settle, n_push)) * meta["dt"]
        e, prof = hp.profile({c: v[x > xc - 1.0] for c, v in D.items()})
        fig, ax = plt.subplots(2, 1, figsize=(7.2, 6.0), gridspec_kw=dict(height_ratios=[2.2, 1]))
        ax[0].scatter(x, y, c=y0, s=1.2, cmap="turbo", vmin=-26, vmax=26, linewidths=0)
        ax[0].plot([xc, xc], [-28.5, 28.5], color="#d9534f", lw=3, solid_capstyle="butt")
        ax[0].add_patch(plt.Rectangle((x_line + 6, -25.5), 112, 51, color="0.92", zorder=-2))
        for yb in (-16, 0, 16):
            ax[0].add_patch(plt.Rectangle((x_line + 10, yb - 6.5), 104, 13, fill=False, ec="0.6", lw=0.6, zorder=-1))
        ax[0].set_xlim(x0 - 5, x0 + meta["stroke"] + 15)
        ax[0].set_ylim(-34, 34)
        ax[0].set_aspect("equal")
        ax[0].set_xlabel("x along the stroke (mm)")
        ax[0].set_ylabel("y (mm)")
        ax[0].set_title(f"{name}: parcels colored by where they were laid along the line; cord in red",
                        fontsize=9)
        yc = 0.5 * (e[:-1] + e[1:])
        ax[1].step(yc, prof, where="mid", color="#4C78A8", lw=1)
        ax[1].set_xlim(-30, 30)
        ax[1].set_ylim(0, max(30.0, 1.2 * float(prof.max())))
        ax[1].set_xlabel("y along the cord (mm)")
        ax[1].set_ylabel("heap ahead of the cord (mg/mm)")
        ax[1].grid(alpha=0.3)
        trav = xc - x0
        ax[1].set_title(f"travel {trav:.0f} mm", fontsize=9)
        fig.tight_layout()
        fig.canvas.draw()
        im = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
        frames.append(im.convert("P", palette=Image.ADAPTIVE, colors=128))
        plt.close(fig)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"anim_{name}.gif")
    frames[0].save(path, save_all=True, append_images=frames[1:] + [frames[-1]] * 6, duration=int(1000 / fps), loop=0)
    print(path)


if __name__ == "__main__":
    main(sys.argv[1])
