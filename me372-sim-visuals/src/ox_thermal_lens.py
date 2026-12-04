"""Optics: a contaminated cover slide becomes a thermal lens and pulls the focus off the plate.

Numbers: desktop-lpbf/analysis/out/optics/thermal_lens.json (PR 294, 555a01d), the 2.5 mm
collimator (current IPG part) with the cover slide, cases clean-AR / light film / fogged / sooted.
Spot: beam_path.md, 92 um diameter at M^2 1.05, z_R = 6.14 mm.
"""
import json
import sys

sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *  # noqa: F401,F403

SRC = "/tmp/src/pr294/desktop-lpbf/analysis/out/optics/thermal_lens.json"
d = json.load(open(SRC))
cases = [c for c in d["cases"] if c["D_coll_mm"] == 2.5 and "cover" in c["element"]]
pick = {"clean, AR": "clean", "light film": "light film", "fogged": "fogged", "sooted": "sooted"}
states = []
for key, label in pick.items():
    c = next(c for c in cases if c["absorption"].startswith(key))
    states.append((label, c["dz_mm"], c["zR_mm"], c["P_abs_W"]))
zR = states[0][2]
D0_UM = 92.0                      # spot diameter at focus, M^2 1.05 (beam_path.md)
w0 = D0_UM / 2

HOLD, MOVE = 30, 14
seq = []                          # (dz, label) per frame
for k, (lab, dz, _, _) in enumerate(states):
    seq += [(dz, lab)] * HOLD
    nxt = states[(k + 1) % len(states)]
    for j in range(1, MOVE + 1):
        s = j / MOVE
        e = s * s * (3 - 2 * s)
        seq.append((dz + (nxt[1] - dz) * e, lab if s < 0.5 else nxt[0]))

fig = new_fig()
ax = fig.add_axes([0.10, 0.14, 0.44, TOP - 0.18])
y = np.linspace(0, 92, 600)
ax.set_xlim(-720, 720)
ax.set_ylim(-6, 92)
ax.set_xticks([-500, 0, 500])
ax.set_yticks([0, 25, 50, 75])
ax.set_xlabel("beam radius (µm)")
ax.set_ylabel("height above plate (mm)")
ax.add_patch(plt.Rectangle((-720, -6), 1440, 6, color="#8e8e93", zorder=3))
fill = [None]
waist, = ax.plot([], [], color="#1d1d1f", lw=4, zorder=4)
spot, = ax.plot([], [], color="#ff2d2d", lw=14, solid_capstyle="butt", zorder=5)
zrband = ax.axhspan(-zR, zR, xmin=0, xmax=1, color=C[0], alpha=0.10, zorder=0)

t_state = fig.text(0.60, 0.70, "", fontsize=56, weight="bold", color="#1d1d1f")
t_spot_l = fig.text(0.60, 0.53, "spot on plate", fontsize=MIN_PT, color=NEUTRAL)
t_spot = fig.text(0.60, 0.44, "", fontsize=60, weight="bold", color=C[1])
t_int_l = fig.text(0.60, 0.30, "peak intensity", fontsize=MIN_PT, color=NEUTRAL)
t_int = fig.text(0.60, 0.21, "", fontsize=60, weight="bold", color=C[1])
t_dz = fig.text(0.60, 0.08, "", fontsize=MIN_PT, color=NEUTRAL)


def update(i):
    dz, lab = seq[i]
    w = w0 * np.sqrt(1 + ((y - dz) / zR) ** 2)
    if fill[0] is not None:
        fill[0].remove()
    fill[0] = ax.fill_betweenx(y, -w, w, color="#ff7a1a", alpha=0.85, lw=0, zorder=2)
    wp = w0 * np.sqrt(1 + (dz / zR) ** 2)
    waist.set_data([-w0 * 3, w0 * 3], [dz, dz])
    spot.set_data([-wp, wp], [0.0, 0.0])
    x2 = (dz / zR) ** 2
    t_state.set_text(lab)
    d_um = 2 * wp
    t_spot.set_text(f"{d_um:,.0f} µm" if d_um < 1000 else f"{d_um / 1000:.1f} mm")
    t_int.set_text(f"{100 / (1 + x2):.0f} %" if 100 / (1 + x2) >= 1 else f"{100 / (1 + x2):.1f} %")
    t_dz.set_text(f"focus {dz:.1f} mm above plate")
    return []


anim = FuncAnimation(fig, update, frames=len(seq))
save_clip(anim, "ox_thermal_lens")
update(HOLD * 3 + MOVE * 2 + 5)
save_poster(fig, "ox_thermal_lens")
