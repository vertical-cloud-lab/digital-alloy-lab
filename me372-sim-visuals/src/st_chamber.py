"""st_chamber: the chamber body under full vacuum (case 1b), committed FEA render + counters.

Committed (PR 294, 555a01d, desktop-lpbf/analysis/out/fea/fea.json case "1b", fea.md):
  frame + floor plate + lid bonded, 6061-T6, full vacuum, 4 leg pads fixed, CalculiX C3D10,
  280,819 nodes: von Mises max 28.76 MPa at (60, 95, 8); max displacement 62.4 um;
  SF 9.6 on yield (6061-T6, 276 MPa), 3.8 on the welded HAZ (110 MPa), Goodman 5.1.
The picture is the committed render c1b_chamber_lid_vm.png (deformation x500, colour bar
0-11.6 MPa), cropped; its own small header and colour-bar labels are replaced by large ones.
The analysis is linear static, so the field and both counters scale with pressure; the
colour fading in with the ramp is a presentation device, not a separate result.
fea.md commits no flat-wall hand calc for the chamber, so none is shown.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from PIL import Image

PNG = "/tmp/src/pr294/desktop-lpbf/analysis/out/fea/c1b_chamber_lid_vm.png"
VM, U_UM, SF, SY = 28.761521877959776, 62.39583447726884, 9.596154235896028, 276.0

im = np.asarray(Image.open(PNG).convert("RGB")).astype(float) / 255.0
body = im[80:812, 150:1024]
gray = body.mean(axis=2, keepdims=True).repeat(3, axis=2)
gray = 0.55 + 0.45 * gray                      # light grey silhouette
strip = im[370:714, 1037:1065]

NUP, NHOLD, NDN, NZ = 96, 48, 18, 6
NF = NUP + NHOLD + NDN + NZ                     # 168 frames = 7 s


def pfrac(i):
    if i < NUP:
        x = i / (NUP - 1); return 0.5 - 0.5 * np.cos(np.pi * x)
    if i < NUP + NHOLD:
        return 1.0
    if i < NUP + NHOLD + NDN:
        x = (i - NUP - NHOLD) / (NDN - 1); return 0.5 + 0.5 * np.cos(np.pi * x)
    return 0.0


fig = new_fig()
ax = fig.add_axes([0.0, 0.02, 0.58, TOP - 0.04]); ax.axis("off")
img = ax.imshow(gray, interpolation="lanczos")
cb = fig.add_axes([0.585, 0.20, 0.022, 0.50]); cb.axis("off")
cb.imshow(strip, aspect="auto", interpolation="bilinear")
fig.text(0.596, 0.72, "11.6", ha="center", va="bottom", fontsize=36)
fig.text(0.596, 0.18, "0", ha="center", va="top", fontsize=36)
fig.text(0.596, 0.80, "σ MPa", ha="center", va="bottom", fontsize=36)

X = 0.68
ptxt = fig.text(X, 0.745, "", fontsize=58, fontweight="bold", color="#1d1d1f", va="center")
fig.text(X, 0.60, "peak σ", fontsize=38, color=NEUTRAL, va="center")
stxt = fig.text(X, 0.535, "", fontsize=60, fontweight="bold", color=C[0], va="center")
fig.text(X, 0.415, "max δ", fontsize=38, color=NEUTRAL, va="center")
dtxt = fig.text(X, 0.35, "", fontsize=60, fontweight="bold", color=C[0], va="center")
fig.text(X, 0.23, "vs yield 276 MPa", fontsize=38, color=NEUTRAL, va="center")
sftxt = fig.text(X, 0.165, "", fontsize=60, fontweight="bold", color=GOOD, va="center")


def update(i):
    f = pfrac(i)
    img.set_data(gray * (1 - f) + body * f)
    ptxt.set_text(f"{101.3 * f:.1f} kPa")
    stxt.set_text(f"{VM * f:.1f} MPa")
    dtxt.set_text(f"{U_UM * f:.0f} µm")
    sftxt.set_text("SF 9.6" if f > 0.999 else "")
    return []


if __name__ == "__main__":
    update(NUP + 4)
    fig.savefig("/tmp/st_chamber_check.png", dpi=DPI); print("poster /tmp/st_chamber_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "st_chamber")
