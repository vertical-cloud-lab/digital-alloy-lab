"""ht_plate: build-plate heater warm-up (full power) and cool-down (heaters off), plate top centre.

Data: PR 294 (commit 555a01d), desktop-lpbf/analysis/out/thermal/thermal.json -> "transient":
heat_<S25|M50|L75> (25 C start, installed heaters 100/150/250 W, plate at z_p 0, chamber 25 C),
cool_<...> (heaters off from the build-end steady state). CalculiX axisymmetric transient FEA.
Each heat-up trace is drawn until the plate centre reaches 200 C (t_target_min), each cool-down
trace until it reaches the 50 C door interlock.
"""
import sys, json
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

SRC = "/tmp/src/pr294/desktop-lpbf/analysis/out/thermal/thermal.json"
import os, subprocess
REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
if os.path.exists(SRC):
    tr = json.load(open(SRC))["transient"]
else:   # fall back to the committed file on PR 294's head (555a01d)
    tr = json.loads(subprocess.check_output(["git", "-C", REPO, "show",
        "555a01d:desktop-lpbf/analysis/out/thermal/thermal.json"]))["transient"]
MODS = ["S25", "M50", "L75"]
COL = {"S25": C[0], "M50": C[1], "L75": C[2]}


def clip_to(name, stop):
    d = tr[name]
    t = np.asarray(d["t"], float) / 60.0
    T = np.asarray(d["T_centre"], float)
    tt = d["t_target_min"]
    keep = t < tt
    return np.append(t[keep], tt), np.append(T[keep], stop), tt


heat = {m: clip_to(f"heat_{m}", 200.0) for m in MODS}
cool = {m: clip_to(f"cool_{m}", 50.0) for m in MODS}
for m in MODS:
    print(m, f"heat {heat[m][2]:.2f} min, cool {cool[m][2]:.1f} min")

fig = new_fig()
axH = fig.add_axes([0.09, 0.15, 0.37, 0.61])
axC = fig.add_axes([0.58, 0.15, 0.39, 0.61])
H_END, C_END = 5.0, 45.0
for ax, xend, xt in [(axH, H_END, [0, 1, 2, 3, 4, 5]), (axC, C_END, [0, 15, 30, 45])]:
    ax.set_xlim(0, xend); ax.set_ylim(0, 225)
    ax.set_xticks(xt); ax.set_yticks([0, 50, 100, 150, 200])
    ax.set_xlabel("time (min)")
axH.set_ylabel("plate centre (°C)")
axH.axhline(200, color=NEUTRAL, lw=3, ls="--", zorder=1)
axC.axhline(50, color=NEUTRAL, lw=3, ls="--", zorder=1)
axC.text(C_END, 42, "door opens", ha="right", va="top", color=NEUTRAL)
fig.text(0.09, 0.80, "heaters on, full power", ha="left", va="bottom", color=BAD, fontweight="bold")
fig.text(0.58, 0.80, "heaters off", ha="left", va="bottom", color=C[0], fontweight="bold")

lines, dots, labs = {}, {}, {}
for key, ax, data in [("h", axH, heat), ("c", axC, cool)]:
    for j, m in enumerate(MODS):
        lines[key, m], = ax.plot([], [], color=COL[m], lw=6, solid_capstyle="round")
        dots[key, m], = ax.plot([], [], "o", color=COL[m], ms=18)
        tt = data[m][2]
        if key == "h":
            txt = f"{m}  {tt:.1f} min"
            pos = (H_END * 0.97, 95 - 32 * j)
        else:
            txt = f"{m}  {tt:.0f} min"
            pos = (C_END * 0.97, 200 - 32 * j)
        labs[key, m] = ax.text(*pos, txt, ha="right", va="center", color=COL[m], alpha=0.0,
                               fontweight="bold")
curH = axH.axvline(0, color="#1d1d1f", lw=2, alpha=0.35)
curC = axC.axvline(0, color="#1d1d1f", lw=2, alpha=0.35)

NF, HOLD = 168, 36          # 7 s: 5.5 s of drawing, 1.5 s hold


def draw(key, data, tc):
    for m in MODS:
        t, T, tt = data[m]
        if tc >= tt:
            x, y = t, T
            labs[key, m].set_alpha(1.0)
        else:
            k = np.searchsorted(t, tc)
            x = np.append(t[:k], tc)
            y = np.append(T[:k], np.interp(tc, t, T))
            labs[key, m].set_alpha(0.0)
        lines[key, m].set_data(x, y)
        dots[key, m].set_data([x[-1]], [y[-1]])


def update(i):
    s = min(1.0, i / (NF - HOLD - 1))
    draw("h", heat, s * H_END)
    draw("c", cool, s * C_END)
    curH.set_xdata([s * H_END]); curC.set_xdata([s * C_END])
    curH.set_alpha(0.35 if s < 1 else 0.0); curC.set_alpha(0.35 if s < 1 else 0.0)
    return []


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "poster":
        update(int(sys.argv[2]) if len(sys.argv) > 2 else NF - 1)
        fig.savefig("/tmp/ht_plate_poster.png", dpi=DPI)
        print("poster /tmp/ht_plate_poster.png")
    else:
        anim = FuncAnimation(fig, update, frames=NF, blit=False)
        save_clip(anim, "ht_plate")
