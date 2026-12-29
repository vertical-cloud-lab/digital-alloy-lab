"""Where to put the calipers on the machine's KF clamp: item 5 on the twist collar's measuring sheet (Dec 24), item 8 on
the catalog cup's (Dec 29). One image for the person at the machine.

    python robot/kf_clamp_guide.py      # writes robot/out/img/kf_clamp_guide.png

The clamp is drawn as a generic hinged KF-50 wing-nut clamp, 93 mm across and 22 mm wide (params.KF50 draws 22;
the vendors' range is 16-26.4, bom/vendor_dims.json). The cone's neck and side port are the 2026-12-04 measurements
(params.CONE_KF, params.CONE_SIDE_PORT). It's a schematic: the machine's own clamp may look different, which is why
it's being measured. Needs only numpy and matplotlib.
"""

import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402

OUT = HERE / "out" / "img" / "kf_clamp_guide.png"
plt.rcParams.update({"font.family": "DejaVu Sans"})
RED = "#c0392b"
BLUE = "#1f5fa8"
INK = "#222222"
AL = np.array([0.80, 0.82, 0.85])          # the clamp, aluminum
HIL = np.array([0.95, 0.72, 0.30])         # the clamp, highlighted in the machine view
STEEL = np.array([0.70, 0.72, 0.75])       # cone, port and cup
NUT = np.array([0.62, 0.64, 0.68])

# ------------------------------------------------------------------------------------------------ sizes (mm)
G = P.CONE_KF.ring_thk / 2                 # 2.0: each sealing face sits this far from the joint's mid-plane (z = 0)
W = P.KF50.clamp_w                         # 22: the clamp's width, as the CAD draws it
R_O = 46.5                                 # the band's outside radius (93 across; vendors 82-94)
R_I = 32.0                                 # its lips' inside radius (McMaster's groove: 62 across)
PIN = 1.2                                  # the hinge pin's ends stand this far proud of the band
R_NECK = P.CONE_KF.tube_od / 2             # 27.6: the cone's neck above its flange
SP = P.CONE_SIDE_PORT                      # side port: 15.6 OD, underside 12.4 above the sealing face, to r 48.3
Z_PORT = G + SP["z_under"] + SP["od"] / 2  # the port's axis above the mid-plane
TH_HINGE, TH_LATCH = 0.0, 180.0            # the hinge under the side port; the wing nut opposite, away from it


# --------------------------------------------------------------------------------------------- tiny 3-D kit
def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _cyl_axes(u):
    u = _unit(u)
    a = np.array([0, 0, 1.0]) if abs(u[2]) < 0.9 else np.array([1.0, 0, 0])
    e1 = _unit(np.cross(u, a))
    return u, e1, np.cross(u, e1)


def ring_sector(r_in, r_out, z0, z1, a0, a1, color, n=None):
    """An annular sector (degrees a0 -> a1): outside, inside, top, bottom and the two end faces."""
    n = n or max(3, int(abs(a1 - a0) / 3))
    a = np.radians(np.linspace(a0, a1, n + 1))
    c, s = np.cos(a), np.sin(a)
    f = []
    for i in range(n):
        am = 0.5 * (a[i] + a[i + 1])
        rad = np.array([math.cos(am), math.sin(am), 0])
        o = [(r_out * c[j], r_out * s[j], z) for j, z in ((i, z0), (i + 1, z0), (i + 1, z1), (i, z1))]
        f.append((np.array(o), rad, color))
        q = [(r_in * c[j], r_in * s[j], z) for j, z in ((i, z0), (i, z1), (i + 1, z1), (i + 1, z0))]
        f.append((np.array(q), -rad, color))
        t = [(r_in * c[i], r_in * s[i], z1), (r_out * c[i], r_out * s[i], z1),
             (r_out * c[i + 1], r_out * s[i + 1], z1), (r_in * c[i + 1], r_in * s[i + 1], z1)]
        f.append((np.array(t), np.array([0, 0, 1.0]), color))
        b = [(x, y, z0) for x, y, _ in t]
        f.append((np.array(b), np.array([0, 0, -1.0]), color))
    for j, sgn in ((0, -1), (n, 1)):
        tng = np.array([-s[j], c[j], 0]) * sgn
        e = [(r_in * c[j], r_in * s[j], z0), (r_out * c[j], r_out * s[j], z0), (r_out * c[j], r_out * s[j], z1),
             (r_in * c[j], r_in * s[j], z1)]
        f.append((np.array(e), tng, color))
    return f


def cylinder(c0, u, r, length, color, n=36, caps=True, r1=None):
    """A cylinder (or a cone frustum, if r1 is given) from c0 along u."""
    u, e1, e2 = _cyl_axes(u)
    r1 = r if r1 is None else r1
    c0 = np.asarray(c0, float)
    c1 = c0 + u * length
    a = np.linspace(0, 2 * np.pi, n + 1)
    ring0 = [c0 + r * (math.cos(t) * e1 + math.sin(t) * e2) for t in a]
    ring1 = [c1 + r1 * (math.cos(t) * e1 + math.sin(t) * e2) for t in a]
    slope = (r - r1) / length
    f = []
    for i in range(n):
        tm = 0.5 * (a[i] + a[i + 1])
        nrm = _unit(math.cos(tm) * e1 + math.sin(tm) * e2 + slope * u)
        f.append((np.array([ring0[i], ring0[i + 1], ring1[i + 1], ring1[i]]), nrm, color))
    if caps:
        f.append((np.array(ring0[:-1][::-1]), -u, color))
        f.append((np.array(ring1[:-1]), u, color))
    return f


def box(center, axes, half, color):
    """A box: center, three unit axes, three half-sizes."""
    c = np.asarray(center, float)
    ex, ey, ez = (np.asarray(a, float) for a in axes)
    hx, hy, hz = half
    f = []
    for ax_, h, o1, h1, o2, h2 in ((ex, hx, ey, hy, ez, hz), (ey, hy, ez, hz, ex, hx), (ez, hz, ex, hx, ey, hy)):
        for sgn in (1, -1):
            fc = c + sgn * ax_ * h
            pts = [fc - o1 * h1 - o2 * h2, fc + o1 * h1 - o2 * h2, fc + o1 * h1 + o2 * h2, fc - o1 * h1 + o2 * h2]
            if sgn < 0:
                pts = pts[::-1]
            f.append((np.array(pts), sgn * ax_, color))
    return f


class View:
    def __init__(self, az, el):
        a, e = math.radians(az), math.radians(el)
        self.d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])   # toward the eye
        self.r = _unit(np.cross([0, 0, 1.0], self.d))
        self.u = np.cross(self.d, self.r)
        self.light = _unit(0.35 * self.r + 0.75 * self.u + 0.8 * self.d)

    def p(self, xyz):
        xyz = np.asarray(xyz, float)
        return np.array([xyz @ self.r, xyz @ self.u])

    def draw(self, ax, faces, zorder=2):
        polys, cols, depth = [], [], []
        for pts, nrm, col in faces:
            nrm = _unit(nrm)
            if nrm @ self.d <= 1e-6:
                continue
            lam = 0.42 + 0.58 * max(0.0, nrm @ self.light)
            spec = max(0.0, _unit(self.light + self.d) @ nrm) ** 24 * 0.25
            polys.append(np.c_[pts @ self.r, pts @ self.u])
            cols.append(np.clip(np.asarray(col) * lam + spec, 0, 1))
            depth.append(float(np.mean(pts @ self.d)))
        order = np.argsort(depth)
        pc = PolyCollection([polys[i] for i in order], facecolors=[cols[i] for i in order],
                            edgecolors=[cols[i] * 0.97 for i in order], linewidths=0.35, zorder=zorder)
        ax.add_collection(pc)


def pol(r, th_deg, z):
    t = math.radians(th_deg)
    return np.array([r * math.cos(t), r * math.sin(t), z])


# ------------------------------------------------------------------------------------------------ the clamp
def clamp(color, wings_vertical=True):
    """A generic hinged KF wing-nut clamp around z = 0: two half bands, the hinge, the ears, the bolt, the wing nut."""
    w = W / 2
    f = []
    gap = 4.0
    f += ring_sector(R_I, R_O, -w, w, TH_HINGE + gap, TH_LATCH - gap, color)
    f += ring_sector(R_I, R_O, -w, w, TH_LATCH + gap, TH_HINGE + 360 - gap, color)
    # hinge: a boss on the band with the pin's ends standing proud top and bottom
    hc = pol(R_O - 1.5, TH_HINGE, -w)
    f += cylinder(hc, (0, 0, 1), 6.0, W, color * 0.97)
    f += cylinder(hc + (0, 0, -PIN), (0, 0, 1), 2.6, PIN, NUT)
    f += cylinder(hc + (0, 0, W), (0, 0, 1), 2.6, PIN, NUT)
    # ears at the latch, a swing bolt through them (tangential), the wing nut on its end
    t = math.radians(TH_LATCH)
    rad, tng = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
    base = rad * (R_O + 5.0)
    for side in (-1, 1):
        f += box(base + tng * side * 7.0, (rad, tng, (0, 0, 1)), (8.5, 4.0, 0.42 * W), color * 0.97)
    bolt0 = rad * (R_O + 6.5) - tng * 14.0
    f += cylinder(bolt0, tng, 3.0, 40.0, NUT)
    hub0 = rad * (R_O + 6.5) + tng * 11.5
    f += cylinder(hub0, tng, 5.0, 6.0, NUT)
    wing_dir = np.array([0, 0, 1.0]) if wings_vertical else rad
    for sgn in (1, -1):
        cen = hub0 + tng * 3.0 + wing_dir * sgn * 9.5
        f += box(cen, (tng, wing_dir, np.cross(tng, wing_dir)), (2.6, 5.5, 1.3), NUT)
    return f, dict(rad=rad, tng=tng, hub=hub0 + tng * 3.0, wing_top=hub0 + tng * 3.0 + wing_dir * 15.0,
                   wing_bot=hub0 + tng * 3.0 - wing_dir * 15.0)


def machine():
    """The cone's neck and side port above the clamp, and the top of the cup below it (schematic)."""
    f = []
    f += cylinder((0, 0, G + 3.0), (0, 0, 1), R_NECK, 38.0, STEEL, caps=False)
    f += cylinder((0, 0, G + 41.0), (0, 0, 1), R_NECK, 30.0, STEEL, caps=False, r1=62.0)
    f += cylinder((0, 0, G), (0, 0, 1), 37.9, 3.0, STEEL, caps=True, r1=33.0)          # the cone's flange, above
    f += cylinder(pol(R_NECK - 4.0, SP["angle_deg"], Z_PORT), pol(1, SP["angle_deg"], 0), SP["od"] / 2,
                  SP["r_end"] - R_NECK + 4.0, STEEL * 0.98, n=28)
    f += cylinder((0, 0, -G - 3.0), (0, 0, 1), 37.9, 3.0, STEEL, caps=True)             # the cup's flange, below
    f += cylinder((0, 0, -G - 40.0), (0, 0, 1), 25.4, 37.0, STEEL, caps=False)
    f += cylinder((0, 0, -G - 70.0), (0, 0, 1), 38.0, 30.0, STEEL, caps=False, r1=25.4)
    return f


# ---------------------------------------------------------------------------------------------- 2-D overlay
def dim_v(ax, p0, p1, x, label, side="left", color=RED, fs=12.5, sub=None):
    """A vertical dimension at screen x between the heights of p0 and p1, with extension lines."""
    for p in (p0, p1):
        ax.plot([p[0], x], [p[1], p[1]], color=color, lw=0.9, zorder=9)
    ax.add_patch(FancyArrowPatch((x, p0[1]), (x, p1[1]), arrowstyle="<|-|>", mutation_scale=13, lw=1.6,
                                 color=color, shrinkA=0, shrinkB=0, zorder=10))
    ym = 0.5 * (p0[1] + p1[1])
    ha = "right" if side == "left" else "left"
    dx = -3.0 if side == "left" else 3.0
    ax.text(x + dx, ym, label, color="white", fontsize=fs, fontweight="bold", ha=ha, va="center", zorder=11,
            bbox=dict(boxstyle="round,pad=0.3", fc=color, ec="none"))
    if sub:
        ax.text(x + dx, ym - 10.5, sub, color=color, fontsize=fs - 3, ha=ha, va="top", zorder=11)


def calipers(ax, top, bot, x_tip, x_beam, zorder=12):
    """Outside jaws closed on a height: the upper jaw's lower edge at top[1], the lower jaw's upper edge at bot[1].
    The beam stands at x_beam; the jaws reach to x_tip (screen units)."""
    col, edge = "#b4bcc6", "#3b4148"
    s = np.sign(x_tip - x_beam)
    jaw_h, beam_w = 6.0, 9.0
    y_t, y_b = top[1], bot[1]
    up = [(x_beam, y_t), (x_tip, y_t), (x_tip - s * 4.0, y_t + jaw_h * 0.55), (x_beam, y_t + jaw_h)]
    lo = [(x_beam, y_b), (x_tip, y_b), (x_tip - s * 4.0, y_b - jaw_h * 0.55), (x_beam, y_b - jaw_h)]
    for poly in (up, lo):
        ax.add_patch(Polygon(poly, closed=True, fc=col, ec=edge, lw=0.9, alpha=0.95, zorder=zorder))
    xb0, xb1 = sorted((x_beam, x_beam + s * beam_w))
    ax.add_patch(Polygon([(xb0, y_b - 30), (xb1, y_b - 30), (xb1, y_t + 34), (xb0, y_t + 34)], closed=True,
                         fc="#d5dae0", ec=edge, lw=0.9, zorder=zorder - 0.5))
    xin = x_beam + s * beam_w
    for k, yy in enumerate(np.arange(y_b - 28, y_t + 32, 2.5)):
        ax.plot([xin, xin - s * (3.2 if k % 4 == 0 else 1.8)], [yy, yy], color=edge, lw=0.5, zorder=zorder - 0.4)
    # the sliding head with its display
    hx0, hx1 = sorted((x_beam - s * 3.0, x_beam + s * (beam_w + 3.0)))
    ax.add_patch(Polygon([(hx0, y_t + jaw_h), (hx1, y_t + jaw_h), (hx1, y_t + jaw_h + 18), (hx0, y_t + jaw_h + 18)],
                         closed=True, fc="#2f3540", ec=edge, lw=0.9, zorder=zorder + 0.2))
    ax.text(0.5 * (hx0 + hx1), y_t + jaw_h + 9, "mm", color="#9fe0a0", fontsize=7.5, ha="center", va="center",
            family="DejaVu Sans Mono", zorder=zorder + 0.3)


def title(fig, pos, n, text, sub):
    x, y = pos.x0 + 0.004, pos.y1 + 0.004
    if n:
        fig.text(x, y, f" {n} ", fontsize=16, fontweight="bold", color="white", va="top", ha="left",
                 bbox=dict(boxstyle="round,pad=0.25", fc=RED, ec="none"))
        x += 0.032
    fig.text(x, y, text, fontsize=15.5, fontweight="bold", color=INK, va="top", ha="left")
    fig.text(pos.x0 + 0.004, y - 0.038, sub, fontsize=11.2, color="#444", va="top", ha="left", linespacing=1.35)


# ---------------------------------------------------------------------------------------------------- panels
def panel_machine(ax):
    v = View(az=-62, el=14)
    cf, info = clamp(HIL, wings_vertical=True)
    v.draw(ax, machine() + cf)
    w = W / 2

    def lab(xy3, txt, dxy, ha="left", color=INK, fs=11.5, weight="normal"):
        p = v.p(xy3)
        ax.annotate(txt, p, p + np.array(dxy), fontsize=fs, color=color, ha=ha, va="center", zorder=12,
                    fontweight=weight, arrowprops=dict(arrowstyle="-", color=color, lw=0.8))
    lab(pol(R_NECK + 22, 200, 58), "cone", (-34, 4), ha="right")
    lab(pol(SP["r_end"] - 2, SP["angle_deg"], Z_PORT + SP["od"] / 2), "side port (closed)", (16, 20))
    lab(pol(R_O, -75, -4), "KF clamp: this one", (52, -36), color="#9a5b00", fs=13.5, weight="bold")
    lab(pol(R_O + 4, TH_HINGE, -w), "hinge", (24, -14))
    lab(info["wing_bot"], "wing nut", (-24, -20), ha="right")
    lab(pol(25.4, -100, -G - 25), "cup", (-46, -22), ha="right")
    # the side port's height over the sealing face, at the hinge
    face = v.p(pol(R_O + 9, TH_HINGE, G))
    port = v.p(pol(R_O - 3, SP["angle_deg"], G + SP["z_under"]))
    x = face[0] + 40
    ax.plot([face[0] - 16, x], [face[1], face[1]], color=BLUE, lw=1.0, ls=(0, (4, 2)), zorder=9)
    ax.plot([port[0], x], [port[1], port[1]], color=BLUE, lw=1.0, zorder=9)
    ax.add_patch(FancyArrowPatch((x, face[1]), (x, port[1]), arrowstyle="<|-|>", mutation_scale=11, lw=1.3,
                                 color=BLUE, shrinkA=0, shrinkB=0, zorder=10))
    ax.text(x + 4, 0.5 * (face[1] + port[1]), "12.4 ± 3 mm, from the sealing\nface (inside the clamp) to\nthe "
            "side port's underside", color=BLUE, fontsize=10.5, ha="left", va="center", zorder=11, linespacing=1.15)
    ax.set_xlim(-112, 168)
    ax.set_ylim(-92, 118)


def panel_hinge(ax):
    v = View(az=-28, el=16)
    cf, _ = clamp(AL, wings_vertical=False)
    v.draw(ax, cf)
    w = W / 2
    top = v.p(pol(R_O + 1.0, TH_HINGE, w + PIN))
    bot = v.p(pol(R_O + 1.0, TH_HINGE, -w - PIN))
    tip = v.p(pol(R_O - 9.0, TH_HINGE, 0))[0]
    calipers(ax, top, bot, x_tip=tip, x_beam=top[0] + 34)
    dim_v(ax, (top[0] - 5, top[1]), (bot[0] - 5, bot[1]), top[0] - 26, "width at the hinge", side="left",
          sub="top of the pin to its bottom")
    p = v.p(pol(R_O + 4.5, TH_HINGE, 0))
    ax.annotate("hinge", p, p + np.array([9, -1]), fontsize=11.5, color=INK, ha="left", va="center", zorder=12,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    # not the diameter
    a, b = v.p(pol(R_O, 62 + 180, w + 0.5)), v.p(pol(R_O, 62, w + 0.5))
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>", mutation_scale=10, lw=1.1, color="#777", ls="--",
                                 shrinkA=0, shrinkB=0, zorder=13))
    m = 0.5 * (a + b)
    for dx in (-1, 1):
        ax.plot([m[0] - 4.5, m[0] + 4.5], [m[1] - 4.5 * dx, m[1] + 4.5 * dx], color=RED, lw=2.6, zorder=13)
    ax.text(m[0], m[1] + 6, "not this: the diameter", color="#555", fontsize=10.5, ha="center", va="bottom",
            zorder=13, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
    ax.set_xlim(-82, 108)
    ax.set_ylim(-62, 56)


def panel_nut(ax):
    v = View(az=202, el=16)
    cf, info = clamp(AL, wings_vertical=True)
    v.draw(ax, cf)
    top, bot = v.p(info["wing_top"]), v.p(info["wing_bot"])
    tip = v.p(info["hub"] - info["rad"] * 6.0)[0]
    calipers(ax, top, bot, x_tip=tip - 8, x_beam=top[0] + 38)
    dim_v(ax, (top[0] - 6, top[1]), (bot[0] - 6, bot[1]), top[0] - 46, "width at the wing nut", side="left",
          sub="the widest part at that end:\nhere the wings, which stick\nout past the ears")
    rad, tng = info["rad"], info["tng"]
    box_ = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85)

    def lab(xy3, txt, dxy, ha="left"):
        p = v.p(xy3)
        ax.annotate(txt, p, p + np.array(dxy), fontsize=11.5, color=INK, ha=ha, va="center", zorder=13, bbox=box_,
                    arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
    lab(info["wing_top"] + np.array([0, 0, -3.0]), "wing nut", (8, 13))
    lab(rad * (R_O + 13.0) - tng * 7.0 + np.array([0, 0, 0.42 * W]), "ears", (-8, 17), ha="right")
    lab(rad * (R_O + 6.5) - tng * 13.5, "bolt", (-3, -21), ha="right")
    c = v.p(info["hub"])
    ax.set_xlim(c[0] - 122, c[0] + 64)
    ax.set_ylim(c[1] - 60, c[1] + 50)


def card(ax):
    import textwrap
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.0, 0.0), 1.0, 1.0, boxstyle="round,pad=0.0,rounding_size=0.03",
                                transform=ax.transAxes, fc="#fbf7ee", ec="#c9b98f", lw=1.2))

    def put(txt, x, y, fs, **kw):
        ax.annotate(txt, xy=(x, 1.0), xycoords="axes fraction", xytext=(0, -y), textcoords="offset points",
                    va="top", fontsize=fs, **kw)
        return y + (txt.count("\n") + 1) * fs * 1.42

    y = put("Write down: calipers, outside jaws, to 0.1 mm", 0.045, 16, 13.5, fontweight="bold", color=INK) + 6
    rows = [("Stamp", "Look all the way around: both halves, the hinge and the wing nut. Write exactly what's there "
             "(KF50, NW50, DN50, QF50, a maker, a part number, AL or SS), or \"none\". Photograph it.", "______"),
            ("Width at the hinge", "Up and down, from the top of the pin to its bottom.", "______ mm"),
            ("Width at the wing nut", "Up and down, across the widest part at that end.", "______ mm")]
    for i, (h, body, blank) in enumerate(rows, 1):
        put(f"{i}", 0.045, y, 12.5, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.22", fc=RED, ec="none"))
        put(h, 0.11, y, 12.5, fontweight="bold", color=INK)
        put(blank, 0.70, y, 12.5, color=INK)
        y = put(textwrap.fill(body, 60), 0.11, y + 19, 11.0, color="#333", linespacing=1.3) + 7
    y += 4
    notes = ["\"Width\" is along the cone's axis, straight up and down, not across the ring. The sheet's \"CAD now\" "
             "value, 26.4 mm, is the widest catalog KF-50 clamp the design was checked against.",
             "Measure in place if the jaws fit. If they don't, wait until the cup is off: don't open the clamp while the "
             "cup hangs on it (it holds the whole cup, about 6 kg).",
             "Film or photograph each reading with the jaws on the clamp."]
    for n in notes:
        put("•", 0.045, y, 11.0, color="#444")
        y = put(textwrap.fill(n, 66), 0.075, y, 11.0, color="#444", linespacing=1.3) + 5


def main():
    fig = plt.figure(figsize=(15.0, 11.2), dpi=120)
    fig.text(0.02, 0.975, "The KF clamp: item 5 on the Dec 24 sheet, item 8 on the current one", fontsize=20,
             fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.937, "Calipers on the clamp that holds the cup to the cone. Two widths, both measured up and "
             "down, and the stamp. Schematic: the machine's clamp may look different.", fontsize=12.5, color="#444",
             va="top")
    gs = fig.add_gridspec(2, 2, left=0.02, right=0.98, top=0.90, bottom=0.04, hspace=0.10, wspace=0.05,
                          height_ratios=[1.0, 0.92], width_ratios=[1.18, 1.0])
    axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])]
    for a in (axs[0], axs[2], axs[3]):
        a.set_aspect("equal")
        a.axis("off")
    panel_machine(axs[0])
    card(axs[1])
    panel_hinge(axs[2])
    panel_nut(axs[3])
    title(fig, gs[0, 0].get_position(fig), None, "Which clamp", "The top clamp, right under the cone's flange. Its wing "
          "nut goes away from the side\nport, which puts the hinge under the port: the hinge's top has to stay below it.")
    title(fig, gs[1, 0].get_position(fig), "2", "Width at the hinge", "Jaws on the top and bottom of the hinge, the "
          "pin's ends included.")
    title(fig, gs[1, 1].get_position(fig), "3", "Width at the wing nut", "Jaws across the ears where the bolt goes "
          "through, or across\nthe wing nut if it reaches higher or lower.")
    fig.text(0.98, 0.012, "robot/kf_clamp_guide.py · a generic KF-50 wing-nut clamp, 93 mm across, 22 mm wide · "
             "neck and side port as measured 2026-12-04", fontsize=9, color="#777", ha="right", va="bottom")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=120, facecolor="white")
    plt.close(fig)
    print("wrote", OUT.relative_to(HERE.parent))


if __name__ == "__main__":
    main()
