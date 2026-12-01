"""Animations: the assembly sequence (the same install paths the interference sweep checks), a turntable of
the aft section with the metal-AM parts highlighted, and the flight from the RocketPy run.

    xvfb-run -a -s "-screen 0 1920x1080x24" python viz/animate.py [assembly] [turntable] [flight]
    writes img/assembly.gif + .mp4, img/turntable_aft.gif + .mp4, img/flight.gif + .mp4
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio.v2 as imageio
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import LABEL, P, am_color, legend_entries, load, plotter  # noqa: E402

FFMPEG = "ffmpeg"


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def write_video(frames, stem, fps, gif_width):
    """MP4 (H.264) and a palette-optimised GIF from a list of RGB frames."""
    mp4 = P.IMG / f"{stem}.mp4"
    imageio.mimwrite(str(mp4), frames, fps=fps, codec="libx264", quality=8, macro_block_size=8,
                     ffmpeg_params=["-pix_fmt", "yuv420p"])
    gif = P.IMG / f"{stem}.gif"
    with tempfile.TemporaryDirectory() as td:
        pal = Path(td) / "pal.png"
        vf = f"fps={min(fps, 12)},scale={gif_width}:-1:flags=lanczos"
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp4), "-vf", f"{vf},palettegen=max_colors=128",
                        str(pal)], check=True)
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp4), "-i", str(pal), "-lavfi",
                        f"{vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4", str(gif)], check=True)
    print(f"{stem}: {len(frames)} frames, mp4 {mp4.stat().st_size / 1e6:.1f} MB, gif {gif.stat().st_size / 1e6:.1f} MB")


def assembly(meta):
    STEPS = {m["step"]: m["step_label"] for m in meta}
    W, H = 1280, 560
    pl = plotter((W, H))
    pl.enable_depth_peeling(10)
    zmax = max(m["bbox_mm"][5] for m in meta)
    zc = 0.5 * zmax
    actors = []
    ghost = {"airframe", "fuel tank", "LOX tank", "recovery", "avionics", "nose"}
    for m in meta:
        op = 0.28 if (m["verdict"] == "no" and m["subsystem"] in ghost and m["key"] not in ("fins",)) else 1.0
        a = pl.add_mesh(m["mesh"], color=am_color(m), smooth_shading=False, specular=0.25, opacity=op)
        a.SetVisibility(False)
        actors.append((m, a, op))
    pl.add_legend(legend_entries(), bcolor="white", border=False, size=(0.19, 0.16), loc="lower right", face="r")
    title = pl.add_text("", position="upper_left", font_size=13, color="black")
    steps = sorted({m["step"] for m in meta})
    fps, move_s, hold_s = 15, 1.5, 0.5
    frames = []

    def cam(zf, d):
        # rocket horizontal (nose right), seen from -Y and a little from above (screen-up is -X)
        e = math.radians(16)
        pl.camera.position = (-d * math.sin(e), -d * math.cos(e), zf)
        pl.camera.focal_point = (0, 0, zf)
        pl.camera.up = (-1, 0, 0)
        pl.camera.view_angle = 30.0

    def span(st):
        z = []
        for m in meta:
            if m["step"] != st:
                continue
            u = np.array(m["insert"], float)
            off = -u / np.linalg.norm(u) * m["explode"] * 1.6 if m["explode"] > 0 else np.zeros(3)
            z += [m["bbox_mm"][2], m["bbox_mm"][5], m["bbox_mm"][2] + off[2], m["bbox_mm"][5] + off[2]]
        return min(z), max(z)

    full = (zc, 4300.0)
    prev = full
    pl.camera_set = True            # stop PyVista from re-fitting the camera to the (initially hidden) actors
    for st in steps:
        z0, z1 = span(st)
        target = (0.5 * (z0 + z1), float(np.clip((z1 - z0) * 0.62 + 600, 1300, 4300)))
        cur = [(m, a, op) for (m, a, op) in actors if m["step"] == st]
        title.SetText(2, f"Step {st}/{len(steps)}: {STEPS[st]}")
        n = int(move_s * fps)
        for i in range(n + int(hold_s * fps)):
            k = ease(i / (0.35 * n))
            cam(prev[0] + (target[0] - prev[0]) * k, prev[1] + (target[1] - prev[1]) * k)
            t = ease((i - 0.25 * n) / (0.75 * n)) if i < n else 1.0
            for m, a, op in cur:
                a.SetVisibility(True)
                u = np.array(m["insert"], float)
                if m["explode"] > 0:
                    off = -u / np.linalg.norm(u) * m["explode"] * 1.6 * (1 - t)
                    a.SetPosition(*off)
                    a.GetProperty().SetOpacity(op)
                else:
                    a.SetPosition(0, 0, 0)
                    a.GetProperty().SetOpacity(op * max(t, 0.05))
            pl.render()
            frames.append(pl.screenshot(return_img=True))
        prev = target
    title.SetText(2, f"Assembled: {len(meta)} parts, 0 interferences, every install path clear "
                     "(orange = strong metal-AM candidate, blue = trade study)")
    n = int(1.5 * fps)
    for i in range(n + int(2.5 * fps)):
        k = ease(i / n)
        cam(prev[0] + (full[0] - prev[0]) * k, prev[1] + (full[1] - prev[1]) * k)
        pl.render()
        frames.append(pl.screenshot(return_img=True))
    pl.close()
    write_video(frames, "assembly", fps, 960)


def turntable(meta):
    W = 900
    pl = plotter((W, 1100))
    pl.enable_depth_peeling(10)
    z_hi = next(m for m in meta if m["key"] == "fuel_aft_bulkhead")["bbox_mm"][5] + 30
    keep = {"engine", "structure", "feed system", "fasteners", "airframe", "fuel tank"}
    for m in meta:
        if m["subsystem"] not in keep or m["bbox_mm"][2] > z_hi:
            continue
        mesh = m["mesh"].clip(normal=(0, 0, 1), origin=(0, 0, z_hi), invert=True)
        if not mesh.n_points:
            continue
        ghost = m["subsystem"] in ("airframe", "fuel tank") or m["key"] in ("fins",)
        pl.add_mesh(mesh, color=am_color(m), smooth_shading=False, specular=0.3, opacity=0.18 if ghost else 1.0)
    pl.add_legend(legend_entries(), bcolor="white", border=False, size=(0.42, 0.11), loc="upper left", face="r")
    pl.add_text("Aft section: engine module and feed system", position="lower_left", font_size=12, color="black")
    zc = 0.5 * z_hi
    frames = []
    n = 96
    for i in range(n):
        a = 2 * math.pi * i / n
        pl.camera.position = (1500 * math.cos(a), 1500 * math.sin(a), zc + 450)
        pl.camera.focal_point = (0, 0, zc - 10)
        pl.camera.up = (0, 0, 1)
        pl.camera.view_angle = 30.0
        pl.render()
        frames.append(pl.screenshot(return_img=True))
    pl.close()
    write_video(frames, "turntable_aft", 24, 560)


def flight():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P.mpl_style()
    f = json.loads((P.OUT / "flight.json").read_text())
    tr, sm = f["trajectory"], f["summary"]
    t = np.array(tr["t"])
    x, y, z = np.array(tr["x"]), np.array(tr["y"]), np.array(tr["z"])
    down = np.hypot(x - x[0], y - y[0])
    mach = np.array(tr["mach"])
    stab = np.array(tr["stability"])
    tb = sm["burnout_time_s"]
    frames = []
    fig = plt.figure(figsize=(10, 5.2), dpi=100)
    gs = fig.add_gridspec(3, 2, width_ratios=[1.15, 1], hspace=0.65, wspace=0.28)
    ax0 = fig.add_subplot(gs[:, 0])
    ax1, ax2, ax3 = fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[2, 1])
    ax0.plot(down / 1e3, z / 1e3, color=P.GRID, lw=2)
    ax0.set_xlabel("downrange (km)")
    ax0.set_ylabel("altitude AGL (km)")
    ax0.set_xlim(-0.2, max(down.max() / 1e3 * 1.15, 1.0))
    ax0.set_ylim(0, z.max() / 1e3 * 1.08)
    ax0.set_title("Trajectory to apogee", loc="left")
    for a, yv, lab, c in ((ax1, z / 1e3, "altitude (km)", P.SERIES[0]), (ax2, mach, "Mach", P.SERIES[1]),
                          (ax3, stab, "stability (cal)", P.SERIES[2])):
        a.plot(t, yv, color=P.GRID, lw=2)
        a.set_ylabel(lab)
        a.set_xlim(0, t[-1])
        a.axvline(tb, color=P.AXIS, lw=1, ls=":")
    ax3.set_xlabel("time (s)")
    trail, = ax0.plot([], [], color=P.SERIES[0], lw=2)
    dot, = ax0.plot([], [], "o", color=P.SERIES[1], ms=7, mec="white", mew=1.5)
    lines = [a.plot([], [], color=c, lw=2)[0] for a, c in ((ax1, P.SERIES[0]), (ax2, P.SERIES[1]), (ax3, P.SERIES[2]))]
    hud = ax0.text(0.03, 0.97, "", transform=ax0.transAxes, va="top", fontsize=10, color=P.INK, family="monospace")
    fig.suptitle(f"RocketPy 6-DOF: apogee {sm['apogee_agl_m'] / 1e3:.1f} km AGL, max Mach {sm['max_mach']:.2f}, "
                 f"max q {sm['max_q_Pa'] / 1e3:.0f} kPa", x=0.01, ha="left", fontsize=11, color=P.INK)
    n = len(t)
    for i in range(1, n, 2):
        trail.set_data(down[:i] / 1e3, z[:i] / 1e3)
        dot.set_data([down[i] / 1e3], [z[i] / 1e3])
        for ln, yv in zip(lines, (z / 1e3, mach, stab)):
            ln.set_data(t[:i], yv[:i])
        phase = "powered" if t[i] < tb else "coast"
        hud.set_text(f"t = {t[i]:5.1f} s  ({phase})\nh = {z[i] / 1e3:5.2f} km\nM = {mach[i]:4.2f}\n"
                     f"SM = {stab[i]:4.2f} cal")
        fig.canvas.draw()
        frames.append(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy())
    frames += [frames[-1]] * 20
    plt.close(fig)
    write_video(frames, "flight", 20, 800)


def main():
    which = set(sys.argv[1:]) or {"assembly", "turntable", "flight"}
    if which & {"assembly", "turntable"}:
        meta = load()
        if "assembly" in which:
            assembly(meta)
        if "turntable" in which:
            turntable(meta)
    if "flight" in which:
        flight()


if __name__ == "__main__":
    main()
