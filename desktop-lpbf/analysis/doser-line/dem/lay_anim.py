"""Animation of the line being laid (issue #347, extension E4, the laying half): a replay of a `line` run from what it
keeps, each parcel's exit time (exitlog, timed against outflow.txt as in line_figures.landing_scatter) and where it
came to rest on the deck. Frame by frame, the parcels that have left the exit appear where they landed, in the deck's
frame, colored by when they left; below, the mass per mm laid so far against the target. The flight (~0.1 s) is
left out, so a parcel shows where it will land as soon as it leaves.

    /tmp/venv/bin/python lay_anim.py L4_micro_primed_along          # writes ../out/anim_lay_L4_micro_primed_along.gif
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import doser_dem as dd  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "out"))


def replay(n):
    import glob
    wd = os.path.join(dd.WORK, n)
    meta = json.load(open(os.path.join(wd, "case.json")))
    cfg = meta["cfg"]
    parts = [np.loadtxt(f, comments="#", ndmin=2) for f in sorted(glob.glob(os.path.join(wd, "exitlog.txt*")))]
    E = np.concatenate([p for p in parts if p.size and p.shape[1] > 1])
    ids, d = E[:, 0].astype(int), E[:, 1]
    m = dd.RHO * np.pi / 6 * d ** 3 * 1e6                # mg
    O = dd.load_outflow(wd)
    t_e = np.interp(np.cumsum(m * 1e-6), O[:, 1], O[:, 0])
    D = dd.read_dump(os.path.join(wd, "final.txt"))
    pos = {int(i): k for k, i in enumerate(D["id"])}
    t_main0 = meta.get("t_main0", cfg["settle_s"])
    t_end = t_main0 + meta["run_s"] + cfg["after_s"]
    keep = [(k, pos[i]) for k, i in enumerate(ids) if i in pos and t_e[k] >= t_main0]
    ke, kd = np.array(keep).T
    if cfg.get("deck_dir", "y") == "x":
        Pt = np.stack([D["x"], D["y"], D["z"]], -1)[kd] * 1e3
        Pw = dd.to_world(Pt, math.radians(cfg["incline_deg"]))
        s, c = -Pw[:, 0], Pw[:, 1]
    else:
        s, c = D["y"][kd] * 1e3, -D["x"][kd] * 1e3
    v = cfg["v_mm_s"]
    s0 = v * (t_end - t_main0)                           # where the exit was when the line began, in the deck's frame
    return dict(t=t_e[ke] - t_main0, s=s0 - s, c=c, m=m[ke], v=v, run=meta["run_s"], after=cfg["after_s"], cfg=cfg)


def main(n, fps=7, dt=0.15):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    R = replay(n)
    t, s, c, m, v = R["t"], R["s"], R["c"], R["m"], R["v"]
    T = R["run"] + R["after"]
    e = np.arange(-5.0, v * T + 6.0, 1.0)
    final, _ = np.histogram(s, bins=e, weights=m)
    target = 13.1
    frames = []
    for tk in np.arange(0.0, T + dt / 2, dt):
        sel = t <= tk
        fig, ax = plt.subplots(2, 1, figsize=(8.0, 4.8), gridspec_kw=dict(height_ratios=[1.0, 1.25]))
        ax[0].scatter(s[sel], c[sel], c=t[sel], s=1.0, cmap="viridis", vmin=0, vmax=T, linewidths=0)
        xe = v * tk                                      # the exit, in the line's frame (the bridge carries on after the tube stops)
        ax[0].plot([xe], [0], "o", ms=9, mfc="none", mec="#d9534f", mew=2)
        ax[0].set_xlim(e[0], e[-1])
        ax[0].set_ylim(-7, 7)
        ax[0].set_aspect("equal")
        ax[0].set_ylabel("across (mm)")
        ax[0].set_title(f"{n}: the line laid so far, t = {tk:.1f} s (colored by when each parcel left; exit in red)",
                        fontsize=8.5)
        h, _ = np.histogram(s[sel], bins=e, weights=m[sel])
        ax[1].step(e[:-1] + 0.5, final, where="mid", color="0.75", lw=1, label="the whole line")
        ax[1].step(e[:-1] + 0.5, h, where="mid", color="#4C78A8", lw=1.2, label="laid so far")
        ax[1].axhline(target, color="#d9534f", lw=0.8, ls="--", label="13.1 mg/mm (dose 1.3)")
        ax[1].set_xlim(e[0], e[-1])
        ax[1].set_ylim(0, 1.25 * max(final.max(), target))
        ax[1].set_xlabel("along the line (mm)")
        ax[1].set_ylabel("mg per mm")
        ax[1].legend(fontsize=7, loc="upper right")
        ax[1].grid(alpha=0.3)
        fig.tight_layout()
        fig.canvas.draw()
        im = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
        frames.append(im.convert("P", palette=Image.ADAPTIVE, colors=64))
        plt.close(fig)
    path = os.path.join(OUT, f"anim_lay_{n}.gif")
    frames[0].save(path, save_all=True, append_images=frames[1:] + [frames[-1]] * 8, duration=int(1000 / fps), loop=0)
    print(path, len(frames))


if __name__ == "__main__":
    main(sys.argv[1])
