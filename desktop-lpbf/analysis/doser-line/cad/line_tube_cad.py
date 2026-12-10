"""The line tube's metering section as a solid (issue #347), drawn from the geometry every line-tube DEM case ran
(dem/cases/L4_micro_primed_along.json): a Ø10 bore, a Ø4 core, two 1.2 mm flights at a 5 mm pitch, and a 6 mm funnel
from Ø8.6 down to a Ø2.5 exit. The whole part turns; the flights join the core to the wall.

    xvfb-run -a -s "-screen 0 1600x1200x24" /tmp/venv/bin/python desktop-lpbf/analysis/doser-line/cad/line_tube_cad.py

Writes cad/out/line_tube.step, .stl and ../out/cad_line_tube.png (a half section). The wall here is 1.5 mm (Ø13) for a
printed bench part; the machine's version (doser_line_cad.py) is a Ø11 x 0.5 stainless sleeve round the same bore,
with the flights and core printed as an insert. The metering section is 56 mm from the exit, as in doser_line_cad.py;
a plain 8 mm collar at its top is where the 12 mm cone to the Ø32 reservoir, or the rig's drive, joins it. Untested:
whether the flights print cleanly inside the bore is the first thing the bench checks.
"""
import json
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
OUTC = os.path.join(HERE, "out")
OUTF = os.path.normpath(os.path.join(HERE, "..", "out"))
CASE = os.path.normpath(os.path.join(HERE, "..", "dem", "cases", "L4_micro_primed_along.json"))

G = json.load(open(CASE))["geometry"]
BORE_R, CORE_R, PITCH, FLIGHT_T = G["bore_r"], G["core_r"], G["pitch"], G["flight_t"]
STARTS, FUNNEL_H, FUNNEL_TOP_R, EXIT_R = G["starts"], G["funnel_h"], G["funnel_top_r"], G["exit_r"]
WALL = 1.5                       # printed wall
L_METER = 56.0                   # exit to the top of the flights (doser_line_cad.py's L_METER)
COLLAR = 8.0                     # plain bore above the flights
LEAD = PITCH * STARTS            # each start advances one lead per turn: two starts, 5 mm apart, 10 mm lead
R_OUT = BORE_R + WALL


def body():
    """The wall, the funnel and the collar as one solid of revolution (z up from the exit)."""
    top = L_METER + COLLAR
    pts = [(EXIT_R, 0.0), (R_OUT, 0.0), (R_OUT, top), (BORE_R, top), (BORE_R, FUNNEL_H), (FUNNEL_TOP_R, FUNNEL_H)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def flight(phase_deg):
    """One start: a 1.2 mm thick ribbon from the core to the bore, swept along a helix of the start's lead."""
    h = L_METER - FUNNEL_H
    helix = cq.Wire.makeHelix(pitch=LEAD, height=h, radius=CORE_R - 0.3)
    w = BORE_R - CORE_R + 0.6                                     # overlaps the core and the wall by 0.3 mm
    prof = cq.Workplane("XZ").center(CORE_R - 0.3 + w / 2, 0).rect(w, FLIGHT_T)
    f = prof.sweep(cq.Workplane(obj=helix), isFrenet=True)
    return f.translate((0, 0, FUNNEL_H)).rotate((0, 0, 0), (0, 0, 1), phase_deg)


def build():
    core = cq.Workplane("XY").workplane(offset=FUNNEL_H).circle(CORE_R).extrude(L_METER - FUNNEL_H)
    part = body().union(core)
    for k in range(STARTS):
        part = part.union(flight(360.0 * k / STARTS))
    return part


def render(part, fn):
    import numpy as np
    import pyvista as pv
    pv.OFF_SCREEN = True
    half = part.cut(cq.Workplane("XY").box(40, 20, 200, centered=(True, False, True)))   # drop y > 0
    verts, tris = half.val().tessellate(0.05, 0.3)
    pts = np.array([(v.x, v.y, v.z) for v in verts])
    faces = np.hstack([[3, *t] for t in tris])
    pl = pv.Plotter(off_screen=True, window_size=(900, 1300))
    pl.set_background("white")
    pl.add_mesh(pv.PolyData(pts, faces), color="#2b6cd2", smooth_shading=False, specular=0.2)
    pl.camera_position = [(0, 160, 32), (0, 0, 32), (0, 0, 1)]   # looking into the cut face (y = 0)
    pl.camera.elevation = 12
    pl.camera.azimuth = 30
    pl.add_text("Line tube, metering section (half section)\nØ10 bore, Ø4 core, 2 starts at 5 mm pitch, 1.2 mm flights;\n"
                "6 mm funnel to a Ø2.5 exit (bottom)", font_size=11, color="black")
    pl.screenshot(fn)
    pl.close()


def main():
    os.makedirs(OUTC, exist_ok=True)
    part = build()
    s = part.val()
    vol = s.Volume()
    info = dict(valid=bool(s.isValid()), volume_mm3=round(vol, 1), height_mm=L_METER + COLLAR, od_mm=2 * R_OUT,
                bore_mm=2 * BORE_R, core_mm=2 * CORE_R, pitch_mm=PITCH, lead_mm=LEAD, starts=STARTS,
                flight_t_mm=FLIGHT_T, funnel_h_mm=FUNNEL_H, funnel_top_mm=2 * FUNNEL_TOP_R, exit_mm=2 * EXIT_R,
                mass_g_PC=round(vol * 1.2e-3, 1))
    cq.exporters.export(part, os.path.join(OUTC, "line_tube.step"))
    cq.exporters.export(part, os.path.join(OUTC, "line_tube.stl"), tolerance=0.02, angularTolerance=0.1)
    render(part, os.path.join(OUTF, "cad_line_tube.png"))
    json.dump(info, open(os.path.join(OUTC, "line_tube.json"), "w"), indent=1)
    print(info)


if __name__ == "__main__":
    main()
