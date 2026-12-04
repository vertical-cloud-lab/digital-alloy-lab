"""cfd_crossflow: reveal the committed OpenFOAM mid-plane render (fix200, round 6)
along the flow direction, then mark the jet over the plate and the recirculation.
Source image: desktop-lpbf/analysis/out/cfd/midplane_fix200_r6.png (PR 294, 555a01d).
Numbers from cfd_r6.json / cfd_summary.md (fix200, round 6)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from me372style import *
from matplotlib.patches import Rectangle, Ellipse, FancyArrowPatch

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/src/pr294/desktop-lpbf/analysis/out/cfd/midplane_fix200_r6.png"
img = plt.imread(SRC)[22:626, 150:1078]          # plot interior only (drop the small title/axes)
h, w = img.shape[:2]

fig = new_fig()
# image panel: full content height, left side
H_FR = TOP - 0.06 - 0.02
W_FR = H_FR * (w / h) * (1080 / 1920)
ax = fig.add_axes([0.02, 0.04, W_FR, H_FR])
ax.imshow(img, extent=[0, w, h, 0], interpolation="lanczos")
ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
cover = Rectangle((0, 0), w, h, facecolor="white", edgecolor="none", zorder=5)
ax.add_patch(cover)
# recirculation highlight (big upper-right vortex, image px)
vort = Ellipse((905 - 150, 255 - 22), 230, 330, fill=False, lw=6, ec=C[1], zorder=6)
ax.add_patch(vort)
jet = Rectangle((330 - 150, 470 - 22), 680, 50, fill=False, lw=6, ec=C[2], zorder=6)
ax.add_patch(jet)

x0 = 0.04 + W_FR
tx = [
    fig.text(x0, 0.74, "200 L/min argon", color=C[0], fontsize=40, weight="bold"),
    fig.text(x0, 0.62, "jet: 2.3 m/s", color=C[2], fontsize=40, weight="bold"),
    fig.text(x0, 0.54, "1 mm over plate", color=NEUTRAL, fontsize=35),
    fig.text(x0, 0.38, "recirculation", color=C[1], fontsize=40, weight="bold"),
    fig.text(x0, 0.30, "above the jet", color=NEUTRAL, fontsize=35),
    fig.text(x0, 0.12, "inlet → outlet", color=NEUTRAL, fontsize=35),
]
fade = Rectangle((0, 0), 1, 1, transform=fig.transFigure, facecolor="white",
                 edgecolor="none", zorder=20, alpha=0)
fig.add_artist(fade)

N = 144  # 6 s at 24 fps
def update(i):
    # 0-56: wipe left (inlet) -> right (outlet)
    r = min(1.0, i / 56)
    cover.set_x(r * w); cover.set_width(w * (1 - r) + 1)
    a = lambda s, e: float(np.clip((i - s) / (e - s), 0, 1))
    tx[5].set_alpha(1.0)
    tx[0].set_alpha(a(4, 16))
    for t in tx[1:3]: t.set_alpha(a(40, 52))
    jet.set_alpha(a(40, 52))
    for t in tx[3:5]: t.set_alpha(a(64, 76))
    pulse = 0.5 + 0.5 * np.sin((i - 64) / 24 * 2 * np.pi)
    vort.set_alpha(a(64, 76) * (0.55 + 0.45 * pulse))
    vort.set_linewidth(5 + 3 * pulse * a(64, 76))
    fade.set_alpha(a(126, 143))
    return []

if __name__ == "__main__":
    update(110)
    if "--poster" in sys.argv:
        fig.savefig("/tmp/cfdwork/cfd_crossflow_poster.png", dpi=DPI); sys.exit()
    anim = FuncAnimation(fig, update, frames=N, blit=False)
    save_clip(anim, "cfd_crossflow")
