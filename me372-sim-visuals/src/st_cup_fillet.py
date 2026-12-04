"""st_cup_fillet: collection-cup floor corner, sharp (87 MPa) vs R6 fillet (61 MPa).

Committed numbers (PR 302, head 05ee31b, atomizer-collection-cup/):
  README.md "How B got here", item 1: a sharp welded floor corner reached 87 MPa (0.82 of
  yield) with 816 g of hot shot; the turned end cap with an R6 inside corner brought it to 61 MPa.
  analysis/out/structural_summary.md, B_hot_60s: 60.8 MPa at (r 31.8, z -244.0) mm.
Geometry (params.py, option B): 3 in tube OD 76.2 x 1.65 wall, 8 mm floor, R6 inside corner.
The section is a schematic close-up of the corner; the frames between sharp and R6 are a
morph between the two committed FEA results, not computed.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from matplotlib.patches import Polygon, Circle
from matplotlib.colors import to_rgb

RI, WALL, FLOOR, ZB = 36.45, 1.65, 8.0, -250.0   # mm
ZF = ZB + FLOOR                                   # top of the floor, -242
S_SHARP, S_R6, R_MAX = 87.0, 61.0, 6.0

H0, M1, H1, M2 = 36, 36, 60, 24
NF = H0 + M1 + H1 + M2                            # 156 frames = 6.5 s


def frac(i):
    """0 = sharp, 1 = R6."""
    if i < H0:
        return 0.0
    if i < H0 + M1:
        x = (i - H0) / (M1 - 1); return 0.5 - 0.5 * np.cos(np.pi * x)
    if i < H0 + M1 + H1:
        return 1.0
    x = (i - H0 - M1 - H1) / (M2 - 1); return 0.5 + 0.5 * np.cos(np.pi * x)


def section(R):
    """Material outline of the corner close-up (r, z), inside corner radius R."""
    pts = [(16.0, ZB), (RI + WALL, ZB), (RI + WALL, -224.0), (RI, -224.0)]
    if R < 1e-3:
        pts += [(RI, ZF)]
    else:
        cx, cz = RI - R, ZF + R
        th = np.linspace(0, -np.pi / 2, 30)
        pts += [(cx + R * np.cos(t), cz + R * np.sin(t)) for t in th]
    pts += [(16.0, ZF)]
    return np.array(pts)


def hot_spot(R):
    if R < 1e-3:
        return RI, ZF
    t = -np.pi / 4
    return RI - R + R * np.cos(t), ZF + R + R * np.sin(t)


def mix(a, b, f):
    a, b = np.array(to_rgb(a)), np.array(to_rgb(b)); return tuple(a + (b - a) * f)


fig = new_fig()
ax = fig.add_axes([0.03, 0.05, 0.55, TOP - 0.08]); ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(14, 46); ax.set_ylim(-254, -222)
body = Polygon(section(0.0), closed=True, fc="#d5d9de", ec="#1d1d1f", lw=4, zorder=2)
ax.add_patch(body)
glows = [ax.add_patch(Circle((RI, ZF), 1.0, fc=BAD, ec="none", alpha=a, zorder=3))
         for a in (0.18, 0.3, 0.55)]
ax.text(22, ZB + FLOOR / 2, "floor", ha="center", va="center", fontsize=40, color="#1d1d1f")
ax.text(RI + WALL + 0.8, -228, "wall", ha="left", va="center", fontsize=40, color="#1d1d1f")
rlab = ax.text(27.5, -233, "", ha="center", va="center", fontsize=56, fontweight="bold")

bx = fig.add_axes([0.62, 0.14, 0.13, TOP - 0.24])
bx.set_xlim(-0.6, 0.6); bx.set_ylim(0, 100)
bx.set_xticks([]); bx.set_yticks([0, 50, 100])
bx.spines["bottom"].set_visible(True)
bx.set_ylabel("peak σ (MPa)")
for v, c in ((S_SHARP, BAD), (S_R6, GOOD)):
    bx.axhline(v, color=c, lw=3, ls="--", zorder=1)
bar = bx.bar([0], [S_SHARP], width=0.7, color=BAD, zorder=2)[0]
vlab = fig.text(0.765, 0.5, "", ha="left", va="center", fontsize=60, fontweight="bold")


def update(i):
    f = frac(i)
    R = R_MAX * f
    body.set_xy(section(R))
    col = mix(BAD, GOOD, f)
    x, z = hot_spot(R)
    size = 4.5 - 1.5 * f
    for g, k in zip(glows, (1.0, 0.65, 0.35)):
        g.center = (x, z); g.set_radius(size * k); g.set_facecolor(col)
    s = S_SHARP + (S_R6 - S_SHARP) * f
    bar.set_height(s); bar.set_color(col)
    if f == 0.0:
        rlab.set_text("sharp"); rlab.set_color(BAD)
        vlab.set_text("87 MPa"); vlab.set_color(BAD)
    elif f == 1.0:
        rlab.set_text("R6"); rlab.set_color(GOOD)
        vlab.set_text("61 MPa"); vlab.set_color(GOOD)
    else:
        rlab.set_text(""); vlab.set_text("")
    vlab.set_y(0.14 + (TOP - 0.24) * s / 100)
    return []


if __name__ == "__main__":
    update(0)
    fig.savefig("/tmp/st_cup_fillet_a.png", dpi=DPI)
    update(H0 + M1 + 5)
    fig.savefig("/tmp/st_cup_fillet_b.png", dpi=DPI); print("posters /tmp/st_cup_fillet_[ab].png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "st_cup_fillet")
