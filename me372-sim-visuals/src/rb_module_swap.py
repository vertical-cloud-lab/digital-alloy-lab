"""rb_module_swap: the UR12e on the MiR250 lifts the build module out (committed MuJoCo/FCL GIF + counters).

Committed (PR 294, 555a01d):
  desktop-lpbf/analysis/out/robot/ops_module_swap_M50.gif   (480x360, 59 frames, last changed in feccd8f)
  desktop-lpbf/analysis/out/robot/ops_r6b.md, "Build module out" rows (newest robot table, 4854051):
    M50: MiR arm x 300 mm, pass, 0 / 0 bad frames, min clearance 0.5 mm (held build module vs the
         Z mounting flange), peak torque 53.3 % of wrist 1's limit, max force 158 N, payload 3.456 kg,
         tip factor 1.88, robot time 26.0 s.  S25: 0.5 mm, 54.7 %, 1.89.  L75: 0.5 mm, 52.1 %, 1.88.
The GIF frames are shown unchanged, only upscaled; the counters appear in turn and are not tied to
specific frames of the path.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from PIL import Image

GIF = "/tmp/src/pr294/desktop-lpbf/analysis/out/robot/ops_module_swap_M50.gif"
g = Image.open(GIF)
FR = []
for k in range(g.n_frames):
    g.seek(k)
    FR.append(np.asarray(g.convert("RGB")))
NG = len(FR)
REP = 3                       # each GIF frame shown for 3 video frames (8 GIF fps)
NHOLD = 30
NF = NG * REP + NHOLD

fig = new_fig()
ax = fig.add_axes([0.012, 0.03, 0.60, TOP - 0.05]); ax.axis("off")
img = ax.imshow(FR[0], interpolation="lanczos")

X = 0.655
rows = [
    ("robot time", "26 s", C[0]),
    ("min clearance", "0.5 mm", GOOD),
    ("wrist-1 torque", "53 % of limit", C[0]),
    ("tip factor", "1.9", GOOD),
]
ys = [0.75, 0.56, 0.37, 0.18]
labs, vals = [], []
for (lab, val, col), y in zip(rows, ys):
    labs.append(fig.text(X, y + 0.055, lab, fontsize=38, color=NEUTRAL, va="center", alpha=0))
    vals.append(fig.text(X, y - 0.02, val, fontsize=62, fontweight="bold", color=col, va="center", alpha=0))


def update(i):
    img.set_data(FR[min(i // REP, NG - 1)])
    for k in range(len(rows)):
        t0 = 12 + k * 30
        a = float(np.clip((i - t0) / 10, 0, 1))
        labs[k].set_alpha(a); vals[k].set_alpha(a)
    return []


if __name__ == "__main__":
    update(NF - 1)
    fig.savefig("/tmp/rb_module_swap_check.png", dpi=DPI); print("poster /tmp/rb_module_swap_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "rb_module_swap")
