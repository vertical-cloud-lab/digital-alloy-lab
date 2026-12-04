"""mat_GR_map: G vs R from the pool bottom to the trailing top, AlSi10Mg 320 W, 1.1 m/s, 25 C plate.

Data (PR 281, 6d1a786): desktop-lpbf/analysis/out/monitoring/melt/fv_cases.jsonl, case
ref_AlSi10Mg_320W_1.1ms_25C, solid.deepest (pool bottom) and solid.centre (top of the rear
liquidus surface on the centreline), from the committed 3D finite-volume melt-pool model (fv3d.py).
The path between the two end points is a straight line in log-log space (schematic).
"""
import sys, json, subprocess
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
TAG = "ref_AlSi10Mg_320W_1.1ms_25C"
txt = subprocess.run(["git", "-C", REPO, "show", "6d1a786:desktop-lpbf/analysis/out/monitoring/melt/fv_cases.jsonl"],
                     capture_output=True, text=True, check=True).stdout
case = next(json.loads(l) for l in txt.splitlines() if json.loads(l)["case"]["tag"] == TAG)
bot, top = case["solid"]["deepest"], case["solid"]["centre"]
Rb, Gb, Rt, Gt = bot["R"], bot["G"], top["R"], top["G"]
print(f"bottom G={Gb:.3g} K/m R={Rb:.3g} m/s G/R={Gb/Rb:.3g}; top G={Gt:.3g} R={Rt:.3g} G/R={Gt/Rt:.3g}")

fig = new_fig()
ax = fig.add_axes([0.12, 0.15, 0.84, TOP - 0.19])
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(0.03, 3); ax.set_ylim(1e5, 3e7)
Rg = np.geomspace(0.01, 10, 50)
for k in (1e5, 1e6, 1e7, 1e8, 1e9):          # G/R iso-lines (morphology)
    ax.plot(Rg, k * Rg, color="#b5b5b5", lw=2.5, ls="--", zorder=0)
ax.set_xlabel("solidification rate R (m/s)")
ax.set_ylabel("gradient G (K/m)")
ax.text(0.035, 1.6e7, "columnar", color=C[0], fontsize=44, weight="bold", va="center")
ax.text(2.8, 1.5e5, "toward\nequiaxed", color=C[1], fontsize=44, weight="bold", ha="right", va="center")
ax.scatter([Rb, Rt], [Gb, Gt], s=500, color="white", edgecolor=NEUTRAL, lw=4, zorder=3)
ax.text(Rb * 0.88, Gb, "bottom", fontsize=38, ha="right", va="center", color=NEUTRAL)
ax.text(Rt, Gt * 0.72, "top", fontsize=38, ha="center", va="top", color=NEUTRAL)
s = np.linspace(0, 1, 100)
ax.plot(Rb * (Rt / Rb) ** s, Gb * (Gt / Gb) ** s, color=NEUTRAL, lw=3, ls=":", zorder=2)

dot = ax.scatter([Rb], [Gb], s=1300, color=C[0], edgecolor="white", lw=4, zorder=5)
lab = ax.text(0, 0, "", fontsize=40, weight="bold", zorder=6,
              bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9))

N = 144
def update(i):
    f = 0.5 * (1 - np.cos(2 * np.pi * i / N))
    R = Rb * (Rt / Rb) ** f; G = Gb * (Gt / Gb) ** f
    gr = G / R; e = int(np.floor(np.log10(gr))); m = gr / 10 ** e
    c = C[0] if f < 0.5 else C[1]
    dot.set_offsets([[R, G]]); dot.set_facecolor(c)
    lab.set_position((R * 1.35, G * 1.25)); lab.set_color(c)
    lab.set_text(rf"$G/R$ = {m:.0f}$\times10^{{{e}}}$ K s/m$^2$")
    return dot, lab

anim = FuncAnimation(fig, update, frames=N, blit=False)
if "--poster" in sys.argv:
    update(int(N * 0.25)); fig.savefig("/tmp/mat_GR_map_poster.png", dpi=DPI)
else:
    save_clip(anim, "mat_GR_map")
