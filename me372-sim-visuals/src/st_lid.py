"""st_lid: FT-1 box lid v1 (custom 14 ga lid, 4 clamps) vs v2 (the box maker's door, latch + 2 hinges), +50 mbar.

Committed (PR 294, 555a01d, desktop-lpbf/fast-track/analysis/out/fea/struct.json, struct.md, case 4a):
  304 stainless, yield 215 MPa; +50 mbar fault inside; door on a spring bed standing in for the gasket.
  v1 (struct.json v1.4a, FKM cord, 60,742 nodes; render struct-lid.png): NLGEOM +50 mbar peak away
     from the clamp patches 69.3 MPa -> SF 3.1; gasket line open 0 mm.
  v2 as drawn (4a drawn, foam 2A2, 52,992 nodes; render struct-lid-v2.png): NLGEOM +50 mbar peak
     112.1 MPa (the return next to the latch) -> SF 1.9; gasket line open 155 mm.
The pictures are the committed linear +50 mbar renders (deformation x50; colour bars 0-92.1 / 0-82.3
MPa), cropped; their small headers and colour-bar labels are replaced by large ones. The colour
fading in and the counters counting up are presentation only.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from PIL import Image

D = "/tmp/src/pr294/desktop-lpbf/fast-track/analysis/out/fea/"
SY = 215.0
VAR = [  # png, NLGEOM peak (MPa), gasket open (mm), colour-bar max, label
    ("struct-lid.png", 69.303953165649, 0.0, "92", "v1: 4 clamps"),
    ("struct-lid-v2.png", 112.07179893279536, 155.0, "82", "v2: latch + 2 hinges"),
]


def load(png):
    im = np.asarray(Image.open(D + png).convert("RGB")).astype(float) / 255.0
    im[340:366, 1018:1033] = 1.0                # blank the render's own colour-bar title
    body = im[150:790, 150:1032]
    gray = 0.55 + 0.45 * body.mean(axis=2, keepdims=True).repeat(3, axis=2)
    strip = im[372:712, 1037:1065]
    return body, gray, strip


NFADE, NSF, NGAS, NHOLD = 48, 36, 48, 60
NF = NFADE + NSF + NGAS + NHOLD                 # 192 frames = 8 s

fig = new_fig()
panels = []
for k, (png, vm, gopen, cbmax, name) in enumerate(VAR):
    body, gray, strip = load(png)
    x0 = 0.02 + 0.50 * k
    ax = fig.add_axes([x0, 0.29, 0.43, 0.56]); ax.axis("off")
    img = ax.imshow(gray, interpolation="lanczos")
    cb = fig.add_axes([x0 + 0.437, 0.40, 0.014, 0.33]); cb.axis("off")
    cb.imshow(strip, aspect="auto", interpolation="bilinear")
    xc = x0 + 0.444
    fig.text(xc, 0.745, cbmax, ha="center", va="bottom", fontsize=36)
    fig.text(xc, 0.385, "0", ha="center", va="top", fontsize=36)
    mid = x0 + 0.215
    fig.text(mid, 0.215, name, ha="center", va="center", fontsize=40, color=NEUTRAL)
    st = fig.text(mid - 0.015, 0.125, "", ha="right", va="center", fontsize=46, fontweight="bold", color=C[0])
    sf = fig.text(mid + 0.015, 0.125, "", ha="left", va="center", fontsize=46, fontweight="bold", color=C[0])
    gt = fig.text(mid, 0.04, "", ha="center", va="center", fontsize=44, fontweight="bold",
                  color=GOOD if gopen == 0 else BAD)
    panels.append((img, body, gray, vm, gopen, st, sf, gt))
fig.text(0.025, 0.815, "+50 mbar", ha="left", va="center", fontsize=40, fontweight="bold", color="#1d1d1f")
fig.text(0.985, 0.30, "MPa", ha="right", va="center", fontsize=36, color=NEUTRAL)


def ease(x):
    x = min(max(x, 0.0), 1.0); return 0.5 - 0.5 * np.cos(np.pi * x)


def update(i):
    f = ease(i / (NFADE - 1))
    g = ease((i - NFADE - NSF) / (NGAS - 1))
    for img, body, gray, vm, gopen, st, sf, gt in panels:
        img.set_data(gray * (1 - f) + body * f)
        if i >= NFADE:
            st.set_text(f"σ {vm:.0f} MPa"); sf.set_text(f"SF {SY / vm:.1f}")
        else:
            st.set_text(""); sf.set_text("")
        gt.set_text(f"gasket open {gopen * g:.0f} mm" if i >= NFADE + NSF else "")
    return []


if __name__ == "__main__":
    update(NF - 1)
    fig.savefig("/tmp/st_lid_check.png", dpi=DPI); print("poster /tmp/st_lid_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "st_lid")
