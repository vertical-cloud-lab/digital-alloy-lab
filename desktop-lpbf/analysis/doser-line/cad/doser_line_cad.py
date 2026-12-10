"""Concept CAD of the doser line on FT-1T3 (issue #347): a stepped powder-doser tube on a y-shuttle on the recoater's
carriage, laying a 55 mm line 9 mm ahead of the Ø3 silicone cord. Simple solids for layout and a render; not a part
drawing. Nothing here touches fast-track/cad (other runs are reworking it): the plate, well block and arm are drawn
from the numbers in fast-track/README.md and ft_model.py (T3, RC150).

    xvfb-run -a -s "-screen 0 1600x1200x24" /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/cad/doser_line_cad.py
Writes cad/out/doser_line_ft1t3.step, .stl and ../out/cad_*.png.

Frame (FT-1T3's): mm, origin at the plate's top centre, x along the recoat stroke (blade moves +x), y across the plate,
z up. The carriage parks at x -64 to dose (the hopper's park today) and at +76.5 while lasing.
"""
import math
import os

import cadquery as cq
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTC = os.path.join(HERE, "out")
OUTF = os.path.normpath(os.path.join(HERE, "..", "out"))

TILT = 22.5                     # deg, tube axis above horizontal, rising toward +x
X_BLADE = -64.0 + 9.0           # the cord's centre when parked to dose (the hopper's park; 9 mm in front of its outlet slot)
LEAD = 9.0                      # line ahead of the cord's centre
LINE = 55.0
Z_CORD = 1.5                    # cord centre above the powder plane (Ø3 cord touching it)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def tube_along(p0, direction, length, r_out, r_in=0.0):
    d = np.array(direction, float)
    d /= np.linalg.norm(d)
    s = cq.Solid.makeCylinder(r_out, length, cq.Vector(*p0), cq.Vector(*d))
    if r_in > 0:
        s = s.cut(cq.Solid.makeCylinder(r_in, length, cq.Vector(*p0), cq.Vector(*d)))
    return cq.Workplane("XY").add(s)


def cone_along(p0, direction, length, r0, r1):
    d = np.array(direction, float)
    d /= np.linalg.norm(d)
    return cq.Workplane("XY").add(cq.Solid.makeCone(r0, r1, length, cq.Vector(*p0), cq.Vector(*d)))


def model(x_carriage=X_BLADE, y_doser=-LINE / 2):
    parts = {}
    # bed: plate on its heater plate in the well block (top at z 0), three blanks below the powder plane
    parts["Plate 112 x 51"] = box(-56, 56, -25.5, 25.5, -6, 0)
    blk = box(-68, 68, -45.5, 45.5, -40, 0).cut(box(-56.1, 56.1, -25.6, 25.6, -41, 1))
    parts["Well block 136 x 91"] = blk
    parts["Overflow slot"] = box(56.1, 66, -25.6, 25.6, -6, -0.2)
    # gas nozzle (front, -y) and collector (back, +y), 15 mm tall bodies along x
    parts["Gas nozzle"] = box(-62, 62, -45, -32.5, 0, 15)
    parts["Collector"] = box(-67.5, 67.5, 32.5, 47.5, 0, 15)
    # carriage arm from the X-LSM150B at y 106 to the blade, over the collector
    xc = x_carriage
    parts["Carriage arm"] = box(xc - 10, xc + 10, -30, 106, 24, 34)
    parts["Cord clamp"] = box(xc - 4, xc + 4, -28.5, 28.5, 3, 24)
    cord = cq.Workplane("XZ").center(xc, Z_CORD).circle(1.5).extrude(-57).translate((0, -28.5, 0))
    parts["Silicone cord Ø3"] = cord
    # y-shuttle: a 90 mm rail on the arm's +x face, a block, the load cell, the doser's cradle
    parts["Shuttle rail (NEMA 8 lead-screw slide)"] = box(xc + 10, xc + 22, -45, 45, 24, 34)
    yd = y_doser
    parts["Shuttle block"] = box(xc + 10, xc + 30, yd - 12, yd + 12, 34, 44)
    parts["Load cell (1 kg, single point)"] = box(xc + 14, xc + 26, yd - 6, yd + 6, 44, 52)
    # the tube: a Ø10 metering section at the outlet, a 12 mm cone, a Ø32 reservoir section (the stepped tube)
    a = math.radians(TILT)
    u = np.array([math.cos(a), 0.0, math.sin(a)])
    outlet = np.array([xc + LEAD, yd, 9.0])            # exit centre, 9 mm above the powder plane
    p = outlet.copy()
    parts["Funnel and Ø2.5 exit"] = cone_along(tuple(p), u, 6, 2.2, 7.0)
    p = p + 6 * u
    parts["Metering section Ø10 (2-start flight)"] = tube_along(tuple(p), u, 24, 7.0, 5.0)
    p = p + 24 * u
    parts["Cone to the reservoir"] = cone_along(tuple(p), u, 12, 7.0, 18.0)
    p = p + 12 * u
    parts["Reservoir section Ø32 x 100"] = tube_along(tuple(p), u, 100, 18.0, 16.0)
    gear_p = p + 30 * u
    parts["44T gear"] = tube_along(tuple(gear_p), u, 8, 24.0, 18.0)
    cap_p = p + 100 * u
    parts["Fill cap"] = tube_along(tuple(cap_p), u, 6, 18.5)
    # the motor beside the gear (NEMA 11, 28 x 28 x 45), on the cradle
    mp = gear_p + np.array([0, 0, 0])
    parts["NEMA 11 + 20T pinion"] = box(mp[0] - 14, mp[0] + 14, yd + 26, yd + 54, mp[2] - 20, mp[2] + 8)
    parts["Cradle"] = box(xc + 14, xc + 70, yd - 20, yd + 56, 52, 56)
    # the line laid so far (a 2.2 mm ridge, 7 mm wide) from y -27.5 to the doser
    y0, y1 = -LINE / 2, min(yd, LINE / 2)
    if y1 > y0 + 1:
        ridge = (cq.Workplane("XZ").polyline([(xc + LEAD - 3.8, 0), (xc + LEAD + 3.8, 0), (xc + LEAD, 2.2)]).close()
                 .extrude(-(y1 - y0)).translate((0, y0, 0)))
        parts["Powder line"] = ridge
    return parts


COLORS = {"Plate 112 x 51": "#8f9aa6", "Well block 136 x 91": "#c9ced4", "Overflow slot": "#5d6670",
          "Gas nozzle": "#7fb3d5", "Collector": "#7fb3d5", "Carriage arm": "#9aa5b1", "Cord clamp": "#9aa5b1",
          "Silicone cord Ø3": "#d9534f", "Shuttle rail (NEMA 8 lead-screw slide)": "#5b6f82", "Shuttle block": "#5b6f82",
          "Load cell (1 kg, single point)": "#f0ad4e", "Funnel and Ø2.5 exit": "#2b6cd2",
          "Metering section Ø10 (2-start flight)": "#2b6cd2", "Cone to the reservoir": "#2b6cd2",
          "Reservoir section Ø32 x 100": "#2b6cd2", "44T gear": "#1f3f73", "Fill cap": "#1f3f73",
          "NEMA 11 + 20T pinion": "#333333", "Cradle": "#5b6f82", "Powder line": "#b0896b"}


def export(parts, stem):
    os.makedirs(OUTC, exist_ok=True)
    asm = cq.Assembly()
    for k, v in parts.items():
        asm.add(v, name=k.replace(" ", "_").replace("/", "_"), color=cq.Color(COLORS.get(k, "#999999")))
    asm.save(os.path.join(OUTC, f"{stem}.step"))
    comp = cq.Workplane("XY")
    for v in parts.values():
        comp = comp.add(v.vals())
    cq.exporters.export(cq.Compound.makeCompound([s for v in parts.values() for s in v.vals()]),
                        os.path.join(OUTC, f"{stem}.stl"), tolerance=0.2, angularTolerance=0.3)


def render(parts, fn, cam, title):
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=(1400, 950))
    pl.set_background("white")
    for k, v in parts.items():
        shape = cq.Compound.makeCompound(v.vals())
        vs, ts = shape.tessellate(0.15, 0.25)
        if not ts:
            continue
        pts = np.array([(p.x, p.y, p.z) for p in vs])
        faces = np.hstack([[3, *t] for t in ts])
        mesh = pv.PolyData(pts, faces)
        op = {"Gas nozzle": 0.15, "Well block 136 x 91": 0.35, "Collector": 0.35, "Cradle": 0.5, "Carriage arm": 0.5,
              "Cord clamp": 0.6}.get(k, 1.0)
        pl.add_mesh(mesh, color=COLORS.get(k, "#999999"), opacity=op, smooth_shading=True, specular=0.3,
                    ambient=0.25, diffuse=0.85)
    pl.camera_position = cam
    pl.enable_parallel_projection() if False else None
    img = pl.screenshot(return_img=True)
    pl.close()
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except OSError:
        f = f2 = None
    d.text((20, 15), title, fill=(20, 20, 20), font=f)
    keys = [k for k in parts if k in COLORS]
    y = 60
    for k in keys:
        d.rectangle((20, y + 3, 36, y + 17), fill=COLORS[k])
        d.text((44, y), k, fill=(40, 40, 40), font=f2)
        y += 22
    os.makedirs(OUTF, exist_ok=True)
    im.save(os.path.join(OUTF, fn))


if __name__ == "__main__":
    P = model(y_doser=5.0)
    export(model(), "doser_line_ft1t3")
    cam_iso = [(120, -430, 230), (-15, 0, 15), (0, 0, 1)]
    render(P, "cad_doser_line_iso.png", cam_iso,
           "FT-1T3 doser line (concept): stepped tube on a y-shuttle on the recoater carriage, laying the line 9 mm ahead of the cord")
    cam_side = [(-5, -420, 30), (-5, 0, 25), (0, 0, 1)]
    render(P, "cad_doser_line_side.png", cam_side, "Side view: 22.5° tube, outlet 9 mm above the plate, the cord behind the line")
    print("ok")
