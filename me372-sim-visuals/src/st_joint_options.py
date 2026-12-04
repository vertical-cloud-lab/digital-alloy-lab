"""st_joint_options: what each gantry joint option buys in mode 1 (committed CalculiX frequencies).

Committed (PR 294, 555a01d, desktop-lpbf/fast-track/analysis/out/fea/struct.md "Options to get
back over 60 Hz", struct-joints.json, struct-joints-options.png): g3 gantry, bolted joints as
springs (3 kN m/rad, 20 kN/mm per joint unless stated), 12 mm mesh, head and lens inertia.
  as drawn (single brackets, middle), feet fixed                        48.8 Hz
  + brace ends stiffened (12 ends, 100 kN m/rad, 100 kN/mm), feet fixed 55.3 Hz
  + lower front and back diagonals, all 16 brace ends stiffened, fixed  70.7 Hz
  the same frame on a thick foot plate (100 kN m/rad, 100 kN/mm)        62.0 Hz
  minimum: 60 Hz.
Bars grow one option at a time; nothing here is schematic except the growth animation.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *

ROWS = [("bolted brackets", 48.8), ("+ stiff brace ends", 55.3),
        ("+ 2 diagonals", 70.7), ("on a thick foot plate", 62.0)]
FMIN = 60.0
NF, T0, GROW, STEP = 192, 12, 30, 36                    # 8 s at 24 fps

fig = new_fig()
ax = fig.add_axes([0.37, 0.15, 0.58, 0.63])
ax.set_xlim(0, 84); ax.set_ylim(len(ROWS) - 0.5, -0.6)
ax.set_yticks(range(len(ROWS))); ax.set_yticklabels([r[0] for r in ROWS], fontsize=40)
ax.tick_params(axis="y", length=0, pad=18)
ax.spines["left"].set_visible(False)
ax.set_xticks([0, 20, 40, 60, 80])
ax.set_xlabel("mode 1, Hz", fontsize=40)
ax.axvline(FMIN, color=NEUTRAL, lw=4, ls=(0, (6, 4)), zorder=1)
ax.text(FMIN, -0.62, "60 Hz min", ha="center", va="bottom", fontsize=38, color=NEUTRAL)
bars, vals = [], []
for k, (lab, f) in enumerate(ROWS):
    col = GOOD if f >= FMIN else BAD
    bars.append(ax.barh(k, 0.0, height=0.62, color=col, zorder=2)[0])
    vals.append(ax.text(0, k, "", va="center", ha="left", fontsize=46, fontweight="bold", color=col,
                         zorder=3, bbox=dict(fc="white", ec="none", pad=3)))


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * np.cos(np.pi * x)


def update(i):
    for k, (lab, f) in enumerate(ROWS):
        e = ease((i - T0 - STEP * k) / GROW)
        v = f * e
        bars[k].set_width(v)
        vals[k].set_position((v + 1.0, k))
        vals[k].set_text(f"{v:.1f}" if e > 0 else "")
    return bars + vals


if __name__ == "__main__":
    update(NF - 1)
    fig.savefig("/tmp/st_joint_options_check.png", dpi=DPI); print("poster /tmp/st_joint_options_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "st_joint_options")
