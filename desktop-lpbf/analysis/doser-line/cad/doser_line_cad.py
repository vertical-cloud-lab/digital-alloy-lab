"""Concept CAD of the doser line on FT-1T3 (issue #347): a stepped powder-doser tube hanging from a load cell on a
fixed y-axis bridge over the plate's -x end. It replaces FT-1T3's hopper (MK-28) on the carriage, which then carries
only the Ø3 silicone cord, on a new clamp bracket where MK-28c holds it today (17 mm behind the carriage's center).
With the carriage parked to dose (its center at x -64, the cord at -81), the doser lays a 52 mm line on the well
block's margin at x -62, 19 mm ahead of the cord and 6 mm before the plate, then parks at the front (y -82), out of
the scanned beam and the carriage's sweep, while the cord spreads the line and the laser scans. Simple solids for layout, clearances
and a render; not a part drawing. Nothing here touches fast-track/cad (other runs are reworking it): the plate, well
block, MK-27 gas bodies and the arm are drawn from the numbers in fast-track/README.md and ft_model.py (T3, RC150).

Why a bridge and not the carriage: on the carriage the tube (rising toward +x, 22.5 deg) would go wherever the cord
goes. At the lasing park (cord at +76.5) its far end would sit at x ~250, past the box's inner wall at x ~173; even a
stroke that ends at the overflow (+65) puts it at ~240. Only a short Ø10 tube (<= 107 mm, ~9 g, a refill every ~13
layers at 40 µm) would fit there, and it would have to lase with the carriage at -64. The bridge keeps the doser
fixed in x, so the full stepped tube fits, and adds nothing to the X-LSM150B's load.

    xvfb-run -a -s "-screen 0 1600x1200x24" /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/cad/doser_line_cad.py
Writes cad/out/doser_line_ft1t3.step, .stl, ../out/cad_*.png and ../out/cad_clearances.json.

Frame (FT-1T3's, moved to the plate's center): mm, origin at the plate's top center, x along the recoat stroke (blade
moves +x), y across the plate (the gas nozzle at -y), z up. The carriage parks at x -64 to dose and at +76.5 while
lasing; the box's inner walls are at x -229 / +173 and y -114 / +187 (ft_model.py: deck_c, box_in).
"""
import json
import math
import os

import cadquery as cq
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTC = os.path.join(HERE, "out")
OUTF = os.path.normpath(os.path.join(HERE, "..", "out"))

TILT = 22.5                     # deg, tube axis above horizontal, rising toward +x
X_CAR = -64.0                   # the carriage's center parked to dose (ft_model.py T3 park, ftctl park_left_x)
X_BLADE = X_CAR - 17.0          # the cord's center there (MK-28c's place: 2 mm behind the hopper's 30 mm body)
X_LINE = -62.0                  # the line, on the well block's margin (the block runs to x -68, the plate starts at
                                # -56, the blanks at -52); its heap spans about -64.5 to -59.5
LEAD = X_LINE - X_BLADE         # 19 mm ahead of the cord's center
H_EXIT = 5.0                    # exit center above the powder plane (the DEM's L2 deck)
L_METER = 56.0                  # Ø10 metering section: long enough that the Ø32 reservoir clears the 15 mm collector
R_METER = 5.5                   # its outside: a Ø11 x 0.5 stainless tube round the Ø10 bore
LINE = 52.0                     # the line: |y| <= 26, the Ø11 tube 1 mm clear of the nozzle and collector faces at |y| 32.5
Y_PARK = -82.0                  # the doser's park between lines: in front of the gas nozzle, out of the beam
X_BR = (-64.0, -50.0)           # the bridge's rail (a lead-screw slide) in x: clear of the scanned beam (x >= -44 there)
Z_BR = (64.0, 74.0)
Z_CORD = 1.5                    # cord center above the powder plane (Ø3 cord touching it)
BOX_IN = dict(x=(-229.3, 173.3), y=(-114.0, 187.0))    # world y (-105.5, 195.5) moved by the plate's y 8.5
APEX = (0.0, -15.0, 298.0)      # the scan head's pivot, roughly: over the window stack (world y -6.5), at the lens's WD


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


def model(x_carriage=X_CAR, y_doser=-LINE / 2):
    parts = {}
    # bed: plate on its heater plate in the well block (top at z 0)
    parts["Plate 112 x 51"] = box(-56, 56, -25.5, 25.5, -6, 0)
    blk = box(-68, 68, -45.5, 45.5, -40, 0).cut(box(-56.1, 56.1, -25.6, 25.6, -41, 1))
    parts["Well block 136 x 91"] = blk
    parts["Overflow slot"] = box(56.1, 66, -25.6, 25.6, -6, -0.2)
    # MK-27's slot nozzle (front, -y; 14 tall) and exhaust collector (back, +y; 15 tall), from ft_model.py's t3_gas()
    # moved to the plate's center (world y 8.5 -> 0): faces 7 mm off the plate's edges, |x| <= 67.5
    parts["Gas nozzle"] = box(-67.5, 67.5, -60.5, -32.5, 0, 14)
    parts["Collector"] = box(-67.5, 67.5, 32.5, 52.5, 0, 15)
    # carriage arm from the X-LSM150B at y 106, over the collector, to a bracket carrying the cord clamp (the hopper off)
    xa = x_carriage
    xc = xa - 17.0
    parts["Carriage arm"] = box(xc - 4, xa + 10, -30, 106, 24, 34)
    parts["Cord clamp"] = box(xc - 4, xc + 4, -28.5, 28.5, 3, 24)
    cord = cq.Workplane("XZ").center(xc, Z_CORD).circle(1.5).extrude(-57).translate((0, -28.5, 0))
    parts["Silicone cord Ø3"] = cord
    # the bridge: a post at the front wall and a y lead-screw slide cantilevered from it to y +34
    parts["Bridge post"] = box(X_BR[0], X_BR[1], -112, -100, -40, Z_BR[1])
    parts["Bridge slide (NEMA 11 lead screw, 120 mm travel)"] = box(X_BR[0], X_BR[1], -112, 34, Z_BR[0], Z_BR[1])
    yd = y_doser
    parts["Slide carriage"] = box(X_BR[0] - 2, X_BR[1] + 2, yd - 12, yd + 12, Z_BR[0] - 6, Z_BR[0])
    parts["Load cell (1 kg, single point)"] = box(X_BR[0] + 1, X_BR[1] - 1, yd - 6, yd + 6, 42, Z_BR[0] - 6)
    # the tube: a Ø10 metering section at the outlet, a 12 mm cone, a Ø32 reservoir section (the stepped tube)
    a = math.radians(TILT)
    u = np.array([math.cos(a), 0.0, math.sin(a)])
    nrm = np.array([-math.sin(a), 0.0, math.cos(a)])     # up, normal to the tube
    outlet = np.array([X_LINE, yd, H_EXIT])            # exit center above the powder plane (fixed in x: the bridge)
    p = outlet.copy()
    parts["Funnel and Ø2.5 exit"] = cone_along(tuple(p), u, 6, 2.2, R_METER)
    p = p + 6 * u
    parts["Metering section Ø10 (2-start flight)"] = tube_along(tuple(p), u, L_METER, R_METER, 5.0)
    p = p + L_METER * u
    parts["Cone to the reservoir"] = cone_along(tuple(p), u, 12, R_METER, 18.0)
    p = p + 12 * u
    res0 = p.copy()
    parts["Reservoir section Ø32 x 100"] = tube_along(tuple(p), u, 100, 18.0, 16.0)
    gear_p = p + 30 * u
    parts["44T gear"] = tube_along(tuple(gear_p), u, 8, 24.0, 18.0)
    cap_p = p + 100 * u
    parts["Fill cap"] = tube_along(tuple(cap_p), u, 6, 18.5)
    # the motor beside the gear (NEMA 11, 28 x 28 x 45; a 20T pinion meshing 34 mm off the tube's axis), on the +y
    # side: parked at y -82 it stays 4 mm in front of the carriage arm's sweep (y >= -30)
    mp = gear_p
    parts["NEMA 11 + 20T pinion"] = box(mp[0] - 14, mp[0] + 14, yd + 20, yd + 48, mp[2] - 20, mp[2] + 8)
    # the cradle: a strap over the tube, parallel to it, 23 mm above the axis, from under the load cell to the cap,
    # with two bearing hangers (drawn as blocks) round the metering section and the reservoir
    c0 = outlet + 21 * u + 23 * nrm                    # x -51.4: in front of the carriage arm's +x face (-54)
    c1 = cap_p + 23 * nrm
    L = float(np.linalg.norm(c1 - c0))
    strap = (cq.Workplane("XY").box(L, 20, 4).rotate((0, 0, 0), (0, 1, 0), -math.degrees(math.atan2(c1[2] - c0[2], c1[0] - c0[0])))
             .translate(tuple((c0 + c1) / 2)))
    parts["Cradle"] = strap
    hang = []
    for s_ in (30.0, 6 + L_METER + 12 + 60):
        q = outlet + s_ * u
        r_ = R_METER if s_ < 6 + L_METER else 18.0
        top = q + 23 * nrm
        hang.append(box(q[0] - 4, q[0] + 4, yd - 6, yd + 6, q[2] + r_ - 1, top[2]))
    parts["Bearing hangers"] = hang[0].union(hang[1])
    # from the load cell (over the arm, z >= 42) a bracket runs +x to a drop at x -52..-46, 2 mm past the arm's +x face
    parts["Hanger under the load cell"] = box(X_BR[0] + 1, -46, yd - 5, yd + 5, 40, 42).union(
        box(-52, -46, yd - 5, yd + 5, c0[2] - 1, 42))
    # the line laid so far (a 2.2 mm ridge, 7 mm wide) from y -26 to the doser
    y0, y1 = -LINE / 2, min(yd, LINE / 2)
    if y1 > y0 + 1:
        ridge = (cq.Workplane("XZ").polyline([(X_LINE - 3.8, 0), (X_LINE + 3.8, 0), (X_LINE, 2.2)]).close()
                 .extrude(-(y1 - y0)).translate((0, y0, 0)))
        parts["Powder line"] = ridge
    return parts


def beam_envelope():
    """The scanned beam: a pyramid from the plate's corners to the scan head's pivot, cut at the cover slide (z 130)."""
    zc = 130.0
    f = (APEX[2] - zc) / APEX[2]
    lo = cq.Workplane("XY").rect(112, 51).val()
    hi = (cq.Workplane("XY").workplane(offset=zc).center(APEX[0] * (1 - f), APEX[1] * (1 - f))
          .rect(112 * f, 51 * f).val())
    return cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.assembleEdges(lo.Edges()),
                                                      cq.Wire.assembleEdges(hi.Edges())], True))


COLORS = {"Plate 112 x 51": "#8f9aa6", "Well block 136 x 91": "#c9ced4", "Overflow slot": "#5d6670",
          "Gas nozzle": "#7fb3d5", "Collector": "#7fb3d5", "Carriage arm": "#9aa5b1", "Cord clamp": "#9aa5b1",
          "Silicone cord Ø3": "#d9534f", "Bridge post": "#5b6f82", "Bridge slide (NEMA 11 lead screw, 120 mm travel)": "#5b6f82",
          "Slide carriage": "#40505f", "Hanger under the load cell": "#5b6f82", "Bearing hangers": "#5b6f82",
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
        op = {"Gas nozzle": 0.15, "Well block 136 x 91": 0.35, "Collector": 0.35, "Cradle": 0.6, "Carriage arm": 0.5,
              "Cord clamp": 0.6, "Scanned beam (to z 130)": 0.25, "Bridge slide (NEMA 11 lead screw, 120 mm travel)": 0.7,
              "Bridge post": 0.7}.get(k, 1.0)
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


DOSER = ["Funnel and Ø2.5 exit", "Metering section Ø10 (2-start flight)", "Cone to the reservoir",
         "Reservoir section Ø32 x 100", "44T gear", "Fill cap", "NEMA 11 + 20T pinion", "Cradle", "Bearing hangers",
         "Hanger under the load cell", "Load cell (1 kg, single point)", "Slide carriage"]


def clearances():
    """Smallest gaps (mm; 0 = touching or overlapping) between the doser and what is around it: at both ends of the
    line (carriage parked to dose), and parked at y -82 against the carriage's whole sweep (-64 to +76.5), the scanned
    beam and the box's walls. The bridge itself is checked against the beam and the sweep."""
    out = {}

    def gap(a, b):
        return round(float(a.val().distance(b.val())), 2)

    for yd in (-LINE / 2, LINE / 2):
        P = model(y_doser=yd)
        for f in ("Gas nozzle", "Collector", "Well block 136 x 91", "Plate 112 x 51", "Cord clamp", "Carriage arm",
                  "Silicone cord Ø3"):
            g = min(gap(P[m], P[f]) for m in DOSER)
            out[f"dosing, y {yd:+.0f}: doser to {f}"] = g
    P = model(y_doser=Y_PARK)
    sweep = box(X_BLADE - 4, 76.5 + 10, -30, 106, 24, 34).union(box(X_BLADE - 4, 76.5 - 17 + 4, -28.5, 28.5, 0, 24))
    beam = beam_envelope()
    for nm, other in (("the carriage's sweep (arm, clamp, cord)", sweep), ("the scanned beam", beam),
                      ("the gas nozzle", P["Gas nozzle"])):
        out[f"parked, y {Y_PARK:+.0f}: doser to {nm}"] = min(gap(P[m], other) for m in DOSER)
    lo = min(P[m].val().BoundingBox().ymin for m in DOSER)
    out[f"parked, y {Y_PARK:+.0f}: doser to the box's front wall"] = round(lo - BOX_IN["y"][0], 2)
    xmax = max(P[m].val().BoundingBox().xmax for m in DOSER)
    out["doser's far end to the box's +x wall"] = round(BOX_IN["x"][1] - xmax, 2)
    for b in ("Bridge slide (NEMA 11 lead screw, 120 mm travel)", "Bridge post"):
        out[f"{b.split(' (')[0].lower()} to the scanned beam"] = gap(P[b], beam)
        out[f"{b.split(' (')[0].lower()} to the carriage's sweep"] = gap(P[b], sweep)
    # the same tube on the carriage instead (what the bridge avoids): its far end at the lasing park
    a = math.radians(TILT)
    axial = 6 + L_METER + 12 + 100 + 6
    out["on the carriage instead: tube's far end at the lasing park (x)"] = round(76.5 + (X_LINE - X_CAR) + axial * math.cos(a) + 18.5 * math.sin(a), 1)
    return out


if __name__ == "__main__":
    cl = clearances()
    os.makedirs(OUTF, exist_ok=True)
    json.dump(cl, open(os.path.join(OUTF, "cad_clearances.json"), "w"), indent=1)
    print(json.dumps(cl, indent=1))
    export(model(), "doser_line_ft1t3")
    P = model(y_doser=5.0)
    cam_iso = [(150, -420, 260), (-10, -10, 20), (0, 0, 1)]
    render(P, "cad_doser_line_iso.png", cam_iso,
           "FT-1T3 doser line (concept): stepped tube on a y-axis bridge, laying the line 19 mm ahead of the parked cord")
    cam_side = [(-5, -420, 30), (-5, 0, 30), (0, 0, 1)]
    render(P, "cad_doser_line_side.png", cam_side, "Side view: 22.5° tube, exit 5 mm above the powder, the line 19 mm ahead of the cord")
    Pk = model(y_doser=Y_PARK)
    Pk["Scanned beam (to z 130)"] = beam_envelope()
    COLORS["Scanned beam (to z 130)"] = "#f7d774"
    cam_park = [(-330, -380, 330), (0, -20, 20), (0, 0, 1)]
    render(Pk, "cad_doser_line_parked.png", cam_park, "Parked at y -82 while the cord spreads and the laser scans")
    print("ok")
