"""st_vacuum: the chamber's laser window under full vacuum, Roark hand calc vs FEA.

Committed numbers (PR 294, 555a01d, desktop-lpbf/analysis/out/fea/fea.json case "7"):
  window D50.8 x 8 mm UV fused silica, 0.1013 MPa, simply supported on D48 (O-ring)
  FEA (CalculiX C3D10, 16,253 nodes): max principal 1.176 MPa, max displacement 0.736 um
  Roark simply supported plate (roark_ss): 1.081 MPa
The Roark centre sag is computed here from the same formula family:
  y = 3 (1 - nu)(5 + nu) q a^4 / (16 E t^3), E = 72.7 GPa, nu = 0.16 (Corning 7980)
The bowing shape is the Kirchhoff plate solution, magnified; stresses and sag scale
linearly with pressure (linear static analysis), so the counters are p/101.3 kPa x the
full-vacuum values.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from matplotlib.patches import Polygon, FancyArrow

Q, A_R, T, R_OUT = 0.101325, 24.0, 8.0, 25.4       # MPa, mm
E, NU = 72700.0, 0.16
S_FEA, S_ROARK, U_FEA = 1.1762971245665215, 1.080631125, 0.7357879338238368
U_ROARK = 3 * (1 - NU) * (5 + NU) * Q * A_R**4 / (16 * E * T**3) * 1000   # um
print("Roark sag %.3f um, Roark sigma check %.4f MPa"
      % (U_ROARK, 3 * (3 + NU) * Q * A_R**2 / (8 * T**2)))
MAG = 8000.0

r = np.linspace(-R_OUT, R_OUT, 201)


def w_shape(rr):
    """Kirchhoff SS plate sag (um at full vacuum), straight overhang beyond the support."""
    a = A_R; ra = np.abs(rr)
    D = E * T**3 / (12 * (1 - NU**2))
    w = Q / (64 * D) * (a**2 - ra**2) * ((5 + NU) / (1 + NU) * a**2 - ra**2)
    slope = Q / (64 * D) * (-2 * a) * ((5 + NU) / (1 + NU) * a**2 - a**2)
    w = np.where(ra <= a, w, slope * (ra - a))
    return w * 1000.0                      # um


W = w_shape(r)

NUP, NHOLD, NDN, NZ = 96, 36, 24, 12
NF = NUP + NHOLD + NDN + NZ                # 168 frames = 7 s


def pfrac(i):
    if i < NUP:
        x = i / (NUP - 1); return 0.5 - 0.5 * np.cos(np.pi * x)
    if i < NUP + NHOLD:
        return 1.0
    if i < NUP + NHOLD + NDN:
        x = (i - NUP - NHOLD) / (NDN - 1); return 0.5 + 0.5 * np.cos(np.pi * x)
    return 0.0


fig = new_fig()
ax = fig.add_axes([0.02, 0.06, 0.56, TOP - 0.10]); ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(-31, 31); ax.set_ylim(-22, 22)
# supports (O-ring) under r = +-24
for xs in (-A_R, A_R):
    ax.add_patch(Polygon([[xs, -T / 2], [xs - 2.2, -T / 2 - 4], [xs + 2.2, -T / 2 - 4]],
                         closed=True, fc="#1d1d1f", ec="none", zorder=2))
ax.plot(r, np.full_like(r, T / 2), color="#bdbdbd", lw=3, ls="--", zorder=1)
ax.plot(r, np.full_like(r, -T / 2), color="#bdbdbd", lw=3, ls="--", zorder=1)
plate = Polygon(np.zeros((2 * len(r), 2)), closed=True, fc="#a9cbe8", ec=C[0], lw=4, zorder=3)
ax.add_patch(plate)
centre_dot, = ax.plot([], [], "o", ms=22, color=BAD, mec="white", mew=3, zorder=5)
arrow_x = np.linspace(-20, 20, 7)
arrows = []
ax.text(0, -19.5, "sag ×8000", ha="center", va="center", fontsize=36, color=NEUTRAL)
ptxt = ax.text(0, 19.0, "", ha="center", va="center", fontsize=54, fontweight="bold",
               color="#1d1d1f")

# counters panel
cx = fig.add_axes([0.60, 0.06, 0.39, TOP - 0.10]); cx.axis("off")
cx.set_xlim(0, 1); cx.set_ylim(0, 1)
cx.text(0.47, 0.88, "Roark", ha="center", fontsize=44, fontweight="bold", color=C[3])
cx.text(0.85, 0.88, "FEA", ha="center", fontsize=44, fontweight="bold", color=C[0])
cx.text(0.0, 0.62, "σ\nMPa", ha="left", va="center", fontsize=40, color="#1d1d1f")
cx.text(0.0, 0.28, "sag\nµm", ha="left", va="center", fontsize=40, color="#1d1d1f")
cx.plot([0.0, 1.0], [0.80, 0.80], color="#bdbdbd", lw=3)
cx.plot([0.0, 1.0], [0.45, 0.45], color="#bdbdbd", lw=3)
vals = [(0.47, 0.62, S_ROARK, C[3]), (0.85, 0.62, S_FEA, C[0]),
        (0.47, 0.28, U_ROARK, C[3]), (0.85, 0.28, U_FEA, C[0])]
vtxt = [cx.text(x, y, "", ha="center", va="center", fontsize=64, fontweight="bold", color=c)
        for x, y, _, c in vals]


def update(i):
    f = pfrac(i)
    z = W * f * MAG / 1000.0               # mm on the drawing
    top = np.c_[r, T / 2 - z]
    bot = np.c_[r[::-1], -T / 2 - z[::-1]]
    plate.set_xy(np.vstack([top, bot]))
    centre_dot.set_data([0], [-T / 2 - z[100]])
    for a in arrows:
        a.remove()
    arrows.clear()
    L = 9.0 * f
    if L > 0.4:
        for xa in arrow_x:
            zt = T / 2 - np.interp(xa, r, z)
            arrows.append(ax.add_patch(FancyArrow(
                xa, zt + 0.6 + L, 0, -L, width=0.55, head_width=2.0,
                head_length=min(2.0, L), length_includes_head=True,
                fc=NEUTRAL, ec="none", zorder=4)))
    ptxt.set_text(f"{101.3 * f:5.1f} kPa")
    for t, (_, _, v, _) in zip(vtxt, vals):
        t.set_text(f"{v * f:.2f}")
    return []


if __name__ == "__main__":
    update(NUP + 2)
    fig.savefig("/tmp/st_vacuum_check.png", dpi=DPI); print("poster /tmp/st_vacuum_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "st_vacuum")
