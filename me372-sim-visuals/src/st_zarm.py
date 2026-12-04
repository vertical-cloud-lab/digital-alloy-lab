"""st_zarm: the Z lift arm is sized by stiffness, not strength (committed FEA render + counters).

Committed (PR 294, 555a01d, desktop-lpbf/analysis/out/fea/fea.json case "5 Z lift arm", fea.md):
  6061-T6, 50 N down + 10 N in x at the rod bore, carriage face (y = 56) fixed; CalculiX, 16,985 nodes.
  von Mises max 2.82 MPa; SF on yield 98; rod sag 5.5 um; plate tilt 7.0 um over D50 against the
  criterion "plate tilt < 10 um across D50 (arm only; the carriage, rail and actuator add their own
  compliance)": pass.
The picture is the committed render c5_zarm_vm.png (deformation x1000, colour bar 0-2.86 MPa) with
its small header and colour-bar labels painted over and replaced by large ones. The solve is linear
static, so the field and every counter scale with load; the load ramp is a presentation device.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from PIL import Image

PNG = "/tmp/src/pr294/desktop-lpbf/analysis/out/fea/c5_zarm_vm.png"
VM, SF, TILT, LIM = 2.8170537970975564, 97.97469976766722, 7.02638895882205, 10.0

im = np.asarray(Image.open(PNG).convert("RGB")).astype(float) / 255.0
im = im.copy()
im[0:62, 0:470] = 1.0                       # header text
im[360:725, 1069:1200] = 1.0                # colour-bar tick labels
hdr = im[340:364, 1020:1145]
body_col = np.median(im[322:338, 1028:1046].reshape(-1, 3), axis=0)
reg = im[338:366, 1018:1145]               # "von Mises (MPa)": white off the body, body colour on it
txt = (reg.max(axis=2) - reg.min(axis=2) < 0.10) & (reg.mean(axis=2) < 0.75)
xs = np.arange(1018, 1145)[None, :].repeat(reg.shape[0], axis=0)
reg[(xs >= 1049)] = 1.0
reg[txt & (xs < 1049)] = body_col
gray = im.mean(axis=2, keepdims=True).repeat(3, axis=2)
gray = 0.55 + 0.45 * gray
white = (im.min(axis=2) > 0.97)[..., None]
gray = np.where(white, 1.0, gray)

NUP, NHOLD = 96, 84
NF = NUP + NHOLD                            # 180 frames = 7.5 s


def lfrac(i):
    if i < NUP:
        x = i / (NUP - 1); return 0.5 - 0.5 * np.cos(np.pi * x)
    return 1.0


fig = new_fig()
ax = fig.add_axes([0.0, 0.03, 0.62, TOP - 0.06]); ax.axis("off")
img = ax.imshow(gray, interpolation="lanczos")
ax.text(1080, 368, "2.86", fontsize=36, va="center", ha="left")
ax.text(1080, 712, "0", fontsize=36, va="center", ha="left")

X = 0.665
fig.text(X, 0.79, "load at the rod", fontsize=38, color=NEUTRAL, va="center")
ltxt = fig.text(X, 0.72, "", fontsize=60, fontweight="bold", color="#1d1d1f", va="center")
fig.text(X, 0.61, "peak σ", fontsize=38, color=NEUTRAL, va="center")
stxt = fig.text(X, 0.54, "", fontsize=60, fontweight="bold", color=C[0], va="center")
sftxt = fig.text(X + 0.205, 0.54, "", fontsize=52, fontweight="bold", color=GOOD, va="center")
fig.text(X, 0.43, "plate tilt over Ø50", fontsize=38, color=NEUTRAL, va="center")
ttxt = fig.text(X, 0.36, "", fontsize=60, fontweight="bold", color=C[1], va="center")
gax = fig.add_axes([X, 0.17, 0.30, 0.07]); gax.axis("off")
gax.set_xlim(0, LIM); gax.set_ylim(0, 1)
gax.add_patch(plt.Rectangle((0, 0), LIM, 1, fc="#eeeeee", ec=NEUTRAL, lw=3))
bar = plt.Rectangle((0, 0), 0, 1, fc=C[1], ec="none"); gax.add_patch(bar)
fig.text(X + 0.30, 0.125, "limit 10 µm", fontsize=36, color=NEUTRAL, ha="right", va="center")


def update(i):
    f = lfrac(i)
    img.set_data(gray * (1 - f) + im * f)
    ltxt.set_text(f"{50 * f:.0f} N")
    stxt.set_text(f"{VM * f:.1f} MPa")
    sftxt.set_text("SF 98" if f > 0.999 else "")
    ttxt.set_text(f"{TILT * f:.1f} µm")
    bar.set_width(TILT * f)
    return []


if __name__ == "__main__":
    update(NF - 1)
    fig.savefig("/tmp/st_zarm_check.png", dpi=DPI); print("poster /tmp/st_zarm_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "st_zarm")
