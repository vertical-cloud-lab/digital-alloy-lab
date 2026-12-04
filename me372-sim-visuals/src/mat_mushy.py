"""mat_mushy: time each alloy spends in the mushy zone (liquidus to solidus), 320 W, 1.1 m/s, 25 C plate.

Data (PR 281, 6d1a786): desktop-lpbf/analysis/out/monitoring/melt/fv_cases.jsonl, solid.t_sol_range
[min, median, max] = (x_liquidus - x_solidus) / v along each row of the rear of the pool, from the 3D
finite-volume model fv3d.py. Solidus/liquidus from props.py (ASM Handbook Vol. 2 for 6061 and 7075).
The bars grow on a shared clock and stop at each alloy's median.
"""
import sys, json, subprocess
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
txt = subprocess.run(["git", "-C", REPO, "show", "6d1a786:desktop-lpbf/analysis/out/monitoring/melt/fv_cases.jsonl"],
                     capture_output=True, text=True, check=True).stdout
cases = {json.loads(l)["case"]["tag"]: json.loads(l) for l in txt.splitlines()}
ALLOYS = [("AlSi10Mg", "ref_AlSi10Mg_320W_1.1ms_25C", C[0]),
          ("6061", "ref_6061_320W_1.1ms_25C", C[2]),
          ("7075", "map_7075_320W_1.1ms", C[1])]
data = []
for name, tag, col in ALLOYS:
    c = cases[tag]
    t_med = c["solid"]["t_sol_range"][1] * 1e6           # us
    dT = c["T_liq"] - c["T_sol"]                          # K
    data.append((name, t_med, dT, col))
    print(f"{name}: freezing range {dT:.0f} K, median mushy time {t_med:.1f} us")

fig = new_fig()
ax = fig.add_axes([0.25, 0.17, 0.62, TOP - 0.24])
TMAX = 130.0
ys = np.arange(len(data))[::-1]
bars = ax.barh(ys, [0] * len(data), height=0.6, color=[d[3] for d in data])
vals = [ax.text(0, y, "", fontsize=44, weight="bold", va="center", color=d[3]) for y, d in zip(ys, data)]
ax.set_yticks(ys); ax.set_yticklabels([f"{d[0]}\nΔT = {d[2]:.0f} K" for d in data], fontsize=40)
ax.set_xlim(0, TMAX); ax.set_ylim(-0.6, len(data) - 0.4)
ax.set_xticks([0, 50, 100])
ax.set_xlabel("time in mushy zone (µs)")
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
clock = ax.axvline(0, color=NEUTRAL, lw=3, ls=":")

N_GROW, N_HOLD = 108, 36                                  # 4.5 s grow + 1.5 s hold = 6 s
def update(i):
    t = TMAX * min(i / N_GROW, 1.0) * 0.95
    for b, v, y, d in zip(bars, vals, ys, data):
        w = min(t, d[1]); b.set_width(w)
        v.set_position((w + 2, y)); v.set_text(f"{w:.0f} µs" if w > 0.5 else "")
    clock.set_xdata([t, t]); clock.set_visible(t < max(d[1] for d in data))
    return list(bars) + vals + [clock]

anim = FuncAnimation(fig, update, frames=N_GROW + N_HOLD, blit=False)
if "--poster" in sys.argv:
    update(N_GROW + 5); fig.savefig("/tmp/mat_mushy_poster.png", dpi=DPI)
else:
    save_clip(anim, "mat_mushy")
