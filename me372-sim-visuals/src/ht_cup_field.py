"""ht_cup_field: the collection cup's transient thermal field (design B, 816 g shot at 1050 C).

No field data (.frd/.vtu/.npz) is committed on PR 302, so this reveals the committed render
atomizer-collection-cup/analysis/img/thermal_field_B_816.png (PR 302, commit 05ee31b; made by
analysis/thermal.py plot_field: CalculiX axisymmetric field, inferno, vmin 20, vmax 1050 C) panel by
panel at its six output times, redraws the colour bar and labels at slide size, marks the tri-clamp
gasket height (z = -134 mm, 1.344 px/mm, z = 0 at row 215 of the source PNG) and adds the committed
gasket peaks from out/thermal_summary.md: 263 C (B) vs 67 C (B', clamp 40.5 mm under the KF face).
"""
import sys, os, io, subprocess
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
import matplotlib.image as mpimg
from matplotlib.colors import Normalize
from matplotlib.colorbar import ColorbarBase

REPO = "/home/runner/work/digital-alloy-lab/digital-alloy-lab"
REL = "atomizer-collection-cup/analysis/img/thermal_field_B_816.png"
SRC = "/tmp/src/pr302/" + REL
if os.path.exists(SRC):
    img = mpimg.imread(SRC)
else:   # committed file on PR 302's head (05ee31b)
    img = mpimg.imread(io.BytesIO(subprocess.check_output(["git", "-C", REPO, "show", f"05ee31b:{REL}"])), format="png")

FRAMES_X = [(71, 205), (232, 367), (393, 528), (555, 689), (716, 851), (878, 1012)]   # panel frame columns
ROW0, ROW1 = 141, 575                                                                  # inside the frame rows
crops = [img[ROW0:ROW1, x0 + 1:x1] for x0, x1 in FRAMES_X]
TLAB = ["10 s", "1 min", "5 min", "15 min", "30 min", "60 min"]
GASKET_ROW = 215 + 134 * 1.344          # tri-clamp joint, z = -134 mm

fig = new_fig()
S = 1.5
H_PX = (ROW1 - ROW0) * S
TOP_PX, X0_PX, GAP = 850, 220, 22
axes, ims = [], []
for i, cr in enumerate(crops):
    w = cr.shape[1] * S
    x = X0_PX + i * (w + GAP)
    ax = fig.add_axes([x / W_PX, (TOP_PX - H_PX) / 1080, w / W_PX, H_PX / 1080])
    ims.append(ax.imshow(cr, aspect="auto", interpolation="bilinear", alpha=0.0))
    ax.set_axis_off()
    axes.append(ax)
    fig.text((x + w / 2) / W_PX, (TOP_PX + 10) / 1080, TLAB[i], ha="center", va="bottom")
x_end = X0_PX + 6 * (crops[0].shape[1] * S + GAP) - GAP

cax = fig.add_axes([(x_end + 60) / W_PX, (TOP_PX - H_PX) / 1080, 32 / W_PX, H_PX / 1080])
cb = ColorbarBase(cax, cmap=plt.get_cmap("inferno"), norm=Normalize(20, 1050), orientation="vertical")
cb.set_ticks([200, 600, 1000]); cb.set_label("T (°C)")

over = fig.add_axes([0, 0, 1, 1], facecolor="none"); over.set_axis_off()
over.set_xlim(0, W_PX); over.set_ylim(0, 1080)
yg = TOP_PX - (GASKET_ROW - ROW0) * S
over.plot([X0_PX - 10, x_end + 10], [yg, yg], color="#00a6d6", lw=4, ls=(0, (3, 2)))
over.text(X0_PX - 18, yg, "gasket", ha="right", va="center", color="#00a6d6", fontweight="bold")
lab_hot = over.text(X0_PX, 95, "gasket peak 263 °C", ha="left", va="center", color=BAD,
                    fontweight="bold", alpha=0.0)
lab_cool = over.text(X0_PX + 720, 95, "clamp moved up: 67 °C", ha="left", va="center", color=GOOD,
                     fontweight="bold", alpha=0.0)

NF, STEP, FADE = 156, 15, 10


def update(i):
    for j, im in enumerate(ims):
        im.set_alpha(float(np.clip((i - j * STEP) / FADE, 0, 1)))
    lab_hot.set_alpha(float(np.clip((i - 96) / 8, 0, 1)))
    lab_cool.set_alpha(float(np.clip((i - 116) / 8, 0, 1)))
    return []


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "poster":
        update(int(sys.argv[2]) if len(sys.argv) > 2 else NF - 1)
        fig.savefig("/tmp/ht_cup_field_poster.png", dpi=DPI)
        print("poster /tmp/ht_cup_field_poster.png")
    else:
        anim = FuncAnimation(fig, update, frames=NF, blit=False)
        save_clip(anim, "ht_cup_field")
