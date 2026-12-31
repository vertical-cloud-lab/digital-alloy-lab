import math, sys
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/tmp/photoE_fit/scripts")
import fit as F
import fit2 as F2
import chamber_proj as CP

cam = np.load("/tmp/photoE_fit/cam2_fixed.npy"); f = 3000.0
sc = trimesh.load("/tmp/repowder_e80a925/repowder.glb", file_type="glb")
im = Image.open("/tmp/photos_x/8182.jpg").convert("RGB")
d = ImageDraw.Draw(im)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)


def edges(name, color, w=4, angle=25.0):
    m = sc.geometry[name].copy(); m.merge_vertices()
    E = m.face_adjacency_edges[m.face_adjacency_angles > math.radians(angle)]
    for a, b in E:
        uv, z = F.project(cam, m.vertices[[a, b]], f)
        if (z > 0).all():
            d.line([tuple(uv[0]), tuple(uv[1])], fill=color, width=w)


def chamber(xc, color, ztop=1130.0, w=6):
    r = 120.0
    pts = [(-403.0, -120.0), (xc, -120.0)] + [(xc + r * math.cos(a), r * math.sin(a))
                                             for a in np.linspace(-math.pi / 2, math.pi / 2, 60)[1:-1]] + [(xc, 120.0), (-403.0, 120.0)]
    uv, _ = F.project(cam, np.c_[pts, np.full(len(pts), ztop)], f)
    d.line([tuple(p) for p in uv], fill=color, width=w)
    s0 = CP.silhouette_x(cam, xc, r, ztop, f); s1 = CP.silhouette_x(cam, xc, r, ztop - 600, f)
    d.line([(s0[0], s0[1]), (s1[0], s1[1])], fill=color, width=w)
    a0, _ = F.project(cam, np.array([[xc, -120.0, ztop], [xc, -120.0, ztop - 600]]), f)
    d.line([tuple(a0[0]), tuple(a0[1])], fill=color, width=w)


edges("cabinet", (255, 230, 0))
edges("main_switch", (0, 255, 0))
edges("furnace_body", (255, 0, 255))
edges("chamber_slots", (0, 255, 255), w=3)
edges("hood_knob", (255, 80, 80))
chamber(-58.0, (255, 40, 40))       # refined: tip 62
chamber(62.0, (40, 110, 255))       # PR: tip 182
# the photo's seam and right silhouette (picked)
for x, y0, y1 in ((1343.0, 3450.0, 3990.0), (1609.0, 3430.0, 3990.0)):
    for yy in np.arange(y0, y1, 60):
        d.line([(x, yy), (x, yy + 30)], fill=(255, 255, 255), width=5)
for n, p, i, w, note in F2.PICKS:
    uv, _ = F.project(cam, np.array([p]), f)
    x, y = i
    d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=(0, 255, 0), width=5)
    d.line([(x, y), tuple(uv[0])], fill=(255, 0, 0), width=4)
lines = ["Photo E (8182) with a camera fitted to the cabinet's corners and edges, the switch plate and the lid knob",
         "(byu-vcl e80a925; RMS 42 px). Chamber top at z 1130, D outline, round end r 120:",
         "  RED  = refined model, tip x 62      BLUE = this PR's scene3d.py, tip x 182",
         "  white dashes = the photo's seam and right edge of the round end (best fit: tip x 184)",
         "  yellow cabinet, magenta furnace body, cyan front slots, green switch plate (model, same camera)"]
for k, t in enumerate(lines):
    d.text((40, 40 + 52 * k), t, fill=(255, 30, 30) if k != 2 else (255, 255, 255), font=font,
           stroke_width=3, stroke_fill=(0, 0, 0))
im.save("/tmp/photoE_fit/overlay.jpg", quality=88)
z = im.crop((880, 2620, 2280, 4000))
z.save("/tmp/photoE_fit/overlay_zoom.jpg", quality=90)
s = z.copy(); s.thumbnail((1400, 1400)); s.save("/tmp/photoE_fit/overlay_zoom_small.jpg", quality=85)
print("ok")
