"""Shared style for the ME 372 simulation clips (1920x1080, >=48 px text).

Usage:
    import sys; sys.path.insert(0, "me372-sim-visuals/src")
    from me372style import *          # plt, np, FuncAnimation, new_fig, save_clip, CONTENT, C
    fig = new_fig()
    ax = fig.add_axes(CONTENT)        # leaves the top 150 px free for the HTML title
    anim = FuncAnimation(fig, update, frames=120)
    save_clip(anim, "ht_meltpool")    # -> me372-sim-visuals/clips/ht_meltpool.mp4

The deck overlays each slide's title (64 px) on the top 150 px of the clip,
so keep that band empty (white). Every piece of text in the clip must be at
least 35 pt (= 48.6 px at dpi 100). Keep text minimal.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import imageio_ffmpeg
from matplotlib.animation import FuncAnimation, FFMpegWriter

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = os.path.join(os.path.dirname(HERE), "clips")
os.makedirs(CLIPS, exist_ok=True)

MIN_PT = 35            # 35 pt at dpi 100 = 48.6 px
plt.rcParams.update({
    "animation.ffmpeg_path": imageio_ffmpeg.get_ffmpeg_exe(),
    "font.family": "DejaVu Sans",
    "font.size": MIN_PT,
    "axes.titlesize": MIN_PT,
    "axes.labelsize": MIN_PT,
    "xtick.labelsize": MIN_PT,
    "ytick.labelsize": MIN_PT,
    "legend.fontsize": MIN_PT,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 2.5,
    "xtick.major.width": 2.5,
    "ytick.major.width": 2.5,
    "xtick.major.size": 10,
    "ytick.major.size": 10,
    "lines.linewidth": 5,
    "text.color": "#1d1d1f",
    "axes.labelcolor": "#1d1d1f",
    "xtick.color": "#1d1d1f",
    "ytick.color": "#1d1d1f",
})

W_PX, H_PX, DPI = 1920, 1080, 100
TITLE_BAND_PX = 150
TOP = 1 - TITLE_BAND_PX / H_PX               # 0.861: nothing above this line
# Default single-panel rect [left, bottom, width, height] in figure fraction,
# with room for 48 px tick labels and axis labels.
CONTENT = [0.10, 0.14, 0.86, TOP - 0.18]

# Categorical colours (colour-blind safe-ish), use in this order.
C = ["#1f5aa6", "#d9532c", "#2a9d5c", "#8a5cc7", "#c79a1f", "#5b5b5b"]
GOOD, BAD, NEUTRAL = "#2a9d5c", "#d9532c", "#5b5b5b"


def new_fig():
    """A 1920x1080 white figure. Never save with bbox_inches='tight'."""
    return plt.figure(figsize=(W_PX / DPI, H_PX / DPI), dpi=DPI)


def save_clip(anim, name, fps=24):
    """Write clips/<name>.mp4 at exactly 1920x1080, H.264, yuv420p."""
    out = os.path.join(CLIPS, f"{name}.mp4")
    writer = FFMpegWriter(
        fps=fps, codec="libx264",
        extra_args=["-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "23",
                    "-movflags", "+faststart"],
    )
    anim.save(out, writer=writer, dpi=DPI)
    print("wrote", out)
    return out


def save_poster(fig, name):
    """Optional: a PNG still of the final frame, clips/<name>.png."""
    out = os.path.join(CLIPS, f"{name}.png")
    fig.savefig(out, dpi=DPI)
    return out
