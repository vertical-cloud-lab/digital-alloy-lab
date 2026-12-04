"""cfd_shear: bed shear on the Ø75 plate (round-6 OpenFOAM cases, coarse mesh) rising
into the Shao & Lu (2000) pickup band for 63 µm AlSi10Mg in argon.
Data: desktop-lpbf/analysis/out/cfd/cfd_r6.json (PR 294, 555a01d):
  <case>.floor_shear_Pa.d75.{mean,max} and threshold_shao_lu['63 um, ...'].tau_Pa"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from me372style import *
from matplotlib.patches import Rectangle

SRC = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".json") else \
    "/tmp/src/pr294/desktop-lpbf/analysis/out/cfd/cfd_r6.json"
d = json.load(open(SRC))
cases = [("coarse", "115 L/min\nno screens"), ("fix140", "140 L/min\nscreens"),
         ("fix200", "200 L/min\nscreens")]
mean = [d[c]["floor_shear_Pa"]["d75"]["mean"] for c, _ in cases]
mx = [d[c]["floor_shear_Pa"]["d75"]["max"] for c, _ in cases]
th = sorted(v["tau_Pa"] for k, v in d["threshold_shao_lu"].items() if k.startswith("63 um"))
lo, hi = th[0], th[-1]
print("mean", mean, "max", mx, "63um band", lo, hi)

fig = new_fig()
ax = fig.add_axes([0.13, 0.17, 0.62, TOP - 0.23])
x = np.arange(len(cases))
band = ax.axhspan(lo, hi, color=C[1], alpha=0.15, lw=0, zorder=0)
ax.axhline(lo, color=C[1], lw=3, ls="--", zorder=1)
bars = ax.bar(x, [0] * 3, width=0.55, color=[NEUTRAL, C[0], C[0]], zorder=2)
vals = [ax.text(i, 0, "", ha="center", va="bottom", fontsize=35, weight="bold", zorder=4,
         bbox=dict(facecolor="white", edgecolor="none", pad=1)) for i in x]
ax.set_xticks(x, [l for _, l in cases])
ax.set_xlim(-0.5, 2.5); ax.set_ylim(0, 0.13)
ax.set_yticks([0, 0.05, 0.10])
ax.set_ylabel("plate shear (Pa)")
lab1 = fig.text(0.77, 0.56, "powder\npickup\n(63 µm)", color=C[1], fontsize=40, weight="bold",
                va="center")
fade = Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor="white",
                 edgecolor="none", zorder=20, alpha=0)
fig.add_artist(fade)

N = 144
def ease(t):
    t = float(np.clip(t, 0, 1)); return 1 - (1 - t) ** 3
def update(i):
    a = lambda s, e: float(np.clip((i - s) / (e - s), 0, 1))
    for k, b in enumerate(bars):
        v = mean[k] * ease((i - 6 - 14 * k) / 44)
        b.set_height(v)
        vals[k].set_position((k, v + 0.003))
        vals[k].set_text(f"{v:.3f}" if v > 0.004 else "")
    band.set_alpha(0.15 * a(0, 12))
    lab1.set_alpha(a(0, 12))
    fade.set_alpha(a(126, 143))
    return []

if __name__ == "__main__":
    update(110)
    if "--poster" in sys.argv:
        fig.savefig("/tmp/cfdwork/cfd_shear_poster.png", dpi=DPI); sys.exit()
    anim = FuncAnimation(fig, update, frames=N, blit=False)
    save_clip(anim, "cfd_shear")
