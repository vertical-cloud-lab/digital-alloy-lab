"""Shared helpers for the scan controller's ngspice simulations (issue 551).

run(deck_name, text) writes the deck next to this file (so it is committed and can be rerun by hand with
`ngspice -b <deck>.cir`), runs ngspice in batch mode and returns the columns its `wrdata` lines wrote.
Plot style follows the dataviz skill's reference palette; every figure is saved twice: a README PNG and a
1920 x 1080 px video PNG whose smallest text is 24 pt.
"""
from __future__ import annotations

import json
import pathlib
import subprocess

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
VID = IMG / "video"
for d in (OUT, IMG, VID):
    d.mkdir(parents=True, exist_ok=True)

# dataviz reference palette (light mode): categorical slots in fixed order, chrome and ink
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2, GRID, AXIS, SURFACE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
GOOD, WARN, SERIOUS, CRITICAL = "#0aac23", "#fbb315", "#f18a59", "#dc3c3d"


def run(name: str, deck: str, timeout: int = 900) -> str:
    """Write <name>.cir next to this file, run ngspice in batch mode, keep the tail of its log in out/."""
    path = HERE / f"{name}.cir"
    path.write_text(deck)
    r = subprocess.run(["nice", "-n", "10", "ngspice", "-b", path.name], cwd=HERE, capture_output=True,
                       text=True, timeout=timeout)
    log = (r.stdout or "") + (r.stderr or "")
    (OUT / f"{name}.log").write_text(log[-20000:])
    if r.returncode != 0:
        raise RuntimeError(f"ngspice failed for {name}:\n{log[-3000:]}")
    return log


def read_wrdata(fname: str) -> dict:
    """Read a wrdata file written with wr_singlescale and wr_vecnames."""
    p = OUT / fname
    with p.open() as f:
        head = f.readline().split()
    data = np.loadtxt(p, skiprows=1)
    if data.ndim == 1:
        data = data[None, :]
    return {h: data[:, i] for i, h in enumerate(head)}


def ctrl(analyses: str) -> str:
    return (".control\nset wr_singlescale\nset wr_vecnames\noption numdgt=10\n" + analyses + "\n.endc\n.end\n")


def save_json(name: str, obj) -> None:
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=2, default=float) + "\n")


# ------------------------------------------------------------------------------------------------------
# plotting
# ------------------------------------------------------------------------------------------------------
STYLES = {
    "readme": dict(size=(9.6, 5.4), dpi=150, title=13, label=11, tick=10, legend=10, note=9, lw=2.0, ref_lw=1.5,
                   marker=6),
    "video": dict(size=(19.2, 10.8), dpi=100, title=36, label=28, tick=24, legend=24, note=24, lw=4.0, ref_lw=3.0,
                  marker=12),
}


def style_axes(ax, st):
    import matplotlib as mpl  # noqa: F401
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(AXIS)
        ax.spines[s].set_linewidth(1.0)
    ax.tick_params(colors=INK2, labelsize=st["tick"], length=4)
    ax.grid(True, color=GRID, linewidth=1.0, linestyle="-")
    ax.set_axisbelow(True)
    ax.xaxis.label.set_color(INK2)
    ax.yaxis.label.set_color(INK2)
    ax.xaxis.label.set_size(st["label"])
    ax.yaxis.label.set_size(st["label"])


def refline(ax, st, y=None, x=None, text="", where="right", va="bottom"):
    """A reference line (limit, threshold): dashed, secondary ink, ends in its name and number."""
    if y is not None:
        ax.axhline(y, color=INK2, lw=st["ref_lw"], ls=(0, (6, 4)), zorder=1.5)
        if text:
            xl = ax.get_xlim()
            xx = xl[1] if where == "right" else xl[0]
            ax.text(xx, y, " " + text + " ", color=INK2, fontsize=st["note"], ha="right" if where == "right" else "left",
                    va=va)
    if x is not None:
        ax.axvline(x, color=INK2, lw=st["ref_lw"], ls=(0, (6, 4)), zorder=1.5)
        if text:
            yl = ax.get_ylim()
            ax.text(x, yl[1], " " + text, color=INK2, fontsize=st["note"], ha="left", va="top")


def figure(st, nrows=1, ncols=1, **kw):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.titleweight": "normal"})
    fig, axes = plt.subplots(nrows, ncols, figsize=st["size"], dpi=st["dpi"], facecolor=SURFACE, **kw)
    return fig, axes


def title(fig, st, text, sub=None):
    fig.suptitle(text, x=0.01, ha="left", fontsize=st["title"], color=INK, y=0.985)
    if sub:
        fig.text(0.01, 0.925 if st is STYLES["readme"] else 0.915, sub, ha="left", fontsize=st["note"], color=INK2)


def save_both(name: str, plot_fn) -> list[str]:
    """plot_fn(st) -> fig. Writes img/<name>.png and img/video/<name>.png."""
    import matplotlib.pyplot as plt
    paths = []
    for mode, d in (("readme", IMG), ("video", VID)):
        st = STYLES[mode]
        fig = plot_fn(st)
        p = d / f"{name}.png"
        fig.savefig(p, dpi=st["dpi"], facecolor=SURFACE)
        plt.close(fig)
        paths.append(str(p.relative_to(HERE)))
    return paths
