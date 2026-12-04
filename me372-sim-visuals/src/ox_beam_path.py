"""Optics: fibre -> collimator -> galvo -> f-theta lens -> spot, and how the collimator sets the spot.

Numbers: desktop-lpbf/analysis/out/optics/beam_path.json (PR 294, 555a01d), rows at the nominal
bare-fibre divergence (140 mrad full angle) and M^2 1.05 (IPG typ): fibre beam diameter 10.2 um,
collimated diameter D, spot diameter and Rayleigh range z_R for each collimator. Lens f = 160 mm
(Thorlabs FTH160-1064), lambda = 1070 nm. The envelope is the Gaussian-beam hand calc through those
inputs: w(z) = w0 sqrt(1 + (z/z_R)^2), w0 = M^2 lambda f / (pi D/2). Positions along the path are
schematic (not to scale) and the beam radius in the top panel is drawn on a log scale, mirrored.
"""
import json
import sys

sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *  # noqa: F401,F403
from matplotlib.patches import Ellipse, Rectangle

SRC = "/tmp/src/pr294/desktop-lpbf/analysis/out/optics/beam_path.json"
d = json.load(open(SRC))
LAM = d["inputs"]["lambda_nm"] * 1e-6          # mm
F = d["inputs"]["f_mm"]                         # 160 mm
M2 = 1.05
TH = 140.0
D_FIB_UM = d["fibre"]["mfd_um_from_divergence"]["140 mrad"]
rows = [c for c in d["collimators"] if c["theta_full_mrad"] == TH and c["M2"] == M2]


def row(prefix):
    return next(c for c in rows if c["collimator"].startswith(prefix))


OPTS = [("IPG 2.5 mm, drawn", row("IPG affixed 2.5")),
        ("+ 1.2× expander", row("IPG 2.5 mm + Sill")),
        ("Wavelength f 30", row("Wavelength COL")),
        ("IPG 5 mm", row("IPG standard, 5 mm")),
        ("IPG 7.5 mm", row("IPG standard, 7.5 mm"))]

WF = D_FIB_UM / 2 * 1e-3                        # mm, fibre-end beam radius
ZRF = np.pi * WF ** 2 / (M2 * LAM)
R0 = 1.5e-3                                     # mm, log-scale reference radius
X_COL, X_GAL, X_LENS, X_PLATE = 1.0, 2.0, 3.0, 4.55


def envelope(D):
    fc = D / (TH * 1e-3)
    wc = D / 2
    w0 = M2 * LAM * F / (np.pi * wc)
    zR = np.pi * w0 ** 2 / (M2 * LAM)
    # log-spaced path coordinate in the two focusing sections, so the cones draw straight
    u = np.linspace(0, 1, 500)
    z1 = ZRF * ((1 + fc / ZRF) ** u - 1)
    x1 = X_COL * u
    r1 = WF * np.sqrt(1 + (z1 / ZRF) ** 2)
    x2 = np.linspace(X_COL, X_LENS, 40)
    r2 = np.full_like(x2, wc)
    q = zR * ((1 + F / zR) ** (1 - u) - 1)          # distance before the focus, mm
    x3 = X_LENS + (X_PLATE - X_LENS) * u
    r3 = w0 * np.sqrt(1 + (q / zR) ** 2)
    x = np.concatenate([x1, x2, x3])
    r = np.concatenate([r1, r2, r3])
    return x, np.log10(r / R0), w0, zR


def fmt_mm(v):
    return f"{v:.2f} mm" if v < 1 else f"{v:.1f} mm"


# ---- timeline ---------------------------------------------------------------
TRAVEL, HOLD0, MOVE, HOLD, END = 60, 14, 10, 18, 12
seq = []                                        # (front_x, D, option index for labels)
D0 = OPTS[0][1]["D_mm"]
for j in range(TRAVEL):
    t = (j + 1) / TRAVEL
    seq.append((X_PLATE * t * t * (3 - 2 * t) + 1e-6, D0, 0))
seq += [(X_PLATE, D0, 0)] * HOLD0
for k in range(1, len(OPTS)):
    a, b = OPTS[k - 1][1]["D_mm"], OPTS[k][1]["D_mm"]
    for j in range(1, MOVE + 1):
        t = j / MOVE
        e = t * t * (3 - 2 * t)
        seq.append((X_PLATE, a + (b - a) * e, k - 1 if t < 0.5 else k))
    seq += [(X_PLATE, b, k)] * HOLD
seq += [(X_PLATE, OPTS[-1][1]["D_mm"], len(OPTS) - 1)] * END

# ---- figure -----------------------------------------------------------------
fig = new_fig()
ax1 = fig.add_axes([0.03, 0.47, 0.94, 0.37])
ax1.set_xlim(-0.55, 4.9)
ax1.set_ylim(-5.4, 5.4)
ax1.axis("off")
ax1.add_patch(Rectangle((-0.5, -0.75), 0.5, 1.5, color="#8e8e93", zorder=3))
for xc in (X_COL, X_LENS):
    ax1.add_patch(Ellipse((xc, 0), 0.13, 7.0, facecolor="#cfe3f7", edgecolor=C[0], lw=3,
                          alpha=0.6, zorder=3))
ax1.plot([X_GAL - 0.12, X_GAL + 0.12], [-3.3, 3.3], color="#1d1d1f", lw=8, zorder=3,
         solid_capstyle="round")
ax1.add_patch(Rectangle((X_PLATE, -3.6), 0.09, 7.2, color="#8e8e93", zorder=4))
LT, LB = 3.85, -3.85
for xc, lab in ((-0.2, "fibre"), (X_COL, "collimator"), (X_GAL, "galvo"), (X_LENS, "lens"),
                (X_PLATE + 0.04, "plate")):
    ax1.text(xc, LT, lab, ha="center", va="bottom", fontsize=MIN_PT, color=NEUTRAL)
b_fib = ax1.text(0, LB, f"Ø {D_FIB_UM:.0f} µm", ha="center", va="top", fontsize=MIN_PT)
b_col = ax1.text(X_COL, LB, "", ha="center", va="top", fontsize=MIN_PT, weight="bold", color=C[0])
b_lens = ax1.text(X_LENS, LB, f"f {F:.0f} mm", ha="center", va="top", fontsize=MIN_PT)
b_spot = ax1.text(X_PLATE + 0.12, LB, "", ha="right", va="top", fontsize=44, weight="bold",
                  color=C[1])
fill1 = [None]

t_opt = fig.text(0.035, 0.33, "", fontsize=42, weight="bold", color="#1d1d1f")
fig.text(0.035, 0.11, r"$d = \frac{4\,M^2\,\lambda\,f}{\pi\,D}$", fontsize=54, color="#1d1d1f")

ax2 = fig.add_axes([0.50, 0.13, 0.47, 0.27])
ax2.set_xlim(-8, 8)
ax2.set_ylim(-200, 200)
ax2.set_xticks([-5, 0, 5])
ax2.set_yticks([-100, 0, 100])
ax2.set_xlabel("mm from focus")
ax2.set_ylabel("r (µm)")
band = Rectangle((0, -200), 0, 400, color=C[0], alpha=0.13, lw=0, zorder=0)
ax2.add_patch(band)
zz = np.linspace(-8, 8, 801)
waist, = ax2.plot([], [], color=C[1], lw=10, solid_capstyle="butt", zorder=5)
t_band = ax2.text(0, 150, "", ha="center", va="center", fontsize=MIN_PT, color=C[0], zorder=6)
fill2 = [None]


def update(i):
    front, D, k = seq[i]
    x, y, w0, zR = envelope(D)
    m = x <= front
    if fill1[0] is not None:
        fill1[0].remove()
    fill1[0] = ax1.fill_between(x[m], -y[m], y[m], color="#ff7a1a", alpha=0.85, lw=0, zorder=2)
    name, r = OPTS[k]
    b_col.set_text(f"Ø {r['D_mm']:.1f} mm" if front >= X_COL else "")
    b_lens.set_alpha(1.0 if front >= X_LENS else 0.0)
    b_spot.set_text(f"Ø {r['spot_um']:.0f} µm" if front >= X_PLATE - 1e-3 else "")
    t_opt.set_text(name)
    if fill2[0] is not None:
        fill2[0].remove()
        fill2[0] = None
    if front >= X_PLATE - 1e-3:
        w_um = w0 * 1e3 * np.sqrt(1 + (zz / zR) ** 2)
        fill2[0] = ax2.fill_between(zz, -w_um, w_um, color="#ff7a1a", alpha=0.85, lw=0, zorder=2)
        waist.set_data([0, 0], [-w0 * 1e3, w0 * 1e3])
        band.set_x(-zR)
        band.set_width(2 * zR)
        t_band.set_text(r"$z_R$ ± " + fmt_mm(r["zR_mm"]))
    else:
        waist.set_data([], [])
        band.set_width(0)
        t_band.set_text("")
    return []


if __name__ == "__main__":
    print("frames", len(seq), "seconds", len(seq) / 24)
    if "--poster" in sys.argv:
        for fr in (40, TRAVEL + 5, len(seq) - 1):
            update(fr)
            fig.savefig(f"/tmp/ox_beam_path_{fr}.png", dpi=DPI)
        sys.exit()
    anim = FuncAnimation(fig, update, frames=len(seq))
    save_clip(anim, "ox_beam_path")
    update(TRAVEL + 5)
    save_poster(fig, "ox_beam_path")
