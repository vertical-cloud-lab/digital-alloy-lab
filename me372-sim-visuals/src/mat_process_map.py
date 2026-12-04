"""mat_process_map: a laser-power sweep at 0.9 m/s through the AlSi10Mg process map.

Data (PR 249, cc25b6f, read-only worktree /tmp/src/pr249):
  arroyave-orchid-tools/keyhole-alternatives/cfd/amalgamation-map-classes.csv
      grid classes of the in-house Thermo-Calc AM-module map (column am_class)
  arroyave-orchid-tools/keyhole-alternatives/am-module-keyhole-boundary-normalized.csv
      the AM module's digitized keyhole boundary P_keyhole(v)
"""
import sys, csv, os
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

SRC = os.environ.get("PR249", "/tmp/src/pr249") + "/arroyave-orchid-tools/keyhole-alternatives"
rows = [r for r in csv.DictReader(open(SRC + "/cfd/amalgamation-map-classes.csv"))
        if r["alloy"] == "alsi10mg" and r["variant"].startswith("eagar-tsai")]
grid = [(float(r["speed_mm_s"]) / 1000, float(r["power_W"]), r["am_class"]) for r in rows]
bnd = [r for r in csv.DictReader(open(SRC + "/am-module-keyhole-boundary-normalized.csv"))
       if r["alloy"] == "alsi10mg"]
bv = np.array([float(r["speed_m_s"]) for r in bnd]); bP = np.array([float(r["P_keyhole_am_W"]) for r in bnd])
o = np.argsort(bv); bv, bP = bv[o], bP[o]

V = 0.9                                    # m/s, the AM render speed
P_KH = float(np.interp(V, bv, bP))         # digitized keyhole boundary at 0.9 m/s
col = sorted((p, c) for v, p, c in grid if abs(v - V) < 1e-9)
last_lof = max(p for p, c in col if c.startswith("lof"))
first_ok = min(p for p, c in col if c == "none")
P_LOF = 0.5 * (last_lof + first_ok)        # midpoint between grid points (no digitized LOF line)
print(f"v={V} m/s: LOF->dense at {P_LOF:.0f} W (grid {last_lof:.0f}/{first_ok:.0f}), keyhole at {P_KH:.0f} W")

CLS = {"lof": ("lack of fusion", C[0]), "lof_hatch": ("lack of fusion", C[0]),
       "none": ("dense", GOOD), "keyhole": ("keyhole", BAD)}

fig = new_fig()
ax = fig.add_axes([0.10, 0.14, 0.86, TOP - 0.18])
for v, p, c in grid:
    ax.scatter(v, p, s=520, marker="s", color=CLS[c][1], alpha=0.35, lw=0, zorder=1)
ax.plot(bv, bP, color=BAD, lw=5, zorder=2)
ax.axvline(V, color=NEUTRAL, lw=2.5, ls=(0, (4, 4)), zorder=1)
ax.text(0.33, 395, "keyhole", color=BAD, fontsize=40, weight="bold", va="center", bbox=dict(fc="white", ec="none", alpha=0.85))
ax.text(1.95, 92, "lack of\nfusion", color=C[0], fontsize=40, weight="bold", ha="center", va="center", bbox=dict(fc="white", ec="none", alpha=0.85))
ax.text(1.55, 285, "dense", color=GOOD, fontsize=40, weight="bold", ha="center", va="center", bbox=dict(fc="white", ec="none", alpha=0.85))
ax.set_xlim(0.2, 2.25); ax.set_ylim(60, 425)
ax.set_xticks([0.5, 1.0, 1.5, 2.0]); ax.set_yticks([100, 200, 300, 400])
ax.set_xlabel("scan speed (m/s)"); ax.set_ylabel("laser power (W)")

dot = ax.scatter([V], [100], s=1400, color="k", edgecolor="white", lw=4, zorder=5)
lab = ax.text(V + 0.07, 100, "", fontsize=44, weight="bold", va="center", zorder=6,
              bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85))

N = 144                                     # 6 s at 24 fps, up then back down
PMIN, PMAX = 75, 400
def power(i):
    return PMIN + (PMAX - PMIN) * 0.5 * (1 - np.cos(2 * np.pi * i / N))

def regime(p):
    if p < P_LOF: return CLS["lof"]
    if p < P_KH: return CLS["none"]
    return CLS["keyhole"]

def update(i):
    p = power(i)
    name, c = regime(p)
    dot.set_offsets([[V, p]]); dot.set_facecolor(c)
    lab.set_position((V + 0.07, p)); lab.set_text(f"{p:.0f} W: {name}"); lab.set_color(c)
    return dot, lab

anim = FuncAnimation(fig, update, frames=N, blit=False)
if "--poster" in sys.argv:
    update(int(N * 0.42)); fig.savefig("/tmp/mat_process_map_poster.png", dpi=DPI)
else:
    save_clip(anim, "mat_process_map")
