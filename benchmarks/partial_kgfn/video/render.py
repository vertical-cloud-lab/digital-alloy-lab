"""Render the video's scenes, frame by frame, from the committed runs (``data/video_data.json``)
and the narration timeline (``timeline.json``).

Every curve, dot and count is drawn from the saved runs, unsmoothed; the only drawings that are
not data are labeled "Schematic". Each scene is written to ``build/scene_<id>.mp4`` (1920x1080,
30 fps, H.264) by piping raw frames to ffmpeg; ``build.sh`` joins them with the narration.

    python -m benchmarks.partial_kgfn.video.render s4            # one scene
    python -m benchmarks.partial_kgfn.video.render s4 --stills 5  # PNG stills every 5 s, no video
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
W, H, FPS = 1920, 1080, 30

plt.rcParams.update({"font.family": "Inter", "mathtext.fontset": "custom", "mathtext.rm": "Inter",
                     "mathtext.it": "Inter:italic", "mathtext.bf": "Inter:bold", "axes.unicode_minus": True})

# sizes in points at 100 dpi (1 pt = 1.389 px): titles ~64 px, body >= 48 px
TITLE, BODY, BIG, SMALL = 46, 35, 62, 22
TEXT, TEXT2, GRID, EDGE, FILL = "#191919", "#555555", "#e3e3e3", "#9a9a9a", "#f3f3f3"
# one color per method, the whole video (validated with the dataviz skill's checker per chart)
C = {"pk_a": "#257de0", "pk_d": "#00b894", "ei_a": "#f47230", "ei_d": "#6a4ce2", "map": "#8c8c8c",
     "pending": "#008a17", "fantasy": "#ee7fac", "ei_r": "#ec4647", "rand": "#555555"}
GROUPS = ["calphad", "powder", "energy", "scan", "thermal", "density", "mech"]
GLABEL = ["CALPHAD", "Powder", "Tracks", "Pads", "Thermal", "Density", "Tensile"]
GCOST = [1, 300, 100, 100, 50, 200, 300]
CHAIN_X = [960 + (i - 3) * 252 for i in range(7)]   # box centers (px)
BOX_W = 220
SYNTH = "Synthetic test functions, not lab data"
MINUS = "−"


def sgn(v: float, nd: int = 2) -> str:
    s = f"{v:+.{nd}f}"
    return s.replace("-", MINUS)


def esc(s: str) -> str:
    """Escape dollar signs so matplotlib never reads a price as mathtext."""
    return s.replace("\\$", "$").replace("$", "\\$")


def blend(c0: str, c1: str, u: float) -> tuple:
    """The color a fraction u of the way from c0 to c1."""
    a, b = np.array(matplotlib.colors.to_rgb(c0)), np.array(matplotlib.colors.to_rgb(c1))
    return tuple(a + (b - a) * min(max(u, 0.0), 1.0))


def ease(t: float, t0: float, d: float = 0.5) -> float:
    """0 before t0, 1 after t0 + d, smoothstep in between."""
    if d <= 0:
        return float(t >= t0)
    x = min(max((t - t0) / d, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Cues:
    def __init__(self, scene: dict):
        self.t0 = scene["start"]
        self.T = scene["end"] - scene["start"]
        self.lines = {ln["id"]: ln for ln in scene["lines"]}

    def s(self, lid: str) -> float:
        return self.lines[lid]["start"] - self.t0

    def e(self, lid: str) -> float:
        return self.lines[lid]["end"] - self.t0

    def kw(self, lid: str, word: str) -> float:
        """Approximate time a word is spoken: its position in the line's TTS text."""
        ln = self.lines[lid]
        say = ln["say"]
        i = say.find(word)
        if i < 0:
            raise KeyError(f"{word!r} not in {lid}")
        return self.s(lid) + (ln["end"] - ln["start"]) * i / max(len(say), 1)


# ---------------------------------------------------------------------------
# Canvas and shared pieces
# ---------------------------------------------------------------------------


class Canvas:
    def __init__(self, synth_label: bool = True):
        self.fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor="white")
        self.bg = self.fig.add_axes([0, 0, 1, 1])
        self.bg.set_xlim(0, W)
        self.bg.set_ylim(H, 0)
        self.bg.axis("off")
        # the dip through white at scene changes: a figure-level patch, drawn over every axes
        # (in the background axes it sat under the charts, which then vanished in one frame)
        self.fade = Rectangle((0, 0), 1, 1, transform=self.fig.transFigure, facecolor="white", edgecolor="none",
                              zorder=1000, alpha=0)
        self.fig.add_artist(self.fade)
        self.synth = None
        if synth_label:
            self.synth = self.text(1890, 1048, SYNTH, size=SMALL, color=TEXT2, ha="right", va="center", z=900,
                                   bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.6", fc="#f6f6f6", ec="#d6d6d6", lw=1))

    def text(self, x, y, s, size=BODY, color=TEXT, ha="left", va="center", weight="normal", z=10, alpha=1.0, **kw):
        s = esc(s)
        return self.bg.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, fontweight=weight, zorder=z,
                            alpha=alpha, **kw)

    def title(self, s):
        return self.text(80, 88, s, size=TITLE, weight="semibold")

    def axes(self, x0, y0, x1, y1):
        """A data axes over the pixel box (x0, y0)-(x1, y1), y measured from the top."""
        ax = self.fig.add_axes([x0 / W, 1 - y1 / H, (x1 - x0) / W, (y1 - y0) / H])
        ax.set_facecolor("none")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#b5b5b5")
            ax.spines[s].set_linewidth(1.5)
        ax.tick_params(colors=TEXT2, labelsize=BODY, length=8, width=1.5, pad=8)
        ax.grid(True, color=GRID, lw=1.2)
        ax.set_axisbelow(True)
        return ax

    def frame(self) -> bytes:
        self.fig.canvas.draw()
        return bytes(self.fig.canvas.buffer_rgba())


def set_alpha(objs, a):
    for o in objs:
        if o is not None:
            o.set_alpha(a)


def fade_axes(ax, a):
    """Fade an axes' frame, ticks, tick labels and grid together (set_visible alone pops them in)."""
    ax.set_visible(a > 0)
    arts = list(ax.spines.values()) + ax.get_xticklabels() + ax.get_yticklabels()
    arts += ax.get_xgridlines() + ax.get_ygridlines()
    for minor in (False, True):
        arts += ax.xaxis.get_ticklines(minor=minor) + ax.yaxis.get_ticklines(minor=minor)
    set_alpha(arts, a)


def box(cv: Canvas, cx, cy, w, h, fc=FILL, ec=EDGE, lw=2.5, z=5, r=16):
    p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       fc=fc, ec=ec, lw=lw, zorder=z)
    cv.bg.add_patch(p)
    return p


class Chain:
    """The LPBF network as its seven evaluation groups, left to right: label above each box."""

    def __init__(self, cv: Canvas, y_label=250, y_box=335, h=96, inside=None, arrows=True):
        self.cv, self.boxes, self.labels, self.inside, self.arrows = cv, [], [], [], []
        for i, x in enumerate(CHAIN_X):
            self.labels.append(cv.text(x, y_label, GLABEL[i], ha="center", weight="semibold"))
            self.boxes.append(box(cv, x, y_box, BOX_W, h))
            self.inside.append(cv.text(x, y_box, "" if inside is None else inside[i], ha="center", z=7))
            if arrows and i < 6:
                a = cv.bg.annotate("", xy=(CHAIN_X[i + 1] - BOX_W / 2 - 4, y_box), xytext=(x + BOX_W / 2 + 4, y_box),
                                   arrowprops=dict(arrowstyle="-|>,head_length=0.6,head_width=0.35", color=TEXT2, lw=2.5),
                                   zorder=4)
                self.arrows.append(a)
        self.y_box, self.h = y_box, h

    def show(self, i, a):
        set_alpha([self.labels[i], self.boxes[i], self.inside[i]], a)
        if i > 0:
            self.arrows[i - 1].set_alpha(a)
            self.arrows[i - 1].arrow_patch.set_alpha(a)

    def light(self, i, level, color):
        """Blend box i's fill from gray toward ``color`` by ``level`` (0-1)."""
        c0 = np.array(matplotlib.colors.to_rgb(FILL))
        c1 = np.array(matplotlib.colors.to_rgb(color))
        self.boxes[i].set_facecolor(tuple(c0 + (c1 - c0) * level))
        self.inside[i].set_color("white" if level > 0.55 else TEXT)


def log_ticks(ax, lo, hi, axis="y"):
    ticks = list(range(lo, hi + 1))
    labels = [f"$10^{{{t}}}$".replace("-", MINUS) for t in ticks]
    if axis == "y":
        ax.set_yticks(ticks, labels)
    else:
        ax.set_xticks(ticks, labels)


def mean_ci_strip(ax, d, mean, lo, hi, y, colors, alpha=1.0, jitter=0.28, size=60, seeds=None):
    """One row of a paired-difference strip: a dot per seed, the mean and its 95% interval."""
    d = np.asarray(d, float)
    n = len(d)
    rng = np.random.default_rng(7)  # fixed vertical jitter, for legibility only (x is exact)
    jy = y + rng.uniform(-jitter, jitter, n)
    col = [colors[0] if v < 0 else colors[1] if v > 0 else C["map"] for v in d]
    sc = ax.scatter(d, jy, s=size, c=col, alpha=alpha, linewidths=0.8, edgecolors="white", zorder=3)
    ci, = ax.plot([lo, hi], [y, y], color=TEXT, lw=6, solid_capstyle="butt", zorder=4, alpha=alpha)
    mk, = ax.plot([mean], [y], marker="D", ms=16, color=TEXT, mec="white", mew=2, zorder=5, alpha=alpha)
    return sc, ci, mk


# ---------------------------------------------------------------------------
# Scenes
# ---------------------------------------------------------------------------


class Scene:
    synth_label = True

    def __init__(self, cues: Cues, data: dict):
        self.q, self.D = cues, data
        self.cv = Canvas(self.synth_label)
        self.build()

    def build(self):
        raise NotImplementedError

    def update(self, t):
        raise NotImplementedError

    def render(self, out: Path | None, stills: float | None = None, only: list[float] | None = None):
        T = self.q.T
        n = int(round(T * FPS))
        if stills or only:
            times = only if only else list(np.arange(0, T, stills)) + [T - 1 / FPS]
            for t in times:
                self.draw(t)
                self.cv.fig.savefig(BUILD / "stills" / f"{out.stem}_{t:06.2f}.png", dpi=100)
            return
        proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                 "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "2", str(out)], stdin=subprocess.PIPE)
        for f in range(n):
            self.draw(f / FPS)
            proc.stdin.write(self.cv.frame())
        proc.stdin.close()
        proc.wait()

    def draw(self, t):
        self.update(t)
        T = self.q.T
        self.cv.fade.set_alpha(min(1.0, max(1 - t / 0.3, (t - (T - 0.3)) / 0.3, 0.0)))


class S0(Scene):
    """Title, the question, and the synthetic-data notice flying into its corner."""
    synth_label = True

    def build(self):
        cv, q = self.cv, self.q
        self.t1 = cv.text(110, 250, "Which experiment next?", size=BIG, weight="semibold")
        self.t2 = cv.text(110, 360, "Bayesian optimization on the lab's LPBF network", color=TEXT)
        self.t3 = cv.text(110, 435, "Issues 343 and 464 · updated December 2026", color=TEXT2)
        self.chain = Chain(cv, y_label=585, y_box=670, inside=[f"${c}" for c in GCOST])
        # set in the corner label's weight and padding, so it lands exactly on it (no doubled text)
        self.note = cv.text(960, 860, SYNTH, ha="center", z=20,
                            bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.6", fc="white", ec=TEXT2, lw=2.5))
        self.cv.synth.set_alpha(0)
        self.cv.synth.get_bbox_patch().set_alpha(0)
        r = cv.fig.canvas.get_renderer()
        self.x_end = 1890 - cv.synth.get_window_extent(r).width / 2   # the corner label's center

    def update(self, t):
        q = self.q
        set_alpha([self.t1], ease(t, 0.2, 0.6))
        set_alpha([self.t2, self.t3], ease(t, 0.8, 0.6))
        t0 = q.kw("s0_question", "cost")
        for i in range(7):
            self.chain.show(i, ease(t, t0 + 0.18 * i, 0.4))
        a = ease(t, q.s("s0_synthetic"), 0.5)
        fly = ease(t, q.T - 1.6, 1.0)
        # the notice shrinks into the corner label the other scenes keep
        x0, y0, x1, y1 = 960, 860, self.x_end, 1048
        self.note.set_position((x0 + (x1 - x0) * fly, y0 + (y1 - y0) * fly))
        self.note.set_fontsize(BODY + (SMALL - BODY) * fly)
        self.note.get_bbox_patch().set_linewidth(2.5 - 1.5 * fly)
        self.note.set_alpha(a * (1 - ease(t, q.T - 0.7, 0.3)))
        self.note.get_bbox_patch().set_alpha(a * (1 - ease(t, q.T - 0.7, 0.3)))
        s = ease(t, q.T - 0.7, 0.3)
        self.cv.synth.set_alpha(s)
        self.cv.synth.get_bbox_patch().set_alpha(s)


class S1(Scene):
    """The network, its costs, a model per box, the goal and regret."""

    def build(self):
        cv = self.cv
        cv.title("1  The problem: steps from $1 to $300")
        self.chain = Chain(cv, y_label=215, y_box=305, h=110, inside=[f"${c}" for c in GCOST])
        for tx in self.chain.inside:
            tx.set_position((tx.get_position()[0], 287))
        # a small model glyph in each box (schematic): a mean line and a band
        xs = np.linspace(-1, 1, 40)
        self.glyphs = []
        for i, x in enumerate(CHAIN_X):
            m = 337 + 9 * np.sin(2.2 * xs + i)
            band = cv.bg.fill_between(x + 70 * xs, m - 8, m + 8, color=C["pk_a"], alpha=0, lw=0, zorder=6)
            line, = cv.bg.plot(x + 70 * xs, m, color=C["pk_a"], lw=2.5, alpha=0, zorder=7)
            self.glyphs.append((band, line))
        y = 390
        self.brace, = cv.bg.plot([CHAIN_X[0] - BOX_W / 2, CHAIN_X[0] - BOX_W / 2, CHAIN_X[-1] + BOX_W / 2,
                                  CHAIN_X[-1] + BOX_W / 2], [y, y + 22, y + 22, y], color=TEXT, lw=3, alpha=0)
        self.full = cv.text(960, y + 70, "One full pass: $1,051", ha="center", weight="semibold", alpha=0)
        self.goal = cv.text(960, 600, "Goal: high yield strength inside the process window", ha="center", alpha=0)
        self.pulse = cv.bg.scatter([], [], s=260, color=C["pk_a"], zorder=8)
        # regret: two points on the true objective's axis
        ya = 790
        self.ax_line, = cv.bg.plot([330, 1590], [ya, ya], color=EDGE, lw=3, alpha=0)
        self.p_guess, = cv.bg.plot([880], [ya], "o", ms=22, color=TEXT2, mec="white", mew=2, alpha=0, zorder=9)
        self.p_best, = cv.bg.plot([1450], [ya], "*", ms=36, color=TEXT, mec="white", mew=1.5, alpha=0, zorder=9)
        self.l_guess = cv.text(880, ya + 70, "true value of its best guess", ha="center", alpha=0)
        self.l_best = cv.text(1450, ya + 70, "best possible", ha="center", alpha=0)
        self.arrow = cv.bg.annotate("", xy=(1430, ya - 48), xytext=(900, ya - 48),
                                    arrowprops=dict(arrowstyle="<|-|>,head_length=0.7,head_width=0.4", color=TEXT, lw=3))
        self.arrow.arrow_patch.set_alpha(0)
        self.l_regret = cv.text(1165, ya - 92, "regret", ha="center", weight="semibold", alpha=0)
        self.l_lower = cv.text(960, 950, "Lower is better; plotted on a log scale", ha="center", color=TEXT2, alpha=0)
        # the model glyphs and the regret diagram are drawings, not data
        self.tag = cv.text(1880, 150, "Schematic", ha="right", color=TEXT2, style="italic", alpha=0)

    def update(self, t):
        q, ch = self.q, self.chain
        times = [q.kw("s1_calphad", "Cal-fad"), q.kw("s1_chain", "atomized"), q.kw("s1_chain", "single"),
                 q.kw("s1_chain", "pads"), q.kw("s1_chain", "monitored"), q.kw("s1_chain", "density"),
                 q.kw("s1_chain", "tensile")]
        ghost = 0.5 * ease(t, q.s("s1_network") + 0.2, 0.6)  # the whole network, half strength, while it is introduced
        for i in range(7):
            ch.show(i, ghost + (1 - 0.5) * ease(t, times[i] - 0.2, 0.4))
            # outline the step being named; the tensile test stays outlined once the goal is stated
            hl = ease(t, times[i] - 0.2, 0.3) * (1 - ease(t, times[i] + 1.0, 0.4))
            if i == 6 and t >= q.s("s1_goal"):
                hl = 1.0
            ch.boxes[i].set_edgecolor(blend(EDGE, TEXT, hl))
            ch.boxes[i].set_linewidth(2.5 + 1.5 * hl)
        a = ease(t, q.s("s1_full"), 0.5)
        self.brace.set_alpha(a)
        self.full.set_alpha(a)
        g = ease(t, q.s("s1_bofn"), 0.6)
        self.tag.set_alpha(g)
        for band, line in self.glyphs:
            band.set_alpha(0.25 * g)
            line.set_alpha(g)
        # information flowing downstream along the arrows while the line is spoken
        t0, t1 = q.kw("s1_bofn", "so cheap"), q.e("s1_bofn")
        if t0 <= t < t1 + 0.6:
            u = ((t - t0) / 2.4) % 1.0
            x = CHAIN_X[0] + u * (CHAIN_X[-1] - CHAIN_X[0])
            self.pulse.set_offsets([[x, ch.y_box + 76]])
            self.pulse.set_alpha(min(1.0, 3 * (t1 + 0.6 - t)))
        else:
            self.pulse.set_offsets(np.empty((0, 2)))
        self.goal.set_alpha(ease(t, q.s("s1_goal"), 0.5))
        r = ease(t, q.s("s1_regret"), 0.5)
        set_alpha([self.ax_line, self.p_best, self.l_best], r)
        r2 = ease(t, q.kw("s1_regret", "how far"), 0.5)
        set_alpha([self.p_guess, self.l_guess], r2)
        r3 = ease(t, q.kw("s1_regret", "falls short"), 0.5)
        self.arrow.arrow_patch.set_alpha(r3)
        self.l_regret.set_alpha(r3)
        self.l_lower.set_alpha(ease(t, q.kw("s1_regret", "Lower"), 0.5))


class S2(Scene):
    """Schematic of aligned draws (a) and the median model (d), then C's EIFN runs on the network."""

    def build(self):
        cv, D = self.cv, self.D["s2"]
        cv.title("2  Carrying uncertainty through the network")
        # --- schematic ---
        self.sch = []
        self.tag = cv.text(1880, 170, "Schematic, not data", ha="right", color=TEXT2, style="italic")
        self.sch.append(self.tag)
        xs = np.linspace(0, 1, 60)
        self.curves, self.medians, self.singles = [], [], []
        centers = [400, 960, 1520]
        names = ["CALPHAD", "Powder", "Tracks"]
        rng = np.random.default_rng(3)
        offs = rng.normal(0, 1, (8, 3))
        for k, cx in enumerate(centers):
            self.sch.append(cv.text(cx, 255, names[k], ha="center", weight="semibold"))
            self.sch.append(box(cv, cx, 420, 440, 260, fc="white"))
            row = []
            for i in range(8):
                y = 425 - 45 * np.sin(2.6 * xs + 0.6 * k) - 11 * offs[i, k] * (0.4 + xs) - 6 * offs[i, (k + 1) % 3] * np.cos(5 * xs)
                ln, = cv.bg.plot(cx - 190 + 380 * xs, y, color=EDGE, lw=2, alpha=0, zorder=6)
                row.append(ln)
            self.curves.append(row)
            ym = 425 - 45 * np.sin(2.6 * xs + 0.6 * k)
            md, = cv.bg.plot(cx - 190 + 380 * xs, ym, color=C["ei_d"], lw=6, alpha=0, zorder=7)
            self.medians.append(md)
            # before the draws: one model per box (a GP), in neutral gray
            one, = cv.bg.plot(cx - 190 + 380 * xs, ym, color=TEXT2, lw=4, alpha=0, zorder=7)
            self.singles.append(one)
            if k < 2:
                a = cv.bg.annotate("", xy=(centers[k + 1] - 226, 420), xytext=(cx + 226, 420),
                                   arrowprops=dict(arrowstyle="-|>,head_length=0.6,head_width=0.35", color=TEXT2, lw=2.5))
                self.sch.append(a.arrow_patch)
        self.thread, = cv.bg.plot([], [], color=C["ei_a"], lw=3, ls=(0, (4, 3)), alpha=0, zorder=8)
        self.cap_a = cv.text(160, 640, "(a) aligned draws: draw i feeds draw i in the next box", alpha=0)
        self.cap_d = cv.text(160, 720, "(d) median model: one model per box", alpha=0)
        self.sw_a, = cv.bg.plot([90, 140], [640, 640], color=C["ei_a"], lw=8, alpha=0)
        self.sw_d, = cv.bg.plot([90, 140], [720, 720], color=C["ei_d"], lw=8, alpha=0)
        self.cap_v = cv.text(160, 800, "8 MCMC draws per box: 8 plausible versions", color=TEXT2, alpha=0)
        # --- data chart ---
        ax = self.ax = cv.axes(230, 225, 1430, 600)
        ax.set_xlim(0, 24)
        ax.set_ylim(-4.0, -0.6)
        ax.set_xticks([0, 8, 16, 24])
        log_ticks(ax, -4, -1)
        ax.grid(True, color=GRID, lw=1.2)
        self.chart_title = cv.text(230, 175, "EIFN, regret of the best point tried, 48 seeds", alpha=0)
        self.xlabel = cv.text(830, 715, "Evaluations after the 16 starting points", ha="center", color=TEXT2, alpha=0)
        x = np.array(D["x"])
        self.thin, self.thick, self.lab = {}, {}, {}
        # the MAP GP with BoTorch's current default priors: the audit's rerun (645d0ad), like for like
        # with the SAAS arms (same 48 seeds, design and budget); the first cut drew the pre-0.12 priors
        keys = [("map_current", "map", "MAP GP,\ncurrent priors"), ("pending_point", "ei_d", "(d) median"),
                ("pending", "ei_a", "(a) aligned")]
        for name, col, label in keys:
            c = D["curves"][name]
            self.thin[name] = [ax.plot(x, row, drawstyle="steps-post", color=C[col], lw=1.2, alpha=0)[0] for row in c["log10"]]
            self.thick[name], = ax.plot(x, c["geo_log10"], drawstyle="steps-post", color=C[col], lw=6, alpha=0, zorder=5,
                                        solid_capstyle="round")
        ends = {name: D["curves"][name]["geo_log10"][-1] for name, _, _ in keys}
        # direct labels at the line ends, pushed apart evenly until no two overlap (a two-line label
        # needs twice the room)
        half = {name: (58 if "\n" in label else 29) for name, _, label in keys}
        px = {k: H - ax.transData.transform((24, v))[1] for k, v in ends.items()}
        order = sorted(px, key=lambda k: px[k])
        for _ in range(200):
            for a_, b_ in zip(order, order[1:]):
                gap = half[a_] + half[b_] + 6 - (px[b_] - px[a_])
                if gap > 0:
                    px[a_] -= gap / 2
                    px[b_] += gap / 2
        shift = max(0.0, px[order[-1]] + half[order[-1]] - 630)
        self.lead = {}
        x_end = ax.transData.transform((24, 0))[0] + 8
        for name, col, label in keys:
            y_line = H - ax.transData.transform((24, ends[name]))[1]
            self.lab[name] = cv.text(1462, px[name] - shift, label, alpha=0, linespacing=1.1)
            # a leader in the line's color, from its end to its label (labels are nudged apart)
            self.lead[name], = cv.bg.plot([x_end, 1450], [y_line, px[name] - shift], color=C[col], lw=3, alpha=0,
                                          solid_capstyle="round", zorder=4)
        self.chart = [ax]
        p = D["paired"]
        self.r1 = cv.text(110, 790, f"(a) vs (d): 1.6× lower · {sgn(p['a-d']['mean'])} "
                          f"[{sgn(p['a-d']['lo'])}, {sgn(p['a-d']['hi'])}] log10, p = 0.002", alpha=0)
        # the audit's own interval for this pair (audit/map_prior_output.md at 645d0ad, sign flipped:
        # "+0.40 [+0.27, +0.53]"), as MCMC_DIMENSION.md quotes it; the mean is the curves' own
        # the same pair on the model's own recommendation, the score a lab can act on: each seed's mean
        # over the last third of the budget (MCMC_DIMENSION.md, C; the audit's finding 10)
        self.r1b = cv.text(150, 850, f"by the model's best guess, last third: 1.4× · {MINUS}0.15 [{MINUS}0.31, +0.01], "
                           "p = 0.08", color=TEXT2, alpha=0)
        self.r2 = cv.text(110, 910, f"(a) vs MAP GP: 2.5× lower · {sgn(p['a-map_current']['mean'])} "
                          f"[{MINUS}0.53, {MINUS}0.27] log10, p < 0.001", alpha=0)
        self.r3 = cv.text(110, 970, f"Four-node problem: (a) vs (d), 0.00 [{MINUS}0.34, +0.31], no clear difference",
                          color=TEXT2, alpha=0)

    def update(self, t):
        q = self.q
        t_chart = q.s("s2_eifn") - 0.2
        out = 1 - ease(t, t_chart, 0.4)  # the schematic goes, then the chart comes: a dip, not a double exposure
        a_sch = ease(t, 0.3, 0.5) * out
        set_alpha(self.sch, a_sch)
        v = ease(t, q.s("s2_versions"), 0.6)
        t_al, t_md = q.s("s2_aligned"), q.s("s2_median")
        med = ease(t, t_md, 0.6)
        hi = int(max(t - t_al, 0) / 0.6) % 8 if t >= t_al else -1
        for k in range(3):
            for i, ln in enumerate(self.curves[k]):
                if i == hi and t < t_md + 0.3:
                    ln.set_color(C["ei_a"])
                    ln.set_linewidth(5)
                    ln.set_alpha(out)
                    ln.set_zorder(9)
                else:
                    ln.set_color(EDGE)
                    ln.set_linewidth(2)
                    ln.set_alpha(v * (1 - 0.75 * med) * out)
                    ln.set_zorder(6)
            self.medians[k].set_alpha(med * out)
            self.singles[k].set_alpha(ease(t, q.s("s2_saas") + 0.8, 0.6) * (1 - v) * out)
        if 0 <= hi and t < t_md + 0.3:
            xs, ys = [], []
            for k in range(2):
                x1, y1 = self.curves[k][hi].get_data()
                x2, y2 = self.curves[k + 1][hi].get_data()
                xs += [x1[-1], x2[0], np.nan]
                ys += [y1[-1], y2[0], np.nan]
            self.thread.set_data(xs, ys)
            self.thread.set_alpha(out)
        else:
            self.thread.set_alpha(0)
        set_alpha([self.cap_v], v * out)
        set_alpha([self.cap_a, self.sw_a], ease(t, t_al, 0.5) * out)
        set_alpha([self.cap_d, self.sw_d], med * out)
        # chart
        c = ease(t, t_chart + 0.4, 0.4)
        fade_axes(self.ax, c)
        set_alpha([self.chart_title, self.xlabel], c)
        # the seeds draw in while the method is introduced, so the axes are never empty for long
        thin = ease(t, q.s("s2_eifn") + 1.5, 1.2)
        thick = ease(t, q.kw("s2_seeds", "thick"), 0.8)
        for name in self.thin:
            for ln in self.thin[name]:
                ln.set_alpha(0.16 * thin * c)
            self.thick[name].set_alpha(thick * c)
            self.lab[name].set_alpha(thick * c)
            self.lead[name].set_alpha(thick * c)
        self.r1.set_alpha(ease(t, q.s("s2_result"), 0.5))
        self.r2.set_alpha(ease(t, q.kw("s2_result", "and two and a half"), 0.5))
        self.r1b.set_alpha(ease(t, q.s("s2_rec"), 0.5))
        self.r3.set_alpha(ease(t, q.s("s2_manu"), 0.5))


class S3(Scene):
    """Batches: what pending experiments are, then the paired per-seed differences."""

    ROWS = [("q8_old", "q = 8, seeds 0–47", "2.1× · first look"),
            ("q8_new", "q = 8, seeds 48–95", "1.4× · not confirmed"),
            ("q12", "q = 12, seeds 0–47", "2.0× · p = 0.009 · 27 of 48"),
            ("q24", "q = 24, seeds 0–47", "2.5× · p < 0.001 · 37 of 48")]

    def build(self):
        cv, D = self.cv, self.D["s3"]
        cv.title("3  Batches: choosing while experiments run")
        # --- schematic: lanes of experiments, some still running ---
        self.sch = [cv.text(1880, 170, "Schematic", ha="right", color=TEXT2, style="italic")]
        self.now_x = 1180
        lanes = [270, 370, 470]
        bars = [(0, 200, 560), (0, 600, 1010), (1, 260, 700), (1, 760, 1320), (2, 330, 880), (2, 930, 1400)]
        self.bars = []
        for lane, x0, x1 in bars:
            run = x1 > self.now_x
            p = FancyBboxPatch((x0, lanes[lane] - 32), x1 - x0, 64, boxstyle="round,pad=0,rounding_size=12",
                               fc="white" if run else "#dedede", ec=TEXT2 if run else "#c8c8c8", lw=2.5,
                               hatch="//" if run else None, zorder=5)
            cv.bg.add_patch(p)
            self.bars.append((p, x0, x1, run))
        self.now, = cv.bg.plot([self.now_x, self.now_x], [215, 530], color=TEXT, lw=3, zorder=6)
        self.now_l = cv.text(self.now_x, 560, "now", ha="center", weight="semibold")
        self.pend_l = cv.text(1430, 370, "still running", color=TEXT2)
        self.next_box = FancyBboxPatch((self.now_x + 20, lanes[0] - 32), 300, 64, boxstyle="round,pad=0,rounding_size=12",
                                       fc=C["pk_a"], ec="white", lw=2, zorder=5, alpha=0)
        cv.bg.add_patch(self.next_box)
        self.next_l = cv.text(self.now_x + 170, lanes[0], "next pick?", ha="center", color="white", weight="semibold", z=7)
        self.sch += [self.now, self.now_l, self.pend_l]
        self.cards = []
        for k, (x0, name, desc, col) in enumerate([(60, "MC pending points", "pending results as random draws", "pending"),
                                                    (980, "Fantasy models", "conditioned on imagined results", "fantasy")]):
            p = box(cv, x0 + 440, 760, 880, 190, fc="white", ec=C[col], lw=4)
            t1 = cv.text(x0 + 36, 715, name, weight="semibold")
            t2 = cv.text(x0 + 36, 800, desc, color=TEXT2)
            self.cards.append([p, t1, t2])
        # --- strips ---
        ax = self.ax = cv.axes(560, 230, 1180, 790)
        ax.set_xlim(-2.9, 2.9)
        ax.set_ylim(3.6, -0.6)
        ax.set_yticks([])
        ax.set_xticks([-2, -1, 0, 1, 2], [f"{MINUS}2", f"{MINUS}1", "0", "+1", "+2"])
        ax.spines["left"].set_visible(False)
        self.zero = ax.axvline(0, color=TEXT2, lw=2.5, zorder=2)
        ax.grid(True, axis="x", color=GRID, lw=1.2)
        ax.grid(False, axis="y")
        self.hdr_l = cv.text(850, 200, "← pending better", ha="right", color=TEXT2)
        self.hdr_r = cv.text(890, 200, "fantasy better →", ha="left", color=TEXT2)
        self.rows = []
        for r, (key, label, verdict) in enumerate(self.ROWS):
            c = D[key]
            arts = mean_ci_strip(ax, c["d"], c["mean"], c["lo"], c["hi"], r, (C["pending"], C["fantasy"]), alpha=0, size=120)
            yy = H - ax.transData.transform((0, r))[1]
            lab = cv.text(80, yy, label, alpha=0)
            ci = cv.text(1210, yy - 32, f"{sgn(c['mean'])} [{sgn(c['lo'])}, {sgn(c['hi'])}]", alpha=0)
            vd = cv.text(1210, yy + 32, verdict, color=TEXT2, alpha=0, weight="semibold" if r == 1 else "normal")
            self.rows.append((arts, lab, ci, vd))
        self.foot = cv.text(80, 900, f"Four-node test problem \u00b7 EIFN \u00b7 log10 regret, pending {MINUS} fantasy",
                            color=TEXT2, alpha=0)
        self.lpbf = cv.text(80, 972, "LPBF network, q = 2, 4, 8 (48 seeds): level, at ≤ 0.5× the compute",
                            weight="semibold", alpha=0)

    def update(self, t):
        q = self.q
        t_strip = q.s("s3_dots") - 0.3
        out = 1 - ease(t, t_strip, 0.4)  # the schematic goes, then the dots come
        a = ease(t, 0.3, 0.5) * out
        set_alpha(self.sch, a)
        for p, x0, x1, run in self.bars:
            p.set_alpha(a)
            p.set_visible(a > 0.01)
        nb = ease(t, q.kw("s3_parallel", "pick"), 0.5) * out
        self.next_box.set_alpha(nb)
        self.next_box.set_visible(nb > 0.01)
        self.now.set_visible(a > 0.01)
        self.next_l.set_alpha(nb)
        for k, card in enumerate(self.cards):
            tk = q.s("s3_methods") if k == 0 else q.kw("s3_methods", "or condition")
            set_alpha(card, ease(t, tk, 0.5) * out)
        c = ease(t, t_strip + 0.4, 0.4)
        fade_axes(self.ax, c)
        self.zero.set_alpha(c)
        set_alpha([self.hdr_l, self.hdr_r, self.foot], c)
        starts = [q.s("s3_dots"), q.s("s3_q8new"), q.s("s3_large"), q.kw("s3_large", "twenty-four")]
        vstarts = [q.s("s3_q8"), q.kw("s3_q8new", "On"), q.kw("s3_large", "clear"), q.kw("s3_large", "two and")]
        for r, (arts, lab, ci, vd) in enumerate(self.rows):
            a = ease(t, starts[r], 0.6)
            arts[0].set_alpha(0.85 * a)
            arts[1].set_alpha(a)
            arts[2].set_alpha(a)
            lab.set_alpha(a)
            ci.set_alpha(a)
            vd.set_alpha(ease(t, vstarts[r], 0.5))
        self.lpbf.set_alpha(ease(t, q.s("s3_lpbf"), 0.5))


class S4(Scene):
    """pKGFN against EIFN at equal cost: whole passes against single steps, all 48 seeds over the
    budget; then EIFN that reuses powder, the comparison fixed in advance, and the median model."""

    # the card on the right steps through the comparisons as the narration gives them
    CARD = [("A16", "paired_a_eifn", "16", "At 16 passes: 1.9× lower", "than EIFN, new powder", "ei_a"),
            ("A24", "paired_a_eifn", "24", "At 24 passes: 1.54× lower", "than EIFN, new powder", "ei_a"),
            ("R16", "paired_a_reuse", "16", "At 16 passes: level", "with EIFN, reuse", "ei_r"),
            ("R24", "paired_a_reuse", "24", "At 24 passes: 1.55× lower", "than EIFN, reuse", "ei_r"),
            ("BAND", "band_a_reuse", "regret_refined", "Passes 12–24: 1.35× lower", "than EIFN, reuse (main test)", "ei_r")]
    SLOTS = [750, 805, 860, 915, 970]

    def build(self):
        cv, D = self.cv, self.D
        cv.title("4  pKGFN against EIFN at equal cost")
        self.chain = Chain(cv, y_label=230, y_box=320, inside=[f"${c}" for c in GCOST])
        self.e_lab = cv.text(110, 470, "EIFN: a whole pass with a new powder, $1,051", alpha=0)
        self.p_lab = cv.text(110, 545, "pKGFN: one step at a time, best value per $", alpha=0)
        self.e_sw, = cv.bg.plot([46, 82], [470, 470], color=C["ei_a"], lw=10, alpha=0)
        self.p_sw, = cv.bg.plot([46, 82], [545, 545], color=C["pk_a"], lw=10, alpha=0)
        self.budget = cv.text(110, 680, "Same start: 16 complete passes. Same budget: 24 more.", weight="semibold", alpha=0)
        self.steps = [s["g"] for s in D["s5"]["steps"][:40]]  # a real run's first choices (seed 21)
        # --- chart ---
        s4 = D["s4"]
        g = np.array(s4["grid"])
        self.g = g
        ax = self.ax = cv.axes(200, 205, 1150, 545)
        ax.set_xlim(0, 24.3)
        ax.set_ylim(-4.8, -0.3)   # room above random search's line for its label
        ax.set_xticks([0, 8, 16, 24])
        log_ticks(ax, -4, -1)
        self.ctitle = cv.text(200, 158, "Regret of the current best guess, 48 seeds", alpha=0)
        self.xlab = cv.text(675, 652, "Budget spent, in full passes", ha="center", color=TEXT2, alpha=0)
        self.span = ax.axvspan(12, 24, color="#000000", alpha=0, lw=0, zorder=0)
        self.thin, self.thick = {}, {}
        style = {"pkgfn_long": ("pk_a", "-"), "eifn_sab": ("ei_a", "-"), "random": ("rand", (0, (1, 1.6))),
                 "reuse": ("ei_r", "-"), "pkgfn_d_long": ("pk_d", (0, (6, 3)))}
        for arm, (col, ls) in style.items():
            c = s4["curves"][arm]
            M = np.array([[np.nan if v is None else v for v in row] for row in c["log10"]], float)
            geo = np.array([np.nan if v is None else v for v in c["geo_log10"]], float)
            if arm in ("pkgfn_long", "eifn_sab", "reuse"):   # random and (d): the mean only
                self.thin[arm] = (M, [ax.plot([], [], color=C[col], lw=1.1, alpha=0)[0] for _ in M])
            cap = "butt" if arm == "random" else "round"
            self.thick[arm] = (geo, ax.plot([], [], color=C[col], lw=6, ls=ls, zorder=6, solid_capstyle="round",
                                            dash_capstyle=cap)[0])
        self.cursor = ax.axvline(0, color=TEXT2, lw=2, alpha=0)
        # legend on the right, one row per method; rows appear with their lines. Random search is
        # labeled on its line, in the space above it that no seed's curve reaches after 2 passes
        self.leg = {}
        for k, (arm, lab) in enumerate((("pkgfn_long", "pKGFN (a)"), ("eifn_sab", "EIFN, new powder"),
                                        ("reuse", "EIFN, reuse"), ("pkgfn_d_long", "pKGFN (d), 47 seeds at 24"))):
            y = 216 + 53 * k
            col, ls = style[arm]
            sw, = cv.bg.plot([1200, 1252], [y, y], color=C[col], lw=6, ls=ls, solid_capstyle="butt",
                             dash_capstyle="butt", alpha=0)
            self.leg[arm] = (sw, cv.text(1270, y, lab, alpha=0))
        self.rand_lab = ax.text(4.0, -0.86, "random search", fontsize=BODY, color=TEXT, ha="left", va="center",
                                alpha=0, zorder=9)
        # markers at 16 and 24: against new-powder EIFN, then against reuse
        self.marks = {}
        for key, other, n, lab in (("A16", "eifn_sab", 16, "1.9×"), ("A24", "eifn_sab", 24, "1.54×"),
                                   ("R16", "reuse", 16, "level"), ("R24", "reuse", 24, "1.55×")):
            i = int(np.argmin(np.abs(g - n)))
            ya, yo = self.thick["pkgfn_long"][0][i], self.thick[other][0][i]
            br, = ax.plot([n, n], [ya, yo], color=TEXT, lw=4, alpha=0, zorder=8, marker="_", ms=22, mew=4)
            tx = ax.text(n - 0.4, min(ya, yo) - 0.62, lab, fontsize=BODY, fontweight="semibold", color=TEXT, ha="right",
                         va="center", alpha=0, zorder=9,
                         bbox=dict(boxstyle="round,pad=0.12,rounding_size=0.3", fc="white", ec="none", alpha=0))
            self.marks[key] = (br, tx)
        # one card on the right, stepping through the comparisons
        y0 = 432
        self.card_box = box(cv, 1535, y0 + 137, 700, 278, fc="white", ec="#d0d0d0", lw=2, z=2)
        self.card_box.set_alpha(0)
        self.cards = {}
        for key, src, n, head, sub, col in self.CARD:
            c = s4[src][n]
            hd = cv.text(1205, y0 + 30, head, weight="semibold", alpha=0)
            sb = cv.text(1205, y0 + 86, sub, color=TEXT2, alpha=0)
            sax = cv.axes(1215, y0 + 112, 1860, y0 + 154)
            sax.set_xlim(-2.4, 1.0)
            sax.set_ylim(-0.7, 0.7)
            sax.set_yticks([])
            sax.set_xticks([])
            sax.spines["left"].set_visible(False)
            sax.spines["bottom"].set_visible(False)
            sax.grid(False)
            sax.axvline(0, color=TEXT2, lw=2)
            arts = mean_ci_strip(sax, c["d"], c["mean"], c["lo"], c["hi"], 0, (C["pk_a"], C[col]), jitter=0.4, size=70)
            if src == "paired_a_eifn":   # as in the first cut (RESULTS.md gives these to three places)
                pv = "p < 0.001" if c["p"] < 1e-3 else f"p = {c['p']:.3f}"
            else:                        # as the reuse tables give them (results_reuse/tables.md)
                pv = "p < 0.001" if c["p"] < 1e-3 else f"p = {c['p']:.2f}"
            l1 = cv.text(1205, y0 + 188, f"{sgn(c['mean'])} [{sgn(c['lo'])}, {sgn(c['hi'])}] log10", alpha=0)
            l2 = cv.text(1205, y0 + 242, f"{pv} · better on {c['a_better']} of {c['n']}", color=TEXT2, alpha=0)
            sax.set_visible(False)
            self.cards[key] = (hd, sb, sax, arts, l1, l2)
        # lines under the chart: the first set goes when EIFN starts reusing powder
        S = self.SLOTS
        self.lines1 = [
            (cv.text(110, S[0], "First 5 passes: by a simpler pick of the best guess, EIFN leads", color=TEXT2, alpha=0),
             ("kw", "s4_lead16", "clear from", 0.6)),
            (cv.text(110, S[1], "With pKGFN's 16-candidate search; a fuller search is untested", color=TEXT2, alpha=0),
             ("kw", "s4_lead16", "near its peak", 1.2)),
            (cv.text(110, S[2], "Issue 343's own EIFN runs, on its score: 1.3× at 24, p = 0.21", alpha=0),
             ("s", "s4_343", None, 0.0)),
            (cv.text(110, S[3], "Melt-pool measurements by 24 passes (median): pKGFN 172, EIFN 40", alpha=0),
             ("s", "s4_count", None, 0.0)),
            (cv.text(110, S[4], "One full pass ($1,051) costs about as much as 10 single tracks ($100)", alpha=0),
             ("kw", "s4_count", "for the price", 0.0))]
        self.lines2 = [
            (cv.text(110, S[0], "Simpler pick of the best guess: 1.25×, p = 0.13, not significant", alpha=0),
             ("kw", "s4_sure", "With a simpler", 0.0)),
            (cv.text(110, S[1], "EIFN that may also make new powder: 1.36×, p = 0.06, borderline", alpha=0),
             ("kw", "s4_sure", "and against", 0.0)),
            (cv.text(110, S[2], "Much of the lead came from not remaking powder (12–24: 1.73× → 1.35×)", weight="semibold",
                     alpha=0), ("s", "s4_takeaway", None, 0.0)),
            (cv.text(110, S[3], "Partial evaluations add a smaller gain, late in the budget", alpha=0),
             ("kw", "s4_takeaway", "Partial", 0.0)),
            (cv.text(110, S[4], "pKGFN (d), ¼ of (a)'s time on ½ its cores: level with EIFN, reuse", alpha=0),
             ("s", "s4_d", None, 0.0))]

    def cue(self, spec):
        kind, lid, word, lag = spec
        return (self.q.kw(lid, word) if kind == "kw" else self.q.s(lid)) + lag

    def update(self, t):
        q, ch = self.q, self.chain
        t_chart = q.s("s4_watch") - 0.4
        out = 1 - ease(t, t_chart, 0.4)  # the chain goes, then the chart comes
        for i in range(7):
            ch.show(i, ease(t, 0.3, 0.5) * out)
        # EIFN: whole passes; pKGFN: one step at a time (seed 21's first choices)
        te0, tp0 = q.s("s4_methods"), q.kw("s4_methods", "P-K-G-F-N")
        tp1 = q.e("s4_methods") + 0.6
        lit = np.zeros(7)
        color = C["ei_a"]
        def pulse(x, d):   # 0.1 s rise, then a fall to 0 at d
            return min(x / 0.1, 1.0) * max(0.0, 1 - x / d) if x >= 0 else 0.0
        if te0 <= t < tp0:
            ps = te0 + 1.1 * int((t - te0) / 1.1)
            if ps + 0.8 <= tp0:   # only pulses that finish before pKGFN takes over
                lit[:] = pulse(t - ps, 0.8)
        elif tp0 <= t < tp1 + 3:
            k = int((t - tp0) / 0.55)
            ps = tp0 + 0.55 * k
            if k < len(self.steps) and ps + 0.45 <= tp1 + 3:
                lit[GROUPS.index(self.steps[k])] = pulse(t - ps, 0.45)
            color = C["pk_a"]
        for i in range(7):
            ch.light(i, lit[i], color)
        set_alpha([self.e_lab, self.e_sw], ease(t, te0, 0.4) * out)
        set_alpha([self.p_lab, self.p_sw], ease(t, tp0, 0.4) * out)
        self.budget.set_alpha(ease(t, q.s("s4_budget"), 0.5) * out)
        # chart, first pass: pKGFN, new-powder EIFN and random search, left to right
        c = ease(t, t_chart + 0.4, 0.4)
        fade_axes(self.ax, c)
        set_alpha([self.ctitle, self.xlab], c)
        ts, te = q.s("s4_watch") + 0.3, q.e("s4_watch") + 3.5
        X = 24.0 * min(max((t - ts) / (te - ts), 0), 1)
        n = int(np.searchsorted(self.g, X + 1e-9))
        # second pass: EIFN that reuses its 16 starting powders, while new-powder EIFN steps back
        t_re = q.s("s4_reuse")
        dim = ease(t, t_re, 0.8)
        tr0 = q.kw("s4_reuse", "Let it reuse")
        XR = 24.0 * min(max((t - tr0) / 4.0, 0), 1)
        nr = int(np.searchsorted(self.g, XR + 1e-9))
        for arm, (M, lines) in self.thin.items():
            m = nr if arm == "reuse" else n
            a = 0.17 * c * ((1 - dim) if arm == "eifn_sab" else 1.0)
            for row, ln in zip(M, lines):
                ln.set_data(self.g[:m], row[:m])
                ln.set_alpha(a)
        for arm, (geo, ln) in self.thick.items():
            if arm == "pkgfn_d_long":
                td = q.s("s4_d")
                m = int(np.searchsorted(self.g, 24.0 * min(max((t - td) / 2.0, 0), 1) + 1e-9))
            else:
                m = nr if arm == "reuse" else n
            ln.set_data(self.g[:m], geo[:m])
            ln.set_alpha(c * ((1 - 0.6 * dim) if arm == "eifn_sab" else 1.0))
        on2 = 0 < XR < 24
        self.cursor.set_xdata([XR, XR] if on2 else [X, X])
        self.cursor.set_alpha(c * (1 - ease(t, te, 0.5)) * (X > 0) if not on2 else 1.0)
        self.span.set_alpha(0.05 * ease(t, q.s("s4_sure"), 0.6))
        la = {"pkgfn_long": c, "eifn_sab": c * (1 - 0.55 * dim), "reuse": ease(t, tr0, 0.4),
              "pkgfn_d_long": ease(t, q.s("s4_d"), 0.5)}
        self.rand_lab.set_alpha(c * ease(t, q.s("s4_random"), 0.5))
        for arm, (sw, tx) in self.leg.items():
            set_alpha([sw, tx], la[arm])
        # markers and the card
        t_in = {"A16": q.kw("s4_lead16", "near its peak"), "A24": q.s("s4_lead24"), "R16": q.kw("s4_reuse", "level"),
                "R24": q.kw("s4_reuse24", "by twenty"), "BAND": q.s("s4_sure")}
        # the first part's lines and card are gone by 0.1 s before the reuse part's voice, where the short cuts in
        t_x = q.e("s4_count") + 0.15
        t_out = {"A16": t_in["A24"], "A24": t_x, "R16": t_in["R24"], "R24": t_in["BAND"], "BAND": 1e9}
        for key, (br, tx) in self.marks.items():
            a = ease(t, t_in[key], 0.5) * (1 - (dim if key[0] == "A" else 0.0))
            set_alpha([br, tx], a)
            tx.get_bbox_patch().set_alpha(0.85 * a)
        self.card_box.set_alpha(max(ease(t, t_in["A16"], 0.4) * (1 - ease(t, t_x - 0.35, 0.35)),
                                    ease(t, t_in["R16"], 0.4)))
        for key, (hd, sb, sax, arts, l1, l2) in self.cards.items():
            a = ease(t, t_in[key], 0.35) * (1 - ease(t, t_out[key] - 0.35, 0.35))
            set_alpha([hd, sb, l1, l2], a)
            sax.set_visible(a > 0)
            arts[0].set_alpha(0.9 * a)
            arts[1].set_alpha(a)
            arts[2].set_alpha(a)
            for ln in sax.lines:
                ln.set_alpha(a)
        for txt, spec in self.lines1:
            txt.set_alpha(ease(t, self.cue(spec), 0.5) * (1 - ease(t, t_x - 0.35, 0.35)))
        for txt, spec in self.lines2:
            txt.set_alpha(ease(t, self.cue(spec), 0.5))


class S5(Scene):
    """Seed 21 replayed step by step: the network lights up, spend accumulates, compositions stop."""

    def build(self):
        cv, D = self.cv, self.D["s5"]
        self.S = D
        cv.title(f"5  Where the money goes: seed {D['seed']}, step by step")
        self.rule = cv.text(80, 165, "Picked by rule: its spending by type is closest to the 48-run average",
                            color=TEXT2, alpha=0)
        self.chain = Chain(cv, y_label=250, y_box=335, h=96, inside=["$0"] * 7)
        self.counts = [cv.text(x, 420, "×0", ha="center", color=TEXT2) for x in CHAIN_X]
        self.stepl = cv.text(80, 505, "", weight="semibold")
        self.budl = cv.text(700, 505, "", color=TEXT2)
        # compositions: one square per composition this run screened
        self.comps = D["comps"]
        self.comp_hdr = cv.text(80, 590, "", weight="semibold")
        self.sq = []
        for k in range(len(self.comps)):
            r, c = divmod(k, 20)
            p = Rectangle((86 + 38 * c, 630 + 38 * r), 30, 30, fc="#bdbdbd", ec="none", alpha=0, zorder=5)
            cv.bg.add_patch(p)
            self.sq.append(p)
        self.atom_l = cv.text(80, 930, "", color=TEXT, weight="semibold")
        # regret panel
        ax = self.ax = cv.axes(1110, 625, 1860, 865)
        ax.set_xlim(0, 24.5)
        ax.set_ylim(-3.4, -1.2)
        ax.set_xticks([0, 8, 16, 24])
        log_ticks(ax, -3, -2)
        self.rl = []
        for k, (lab, col, x0) in enumerate((("pKGFN (a)", "pk_a", 1000), ("EIFN, new powder", "ei_a", 1350))):
            ln, = cv.bg.plot([x0 - 10, x0 + 35], [590, 590], color=C[col], lw=8)
            self.rl.append((ln, cv.text(x0 + 58, 590, lab)))
        self.g = np.array(self.D["s4"]["grid"])
        self.pk = np.array([np.nan if v is None else v for v in D["pk_curve"]], float)
        self.ei = np.array([np.nan if v is None else v for v in D["eifn_curve"]], float)
        self.l_pk, = ax.plot([], [], color=C["pk_a"], lw=4.5, zorder=5)
        self.l_ei, = ax.plot([], [], color=C["ei_a"], lw=4.5, zorder=4)
        # the 48-run summary cards (replace the composition grid)
        self.all1 = cv.text(80, 610, "All 48 runs: 6,044 of 6,100", weight="semibold", alpha=0)
        self.all2 = cv.text(80, 680, "screened compositions stopped", alpha=0)
        self.all3 = cv.text(80, 750, "at CALPHAD: 99%", alpha=0)
        self.all4 = cv.text(80, 820, "Roughly 97–99% with a full search", color=TEXT2, alpha=0)
        # why stopping there is right on these functions: the best starting powder, with the process
        # re-tuned, leaves almost none of the regret the methods end with (orc/RESULTS.md)
        self.why1 = cv.text(80, 610, "All 48 runs, regret ×10⁻³", weight="semibold", alpha=0)
        self.why = []
        for k, (a, b) in enumerate((("best starting powder, tuned", "≤ 0.4"), ("pKGFN at 24, geometric mean", "3.5"),
                                    ("EIFN at 24, geometric mean", "5.4"))):
            y = 672 + 60 * k
            self.why.append((cv.text(80, y, a, alpha=0), cv.text(900, y, b, ha="right", alpha=0)))
        self.why4 = cv.text(80, 855, "So reusing powder looks free here", weight="semibold", alpha=0)
        self.end1 = cv.text(80, 925, "Seed 21: EIFN ends lower", weight="semibold", alpha=0)
        self.end2 = cv.text(80, 985, "All 48 seeds: pKGFN better on 31", alpha=0)
        self.xcap = cv.text(1485, 972, "Regret by budget spent, in passes", ha="center", color=TEXT2)
        steps = D["steps"]
        self.n = len(steps)
        cum = np.zeros((self.n + 1, 7))
        cnt = np.zeros((self.n + 1, 7), int)
        for k, s in enumerate(steps):
            gi = GROUPS.index(s["g"])
            cum[k + 1] = cum[k]
            cnt[k + 1] = cnt[k]
            cum[k + 1, gi] += GCOST[gi]
            cnt[k + 1, gi] += 1
        self.cum, self.cnt = cum, cnt
        self.batch_of_step = [s["b"] for s in steps]
        self.x_of_step = [s["x"] for s in steps]
        self.atom_step = next(k for k, s in enumerate(steps) if s["g"] == "powder")

    def step_at(self, t) -> float:
        """How many steps have happened at time t (float, for flashing)."""
        q = self.q
        t0 = q.s("s5_flash") + 0.3
        t1 = t0 + 6.0
        # the run ends as the narration gives its count ("screened 134"), so the counter already shows it
        t3 = q.kw("s5_count", "screened")
        t2 = t3 - 3.0
        k0, k1, k2 = 24, self.atom_step + 1, self.n
        if t < t0:
            return 0.0
        if t < t1:
            return k0 * (t - t0) / (t1 - t0)
        if t < t2:
            return k0 + (k1 - k0) * (t - t1) / (t2 - t1)
        if t < t3:
            return k1 + (k2 - k1) * (t - t2) / (t3 - t2)
        return float(k2)

    def update(self, t):
        q, ch = self.q, self.chain
        self.rule.set_alpha(ease(t, q.kw("s5_seed", "picked because"), 0.5))
        kf = self.step_at(t)
        k = int(kf)
        lev = np.zeros(7)
        if 0 < k <= self.n:
            # light the box of every step in the last 0.12 s (at least the latest)
            back = max(1, int(kf - self.step_at(t - 0.12)) + 1)
            for j in range(max(0, k - back), k):
                gi = GROUPS.index(self.S["steps"][j]["g"])
                frac = kf - (j + 1)
                lev[gi] = max(lev[gi], 1.0 - min(frac / 3.0, 0.7) if k < self.n else 0.0)
        for i in range(7):
            ch.light(i, lev[i], C["pk_a"])
            ch.inside[i].set_text(esc(f"${int(self.cum[k, i]):,}"))
            self.counts[i].set_text(f"×{self.cnt[k, i]}")
        x = self.x_of_step[k - 1] if k > 0 else 0.0
        self.stepl.set_text(f"Step {k} of {self.n}")
        # every run ends just past the budget; regret is read at 24 (nothing past it is credited)
        self.budl.set_text(f"budget spent: {max(x, 0):.1f} of 24 passes" + (" · scored at 24" if x > 24.05 else ""))
        # compositions screened so far, and the one atomized
        b_now = self.batch_of_step[k - 1] if k > 0 else 0
        ns = sum(c["b"] <= b_now for c in self.comps)
        # the grid out, then the summary in (they share the same lines)
        summary = ease(t, q.s("s5_all") - 0.35, 0.4)
        grid_a = 1 - ease(t, q.s("s5_all") - 0.75, 0.3)
        self.comp_hdr.set_text(f"Compositions screened: {ns}")
        self.comp_hdr.set_alpha(grid_a)
        atom = None
        for j, (c, p) in enumerate(zip(self.comps, self.sq)):
            on = c["b"] <= b_now
            p.set_alpha(grid_a if on else 0)
            if c["powder_batch"] is not None and b_now >= c["powder_batch"]:
                p.set_facecolor(C["pk_a"])
                atom = c
        if atom is not None:
            self.atom_l.set_text("1 atomized; it reached single tracks")
        self.atom_l.set_alpha(grid_a if atom is not None else 0)
        n = int(np.searchsorted(self.g, x + 1e-9)) if k > 0 else 1
        self.l_pk.set_data(self.g[:n], self.pk[:n])
        self.l_ei.set_data(self.g[:n], self.ei[:n])
        # one block out, then the next in (they share the same lines)
        a1 = summary * (1 - ease(t, q.s("s5_why") - 0.55, 0.3))
        set_alpha([self.all1, self.all2, self.all3], a1)
        self.all4.set_alpha(ease(t, q.s("s5_all") + 1.2, 0.5) * a1)   # the 99% is on screen from the start
        a2 = ease(t, q.s("s5_why") - 0.2, 0.35)
        set_alpha([self.why1] + [o for pair in self.why for o in pair], a2)
        self.why4.set_alpha(ease(t, q.kw("s5_why", "That also makes"), 0.4))
        self.end1.set_alpha(ease(t, q.s("s5_seedresult"), 0.5))
        self.end2.set_alpha(ease(t, q.kw("s5_seedresult", "P-K-G-F-N"), 0.5))


class S6(Scene):
    def build(self):
        cv = self.cv
        cv.title("6  What to use now, and what is still open")
        self.items = []
        y = 190
        self.h1 = cv.text(80, y, "Use now", weight="semibold", size=40)
        rows = [("s6_draws", ["Carry the SAAS draws aligned (a); keep the full SAAS fit (LPBF network)"]),
                ("s6_batches", ["Batches: MC pending points with sample_around_best;",
                                "fantasy models at 12 or more (on the four-node problem)"]),
                ("s6_partial", ["LPBF network: reuse powder; pKGFN (a) adds a smaller,",
                                "late gain, at about 10× reuse-only EIFN's running time, on 2 cores to its 1"])]
        y += 80
        for lid, lines in rows:
            objs = [cv.text(95, y, "•", weight="semibold")]
            for j, s in enumerate(lines):
                objs.append(cv.text(140, y + 62 * j, s))
            self.items.append((lid, objs))
            y += 62 * len(lines) + 30
        y += 40
        self.h2 = cv.text(80, y, "Still open", weight="semibold", size=40)
        y += 80
        for lid, lines in [("s6_open", ["Where composition matters, as in real alloys:",
                                        "do screening and new powders pay off?"]),
                           ("s6_open2", ["Would a fuller search change pKGFN's lead?"])]:
            objs = [cv.text(95, y, "•", weight="semibold")]
            for j, s in enumerate(lines):
                objs.append(cv.text(140, y + 62 * j, s))
            self.items.append((lid, objs))
            y += 62 * len(lines) + 30

    def update(self, t):
        q = self.q
        self.h1.set_alpha(ease(t, 0.3, 0.5))
        self.h2.set_alpha(ease(t, q.s("s6_open"), 0.5))
        for lid, objs in self.items:
            t0 = q.kw("s6_open", "and whether a fuller") if lid == "s6_open2" else q.s(lid)
            set_alpha(objs, ease(t, t0, 0.5))


class S7(Scene):
    def build(self):
        cv = self.cv
        cv.title("Data and code")
        rows = [("Data (Zenodo):", "doi.org/10.5281/zenodo.25142878"),
                ("Issue 343:", "pull request 381"),
                ("Issue 464:", "pull request 468"),
                ("Repository:", "github.com/vertical-cloud-lab/digital-alloy-lab"),
                ("Audit:", "commit 645d0ad, with scene 2's MAP rerun")]
        self.objs = []
        for k, (a, b) in enumerate(rows):
            y = 250 + 95 * k
            self.objs.append((cv.text(80, y, a, color=TEXT2), cv.text(480, y, b, weight="semibold")))
        self.note = cv.text(80, 720, "Every curve and count was drawn from the saved runs;", color=TEXT2)
        self.note1 = cv.text(80, 790, "the drawings marked “Schematic” are not data.", color=TEXT2)
        self.note2 = cv.text(80, 860, "Narration: Kokoro TTS. Scripts: benchmarks/partial_kgfn/video/", color=TEXT2)

    def update(self, t):
        for k, (a, b) in enumerate(self.objs):
            set_alpha([a, b], ease(t, 0.3 + 0.35 * k, 0.5))
        set_alpha([self.note, self.note1, self.note2], ease(t, 2.0, 0.6))


SCENES = {"s0": S0, "s1": S1, "s2": S2, "s3": S3, "s4": S4, "s5": S5, "s6": S6, "s7": S7}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes", nargs="*", default=list(SCENES))
    ap.add_argument("--stills", type=float, default=None, help="write PNG stills every N s instead of video")
    ap.add_argument("--at", type=float, nargs="*", default=None, help="write PNG stills at these times (s)")
    a = ap.parse_args()
    data = json.loads((HERE / "data" / "video_data.json").read_text())
    tl = json.loads((HERE / "timeline.json").read_text())
    by_id = {s["id"]: s for s in tl["scenes"]}
    BUILD.mkdir(exist_ok=True)
    (BUILD / "stills").mkdir(exist_ok=True)
    for sid in a.scenes:
        sc = SCENES[sid](Cues(by_id[sid]), data)
        out = BUILD / f"scene_{sid}.mp4"
        sc.render(out, stills=a.stills, only=a.at)
        plt.close(sc.cv.fig)
        print(f"{sid}: {'stills' if (a.stills or a.at) else out.name} ({by_id[sid]['end'] - by_id[sid]['start']:.1f} s)",
              flush=True)


if __name__ == "__main__":
    main()
