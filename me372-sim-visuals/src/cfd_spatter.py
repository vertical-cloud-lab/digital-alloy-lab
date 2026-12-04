"""cfd_spatter: reveal the committed OpenFOAM tracer render (fix200, round 6): where spatter
lands (left) and condensate tracer paths (right), with the committed tracer fractions.
Image: desktop-lpbf/analysis/out/cfd/particles_fix200_r6.png; numbers: cfd_r6.json
fix200.spatter / fix200.condensate (PR 294, 555a01d)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from me372style import *
from matplotlib.patches import Rectangle

D = sys.argv[1] if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]) else \
    "/tmp/src/pr294/desktop-lpbf/analysis/out/cfd"
img = plt.imread(os.path.join(D, "particles_fix200_r6.png"))
h, w = img.shape[:2]
f = json.load(open(os.path.join(D, "cfd_r6.json")))["fix200"]
back = max(f["spatter"][s]["back_on_d75_plate"] for s in f["spatter"])
cond_out = f["condensate"]["outlet"]
print({s: f["spatter"][s]["back_on_d75_plate"] for s in f["spatter"]}, "condensate out", cond_out,
      "median s", f["condensate"]["median_time_to_outlet_s"])

fig = new_fig()
WF = 0.98; HF = WF * (h / w) * (1920 / 1080)
ax = fig.add_axes([0.01, TOP - HF - 0.015, WF, HF])
ax.imshow(img, extent=[0, w, h, 0], interpolation="lanczos")
ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
split = 660
covL = Rectangle((0, 0), split, h, facecolor="white", edgecolor="none", zorder=5)
covR = Rectangle((split, 0), w - split, h, facecolor="white", edgecolor="none", zorder=5)
ax.add_patch(covL); ax.add_patch(covR)
yb = (TOP - HF - 0.015) / 2
t1 = fig.text(0.26, yb, f"spatter back on plate ≤ {100 * back:.0f} %", color=C[2], fontsize=40,
              weight="bold", ha="center", va="center")
t2 = fig.text(0.76, yb, f"condensate out: {100 * cond_out:.0f} %", color=C[0], fontsize=40,
              weight="bold", ha="center", va="center")
fade = Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor="white",
                 edgecolor="none", zorder=20, alpha=0)
fig.add_artist(fade)

N = 144
def update(i):
    a = lambda s, e: float(np.clip((i - s) / (e - s), 0, 1))
    r = a(0, 36); covL.set_x(r * split); covL.set_width(split * (1 - r) + 1)
    r = a(56, 92); covR.set_x(split + r * (w - split)); covR.set_width((w - split) * (1 - r) + 1)
    t1.set_alpha(a(36, 48)); t2.set_alpha(a(92, 104))
    fade.set_alpha(a(126, 143))
    return []

if __name__ == "__main__":
    update(115)
    if "--poster" in sys.argv:
        fig.savefig("/tmp/cfdwork/cfd_spatter_poster.png", dpi=DPI); sys.exit()
    anim = FuncAnimation(fig, update, frames=N, blit=False)
    save_clip(anim, "cfd_spatter")
