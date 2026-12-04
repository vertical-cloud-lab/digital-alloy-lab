"""ht_laser_heat: laser heat into a heated build module (M50, build end), committed FEA sweep.

Committed (PR 294, 555a01d, desktop-lpbf/analysis/out/thermal/laser_heat.json, laser_heat.md):
CalculiX axisymmetric steady runs of the M50 module at the end of a build, chamber 25 C, the
heater holding the plate centre at 200 C until the laser alone keeps it there. Swept absorbed
laser power 0/30/60/90/120/150 W: heater 52.1/21.6/0/0/0/0 W, plate centre 200/200/227/313/393/468 C,
rod-gland O-rings 113/112/124/169/210/248 C (FKM 200, 150 preferred), magnet face ("T_rod_end")
59/58/63/79/92/105 C (NdFeB 80). Crossings from "summary": heater off at 51 W, gland 150 C at 77.3 W,
magnet 80 C at 93.0 W. A dense layout (70 % of the plate) puts in 81.1 W ("laser_loads").
The sweep is drawn point to point; the counters between FE points are linear interpolation, with
the heater reaching 0 W and the plate held at 200 C up to the committed switch-off power (51 W).
"""
import sys, json, os, subprocess
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

SRC = "/tmp/src/pr294/desktop-lpbf/analysis/out/thermal/laser_heat.json"
REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
if os.path.exists(SRC):
    d = json.load(open(SRC))
else:   # fall back to the committed file on PR 294's head (555a01d)
    d = json.loads(subprocess.check_output(["git", "-C", REPO, "show",
        "555a01d:desktop-lpbf/analysis/out/thermal/laser_heat.json"]))
rows = [r for r in d["rows"] if r["key"] == "M50" and r["pos"] == "end"]
Q = np.array([r["Q_laser_W"] for r in rows])
HEAT = np.array([r["P_heater_W"] for r in rows])
PLATE = np.array([r["T_plate_centre"] for r in rows])
GLAND = np.array([r["T_gland_max"] for r in rows])
MAG = np.array([r["T_rod_end"] for r in rows])
S = d["summary"]["M50_end"]
Q_OFF, Q_G150, Q_M80 = S["heater_off_from_W"], S["Q_gland_150C"], S["Q_magnet_80C"]
Q_DENSE = d["laser_loads"]["M50"]["dense (70 % of the plate)"]["Q_W"]
LIM_G, LIM_M = d["assumptions"]["limits"]["oring_pref"], d["assumptions"]["limits"]["magnet"]
# heater power: committed points plus the committed switch-off power
QH = np.array([Q[0], Q[1], Q_OFF] + list(Q[2:]))
HH = np.array([HEAT[0], HEAT[1], 0.0] + list(HEAT[2:]))
PP = np.array([PLATE[0], PLATE[1], PLATE[0]] + list(PLATE[2:]))   # held at set point while the heater is on

N0, N1, NP, N2, NE = 12, 84, 29, 60, 24          # still, sweep to dense, pause, sweep on, hold
NF = N0 + N1 + NP + N2 + NE                      # 209 frames = 8.7 s


def qof(i):
    if i < N0:
        return 0.0
    i -= N0
    if i < N1:
        return Q_DENSE * i / N1
    i -= N1
    if i < NP:
        return Q_DENSE
    i -= NP
    if i < N2:
        return Q_DENSE + (Q[-1] - Q_DENSE) * (i + 1) / N2
    return Q[-1]


COL_G, COL_M, COL_H = C[1], C[0], C[3]
fig = new_fig()
ax = fig.add_axes([0.11, 0.15, 0.52, 0.67])
ax.set_xlim(0, 150); ax.set_ylim(40, 260)
ax.set_xticks([0, 50, 100, 150]); ax.set_yticks([50, 100, 150, 200, 250])
ax.set_xlabel("absorbed laser power (W)")
ax.set_ylabel("°C", labelpad=6)
ax.axvspan(0, Q_OFF, color=COL_H, alpha=0.13, lw=0)
ax.text(Q_OFF / 2, 205, "heater on", ha="center", va="center", fontsize=36, color=COL_H)
ax.axhline(LIM_G, color=COL_G, ls=(0, (6, 4)), lw=3)
ax.axhline(LIM_M, color=COL_M, ls=(0, (6, 4)), lw=3)
ax.text(148, LIM_G - 4, f"{LIM_G:.0f}", ha="right", va="top", fontsize=36, color=COL_G)
ax.text(148, LIM_M - 4, f"{LIM_M:.0f}", ha="right", va="top", fontsize=36, color=COL_M)
ax.axvline(Q_DENSE, color=NEUTRAL, ls=":", lw=3)
ax.text(Q_DENSE + 2, 252, "dense build", ha="left", va="center", fontsize=36, color=NEUTRAL)
lg, = ax.plot([], [], color=COL_G, lw=6)
lm, = ax.plot([], [], color=COL_M, lw=6)
pg, = ax.plot([], [], "o", color=COL_G, ms=13, ls="none")
pm, = ax.plot([], [], "o", color=COL_M, ms=13, ls="none")
hg, = ax.plot([], [], "o", color=COL_G, ms=22, mec="white", mew=3, clip_on=False)
hm, = ax.plot([], [], "o", color=COL_M, ms=22, mec="white", mew=3, clip_on=False)

X = 0.675
ROWS = [("laser", "#1d1d1f"), ("heater", COL_H), ("plate", "#1d1d1f"),
        ("gland O-ring", COL_G), ("magnet face", COL_M)]
vals = []
for k, (lab, col) in enumerate(ROWS):
    y = 0.80 - 0.142 * k
    fig.text(X, y, lab, fontsize=36, color=NEUTRAL, va="center")
    vals.append(fig.text(X, y - 0.062, "", fontsize=50, fontweight="bold", color=col, va="center"))


def draw_to(ax_line, pts_line, head, q, y):
    keep = Q <= q + 1e-9
    xs = list(Q[keep]); ys = list(y[keep])
    yq = float(np.interp(q, Q, y))
    if q > xs[-1]:
        xs.append(q); ys.append(yq)
    ax_line.set_data(xs, ys)
    pts_line.set_data(Q[keep], y[keep])
    head.set_data([q], [yq])
    return yq


def update(i):
    q = qof(i)
    g = draw_to(lg, pg, hg, q, GLAND)
    m = draw_to(lm, pm, hm, q, MAG)
    h = float(np.interp(q, QH, HH))
    p = float(np.interp(q, QH, PP))
    vals[0].set_text(f"{q:.0f} W")
    vals[1].set_text(f"{h:.0f} W" if h > 0.05 else "0 W (off)")
    vals[2].set_text(f"{p:.0f} °C")
    vals[3].set_text(f"{g:.0f} °C")
    vals[4].set_text(f"{m:.0f} °C")
    vals[3].set_color(BAD if g >= LIM_G else COL_G)
    vals[4].set_color(BAD if m >= LIM_M else COL_M)
    return []


if __name__ == "__main__":
    print("heater off", Q_OFF, "gland 150 at", Q_G150, "magnet 80 at", Q_M80, "dense", Q_DENSE)
    update(N0 + N1 + 5)
    fig.savefig("/tmp/ht_laser_heat_dense.png", dpi=DPI)
    update(NF - 1)
    fig.savefig("/tmp/ht_laser_heat_check.png", dpi=DPI); print("poster /tmp/ht_laser_heat_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "ht_laser_heat")
