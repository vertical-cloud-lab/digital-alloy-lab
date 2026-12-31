import math, sys
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/tmp/photoE_fit/scripts")
import fit as F
import chamber_proj as CP

cam_tag = sys.argv[1] if len(sys.argv) > 1 else "cam2_fixed"
cam = np.load(f"/tmp/photoE_fit/{cam_tag}.npy")
f = None if len(cam) > 6 else 3000.0
sc = trimesh.load("/tmp/repowder_e80a925/repowder.glb", file_type="glb")
G = sc.geometry
im = Image.open("/tmp/photos_x/8182.jpg").convert("RGB")
d = ImageDraw.Draw(im)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)


def seg2d(P):
    uv, z = F.project(cam, np.asarray(P, float), f)
    return uv, z


def draw_edges(name, color, angle=25.0, width=3):
    m = G[name].copy(); m.merge_vertices()
    ang = m.face_adjacency_angles
    E = m.face_adjacency_edges[ang > math.radians(angle)]
    # boundary edges too
    for a, b in E:
        uv, z = seg2d(m.vertices[[a, b]])
        if (z > 0).all():
            d.line([tuple(uv[0]), tuple(uv[1])], fill=color, width=width)


def d_outline(x0, xc, y0, y1, n=60):
    r = (y1 - y0) / 2
    pts = [(x0, y0), (xc, y0)]
    for a in np.linspace(-math.pi / 2, math.pi / 2, n)[1:-1]:
        pts.append((xc + r * math.cos(a), (y0 + y1) / 2 + r * math.sin(a)))
    pts += [(xc, y1), (x0, y1), (x0, y0)]
    return np.array(pts)


def draw_chamber(xc, ztop, color, width=4):
    ol = d_outline(-403.0, xc, -120.0, 120.0)
    for z in (ztop,):
        P = np.c_[ol, np.full(len(ol), z)]
        uv, _ = seg2d(P)
        d.line([tuple(p) for p in uv], fill=color, width=width)
    # the front seam (vertical) and the right silhouette, down 400 mm
    for z0, z1 in ((ztop, ztop - 500.0),):
        uv, _ = seg2d([(xc, -120.0, z0), (xc, -120.0, z1)])
        d.line([tuple(uv[0]), tuple(uv[1])], fill=color, width=width)
        s0 = CP.silhouette_x(cam, xc, 120.0, z0, f)
        s1 = CP.silhouette_x(cam, xc, 120.0, z1, f)
        d.line([(s0[0], s0[1]), (s1[0], s1[1])], fill=color, width=width)


for name, col in (("cabinet", (255, 255, 0)), ("side_door_r", (255, 200, 0)), ("main_switch", (0, 255, 0)),
                  ("hmi_screen", (0, 255, 255)), ("hmi", (0, 180, 255)), ("furnace_body", (255, 0, 255)),
                  ("hood", (255, 120, 255)), ("hood_window_plate", (255, 255, 255)), ("hood_knob", (255, 60, 60)),
                  ("latch_lever", (255, 150, 0)), ("stack_cover", (160, 255, 160)), ("platform", (200, 200, 255)),
                  ("chamber_slots", (120, 255, 255))):
    draw_edges(name, col)
draw_chamber(-58.0, 1130.0, (255, 40, 40))         # refined: tip 62
draw_chamber(62.0, 1130.0, (40, 120, 255))         # PR: tip 182
draw_chamber(62.0, 1070.0, (40, 120, 255), 2)
draw_chamber(-58.0, 1070.0, (255, 40, 40), 2)
# picks
for p in __import__("fit2").PICKS:
    uv, _ = seg2d([p[1]])
    x, y = p[2]
    d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(0, 255, 0), width=4)
    d.line([(x, y), tuple(uv[0])], fill=(255, 0, 0), width=3)
d.text((40, 40), "red: refined model's chamber (tip x 62); blue: PR's (tip x 182); thick: top z 1130, thin: 1070",
       fill=(255, 0, 0), font=font)
d.text((40, 90), f"camera {cam_tag}: fitted on the cabinet's corners and edges, the switch plate and the lid knob",
       fill=(255, 0, 0), font=font)
im.save(f"/tmp/photoE_fit/overlay_{cam_tag}.jpg", quality=88)
z = im.crop((900, 2550, 2300, 3950))
z.save(f"/tmp/photoE_fit/overlay_zoom_{cam_tag}.jpg", quality=90)
print("ok")
