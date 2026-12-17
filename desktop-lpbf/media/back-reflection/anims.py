"""Animations for the back-reflection video (issue 451): the tilt, melt-pool, keyhole, ladder-plate and pivot scenes.

    /tmp/venv312/bin/python anims.py [tilt pool keyhole ladder pivot]   # $BRV_SCRATCH/clips/<scene id>.mp4

Each clip runs for its scene's lead-in, narration and tail (LEAD + out/narration.json's seconds + TAIL) at 30 fps,
and its motion is cued to the narration's words as Whisper heard them (timing.py, out/words.json). The numbers come
from the study's tables in desktop-lpbf/analysis/optics/back-reflection/out/. The tilt scene's curves are traced
here with the study's own tracer (sim/beamline.py specular_case, the same call and seed as run_returns.py's checks,
on a finer step) and cached in out/tilt_sweep.json. The pool, keyhole, ladder and pivot pictures are schematic: the
rays are reflected exactly off the drawn shapes, but the angles are exaggerated, and each frame says so.

Colors: the laser beam going down is orange and light coming back is blue, as on the slides and in the 3D renders.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import look as L  # noqa: E402
import timing  # noqa: E402
from look import AQUA, BLUE, INK, INK2, ORANGE, plt  # noqa: E402

from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

OUT = L.BR / "out"
SIM = L.BR / "sim"
MY_OUT = HERE / "out"
CLIPS = L.SCR / "clips"
FPS = 30
LEAD, TAIL = 0.4, 0.6                     # seconds of picture before and after each passage (compose.py uses these)
GRAY_BAND = "#aab2bd"
SOLID = "#e4e7eb"
LIQUID = "#fbd9c4"


def J(name):
    return json.loads((OUT / name).read_text())


def seconds(sid: str) -> float:
    return json.loads((MY_OUT / "narration.json").read_text())["passages"][sid]["seconds"]


def clip_len(sid: str) -> float:
    return LEAD + seconds(sid) + TAIL


def cue(sid: str, pat: str, k: int = 0) -> float:
    """Clip time (s) at which the k-th heard word matching pat starts."""
    return LEAD + timing.t_word(sid, pat, k)


def ease(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return float(t >= t1)
    x = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def keyframes(t: float, keys) -> float:
    """Value at time t from [(t, value), ...], eased between neighbors, held outside."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease(t, t0, t1)
    return keys[-1][1]


class Writer:
    """Pipes matplotlib frames into ffmpeg (H.264, yuv420p, 1920 x 1080)."""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.p = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1920x1080",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)

    def frame(self, fig):
        fig.canvas.draw()
        a = np.asarray(fig.canvas.buffer_rgba())
        assert a.shape == (1080, 1920, 4), a.shape
        self.p.stdin.write(a.tobytes())

    def close(self):
        self.p.stdin.close()
        assert self.p.wait() == 0, f"ffmpeg failed on {self.path}"


class Dyn:
    """Artists redrawn every frame."""

    def __init__(self):
        self.a = []

    def add(self, art):
        self.a.append(art)
        return art

    def clear(self):
        for art in self.a:
            art.remove()
        self.a = []


PREVIEW: list[float] = []                 # clip times to save as PNG stills instead of a clip (main's --at)


def run(sid: str, fig, update, path: Path):
    if PREVIEW:
        for t in PREVIEW:
            t = min(t, clip_len(sid) - 1 / FPS) if t >= 0 else clip_len(sid) + t
            update(t)
            L.check_fonts(fig)
            fig.savefig(L.SCR / "preview" / f"{sid}_{t:05.2f}.png", dpi=L.DPI, facecolor="white")
        plt.close(fig)
        return None
    n = int(round(clip_len(sid) * FPS))
    w = Writer(path)
    for i in range(n):
        update(i / FPS)
        if i % 45 == 0 or i == n - 1:
            L.check_fonts(fig)
        w.frame(fig)
    w.close()
    plt.close(fig)
    print(f"  {sid}: {n} frames, {n / FPS:.1f} s -> {path}", flush=True)
    return path


def arrow(ax, a, b, color, lw=3.0, ms=22, z=5, alpha=1.0, ls="-"):
    return FancyArrowPatch(tuple(a), tuple(b), arrowstyle="-|>", mutation_scale=ms, lw=lw, color=color, zorder=z,
                           alpha=alpha, linestyle=ls, shrinkA=0, shrinkB=0)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def hit2d(p, d, poly):
    """First hit of the ray p + t d (t > 0) on the polyline poly ((n, 2)): (point, reflected direction) or None."""
    a, b = poly[:-1], poly[1:]
    e = b - a
    den = d[0] * e[:, 1] - d[1] * e[:, 0]
    ok = np.abs(den) > 1e-12
    den = np.where(ok, den, 1.0)
    w = a - p
    t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den
    s = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
    m = ok & (t > 1e-7) & (s >= 0) & (s <= 1)
    if not m.any():
        return None
    i = int(np.argmin(np.where(m, t, np.inf)))
    h = p + t[i] * d
    n = unit([-e[i, 1], e[i, 0]])
    return h, d - 2 * np.dot(d, n) * n


def bounce(p, d, poly, z_exit=0.02, n_max=5):
    """Follow a ray down into a surface (polyline) through up to n_max reflections; returns the path's points and the
    direction it leaves with."""
    pts = [np.asarray(p, float)]
    p, d = np.asarray(p, float), unit(d)
    for _ in range(n_max):
        h = hit2d(p, d, poly)
        if h is None:
            break
        p, d = h
        pts.append(p)
        if d[1] > 0 and p[1] > z_exit:
            break
    return np.array(pts), d


def block(fig, x, y, label, value, alpha=1.0, big=54, color=INK):
    """A readout: a small label over a large number (fig coords; y is the label's baseline area)."""
    a = fig.text(x, y, label, fontsize=L.SMALL, color=INK2, alpha=alpha, va="center")
    b = fig.text(x, y - 0.075, value, fontsize=big, weight="semibold", color=color, alpha=alpha, va="center")
    return a, b


# ---------------------------------------------------------------------------------------------------------------
# 1. Tilt: where a polished plate's return goes as the plate tilts, on the lens axis (the study's tracer)
# ---------------------------------------------------------------------------------------------------------------
def tilt_sweep():
    f = MY_OUT / "tilt_sweep.json"
    if f.exists():
        return json.loads(f.read_text())
    sys.path.insert(0, str(SIM))
    import beamline as B
    rows = []
    for deg in np.round(np.arange(0.0, 2.5001, 0.025), 3):
        o = B.specular_case(B.Config(k2=0.72, plate_tilt=(0.0, math.radians(float(deg)))), (0.0, -30.0), n=60000)
        head = o[B.BINS[4]] + o[B.BINS[5]]
        rest = sum(o[b] for b in B.BINS[:4] + B.BINS[6:9])
        rows.append(dict(deg=float(deg), core=o["core"], cladding=o["cladding"],
                         housing=o["port and collimator housing"], head=head, rest=rest))
    data = dict(note="Polished plate on the lens axis (bed point (0, -30)), k 0.72, tilted about x; 400 W, 342 W back "
                     "to the lens (the first study's convention); beamline.specular_case(n=60000, seed 0) as in "
                     "run_returns.py's checks. head = missed the Y or X mirror (inside the head); rest = every other "
                     "bin (stack, tube, lens, entrance face, turret, fold mount). Simulated.",
                rows=rows)
    f.write_text(json.dumps(data, indent=1))
    return data


def a_tilt(path):
    sid = "tilt"
    X_END = 2.2                       # past 2.25 degrees some light starts to hit the lens's own entrance rim
    rows = [r for r in tilt_sweep()["rows"] if r["deg"] <= X_END + 1e-9]
    deg = np.array([r["deg"] for r in rows])
    assert max(r["rest"] for r in rows) < 0.05
    bands = [("core", "Fiber core", BLUE), ("cladding", "Fiber cladding", AQUA),
             ("housing", "Collimator housing", ORANGE), ("head", "Inside the head", GRAY_BAND)]
    Y = {k: np.array([r[k] for r in rows]) for k, *_ in bands}
    xs = np.linspace(0, X_END, 881)
    Yd = {k: np.interp(xs, deg, Y[k]) for k in Y}

    fig = L.new("A fraction of a degree decides it",
                "Simulated · simple model · polished, on the axis · README §1.2, §10.2")
    fig.text(0.042, 0.775, "Plate tilt", fontsize=L.SMALL, color=INK2, va="center")
    t_deg = fig.text(0.042, 0.69, "", fontsize=60, weight="semibold", color=INK, va="center")
    fig.text(0.042, 0.585, "Where the 342 W go", fontsize=L.SMALL, color=INK2, va="center")
    names, vals, sw = [], [], []
    for i, (k, name, c) in enumerate(bands):
        y = 0.505 - i * 0.092
        sw.append(fig.add_artist(Rectangle((0.042, y - 0.019), 0.017, 0.038, transform=fig.transFigure, fc=c,
                                           ec="none")))
        names.append(fig.text(0.07, y, name, fontsize=L.BODY, color=INK, va="center"))
        vals.append(fig.text(0.462, y, "", fontsize=L.BODY, color=INK, va="center", ha="right", weight="semibold"))
    fig.text(0.07, 0.505 - 3 * 0.092 - 0.052, "(missed the scan mirrors)", fontsize=L.SMALL, color=INK2, va="center")

    ax = L.plain(fig.add_axes([0.575, 0.215, 0.39, 0.56]))
    ax.set_xlim(0, X_END)
    ax.set_ylim(0, 375)
    ax.set_xticks([0, 0.5, 1, 1.5, 2], ["0°", "0.5°", "1°", "1.5°", "2°"])
    ax.set_yticks([0, 100, 200, 300], ["0", "100", "200", "300 W"])
    ax.grid(axis="y", color=L.GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_xlabel("Plate tilt", labelpad=10)
    cursor = ax.axvline(0, color=INK, lw=2.2, zorder=6)
    dyn = Dyn()

    T = lambda p, k=0: cue(sid, p, k)  # noqa: E731
    keys = [(0.0, 0.0), (T("tilted|tilt") - 0.15, 0.0), (T("156") + 0.1, 0.25), (T("half") - 0.15, 0.25),
            (T("15") + 0.1, 0.5), (T("one") - 0.15, 0.5), (T("milliwatt") + 0.1, 1.0), (T("only") - 0.1, 1.0),
            (T("mirrors") + 0.5, X_END)]
    hl_spans = [("cladding", T("cladding") - 0.1, T("then")), ("housing", T("col.*") - 0.1, T("only") - 0.1),
                ("head", T("only") - 0.1, T("mirrors") + 0.9)]

    def fmt(v):
        if v < 5e-4:
            return "≈ 0 W"
        return L.fmt_w(v) + " W"

    def update(t):
        dyn.clear()
        x = keyframes(t, keys)
        hl = next((k for k, a, b in hl_spans if a <= t < b), None)
        n = int(np.searchsorted(xs, x, side="right"))
        base = np.zeros(n)
        for k, name, c in bands:
            top = base + Yd[k][:n]
            if n > 1:
                dyn.add(ax.fill_between(xs[:n], base, top, color=c, lw=0, alpha=1.0 if hl in (None, k) else 0.3,
                                        zorder=2))
                dyn.add(ax.plot(xs[:n], top, color="white", lw=2, zorder=3)[0])
            base = top
        if n <= 2:                    # level plate: everything in the core, drawn as a bar on the axis
            dyn.add(ax.plot([0.012, 0.012], [0, Y["core"][0]], color=BLUE, lw=9, solid_capstyle="butt", zorder=4)[0])
        cursor.set_xdata([x, x])
        t_deg.set_text(f"{x:.2f}°")
        v = {k: float(np.interp(x, deg, Y[k])) for k in Y}
        big = max(v, key=v.get)
        for (k, *_), tn, tv in zip(bands, names, vals):
            tv.set_text(fmt(v[k]))
            w = "semibold" if k == big else "normal"
            tn.set_weight(w)
            tv.set_weight(w)

    return run(sid, fig, update, path)


# ---------------------------------------------------------------------------------------------------------------
# 2. The melt pool's front wall and the hatch direction
# ---------------------------------------------------------------------------------------------------------------
POOL_D, POOL_U0, POOL_AF, POOL_AB = 0.65, 0.2, 1.5, 3.0     # depth, bottom, front end, back end (travel coords)


def pool_profile(y, s):
    """Free surface z(y) of a pool traveling toward s (+1: +y, outward; -1: toward the axis). Schematic: a long
    trailing slope and a straight front wall leaning back by atan(D / (AF - U0)) = 26.6 degrees."""
    u = s * y
    z = np.zeros_like(y)
    back = (u >= -POOL_AB) & (u < POOL_U0)
    z[back] = -POOL_D * (1 - ((u[back] - POOL_U0) / (POOL_AB + POOL_U0)) ** 2)
    front = (u >= POOL_U0) & (u <= POOL_AF)
    z[front] = -POOL_D * (1 - (u[front] - POOL_U0) / (POOL_AF - POOL_U0))
    return z


def pool_bottom(y, s):
    u = s * y
    c, hw, dep = -0.75, 2.45, 1.25
    z = np.zeros_like(y)
    m = np.abs(u - c) <= hw
    z[m] = -dep * np.sqrt(np.clip(1 - ((u[m] - c) / hw) ** 2, 0, 1))
    return z


def a_pool(path):
    sid = "pool"
    d = J("design.json")
    w_any, w_rule = d["pool_any_direction_W"], d["pool_direction_rule_W"]
    fig = L.new("The melt pool is a mirror on any plate",
                "Simulated · smooth pool, uncoated slide · README §10.4")
    ax = L.off(fig.add_axes([0.03, 0.11, 0.58, 0.72]))
    ax.set_xlim(-3.9, 3.9)
    ax.set_ylim(-1.55, 3.95)
    ax.set_aspect("equal")
    ax.text(-3.85, 3.85, "← toward the lens axis", fontsize=L.SMALL, color=INK2, va="top")
    ax.text(3.85, 3.85, "outward →", fontsize=L.SMALL, color=INK2, va="top", ha="right")
    ax.text(3.85, -1.5, "angles exaggerated", fontsize=L.SMALL, color=INK2, va="bottom", ha="right", zorder=6)
    ax.add_patch(Rectangle((-3.9, -1.55), 7.8, 1.55, fc=SOLID, ec="none", zorder=0))
    ys = np.linspace(-3.9, 3.9, 781)
    lean_max = math.degrees(math.atan(POOL_D / (POOL_AF - POOL_U0)))
    dyn = Dyn()
    T = lambda p, k=0: cue(sid, p, k)  # noqa: E731
    t_flip = T("hatch(ed)?", 1) - 0.1
    t_front, t_leans = T("front"), T("leans")
    t_lean0, t_lean1 = T("arrives"), T("outward") + 0.4
    t_hatch, t_straight = T("hatch(ed)?"), T("straight")
    t_r1, t_r2 = T("29"), T("four|4")

    def update(t):
        dyn.clear()
        f = ease(t, t_flip, t_flip + 0.8)
        s_now = -1.0 if f >= 1 else 1.0
        z = (1 - f) * pool_profile(ys, 1) + f * pool_profile(ys, -1)
        zb = (1 - f) * pool_bottom(ys, 1) + f * pool_bottom(ys, -1)
        poly = np.column_stack([ys, z])
        dyn.add(ax.fill_between(ys, z, 0, color="white", lw=0, zorder=1))
        dyn.add(ax.fill_between(ys, zb, z, where=zb < z - 1e-6, color=LIQUID, lw=0, zorder=1))
        dyn.add(ax.plot(ys, z, color=INK, lw=2.5, zorder=4)[0])
        dyn.add(ax.text((-0.9 if f < 0.5 else 0.9), -0.92, "melt pool", fontsize=L.SMALL, color=INK, ha="center",
                        va="center", zorder=5))
        # travel arrow, just above the surface ahead of the pool
        a_al = 1 - min(ease(t, t_flip, t_flip + 0.35), 1 - ease(t, t_flip + 0.45, t_flip + 0.8))
        if f < 0.5:
            txt = "hatch\noutward" if t >= t_hatch else "travel"
            dyn.add(ax.add_patch(arrow(ax, (1.75, 0.45), (3.55, 0.45), INK, lw=3, alpha=a_al)))
            dyn.add(ax.text(2.65, 0.7, txt, fontsize=L.SMALL, color=INK, ha="center", va="bottom", alpha=a_al,
                            linespacing=1.1))
        else:
            dyn.add(ax.add_patch(arrow(ax, (3.55, 0.45), (1.75, 0.45), INK, lw=3, alpha=a_al)))
            dyn.add(ax.text(2.65, 0.7, "hatch toward\nthe axis", fontsize=L.SMALL, color=INK, ha="center",
                            va="bottom", alpha=a_al, linespacing=1.1))
        # front wall highlight and its normal
        s_w = 1.0 if f < 0.5 else -1.0
        if t >= t_front and 0.05 < f < 0.95:
            pass
        elif t >= t_front:
            fu = np.linspace(POOL_U0, POOL_AF, 20)
            fy = s_w * fu
            fz = -POOL_D * (1 - (fu - POOL_U0) / (POOL_AF - POOL_U0))
            dyn.add(ax.plot(fy, fz, color=L.DARK, lw=7, solid_capstyle="round", zorder=5)[0])
            dyn.add(ax.text(s_w * 2.25, -0.38, "front wall", fontsize=L.SMALL, color=INK, ha="center", va="center",
                            zorder=6))
            if t >= t_leans:
                mu = 0.5 * (POOL_U0 + POOL_AF)
                p0 = np.array([s_w * mu, -POOL_D * (1 - (mu - POOL_U0) / (POOL_AF - POOL_U0))])
                nrm = unit([-s_w * POOL_D, POOL_AF - POOL_U0])
                dyn.add(ax.plot(*np.column_stack([p0, p0 + 1.6 * nrm]), color=INK2, lw=2, ls=(0, (4, 3)),
                                zorder=5)[0])
        # the beam: five parallel rays, leaning outward once the narration says so
        lean = math.radians(lean_max) * ease(t, t_lean0, t_lean1)
        dvec = np.array([math.sin(lean), -math.cos(lean)])
        straight = t >= t_straight and f < 0.05
        for j, uu in enumerate(np.linspace(0.45, 1.05, 5)):
            tgt_y = uu * s_w if f < 0.05 or f > 0.95 else uu
            tgt = np.array([tgt_y, float(np.interp(tgt_y, ys, z))])
            p0 = tgt - dvec * (3.6 - tgt[1]) / math.cos(lean)
            h = hit2d(p0, dvec, poly)
            if h is None:
                continue
            hp, r = h
            dyn.add(ax.plot([p0[0], hp[0]], [p0[1], hp[1]], color=ORANGE, lw=3, zorder=3)[0])
            h2 = hit2d(hp, r, poly)
            ln = 3.4 if h2 is None else min(3.4, float(np.linalg.norm(h2[0] - hp)) - 0.12)
            off = 0.06 * np.array([-r[1], r[0]]) if straight else np.zeros(2)
            dyn.add(ax.add_patch(arrow(ax, hp + off, hp + off + r * ln, BLUE, lw=4.5 if straight else 3, ms=20,
                                       z=4)))
        if t >= t_lean1 - 0.2:
            dyn.add(ax.text(3.7, 3.3, "beam leans outward", fontsize=L.SMALL, color=INK, va="top", ha="right"))
        if straight:
            dyn.add(ax.text(3.7, 2.75, "straight back\nup the beam", fontsize=L.SMALL, color=INK, va="top",
                            ha="right", linespacing=1.15))
        a1 = ease(t, t_r1 - 0.1, t_r1 + 0.25)
        if a1 > 0:
            for art in block(fig, 0.66, 0.74, "Hatched outward", f"up to {w_any:.0f} W", a1):
                dyn.add(art)
            dyn.add(fig.text(0.66, 0.595, "into the fiber core", fontsize=L.SMALL, color=INK2, alpha=a1,
                             va="center"))
        a2 = ease(t, t_r2 - 0.1, t_r2 + 0.25)
        if a2 > 0:
            for art in block(fig, 0.66, 0.44, "Hatched toward the axis", f"{w_rule:.1f} W", a2):
                dyn.add(art)
            dyn.add(fig.text(0.66, 0.295, "ftctl's hatch rule", fontsize=L.SMALL, color=INK2, alpha=a2,
                             va="center"))
        _ = s_now

    return run(sid, fig, update, path)


# ---------------------------------------------------------------------------------------------------------------
# 3. The keyhole: parked (a symmetric bowl about the focus: rays come straight back) against moving (it leans)
# ---------------------------------------------------------------------------------------------------------------
KH_PARKED = (0.0, 1.55, 1.55, 1.55)      # deepest point, back and front half-widths, depth: a bowl about the focus
KH_MOVING = (-1.0, 1.0, 2.2, 1.6)        # deepest point behind the focus, long front wall: the keyhole leans back


def keyhole_poly(depth, m):
    """A keyhole wall as a polyline, surface to surface. depth 0..1 grows the parked bowl (a hemisphere centered on
    the beam's focus at (0, 0), so every ray meets it square and goes back the way it came); m 0..1 morphs it into
    the leaning keyhole of a moving beam (travel toward +y), whose front wall sends the light back at 36-45 degrees,
    outside the beam's cone."""
    cx, ab, af, b = (np.array(KH_PARKED) * (1 - m) + np.array(KH_MOVING) * m)
    th = np.linspace(math.pi, 2 * math.pi, 181)
    x = np.where(np.cos(th) < 0, ab * np.cos(th), af * np.cos(th)) + cx
    pts = np.column_stack([x, b * depth * np.sin(th)])
    return np.vstack([[-4.5, 0.0], [pts[0, 0], 0.0], pts, [pts[-1, 0], 0.0], [4.5, 0.0]])


def a_keyhole(path):
    sid = "keyhole"
    d = J("design.json")
    parked, moving = d["keyhole_parked_W"], d["keyhole_moving_W"]
    fig = L.new("Never park the beam",
                "Simulated · 100 mm/s floor: an estimate · README §10.4, §10.8")
    ax = L.off(fig.add_axes([0.03, 0.11, 0.56, 0.72]))
    ax.set_xlim(-3.7, 3.7)
    ax.set_ylim(-2.9, 2.35)
    ax.set_aspect("equal")
    ax.add_patch(Rectangle((-3.7, -2.9), 7.4, 2.9, fc=SOLID, ec="none", zorder=0))
    ax.text(-3.65, -2.85, "schematic", fontsize=L.SMALL, color=INK2, va="bottom")
    dyn = Dyn()
    T = lambda p, k=0: cue(sid, p, k)  # noqa: E731
    t_dig0, t_dig1 = T("digs") - 0.2, T("keyhole") + 0.4
    t_eye = T("perfect")
    t_move0, t_move1 = T("moves") - 0.2, T("leans") + 0.3
    t_r1, t_r2 = T("150"), T("half")
    t_rule, t_rule2 = T("ft|ftctl") - 0.1, T("no") - 0.1
    angs = np.radians(np.linspace(-21, 21, 7))

    def update(t):
        dyn.clear()
        dep = 0.04 + 0.96 * ease(t, t_dig0, t_dig1)
        mv = ease(t, t_move0, t_move1)
        poly = keyhole_poly(dep, mv)
        inside = poly[1:-1]
        dyn.add(ax.add_patch(Polygon(np.vstack([inside, inside[:1]]), closed=True, fc="white", ec="none",
                                     zorder=1)))
        dyn.add(ax.add_patch(Polygon(np.vstack([inside * [1.18, 1.22] + [0, -0.06], inside[::-1]]), closed=True,
                                     fc=LIQUID, ec="none", zorder=1)))
        dyn.add(ax.plot(poly[:, 0], poly[:, 1], color=INK, lw=2.5, zorder=4)[0])
        straight = dep > 0.97 and mv < 0.02
        for a in angs:
            dvec = np.array([math.sin(a), -math.cos(a)])
            p0 = -dvec * 2.3 / math.cos(a)
            pts, dout = bounce(p0, dvec, poly)
            dyn.add(ax.plot(pts[:, 0], pts[:, 1], color=ORANGE, lw=2.6, zorder=3)[0])
            if len(pts) < 2:
                continue
            q = pts[-1]
            if straight:
                off = 0.07 * np.array([math.cos(a), math.sin(a)])
                dyn.add(ax.add_patch(arrow(ax, q + off, p0 * 0.62 + off, BLUE, lw=3.2, ms=18, z=4)))
            else:
                dyn.add(ax.add_patch(arrow(ax, q, q + dout * 2.6, BLUE, lw=3, ms=18, z=4)))
        if t < t_move0:
            msg = "parked beam" if dep < 0.5 else ("a perfect cat's eye:\nstraight back" if t >= t_eye else
                                                   "symmetric keyhole")
        else:
            msg = "moving:\nthe keyhole leans"
            dyn.add(ax.add_patch(arrow(ax, (1.2, 1.75), (3.2, 1.75), INK, lw=3)))
            dyn.add(ax.text(2.2, 1.95, "travel", fontsize=L.SMALL, color=INK, ha="center", va="bottom"))
        dyn.add(ax.text(-3.6, 2.25, msg, fontsize=L.SMALL, color=INK, va="top", linespacing=1.15))
        a1 = ease(t, t_r1 - 0.1, t_r1 + 0.25)
        if a1 > 0:
            for art in block(fig, 0.64, 0.75, "Parked", f"{parked:.0f} W", a1):
                dyn.add(art)
            dyn.add(fig.text(0.64, 0.605, "into the fiber core", fontsize=L.SMALL, color=INK2, alpha=a1,
                             va="center"))
        a2 = ease(t, t_r2 - 0.1, t_r2 + 0.25)
        if a2 > 0:
            for art in block(fig, 0.64, 0.48, "Moving", f"≤ {moving:.2f} W", a2):
                dyn.add(art)
        a3 = ease(t, t_rule, t_rule + 0.3)
        if a3 > 0:
            dyn.add(fig.add_artist(Rectangle((0.625, 0.1), 0.345, 0.235, transform=fig.transFigure, fc=L.WASH,
                                             ec="none", alpha=a3, zorder=0)))
            dyn.add(fig.text(0.64, 0.315, "ftctl refuses marks\nslower than 100 mm/s", fontsize=L.BODY, color=INK,
                             va="top", alpha=a3, linespacing=1.2))
            a4 = ease(t, t_rule2, t_rule2 + 0.3)
            dyn.add(fig.text(0.64, 0.14, "No spot welds or dwells.", fontsize=L.SMALL, color=INK, va="center",
                             alpha=a4, weight="semibold"))

    return run(sid, fig, update, path)


# ---------------------------------------------------------------------------------------------------------------
# 4. The focus-ladder plate: tilted 10 degrees three ways
# ---------------------------------------------------------------------------------------------------------------
def a_ladder(path):
    sid = "ladder"
    lad = J("design.json")["ladder"]
    toward, away, side = lad["toward the axis"], lad["away from the axis"], lad["along +x"]
    fig = L.new("Trap 1: a ladder plate leaning the wrong way",
                "Simulated · 400 W, uncoated slide, worst over the plate · README §10.3")
    sub = fig.text(0.042, 0.835, "Into the fiber core, with the plate tilted 10°", fontsize=L.SMALL, color=INK2,
                   va="center")
    dyn = Dyn()
    T = lambda p, k=0: cue(sid, p, k)  # noqa: E731
    cols = [
        dict(x=0.2, head="Leaning toward\nthe lens axis", view="side", n_sign=-1, t0=T("tilted"),
             rows=[(T("225"), f"{toward['plate_polished_W']:.0f} W", "polished plate"),
                   (T("165"), f"{toward['pool_W']:.0f} W", "melt pool, rule or not")]),
        dict(x=0.5, head="Leaning sideways", view="front", n_sign=1, t0=T("sideways") - 0.3,
             rows=[(T("23"), f"{side['pool_W']:.0f} W", "melt pool")]),
        dict(x=0.8, head="Leaning away\nfrom the axis", view="side", n_sign=1, t0=T("leaning") - 0.3,
             rows=[(T("under"), f"{away['pool_with_direction_rule_W']:.2f} W", "melt pool, hatch rule")]),
    ]
    t_retro = T("retro")
    t_you = T("ft") - 0.1
    axes = []
    for c in cols:
        ax = L.off(fig.add_axes([c["x"] - 0.135, 0.37, 0.27, 0.29]))
        ax.set_xlim(-1.75, 1.75)
        ax.set_ylim(-0.55, 1.95)
        ax.set_aspect("equal")
        axes.append(ax)
    lean = math.radians(10.0)

    def update(t):
        dyn.clear()
        if t >= t_you:
            sub.set_text("ftctl can't see the plate's tilt: checking it is on you")
            sub.set_color(INK)
            sub.set_fontsize(L.BODY)
            sub.set_weight("semibold")
        for c, ax in zip(cols, axes):
            a = ease(t, c["t0"] - 0.15, c["t0"] + 0.2)
            if a <= 0:
                continue
            front = c["view"] == "front"
            dyn.add(fig.text(c["x"], 0.757 if front else 0.735, c["head"], fontsize=L.BODY, color=INK, ha="center",
                             va="center", alpha=a, linespacing=1.15))
            if front:
                dyn.add(fig.text(c["x"], 0.703, "seen from the front", fontsize=L.SMALL, color=INK2, ha="center",
                                 va="center", alpha=a))
            tilt = math.radians(10.0) * ease(t, c["t0"] + 0.1, c["t0"] + 1.1)
            nrm = np.array([c["n_sign"] * math.sin(tilt), math.cos(tilt)])
            along = np.array([nrm[1], -nrm[0]])
            pl = np.array([-1.25 * along, 1.25 * along])
            thick = -0.17 * nrm
            dyn.add(ax.add_patch(Polygon(np.vstack([pl, pl[::-1] + thick]), closed=True, fc=L.METAL, ec=L.DARK,
                                         lw=1.5, alpha=a, zorder=2)))
            if c["view"] == "side":
                dvec = np.array([math.sin(lean), -math.cos(lean)])
                dyn.add(ax.plot([-1.6, -1.6], [-0.4, 1.85], color=INK2, lw=1.6, ls=(0, (4, 3)), alpha=a)[0])
                dyn.add(ax.text(-1.52, 1.9, "axis", fontsize=L.SMALL, color=INK2, va="top", alpha=a))
            else:
                dvec = np.array([0.0, -1.0])
            p0 = -dvec * 1.75 / abs(dvec[1])
            r = dvec - 2 * np.dot(dvec, nrm) * nrm
            dyn.add(ax.add_patch(arrow(ax, p0, (0, 0), ORANGE, lw=3.2, ms=20, alpha=a, z=4)))
            retro = c is cols[0] and t >= t_retro
            off = 0.07 * np.array([-r[1], r[0]]) if np.dot(r, -dvec) > 0.995 else np.zeros(2)
            dyn.add(ax.add_patch(arrow(ax, off, off + r * 1.75, BLUE, lw=4.6 if retro else 3.2, ms=20, alpha=a,
                                       z=5)))
            if retro:
                dyn.add(ax.text(0.22, 1.45, "straight\nback", fontsize=L.SMALL, color=INK, va="center",
                                linespacing=1.1))
            for i, (tr, val, lab) in enumerate(c["rows"]):
                b = ease(t, tr - 0.1, tr + 0.25)
                if b <= 0:
                    continue
                y = 0.3 - (len(c["rows"]) - 1 - i) * 0.0 - (i if len(c["rows"]) > 1 else 1) * 0.14
                dyn.add(fig.text(c["x"], y + 0.02, val, fontsize=40, weight="semibold", color=INK, ha="center",
                                 va="center", alpha=b))
                dyn.add(fig.text(c["x"], y - 0.045, lab, fontsize=L.SMALL, color=INK2, ha="center", va="center",
                                 alpha=b))

    return run(sid, fig, update, path)


# ---------------------------------------------------------------------------------------------------------------
# 5. The pivot: turned about the bed against turned about the seat, and the fix (side view, true scale, tilt x5)
# ---------------------------------------------------------------------------------------------------------------
def a_pivot(path):
    sid = "pivot"
    pv = J("pivot.json")
    rows = pv["rows"]
    flange = pv["flange_mm"]
    w_bed = rows["1 deg the right way, about the bed"]["worst_with_direction_rule_W"]
    w_seat = rows["1 deg the right way, about the seat"]["worst_with_direction_rule_W"]
    shift = rows["1 deg the right way, about the seat"]["axis_on_bed"][1] - (-30.0)
    EX = 5.0                                           # tilt drawn 5x larger
    tau = math.radians(1.0 * EX)
    F_K = 254.4 / 0.72                                 # chief rays fan out from F/k above the bed (k 0.72)
    fig = L.new("Trap 3: turn the head about the bed, not its seat",
                "Simulated · uncoated slide · README §10.4 · tilt drawn 5× larger")
    ax = L.off(fig.add_axes([0.02, 0.09, 0.56, 0.76]))
    ax.set_ylim(-48, 430)
    ax.set_xlim(-205, 245)
    ax.set_aspect("equal", adjustable="datalim")
    ax.plot([-200, 200], [0, 0], color=INK2, lw=2)
    ax.add_patch(Rectangle((-17, -7), 51, 7, fc=L.METAL, ec=L.DARK, lw=1.5, zorder=3))
    ax.text(8.5, -12, "plate", fontsize=L.SMALL, color=INK, ha="center", va="top")
    ax.text(198, 6, "bed", fontsize=L.SMALL, color=INK2, va="bottom", ha="right")
    targets = np.array([-14.0, 2.0, 18.0, 31.0])
    head_parts = [np.array([[-90, 298], [30, 298], [30, 367], [-90, 367]], float),          # lens
                  np.array([[-131, 367], [25, 367], [25, 527], [-131, 527]], float)]        # scan head
    dyn = Dyn()
    T = lambda p, k=0: cue(sid, p, k)  # noqa: E731
    tb0, tb1 = T("turns") - 0.2, T("meets") + 0.2
    tr0, tr1 = T("shim") - 0.95, T("shim") - 0.25
    ts0, ts1 = T("shim"), T("seat") + 0.4
    tm0, tm1 = T("slide") - 0.2, T("plate") - 0.1
    t_fan = T("fan") - 0.2
    t_r1, t_r2, t_r3 = T("meets"), T("three", 1), T("plate")

    def state(t):
        if t < tr1:
            return tau * (ease(t, tb0, tb1) - ease(t, tr0, tr1)), np.array([-30.0, 0.0]), 0.0
        slide = -shift * EX * ease(t, tm0, tm1)
        return tau * ease(t, ts0, ts1), np.array([-30.0, flange]), slide

    def xf(pts, ang, piv, slide):
        c, s = math.cos(ang), math.sin(ang)
        rot = np.array([[c, -s], [s, c]])             # positive angle: the top swings toward -y (the right way)
        return (pts - piv) @ rot.T + piv + [slide, 0.0]

    def update(t):
        dyn.clear()
        ang, piv, slide = state(t)
        for k, part in enumerate(head_parts):
            dyn.add(ax.add_patch(Polygon(xf(part, ang, piv, slide), closed=True, fc=L.GLASS if k == 0 else "#eef0f3",
                                         ec=L.DARK, lw=1.6, zorder=2)))
        axis = xf(np.array([[-30.0, 545.0], [-30.0, -40.0]]), ang, piv, slide)
        dirv = unit(axis[1] - axis[0])
        foot = axis[0] + dirv * (0 - axis[0][1]) / dirv[1]
        dyn.add(ax.plot([axis[0][0], foot[0]], [axis[0][1], foot[1]], color=INK2, lw=1.6, ls=(0, (6, 4)),
                        zorder=3)[0])
        dyn.add(ax.plot([foot[0]], [0], marker="o", ms=10, color=INK, zorder=6)[0])
        apex = xf(np.array([[-30.0, F_K]]), ang, piv, slide)[0]
        lens_bot = xf(np.array([[-30.0, 298.0]]), ang, piv, slide)[0]
        for y in targets:
            q = np.array([y, 0.0])
            v = unit(q - apex)
            tt = (lens_bot[1] - apex[1]) / v[1]
            e = apex + v * tt
            dyn.add(ax.plot([apex[0], e[0]], [apex[1], e[1]], color=ORANGE, lw=1.4, ls=(0, (3, 3)), alpha=0.7,
                            zorder=3)[0])
            dyn.add(ax.plot([e[0], y], [e[1], 0], color=ORANGE, lw=2.6, zorder=4)[0])
        seat = xf(np.array([[-30.0, flange]]), ang, piv, slide)[0]
        dyn.add(ax.plot(*seat, marker="o", ms=11, color=INK, mec="white", mew=1.5, zorder=7)[0])
        at_seat = piv[1] > 1 and tb0 - 0.6 <= t < tm0
        dyn.add(ax.text(seat[0] + 75, seat[1] + 22, ("pivot: " if at_seat else "") + f"seat, {flange:.0f} mm up",
                        fontsize=L.SMALL, color=INK, va="bottom", zorder=7))
        dyn.add(ax.plot([seat[0] + 4, seat[0] + 72], [seat[1] + 3, seat[1] + 30], color=INK, lw=1.2, zorder=7)[0])
        if tb0 - 0.6 <= t < tm0:
            pv_now = piv
            dyn.add(ax.add_patch(Circle(tuple(pv_now), 9, fc="none", ec=INK, lw=3.5, zorder=8)))
            if not at_seat:
                dyn.add(ax.text(pv_now[0] - 16, pv_now[1] + 14, "pivot", fontsize=L.SMALL, color=INK, ha="right",
                                va="bottom", zorder=8))
        if t >= t_fan:
            dyn.add(ax.plot(*apex, marker="o", ms=9, color=ORANGE, zorder=7)[0])
            dyn.add(ax.text(75, 262, "beams fan out\nfrom about here", fontsize=L.SMALL, color=INK, ha="left",
                            va="center", linespacing=1.1, zorder=7))
            dyn.add(ax.plot([71, apex[0] + 6], [268, apex[1] - 4], color=INK, lw=1.2, zorder=7)[0])
        if t >= ts1 - 0.3 and t < tm1 + 0.4:
            a = ease(t, ts1 - 0.3, ts1 + 0.2) * (1 - ease(t, tm1, tm1 + 0.4))
            dyn.add(ax.text(foot[0] - 30, 18, "axis lands 6 mm\nnearer the plate", fontsize=L.SMALL, color=INK,
                            va="bottom", ha="right", alpha=a, linespacing=1.1))
        for (tr, lab, val, y) in ((t_r1, "Turned about the bed", f"{w_bed:.1f} W", 0.76),
                                  (t_r2, "About its seat (a shim alone)", f"{w_seat:.1f} W", 0.52),
                                  (t_r3, "Shim, head moved back 6 mm", f"{w_bed:.1f} W", 0.28)):
            b = ease(t, tr - 0.1, tr + 0.25)
            if b > 0:
                for art in block(fig, 0.62, y, lab, val, b, big=46):
                    dyn.add(art)
        b = ease(t, t_r1 - 0.1, t_r1 + 0.25)
        if b > 0:
            dyn.add(fig.text(0.62, 0.845, "Into the fiber core at 1°", fontsize=L.SMALL, color=INK2, va="center",
                             alpha=b))

    return run(sid, fig, update, path)


ANIMS = {"tilt": a_tilt, "pool": a_pool, "keyhole": a_keyhole, "ladder": a_ladder, "pivot": a_pivot}


def main(args):
    names = [a for a in args if a in ANIMS] or list(ANIMS)
    if "--at" in args:
        PREVIEW.extend(float(v) for v in args[args.index("--at") + 1].split(","))
        (L.SCR / "preview").mkdir(parents=True, exist_ok=True)
    for n in names:
        ANIMS[n](CLIPS / f"{n}.mp4")


if __name__ == "__main__":
    main(sys.argv[1:])
