"""Draw a very generic picture of how a CubXL run goes, for the poster (#306).

    python cubxl-poster/workflow/draw_cubxl_workflow.py

writes cubxl_workflow.pdf (vector, fonts embedded) and cubxl_workflow.png
(300 dpi) next to this file, 6.5 in x 4.0 in, the same size as
../schematic/cubxl_schematic.png, in Times New Roman like it.

A researcher asks in a GitHub issue; the AI agent writes the protocol, tests
it in a simulated run and waits for the researcher's go; it starts the run on
the CubXL's Raspberry Pi, where CubOS drives the gantry and tools; cameras,
sensors and logs record the run, which is saved to GitHub; and the agent and
the researcher check the record, correct positions or steps, and run again.
The texts are in STEPS and KEY; what each box stands for, with links to
byu-vcl, is in README.md.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import (  # noqa: E402
    Circle,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
    Rectangle,
)

HERE = Path(__file__).resolve().parent
FIG_W_IN, FIG_H_IN = 6.5, 4.0  # the schematic's size

plt.rcParams.update(
    {
        "font.family": "Times New Roman",
        "mathtext.fontset": "custom",
        "mathtext.rm": "Times New Roman",
        "pdf.fonttype": 42,  # embed TrueType, keep text selectable
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    }
)

INK = "#1a1a1a"
MUTED = "#55595f"
# who does each step; the CubXL's blue is the Genmitsu end plates' in the schematic
ACTORS = {
    "person": ("Researcher", "#b06a12"),
    "agent": ("AI agent", "#2e7466"),
    "cubxl": ("CubXL", "#3f6eb5"),
}

# (number, title, text, actors, icon). Kept very generic on purpose; what
# each box stands for, with links, is in README.md.
STEPS = {
    "ask": (1, "Ask",
            "A researcher asks for an experiment in a GitHub issue, in plain words.",
            ("person",), "bubble"),
    "plan": (2, "Plan",
             "The AI agent writes the protocol and tests it in a simulated run. The "
             "researcher looks it over and says go.",
             ("agent", "person"), "list"),
    "run": (3, "Run",
            "Over the lab’s private network, the agent starts the run on the CubXL’s "
            "Raspberry Pi. After safety checks, CubOS moves the gantry and tools.",
            ("cubxl", "agent"), "gantry"),
    "record": (4, "Record",
               "Cameras, sensors and logs record the run. The agent saves it all to GitHub "
               "and reports back in the issue.",
               ("cubxl", "agent"), "camera"),
    "adjust": (5, "Check and adjust",
               "The agent and the researcher compare the camera frames and logs with the "
               "plan, correct positions or steps, and run again.",
               ("agent", "person"), "sliders"),
}

KEY_TITLE = "Who does what"
KEY = [
    ("person", "Asks, sets up the deck, says go, and can hit the E-stop."),
    ("agent", "Claude, started from GitHub: plans, runs and records."),
    ("cubxl", "The gantry robot, run by CubOS on a Raspberry Pi."),
]
KEY_FS = 9.5
KEY_GAP = 0.08  # between rows, in
TITLE_FS = 13.0
TEXT_FS = 10.0
TAG_FS = 8.5
ICON_IN = 0.36
LEADING = 1.2
PAD = 0.12  # box edge to text, in
BOX_LW = 0.9
ARROW_LW = 1.4


def tint(color, k):
    """`color` mixed k of the way to white."""
    rgb = np.array(matplotlib.colors.to_rgb(color))
    return tuple((1 - k) * rgb + k)


# ---------------------------------------------------------------------------
# icons: drawn in a unit box centered on (x, y), `s` inches across
# ---------------------------------------------------------------------------
def icon(ax, kind, x, y, s, color):
    lw = 1.0
    kw = dict(fc="none", ec=color, lw=lw, joinstyle="round", capstyle="round", zorder=6)

    def P(pts):
        return np.array([(x + s * px, y + s * py) for px, py in pts])

    if kind == "bubble":  # speech bubble with three lines of text
        ax.add_patch(FancyBboxPatch((x - 0.46 * s, y - 0.22 * s), 0.92 * s, 0.6 * s,
                                    boxstyle=f"round,pad=0,rounding_size={0.12 * s}", **kw))
        ax.add_patch(Polygon(P([(-0.22, -0.225), (-0.32, -0.45), (-0.04, -0.225)]),
                             closed=False, **kw))
        ax.add_patch(Rectangle((x - 0.21 * s, y - 0.235 * s), 0.16 * s, 0.03 * s, fc="white",
                               ec="none", zorder=6.5))
        for k, w in enumerate((0.6, 0.6, 0.38)):
            yy = y + (0.24 - 0.15 * k) * s
            ax.plot([x - 0.3 * s, x + (w - 0.3) * s], [yy, yy], color=color, lw=lw,
                    solid_capstyle="round", zorder=6)
    elif kind == "list":  # numbered list on a sheet
        ax.add_patch(Polygon(P([(-0.36, -0.46), (0.36, -0.46), (0.36, 0.3), (0.2, 0.46),
                                (-0.36, 0.46)]), closed=True, **kw))
        ax.add_patch(Polygon(P([(0.2, 0.46), (0.2, 0.3), (0.36, 0.3)]), closed=False, **kw))
        for k in range(4):
            yy = y + (0.22 - 0.2 * k) * s
            ax.add_patch(Circle((x - 0.2 * s, yy), 0.035 * s, fc=color, ec="none", zorder=6))
            ax.plot([x - 0.1 * s, x + 0.22 * s], [yy, yy], color=color, lw=lw,
                    solid_capstyle="round", zorder=6)
    elif kind == "gantry":  # two uprights, a beam, a head over a deck
        ax.plot(*P([(-0.48, -0.42), (0.48, -0.42)]).T, color=color, lw=lw * 1.3,
                solid_capstyle="round", zorder=6)
        for px in (-0.38, 0.38):
            ax.add_patch(Rectangle((x + (px - 0.05) * s, y - 0.42 * s), 0.1 * s, 0.78 * s,
                                   **kw))
        ax.add_patch(Rectangle((x - 0.46 * s, y + 0.22 * s), 0.92 * s, 0.14 * s, **kw))
        ax.add_patch(Rectangle((x - 0.1 * s, y - 0.12 * s), 0.2 * s, 0.34 * s, **kw))
        ax.plot(*P([(0.0, -0.12), (0.0, -0.24)]).T, color=color, lw=lw, zorder=6)
        ax.add_patch(Rectangle((x - 0.07 * s, y - 0.42 * s), 0.14 * s, 0.1 * s, fc=color,
                               ec=color, lw=lw * 0.6, zorder=6))
    elif kind == "camera":
        ax.add_patch(FancyBboxPatch((x - 0.46 * s, y - 0.3 * s), 0.92 * s, 0.6 * s,
                                    boxstyle=f"round,pad=0,rounding_size={0.08 * s}", **kw))
        ax.add_patch(Polygon(P([(-0.2, 0.3), (-0.12, 0.42), (0.12, 0.42), (0.2, 0.3)]),
                             closed=False, **kw))
        ax.add_patch(Circle((x, y), 0.19 * s, **kw))
        ax.add_patch(Circle((x, y), 0.07 * s, fc=color, ec="none", zorder=6))
        ax.add_patch(Circle((x + 0.32 * s, y + 0.17 * s), 0.035 * s, fc=color, ec="none",
                            zorder=6))
    elif kind == "sliders":  # three sliders, set to different values
        for k, knob in enumerate((0.15, -0.2, 0.3)):
            yy = y + (0.3 - 0.3 * k) * s
            ax.plot([x - 0.44 * s, x + 0.44 * s], [yy, yy], color=color, lw=lw,
                    solid_capstyle="round", zorder=6)
            ax.add_patch(Circle((x + knob * s, yy), 0.085 * s, fc="white", ec=color, lw=lw,
                                zorder=6.5))
    else:
        raise ValueError(kind)


# ---------------------------------------------------------------------------
# boxes and arrows
# ---------------------------------------------------------------------------
def step_box(ax, key, x0, y0, w, h):
    num, title, text, actors, kind = STEPS[key]
    lead = ACTORS[actors[0]][1]
    r = 0.09
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=tint(lead, 0.93), ec=lead, lw=BOX_LW, zorder=2))
    # number badge and title
    bx, by = x0 + 0.2, y0 + h - 0.2
    ax.add_patch(Circle((bx, by), 0.12, fc=lead, ec="none", zorder=5))
    ax.text(bx, by - 0.005, str(num), ha="center", va="center", color="white",
            fontsize=TITLE_FS - 2, fontweight="bold", zorder=6)
    ax.text(bx + 0.19, by - 0.005, title, ha="left", va="center", color=INK,
            fontsize=TITLE_FS, fontweight="bold", zorder=6)
    icon(ax, kind, x0 + w - 0.12 - 0.5 * ICON_IN, y0 + 0.1 + 0.5 * ICON_IN, ICON_IN, lead)
    # description, wrapped to the box
    lines(ax, x0 + PAD, y0 + h - 0.53, wrap(ax.figure, text, TEXT_FS, w - 2 * PAD), TEXT_FS)
    # who does it: one pill per actor, bottom left
    tx, ty = x0 + PAD, y0 + 0.17
    for a in actors:
        tx += pill(ax, tx, ty, a) + 0.05


def lines(ax, x, y, text, fs, **kw):
    """Draw `text` line by line, first baseline at y, evenly spaced (matplotlib's
    own multi-line layout spaces lines by their glyphs, so a line with no
    ascenders sits closer to the one above)."""
    pitch = fs / 72 * LEADING
    for k, line in enumerate(text.split("\n")):
        ax.text(x, y - k * pitch, line, ha="left", va="baseline", color=INK, fontsize=fs,
                zorder=6, **kw)


def text_size_in(fig, text, fs, **kw):
    t = fig.text(0, 0, text, fontsize=fs, linespacing=LEADING, **kw)
    bb = t.get_window_extent(fig.canvas.get_renderer())
    t.remove()
    return bb.width / fig.dpi, bb.height / fig.dpi


def wrap(fig, text, fs, width_in, first_in=None):
    """Greedy word wrap of `text` to `width_in` at `fs` pt (the first line to
    `first_in`, if given)."""
    done, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        limit = first_in if (first_in is not None and not done) else width_in
        if line and text_size_in(fig, trial, fs)[0] > limit:
            done.append(line)
            line = word
        else:
            line = trial
    return "\n".join(done + [line])


def shade(color, k):
    rgb = np.array(matplotlib.colors.to_rgb(color))
    return tuple(np.clip(rgb * k, 0, 1))


def pill(ax, x, y, actor, fs=None):
    """Actor tag with its left end at x, centered on y; returns its width, in."""
    fs = fs or TAG_FS
    name, color = ACTORS[actor]
    tw, _ = text_size_in(ax.figure, name, fs, fontweight="bold")
    hh = 0.17 * fs / TAG_FS
    ax.add_patch(FancyBboxPatch((x, y - 0.5 * hh), tw + 0.12, hh,
                                boxstyle=f"round,pad=0,rounding_size={0.35 * hh}",
                                fc=tint(color, 0.8), ec="none", zorder=5))
    ax.text(x + 0.06, y - 0.005, name, ha="left", va="center", color=shade(color, 0.8),
            fontsize=fs, fontweight="bold", zorder=6)
    return tw + 0.12


def key_box(ax, x0, y0, w, h):
    """Who does what: one row per actor, in the corner the loop leaves free.
    Each row starts with the actor's tag and runs on under it."""
    ax.text(x0 + 0.02, y0 + h - 0.04, KEY_TITLE, ha="left", va="top", color=INK,
            fontsize=TITLE_FS, fontweight="bold")
    line_in = KEY_FS / 72 * LEADING
    y = y0 + h - 0.4  # center of the first row's tag
    for actor, text in KEY:
        pw = pill(ax, x0 + 0.02, y, actor)
        body = wrap(ax.figure, text, KEY_FS, w - 0.04, first_in=w - 0.04 - pw - 0.06)
        base = y - 0.3 * KEY_FS / 72  # first baseline: the x-height centered on the tag
        first, _, rest = body.partition("\n")
        ax.text(x0 + 0.02 + pw + 0.06, base, first, ha="left", va="baseline", color=INK,
                fontsize=KEY_FS, zorder=6)
        if rest:
            lines(ax, x0 + 0.02, base - line_in, rest, KEY_FS)
        y -= (body.count("\n") + 1) * line_in + KEY_GAP


def arrow(ax, p, q, rad=0.0, color=MUTED):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>,head_length=0.09,head_width=0.055",
                                 mutation_scale=72, connectionstyle=f"arc3,rad={rad}",
                                 color=color, lw=ARROW_LW, shrinkA=0, shrinkB=0, zorder=3,
                                 joinstyle="miter", capstyle="butt"))


def main():
    fig = plt.figure(figsize=(FIG_W_IN, FIG_H_IN), dpi=300)  # measure text as saved
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, FIG_W_IN)
    ax.set_ylim(0, FIG_H_IN)
    ax.set_aspect("equal")
    ax.set_axis_off()

    m = 0.06  # margin, in
    gx, gy = 0.32, 0.42  # gaps between boxes for the arrows
    w = (FIG_W_IN - 2 * m - 2 * gx) / 3
    h = (FIG_H_IN - 2 * m - gy) / 2
    col = [m + k * (w + gx) for k in range(3)]
    top, bot = m + h + gy, m
    cells = {"ask": (col[0], top), "plan": (col[1], top), "run": (col[2], top),
             "record": (col[2], bot), "adjust": (col[1], bot)}
    for key, (x0, y0) in cells.items():
        step_box(ax, key, x0, y0, w, h)

    yt, yb = top + 0.5 * h, bot + 0.5 * h
    arrow(ax, (col[0] + w + 0.03, yt), (col[1] - 0.03, yt))  # ask -> plan
    arrow(ax, (col[1] + w + 0.03, yt), (col[2] - 0.03, yt))  # plan -> run
    xr = col[2] + 0.5 * w
    arrow(ax, (xr, top - 0.03), (xr, bot + h + 0.03))  # run -> record
    arrow(ax, (col[2] - 0.03, yb), (col[1] + w + 0.03, yb))  # record -> adjust
    xm = col[1] + 0.5 * w
    arrow(ax, (xm, bot + h + 0.03), (xm, top - 0.03))  # adjust -> plan: the loop
    ax.text(xm + 0.07, m + h + 0.5 * gy, "repeat", ha="left", va="center", color=MUTED,
            fontsize=TAG_FS + 0.5, style="italic", zorder=6)

    # the free cell: who does what
    key_box(ax, col[0], bot, w, h)

    for ext, kw in (("pdf", {}), ("png", {"dpi": 300})):
        fig.savefig(HERE / f"cubxl_workflow.{ext}", **kw)
    plt.close(fig)


if __name__ == "__main__":
    main()
