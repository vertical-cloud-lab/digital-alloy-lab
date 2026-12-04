"""st_recoater_zarm: recoater carriage block + arm + blade holder, first layout vs as built (case 4).

Committed (PR 294, 555a01d, desktop-lpbf/analysis/out/fea/fea.json case "4", fea.md):
  6061-T6, CalculiX C3D10. Spreading load 10 N up + 10 N drag (-x) on the holder's bottom face;
  hit 50 N (-x) on its front end; carriage face fixed in y,z, nut bore in x.
  first layout (114,961 nodes): spread von Mises max 13.07 MPa, blade |uz| 28.1 um; hit 75.1 MPa, SF 3.7.
  as built in lpbf_low.py (300,172 nodes): spread 2.12 MPa, blade |uz| 5.07 um; hit 11.4 MPa, SF 24.1.
  Criterion: blade deflection < 5 um spreading; no yield in a hit.
The pictures are the committed renders c4a_recoater_vm.png / c4b_recoater_vm.png (spreading load;
deformation x500 / x2000; colour bars 0-13.1 / 0-2.12 MPa), cropped; their small headers and
colour-bar labels are replaced by large ones. Linear static, so the field and the counters scale
with the load; the colour fading in with the ramp is a presentation device.
The Z lift arm (case 5: 2.8 MPa, SF 98, plate tilt 7.0 um) is not drawn, to keep one message.
"""
import sys
sys.path.insert(0, "/home/runner/work/digital-alloy-lab/digital-alloy-lab/me372-sim-visuals/src")
from me372style import *
from PIL import Image

D = "/tmp/src/pr294/desktop-lpbf/analysis/out/fea/"
VAR = [  # png, spread vm max (MPa), blade |uz| max (um), hit SF, colour-bar max
    ("c4a_recoater_vm.png", 13.068857615319713, 28.1477, 3.6730162939206976, "13.1", "first layout", BAD),
    ("c4b_recoater_vm.png", 2.1178511635143296, 5.07019, 24.132830458086815, "2.1", "as built", GOOD),
]


def load(png):
    im = np.asarray(Image.open(D + png).convert("RGB")).astype(float) / 255.0
    body = im[75:823, 255:945]
    gray = 0.55 + 0.45 * body.mean(axis=2, keepdims=True).repeat(3, axis=2)
    strip = im[372:712, 1037:1065]
    return body, gray, strip


NUP, NHOLD, NHIT = 96, 30, 54
NF = NUP + NHOLD + NHIT                         # 180 frames = 7.5 s

fig = new_fig()
panels = []
for k, (png, vm, uz, sf, cbmax, name, col) in enumerate(VAR):
    body, gray, strip = load(png)
    x0 = 0.06 + 0.48 * k
    ax = fig.add_axes([x0, 0.27, 0.30, 0.58]); ax.axis("off")
    img = ax.imshow(gray, interpolation="lanczos")
    cb = fig.add_axes([x0 + 0.325, 0.36, 0.016, 0.36]); cb.axis("off")
    cb.imshow(strip, aspect="auto", interpolation="bilinear")
    xc = x0 + 0.333
    fig.text(xc, 0.735, cbmax, ha="center", va="bottom", fontsize=36)
    fig.text(xc, 0.345, "0", ha="center", va="top", fontsize=36)
    mid = x0 + 0.18
    fig.text(mid, 0.215, name, ha="center", va="center", fontsize=40, color=NEUTRAL)
    st = fig.text(mid - 0.012, 0.125, "", ha="right", va="center", fontsize=46, fontweight="bold", color=C[0])
    dt = fig.text(mid + 0.012, 0.125, "", ha="left", va="center", fontsize=46, fontweight="bold", color=C[0])
    ht = fig.text(mid, 0.04, "", ha="center", va="center", fontsize=44, fontweight="bold", color=col)
    panels.append((img, body, gray, vm, uz, sf, st, dt, ht))
fig.text(0.96, 0.345, "MPa", ha="right", va="top", fontsize=36, color=NEUTRAL)


def pfrac(i):
    if i < NUP:
        x = i / (NUP - 1); return 0.5 - 0.5 * np.cos(np.pi * x)
    return 1.0


def update(i):
    f = pfrac(i)
    for img, body, gray, vm, uz, sf, st, dt, ht in panels:
        img.set_data(gray * (1 - f) + body * f)
        st.set_text(f"σ {vm * f:.1f} MPa")
        dt.set_text(f"δ {uz * f:.1f} µm")
        ht.set_text(f"50 N hit: SF {sf:.1f}" if i >= NUP + NHOLD else "")
    return []


if __name__ == "__main__":
    update(NF - 1)
    fig.savefig("/tmp/st_recoater_zarm_check.png", dpi=DPI); print("poster /tmp/st_recoater_zarm_check.png")
    if "--poster-only" in sys.argv:
        sys.exit()
    anim = FuncAnimation(fig, update, frames=NF)
    save_clip(anim, "st_recoater_zarm")
