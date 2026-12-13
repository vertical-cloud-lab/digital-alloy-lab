"""img/video-room-safety.png: the video's room model (scene.py room()) as the video draws it, with the safety kit as
trimmed on 2026-12-13 (PR 294): room actors opaque, as v3's story3.py draws them, and the machine from the video's
pinned model (scene.py MODEL_REV). Three cameras: v3's room shot, and cad/ft_safety.py's door and inside.

    xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/video/room_still.py [state] [out.png]
"""
import pathlib
import sys

FT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FT / "video"))
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
import scene as S
import ft_safety as FS

pv.OFF_SCREEN = True
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MAT = dict(smooth_shading=True, specular=0.3, specular_power=18, ambient=0.22, diffuse=0.85)
W, H = 800, 450
FLAT = dict(smooth_shading=False, specular=0.0, ambient=0.35, diffuse=0.75)

def hex2rgb(h):
    return tuple(int(h[k:k + 2], 16) / 255 for k in (1, 3, 5))

def poly(V, F):
    return pv.PolyData(np.asarray(V, float), np.c_[np.full(len(F), 3), np.asarray(F)].ravel())

state = sys.argv[1] if len(sys.argv) > 1 else "FT-1"
machine = S.state_meshes(state)
room = S.room()
assert not S.service_barrier(), "service_barrier() should be empty since 2026-12-13"
zf = S.floor_z()
extra = {"Room: floor, extended": (S._box(2150.0, 3700.0, -2400.0, 2400.0, zf - 20.0, zf), "#d9dcdf"),
         "Room: back wall, extended": (S._box(2200.0, 3700.0, 2400.0, 2420.0, zf, zf + 2700.0), "#eef0f2")}
print("machine", state, len(machine), "room", len(room))

def panel(pos, foc, ang):
    pl = pv.Plotter(off_screen=True, window_size=(W, H), lighting="three lights")
    pl.set_background("#f7f9fb", top="#dce5ee")
    pl.enable_anti_aliasing("ssaa")
    for n, d in machine.items():
        if n.startswith("Keep-out") or d.get("sub") == "keepout":
            continue
        pl.add_mesh(poly(d["V"], d["F"]), color=hex2rgb(d["color"]), opacity=d["opacity"], **MAT)
    for n, d in room.items():
        pl.add_mesh(poly(d["V"], d["F"]), color=hex2rgb(d["color"]), opacity=1.0, **FLAT)
    for n, (m, c) in extra.items():
        pl.add_mesh(poly(*m), color=hex2rgb(c), opacity=1.0, **FLAT)
    pl.camera.position, pl.camera.focal_point, pl.camera.up = pos, foc, (0, 0, 1)
    pl.camera.view_angle = ang
    img = pl.screenshot(return_img=True)
    pl.close()
    return Image.fromarray(img)

# warm-up (software GL's first window can fail to set its shader)
try:
    p = pv.Plotter(off_screen=True, window_size=(64, 64)); p.add_mesh(pv.Sphere()); p.screenshot(return_img=True); p.close()
except Exception:
    pass

shots = [("room (v3)", ((300.0, -4700.0, 1350.0), (800.0, 0.0, -650.0), 42)),
         ("door", FS.CAMS["door"]), ("inside", FS.CAMS["inside"])]
assert set(FS.CAMS) == {"door", "inside"}, FS.CAMS.keys()
f1 = ImageFont.truetype(FONT, 16); f2 = ImageFont.truetype(FONT, 14)
band = 34
out = Image.new("RGB", (W * 2, band + H * 2), "#26323f")
d = ImageDraw.Draw(out)
d.text((10, 8), "Video room model with the safety kit as trimmed on 2026-12-13 (video/scene.py room(); room actors "
       "opaque as story3 draws them); no barrier ring", fill="#ffffff", font=f1)
for k, (name, (pos, foc, ang)) in enumerate(shots):
    im = panel(pos, foc, ang)
    x, y = (k % 2) * W, band + (k // 2) * H
    out.paste(im, (x, y))
    d.text((x + 8, y + 6), f"camera: {name}", fill="#26323f", font=f2)
# the fourth panel: the key
x, y = W, band + H
d.rectangle((x, y, x + W, y + H), fill="#f4f6f8")
lines = ["What changed since #412's render:",
         "- no barrier ring (S9): every step above the guide",
         "  laser runs in the closed, interlocked box",
         "- the lit DANGER sign (S7, S8) is the LSO's option;",
         "  the NOTICE sign (Thorlabs LSS10N, S10) is drawn",
         "- three pairs of eyewear (S2) in their cases on a",
         "  shelf inside the strip doors, no dispenser (S12)",
         "",
         "Drawn by cad/ft_safety.py, items in parts.csv S2-S28;",
         "the audit: day0/safety-equipment.md section 2"]
for i, t in enumerate(lines):
    d.text((x + 24, y + 30 + 30 * i), t, fill="#26323f", font=f2)
dst = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else FT / "img" / "video-room-safety.png"
out.save(dst)
print("wrote", dst, out.size)
