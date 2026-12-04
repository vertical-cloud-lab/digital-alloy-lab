"""ht_cup: tri-clamp gasket temperature after an 816 g shot charge lands in the collection cup.

Data: PR 302 (commit 05ee31b), atomizer-collection-cup/analysis/out/thermal/{B_816,B_816_adapter}/result.json,
series N_GASKET (CalculiX axisymmetric transient, 180 output times over 1 h). B = split cup with the
tri-clamp joint 134 mm under the KF face; B' (B_816_adapter) = turned KF-50 to 3 in adapter, joint 40.5 mm
under the KF face (thermal_summary.md). Peaks: 263.3 C at 420 s (B) vs 66.8 C at 799 s (B').
"""
import sys, json, os, subprocess
REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

BASE = "/tmp/src/pr302/atomizer-collection-cup/analysis/out/thermal"
CASES = [("B_816", "clamp 134 mm down", BAD), ("B_816_adapter", "clamp 40.5 mm down", GOOD)]
data = []
for c, lab, col in CASES:
    f = f"{BASE}/{c}/result.json"
    if os.path.exists(f):
        d = json.load(open(f))
    else:   # fall back to the committed file on PR 302's head (05ee31b)
        d = json.loads(subprocess.check_output(["git", "-C", REPO, "show",
            f"05ee31b:atomizer-collection-cup/analysis/out/thermal/{c}/result.json"]))
    s = d["series"]["N_GASKET"]
    t = np.asarray(s["t"], float) / 60.0
    T = np.asarray(s["T"], float)
    pk = d["peaks"]["N_GASKET"]
    data.append((t, T, pk["T_max"], pk["t_at_max_s"] / 60.0, lab, col))
    print(c, "peak", pk["T_max"], "at", pk["t_at_max_s"], "s")

fig = new_fig()
ax = fig.add_axes([0.10, 0.15, 0.56, 0.64])
ax.set_xlim(0, 60); ax.set_ylim(0, 300)
ax.set_xticks([0, 15, 30, 45, 60]); ax.set_yticks([0, 100, 200, 300])
ax.set_xlabel("time after the shot lands (min)")
ax.set_ylabel("gasket T (°C)")
lines, dots, pks, ends = [], [], [], []
for t, T, Tm, tm, lab, col in data:
    ln, = ax.plot([], [], color=col, lw=6, solid_capstyle="round")
    dt, = ax.plot([], [], "o", color=col, ms=18)
    pk = ax.text(tm + 1.0, Tm + 8, f"{Tm:.0f} °C", color=col, ha="left", va="bottom",
                 fontweight="bold", alpha=0.0)
    en = ax.text(61.5, T[-1], lab, color=col, ha="left", va="center", fontweight="bold",
                 alpha=0.0, clip_on=False)
    lines.append(ln); dots.append(dt); pks.append(pk); ends.append(en)
ax.axhline(200, color=NEUTRAL, lw=3, ls="--", zorder=1)   # FKM continuous rating (thermal_summary.md)
ax.text(59, 206, "FKM gasket limit 200 °C", ha="right", va="bottom", color=NEUTRAL)
cur = ax.axvline(0, color="#1d1d1f", lw=2, alpha=0.35)

NF, HOLD = 168, 36


def update(i):
    s = min(1.0, i / (NF - HOLD - 1))
    tc = s * 60.0
    for (t, T, Tm, tm, lab, col), ln, dt, pk, en in zip(data, lines, dots, pks, ends):
        k = np.searchsorted(t, tc)
        if k == 0:
            x, y = [], []
        else:
            x = np.append(t[:k], tc) if tc < t[-1] else t
            y = np.append(T[:k], np.interp(tc, t, T)) if tc < t[-1] else T
        ln.set_data(x, y)
        dt.set_data(([x[-1]], [y[-1]]) if len(x) else ([], []))
        pk.set_alpha(1.0 if tc >= tm else 0.0)
        en.set_alpha(1.0)
    cur.set_xdata([tc]); cur.set_alpha(0.35 if s < 1 else 0.0)
    return []


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "poster":
        update(int(sys.argv[2]) if len(sys.argv) > 2 else NF - 1)
        fig.savefig("/tmp/ht_cup_poster.png", dpi=DPI)
        print("poster /tmp/ht_cup_poster.png")
    else:
        anim = FuncAnimation(fig, update, frames=NF, blit=False)
        save_clip(anim, "ht_cup")
