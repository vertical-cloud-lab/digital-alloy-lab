#!/usr/bin/env python3
"""The tall Ø40 build module (v40), the shared interface and the BYU-built screw drive in FT-1: CadQuery model and fit
check (issue 544, PR 562).

The plan (../README.md, sections A and B) gives the tall module's stack-up as arithmetic (../modules.py: Z,
PLATE_STACK, ROD, stackup(collar=True)). This draws it at FT-1's real levels (cad/ft_model.py: levels('FT-1') and
build('FT-1', bed='d40') for everything around it) and checks it at both ends of the 120 mm stroke.

Drawn here (simple solids at the right sizes; no threads or fillets):
  module    the well top (MK-03's 80 x 80 x 40 footprint and Macor standoffs) and a Ø52 tube bored Ø40.00 down to
            z -147, one piece (A45: "MK-40"); two well-top heaters; the Ø39.6 plate stack (substrate 6 + heater
            plate 24, rope wiper); the 1/2 x 0.035 in. 304 rod with its potted plug; the gland cap (z -147 to -159)
            with its purge fitting; three E8 blanks on a 3 mm base at the end of a build (bottom of the stroke only)
  interface the Ø57 port through the deck (MK-01) and the box floor (cut into copies of those two parts); port
            plate T (a 6061 ring, Ø100 x 20, two radial O-ring grooves on the tube's Ø52, a face O-ring groove)
  drive     the BYU-built screw piston (A07-A16, A43): an SFU1204 screw 250 mm long with a BK10 at the top, 7.4 mm
            under the box's underside, and a BF10 at the bottom; two 200 mm MGN12 rails on rail bases, two MGN12H
            carriages; a 1/2 in. 6061 tower plate hung from the two support rails by a hanger plate; one carriage
            arm (carriage plate, nut bracket and arm, one piece) reaching under the tube to a 20 mm split collar on
            the rod; the module plug (A41) on the carriage plate. The motor (closed-loop NEMA 17, 1-CL42T kit) and
            jaw coupler hang under the BF10: with the BK10 at the box's underside there is no room for them above it,
            so the screw's motor journal is at the BF10 end (see README.md)

Z = 0 is the powder plane; x is the recoat direction, y points to the back (ft_model's frame). The plate's top is
+5 at the top of the stroke (loading lift) and -115 at the bottom.

Run (from this folder):
  python3 tall_module.py           # build, check, write out/fit.json, out/tall-module.step, out/section-*.png and,
                                   # through xvfb-run if there is no display, out/iso-below.png  (about 6 min)
  python3 tall_module.py --quick   # skip the lift-out sweep and the renders
Needs CadQuery 2.8, numpy, matplotlib, shapely (ft_model's motion-powder parts) and, for the isometric render, VTK.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import replace

HERE = pathlib.Path(__file__).resolve().parent             # build-modules/cad
BM = HERE.parent                                            # build-modules
FT = BM.parent                                              # fast-track
OUT = HERE / "out"


def _iso_main(npz, png):                                    # the VTK render, run in its own process (needs a display)
    import numpy as np
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    d = np.load(npz, allow_pickle=True)
    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.SetSize(1600, 1200)
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    rw.AddRenderer(ren)
    for i, (rgb, op) in enumerate(zip(d["colors"], d["opac"])):
        V_, T_ = d[f"v{i}"], d[f"t{i}"]
        pts = vtk.vtkPoints()
        pts.SetData(numpy_to_vtk(np.ascontiguousarray(V_, dtype=float), deep=True))
        cells = np.hstack([np.full((len(T_), 1), 3), T_]).astype(np.int64).ravel()
        ca = vtk.vtkCellArray()
        ca.SetCells(len(T_), numpy_to_vtkIdTypeArray(cells, deep=True))
        pd = vtk.vtkPolyData()
        pd.SetPoints(pts)
        pd.SetPolys(ca)
        nm = vtk.vtkPolyDataNormals()
        nm.SetInputData(pd)
        nm.SetFeatureAngle(35)
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputConnection(nm.GetOutputPort())
        a = vtk.vtkActor()
        a.SetMapper(mp)
        a.GetProperty().SetColor(*rgb)
        a.GetProperty().SetOpacity(float(op))
        a.GetProperty().SetSpecular(0.15)
        ren.AddActor(a)
    ta = vtk.vtkTextActor()
    ta.SetInput(str(d["title"]))
    ta.GetTextProperty().SetFontSize(20)
    ta.GetTextProperty().SetColor(0.1, 0.1, 0.1)
    ta.GetTextProperty().SetBackgroundColor(1, 1, 1)
    ta.GetTextProperty().SetBackgroundOpacity(0.9)
    ta.SetDisplayPosition(20, 1140)
    ta.GetTextProperty().SetVerticalJustificationToTop()
    ren.AddActor2D(ta)
    cam = ren.GetActiveCamera()
    cam.SetFocalPoint(*d["focus"])
    cam.SetPosition(*d["eye"])
    cam.SetViewUp(0, 0, 1)
    cam.SetViewAngle(24)
    ren.ResetCameraClippingRange()
    rw.Render()
    w = vtk.vtkWindowToImageFilter()
    w.SetInput(rw)
    w.Update()
    p = vtk.vtkPNGWriter()
    p.SetFileName(png)
    p.SetInputConnection(w.GetOutputPort())
    p.Write()


if len(sys.argv) == 4 and sys.argv[1] == "iso":           # python3 tall_module.py iso <npz> <png>
    _iso_main(sys.argv[2], sys.argv[3])
    sys.exit(0)

sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(BM))
import cadquery as cq  # noqa: E402
import ft_model as M  # noqa: E402
import modules as MOD  # noqa: E402

box, cyl, tube, comp, V = M.box, M.cyl, M.tube, M.comp, cq.Vector
VOL_TOL = 0.5                                               # mm3, as cad/ft_checks.py

# --- the plan's numbers (modules.py), and FT-1's levels (ft_model.py) ----------------------------------------------
LV = M.levels("FT-1")
SU = MOD.stackup(collar=True)                               # the README's stack-up with the 20 mm split collar
STROKE, LIFT = SU["stroke"], 5.0
Z_BOX_UNDER = LV["under"]                                   # -64.605
Z_FLOOR = LV["floor_top"]                                   # -62.7: the box floor's inside = the deck's underside
Z_DECK_TOP = LV["deck_top"]                                 # -52.7
Z_BENCH = M.P["bench_z"]                                    # -272.6
SUB_T, HP_T = 6.0, 24.0                                     # MOD.PLATE_STACK = 30
PLATE_D, BORE_D, TUBE_OD = 39.6, 40.0, 52.0
Z_TUBE_BOT, Z_GLAND_BOT = SU["tube_bottom"], SU["gland_bottom"]       # -147, -159
CLAMP_H = SU["block_height"]                                # 20
Z_CLAMP_TOP = {"top": SU["block_top_at_top"], "bottom": SU["block_top_at_top"] - STROKE}   # -162, -282
Z_PLATE_TOP = {"top": LIFT, "bottom": LIFT - STROKE}        # +5, -115
WELL = M.P["well"]                                          # 80 x 80 x 40 (MK-03)
ROD_OD, ROD_WALL = MOD.ROD["od"], MOD.ROD["wall"]
SOCKET = M.P["socket"]                                      # rod 8 mm into the heater plate
PORT_D = 57.0
PT = dict(od=100.0, t=20.0, bore=52.1, grooves=(-71.0, -79.0), groove_w=4.8, groove_d=2.9,
          screws_r=42.0, screws_a=(60, 120, 240, 300), dowels=((0.0, 42.0), (0.0, -42.0)))   # port plate T (this file)
# the BYU drive: SFU1204 (Ø12, nut flange Ø42 x 8, body Ø22, 35 long); BK10 / BF10 (60 wide, 39 high, centre height 22,
# 25 / 20 long); MGN12 rail 12 x 8, MGN12H block 27 wide, 45.4 long, top 13 over the rail's base (HIWIN MG catalog);
# closed-loop NEMA 17 42.3 square, 48 body + 20 encoder; jaw coupler Ø25 x 30
XS = -72.0                                                  # the screw's axis (x, y = 0): 72 mm from the tube's axis
X_TP = XS - 22.0                                            # tower plate's front face (BK10's centre height 22)
Z_BK_TOP = -80.0                                            # BK10's top; its lock nut reaches -72 (7.4 under the box)
SCREW_L, BK_L, BF_L, LOCKNUT = 250.0, 25.0, 20.0, 8.0
Z_SCREW_TOP = Z_BK_TOP + LOCKNUT                            # -72
Z_SCREW_BOT = Z_SCREW_TOP - SCREW_L                         # -322
Z_BK_BOT, Z_BF_TOP = Z_BK_TOP - BK_L, Z_SCREW_BOT + BF_L    # -105, -302
RAIL = dict(y=40.0, base_t=31.0, z=(-307.0, -107.0))       # rails at y +-40 on 31 mm rail bases, 200 long
CAR_DZ = 10.0                                               # carriages' centre above the arm's top
NUT = dict(flange=(21.0, 8.0), body=(11.0, 27.0))
ARM_T = 12.7                                                # 1/2 in. 6061 (A43)
COUPLER, Z_MOTOR_TOP = (12.5, 30.0), -362.0
MOTOR = dict(half=21.15, body=48.0, enc=20.0)

C = dict(M.C)
C.update(new_mod="#e8894a", new_tube="#d9a066", new_plate="#c0392b", new_drive="#4a5866", new_move="#2b6cd2",
         new_clamp="#1b4fa0", new_seal="#6d7b88", new_motor="#2a2f36")


class P_:                                                   # a part: ft_model.Part's fields, plus 'role'
    def __init__(self, name, shape, color, role, pid="", opacity=1.0):
        self.name, self.shape, self.color, self.role, self.pid, self.opacity = name, shape, color, role, pid, opacity


# ------------------------------------------------------------------------------------------------------------------
# The new parts
# ------------------------------------------------------------------------------------------------------------------
def module_static():
    bw, bd, bh = WELL
    w = box(-bw / 2, bw / 2, -bd / 2, bd / 2, -bh, 0.0)
    w = w.fuse(cyl(TUBE_OD / 2, (0, 0, Z_TUBE_BOT), "z", -bh - Z_TUBE_BOT))
    w = w.cut(cyl(BORE_D / 2, (0, 0, Z_TUBE_BOT - 1), "z", -Z_TUBE_BOT + 2))
    ox0, ox1 = M.P["ovf_x"]                                 # MK-03's overflow slot, as the "same footprint" implies
    w = w.cut(box(ox0, ox1, -M.P["ovf_y"], M.P["ovf_y"], -bh, 1.0))
    hd, hdep = M.P["heater_hole"]
    for y_ in (-15.0, 15.0):                                # 2 heaters in the well top (A48), MK-03's inner two holes
        w = w.cut(cyl(hd / 2, (-bw / 2 - 1, y_, -bh / 2), "x", hdep + 1))
    w = w.cut(cyl(0.8, (-bw / 2 - 1, 0.0, -8.0), "x", 16))   # TC hole, as MK-03
    heaters = comp([cyl(3.0, (-bw / 2 - 0.5, y_, -bh / 2), "x", 20.0) for y_ in (-15.0, 15.0)])
    gl = cyl(TUBE_OD / 2, (0, 0, Z_GLAND_BOT), "z", Z_TUBE_BOT - Z_GLAND_BOT)
    gl = gl.cut(cyl(ROD_OD / 2 + 0.1, (0, 0, Z_GLAND_BOT - 1), "z", 20))
    zg = (Z_TUBE_BOT + Z_GLAND_BOT) / 2
    fit = cyl(6.5, (0, TUBE_OD / 2, zg), "y", 18.0)         # 1/8 NPT push-to-connect on the gland cap's purge port
    pt = tube(PT["od"] / 2, PT["bore"] / 2, (0, 0, Z_BOX_UNDER - PT["t"]), "z", PT["t"])
    for zc in PT["grooves"]:
        pt = pt.cut(tube(PT["bore"] / 2 + PT["groove_d"], PT["bore"] / 2 - 0.5, (0, 0, zc - PT["groove_w"] / 2), "z",
                         PT["groove_w"]))
    pt = pt.cut(tube(36.5, 32.5, (0, 0, Z_BOX_UNDER - 2.6), "z", 2.7))      # face O-ring groove
    for a in PT["screws_a"]:
        x_, y_ = PT["screws_r"] * math.cos(math.radians(a)), PT["screws_r"] * math.sin(math.radians(a))
        pt = pt.cut(cyl(2.75, (x_, y_, Z_BOX_UNDER - PT["t"] - 1), "z", PT["t"] + 2))
        pt = pt.cut(cyl(4.5, (x_, y_, Z_BOX_UNDER - PT["t"] - 1), "z", 6.5))   # M5 counterbores from below
    for x_, y_ in PT["dowels"]:
        pt = pt.cut(cyl(3.0, (x_, y_, Z_BOX_UNDER - PT["t"] / 2), "z", PT["t"]))
    return [P_("Tall Ø40 well top and Ø52 tube, one piece, bored Ø40.00 (MK-40)", w, C["new_mod"], "module", "MK-40"),
            P_("Tall Ø40 well-top heaters, 2 x Ø6 x 20, 50 W (A48)", heaters, C["copper"], "module", "A48"),
            P_("Tall Ø40 gland cap, 2 x AS568-112 rod seals (MK-40)", gl, C["new_seal"], "module", "MK-40"),
            P_("Gland cap purge fitting, 1/8 NPT push-to-connect (A40, A50)", fit, C["brass"], "module", "A40"),
            P_("Port plate T: 6061 ring, 2 radial O-rings on the Ø52, face O-ring (A42, A43)", pt, C["alu_dark"],
               "interface", "A43")]


def module_moving(end):
    zt = Z_PLATE_TOP[end]
    zc = Z_CLAMP_TOP[end]
    hp0 = zt - SUB_T - HP_T
    sub = cyl(PLATE_D / 2, (0, 0, zt - SUB_T), "z", SUB_T)
    hp = cyl(PLATE_D / 2, (0, 0, hp0), "z", HP_T)
    hp = hp.cut(tube(PLATE_D / 2 + 1, PLATE_D / 2 - M.P["rope"], (0, 0, zt - SUB_T - 7), "z", M.P["rope"]))
    hp = hp.cut(cyl(ROD_OD / 2 + 0.05, (0, 0, hp0 - 1), "z", SOCKET + 1))
    rope = tube(BORE_D / 2 - 0.02, PLATE_D / 2 - M.P["rope"], (0, 0, zt - SUB_T - 7), "z", M.P["rope"])
    z_rod_top, z_rod_bot = hp0 + SOCKET, zc - CLAMP_H        # the rod passes through the collar: its end flush below
    rod = tube(ROD_OD / 2, ROD_OD / 2 - ROD_WALL, (0, 0, z_rod_bot), "z", z_rod_top - z_rod_bot)
    plug = cyl(ROD_OD / 2 - ROD_WALL - 0.01, (0, 0, z_rod_bot), "z", M.P["plug_l"])
    out = [P_("Tall Ø40 substrate, Ø39.6 x 6", sub, C["sub"], "moving"),
           P_("Tall Ø40 heater plate, Ø39.6 x 24", hp, C["new_plate"], "moving"),
           P_("Rope wiper on the Ø39.6 plate", rope, C["white"], "moving"),
           P_("Rod, 1/2 x 0.035 in. 304 tube (A47)", rod, C["ss"], "moving", "A47"),
           P_("Rod's potted lead plug", plug, C["epoxy"], "moving")]
    if end == "bottom":                                     # the end of a 107 mm build: 3 blanks on a 3 mm base
        bl = [box(-15.0, 15.0, -6.5, 6.5, zt, zt + 3.0)]
        bl += [box(x0, x0 + 8.0, -6.5, 6.5, zt + 3.0, zt + 107.0) for x0 in (-15.0, -4.0, 7.0)]
        out.append(P_("Three E8 blanks, 8 x 13 x 104, on a 3 mm base (end of build)", comp(bl), C["powder"],
                      "moving"))
    return out


def drive_static():
    bk = box(X_TP, X_TP + 39.0, -30, 30, Z_BK_BOT, Z_BK_TOP).cut(cyl(5.1, (XS, 0, Z_BK_BOT - 1), "z", BK_L + 2))
    lock = tube(9.0, 5.0, (XS, 0, Z_BK_TOP), "z", LOCKNUT)
    bf = box(X_TP, X_TP + 39.0, -30, 30, Z_SCREW_BOT, Z_BF_TOP).cut(cyl(4.1, (XS, 0, Z_SCREW_BOT - 1), "z", BF_L + 2))
    j_bot = Z_SCREW_BOT - 17.0                              # the motor journal: 17 mm through and below the BF10
    sc = cyl(6.0, (XS, 0, Z_BF_TOP), "z", Z_BK_BOT - Z_BF_TOP)
    sc = sc.fuse(cyl(5.0, (XS, 0, Z_BK_BOT), "z", Z_SCREW_TOP - Z_BK_BOT))
    sc = sc.fuse(cyl(4.0, (XS, 0, j_bot), "z", Z_BF_TOP - j_bot))
    r0, r1 = RAIL["z"]
    bases = comp([box(X_TP, X_TP + RAIL["base_t"], s * RAIL["y"] - 6, s * RAIL["y"] + 6, r0, r1) for s in (-1, 1)])
    xr0 = X_TP + RAIL["base_t"]
    rails = comp([box(xr0, xr0 + 8.0, s * RAIL["y"] - 6, s * RAIL["y"] + 6, r0, r1) for s in (-1, 1)])
    tp = box(X_TP - 12.7, X_TP, -50.8, 50.8, Z_MOTOR_TOP, -70.0)
    ry = (M.P["deck_c"][1] - M.P["rail_dy"], M.P["deck_c"][1] + M.P["rail_dy"])   # the support rails' y
    z_rail_bot = Z_BOX_UNDER - 30.0
    hang = box(X_TP - 12.7 - 60.0, X_TP - 12.7, ry[0] - 15, ry[1] + 15, z_rail_bot - 12.7, z_rail_bot)
    cp = tube(COUPLER[0], 4.0, (XS, 0, Z_MOTOR_TOP + 8.0), "z", COUPLER[1])   # coupler -354 .. -324
    mb = box(X_TP, X_TP + 54.0, -30, 30, Z_MOTOR_TOP, Z_MOTOR_TOP + 6.0).cut(cyl(11.5, (XS, 0, Z_MOTOR_TOP - 1), "z", 8))
    h = MOTOR["half"]
    mot = box(XS - h, XS + h, -h, h, Z_MOTOR_TOP - MOTOR["body"] - MOTOR["enc"], Z_MOTOR_TOP)
    mot = mot.fuse(cyl(11.0, (XS, 0, Z_MOTOR_TOP), "z", 2.0)).fuse(cyl(2.5, (XS, 0, Z_MOTOR_TOP), "z", 23.0))
    return [P_("Drive hanger plate under both support rails, 1/2 in. 6061 (A43)", hang, C["alu"], "drive", "A43"),
            P_("Drive tower plate, 1/2 in. 6061 (A43)", tp, C["alu"], "drive", "A43"),
            P_("BK10 fixed support, with lock nut (A07)", comp([bk, lock]), C["new_drive"], "drive", "A07"),
            P_("BF10 floating support (A07)", bf, C["new_drive"], "drive", "A07"),
            P_("SFU1204 ball screw, 250 mm, motor journal at the BF10 end (A07)", sc, C["steel_gray"], "drive", "A07"),
            P_("MGN12 rail bases, 6061 (A15)", bases, C["alu_dark"], "drive", "A15"),
            P_("MGN12 rails, 200 mm (2) (A08)", rails, C["ss_dark"], "drive", "A08"),
            P_("Motor bracket, 6061 (A15)", mb, C["alu_dark"], "drive", "A15"),
            P_("Jaw coupler Ø25 x 30 (A10)", cp, C["red"], "drive", "A10"),
            P_("Closed-loop NEMA 17, 1-CL42T kit (A09)", mot, C["new_motor"], "drive", "A09")]


def drive_moving(end):
    za = Z_CLAMP_TOP[end]                                   # the arm's top = the collar's top
    zc = za + CAR_DZ
    xr0 = X_TP + RAIL["base_t"]
    cars = []
    for s in (-1, 1):
        cb = box(X_TP + 34.0, X_TP + 44.0, s * RAIL["y"] - 13.5, s * RAIL["y"] + 13.5, zc - 22.7, zc + 22.7)
        cars.append(cb.cut(box(xr0 - 1, xr0 + 8.0, s * RAIL["y"] - 6.0, s * RAIL["y"] + 6.0, zc - 30, zc + 30)))
    x_cp = X_TP + 44.0                                      # the carriage plate's back face (-50)
    cpl = box(x_cp, x_cp + 10.0, -50, 50, za - ARM_T, za + 50.0)
    nb = box(X_TP + 1.0, x_cp, -25, 25, za - ARM_T, za).cut(cyl(7.0, (XS, 0, za - ARM_T - 1), "z", ARM_T + 2))
    arm = box(x_cp + 10.0, -12.0, -16, 16, za - ARM_T, za)
    carm = cpl.fuse(nb).fuse(arm)
    nut = cyl(NUT["flange"][0], (XS, 0, za), "z", NUT["flange"][1])
    nut = nut.fuse(cyl(NUT["body"][0], (XS, 0, za + NUT["flange"][1]), "z", NUT["body"][1]))
    nut = nut.cut(cyl(6.0, (XS, 0, za - 1), "z", 40))
    cl = tube(16.0, ROD_OD / 2, (0, 0, za - CLAMP_H), "z", CLAMP_H)
    cl = cl.fuse(box(10.0, 24.0, -9.0, 9.0, za - CLAMP_H, za)).cut(cyl(ROD_OD / 2, (0, 0, za - CLAMP_H - 1), "z", 22))
    cl = cl.cut(box(5.0, 25.0, -0.6, 0.6, za - CLAMP_H - 1, za + 1))       # the split
    plug = box(x_cp + 10.0, x_cp + 22.0, 26.0, 50.0, za + 10.0, za + 40.0)
    return [P_("MGN12H carriages (2) (A08)", comp(cars), C["steel_gray"], "moving", "A08"),
            P_("Carriage arm: carriage plate, nut bracket and arm, one piece, 1/2 in. 6061 (A43)", carm, C["new_move"],
               "moving", "A43"),
            P_("SFU1204 nut (A07)", nut, C["steel_gray"], "moving", "A07"),
            P_("Rod clamp: split collar Ø32 x 20 with its lug (A43)", cl, C["new_clamp"], "moving", "A43"),
            P_("Module plug on the carriage: 2 Powerpole pairs, 2 mini type-K, ID plug (A41)", plug, C["yellow"],
               "moving", "A41")]


def new_parts(end):
    return module_static() + drive_static() + module_moving(end) + drive_moving(end)


# designed contacts among the new parts (bolted, pressed, sliding or wrapped); anything else is checked
NEW_JOINTS = [("Rod, 1/2", "Rod clamp"), ("Rod, 1/2", "heater plate"), ("potted lead plug", "Rod, 1/2"),
              ("SFU1204 nut", "SFU1204 ball screw"), ("SFU1204 nut", "Carriage arm"), ("MGN12H", "MGN12 rails"),
              ("MGN12H", "Carriage arm"), ("Carriage arm", "Rod clamp"), ("Module plug", "Carriage arm")]


# ------------------------------------------------------------------------------------------------------------------
# FT-1 around it
# ------------------------------------------------------------------------------------------------------------------
REPLACED = ("Well block, Ø40.00 bore (MK-03)", "Well-block heaters, 4 x", "Substrate disc Ø39.8", "Heater plate Ø39.8",
            "Fibreglass rope wiper", "Plate heaters", "Plate thermocouple", "Piston rod", "Potted lead plug",
            "Rod gland plate", "Gland screws M5", "Gland O-rings", "Rod-end block", "Rod clamp screw M4",
            "Lead terminal block, 6-way", "Lead pigtail", "AE sensor", "AE cable", "Zaber X-VSR20A",
            "X-VSR20A", "Piston-stage bracket plate", "Bracket-plate screws to the base rails",
            "Recoater M8 cordset outside the box, to the X-VSR20A", "Heater and thermocouple harness",
            "Zaber 48 V cord")


def context(lid_open=False):
    """FT-1 with the Ø40 bed (build('FT-1', bed='d40')), less the parts the tall module and the BYU drive replace,
    with the Ø57 port cut through the deck and the box floor."""
    parts = M.build("FT-1", bed="d40", lid_open=lid_open)
    keep, dropped = [], []
    port = cyl(PORT_D / 2, (0, 0, Z_BOX_UNDER - 1), "z", Z_DECK_TOP - Z_BOX_UNDER + 2)
    for p in parts:
        if any(p.name.startswith(r) for r in REPLACED):
            dropped.append(p.name)
            continue
        if p.name.startswith("Deck plate, 306") or p.name.startswith("Saginaw SCE-16EL1208SSLP 304 box"):
            p = replace(p, shape=p.shape.cut(port), name=p.name + " [Ø57 port cut]")
        keep.append(p)
    return keep, dropped


# ------------------------------------------------------------------------------------------------------------------
# Geometry helpers
# ------------------------------------------------------------------------------------------------------------------
def bb(s):
    b = s.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


_SOL = {}


def solids(shape):
    """A shape's solids with their bounding boxes, cached: the frame, gantry and cable compounds span the whole
    machine, so a boolean or a distance is only run on the solids near the part checked."""
    k = id(shape)
    if k not in _SOL:
        ss = shape.Solids() or [shape]
        _SOL[k] = (shape, bb(shape), [(x, bb(x)) for x in ss])
    return _SOL[k][2]


def bbc(shape):
    solids(shape)
    return _SOL[id(shape)][1]


def bb_gap(a, b):
    dx = max(0.0, a[0] - b[1], b[0] - a[1])
    dy = max(0.0, a[2] - b[3], b[2] - a[3])
    dz = max(0.0, a[4] - b[5], b[4] - a[5])
    return math.sqrt(dx * dx + dy * dy + dz * dz)


def overlap_vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:                                       # noqa: BLE001
        return float("nan")


def dist(a, b):
    try:
        return a.distance(b)
    except Exception:                                       # noqa: BLE001
        return float("nan")


def r1(x):
    return None if x is None else round(float(x), 1)


def joint(a, b):
    return any((x in a and y in b) or (x in b and y in a) for x, y in NEW_JOINTS)


def clashes_against(news, others, joints=lambda a, b: False):
    """Every new part against every other part whose bounding box it overlaps: shared volume over VOL_TOL."""
    rows = []
    for n in news:
        bn = bb(n.shape)
        for o in others:
            if o is n or bb_gap(bn, bbc(o.shape)) > 0.0 or joints(n.name, o.name):
                continue
            v = sum(overlap_vol(n.shape, x) for x, bx in solids(o.shape) if bb_gap(bn, bx) <= 0.0)
            if v > VOL_TOL or v != v:
                rows.append(dict(new=n.name, part=o.name, volume_mm3=r1(v) if v == v else "OCC failed"))
    return rows


def nearest(target, cands, limit=60.0):
    """Exact smallest distance from target to the candidates, checked in order of their bounding-box gap."""
    bt = bb(target.shape)
    order = [(bb_gap(bt, bx), x, c.name) for c in cands if c is not target and bb_gap(bt, bbc(c.shape)) <= limit
             for x, bx in solids(c.shape)]
    order.sort(key=lambda t: t[0])
    best, who = None, None
    for g, x, name in order:
        if g > limit or (best is not None and g >= best):
            break
        d = dist(target.shape, x)
        if d == d and (best is None or d < best):
            best, who = d, name
    return best, who


# ------------------------------------------------------------------------------------------------------------------
# The checks
# ------------------------------------------------------------------------------------------------------------------
WATCH = [("box floor and underside", "Saginaw SCE-16EL1208SSLP 304 box"), ("deck (MK-01)", "Deck plate, 306"),
         ("base frame: base and support rails", "T-slot base and support rails"),
         ("bench top", "Bench top"), ("bench frame", "Bench frame"),
         ("gantry posts (front and back)", "Gantry uprights"), ("front-post feet", "Front-post foot plates"),
         ("base-frame knee braces", "Base-frame knee braces:"), ("base-frame hold-down screws", "Base-frame hold-down:"),
         ("box mounting screws", "Box mounting screws"), ("cover-slide holder above the well", "Cover-slide holder"),
         ("Macor standoffs", "Macor standoffs"), ("Ø40 overflow cup MK-16", "Overflow cup (MK-16)"),
         ("Ø40 slot nozzle MK-11", "Slot nozzle 45"), ("Ø40 exhaust collector MK-11", "Exhaust collector (MK-11)"),
         ("recoater blade", "Silicone-cord blade"), ("Ø40 hopper", "Hopper"),
         ("well-block heater leads", "Well-block heaters: leads"), ("well-block TC", "Well-block thermocouple"),
         ("XY2-100 cable (routed under the box)", "XY2-100 cable"),
         ("head cooling water in hose", "Head cooling water in hose"),
         ("head cooling water out hose", "Head cooling water out hose"), ("head purge air hose", "Head purge air hose")]


def find(parts, key):
    return [p for p in parts if p.name.startswith(key)]


def nearest_new(target, news):
    """One exact distance from target to all the new parts at once; the nearest new part is the one holding the
    solution point."""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    allnew = comp([n.shape for n in news])
    ba = bb(allnew)
    best, pt = None, None
    for g, x in sorted(((bb_gap(ba, bx), x) for x, bx in solids(target.shape)), key=lambda t: t[0]):
        if best is not None and g >= best:
            break
        ext = BRepExtrema_DistShapeShape(x.wrapped, allnew.wrapped)
        ext.Perform()
        if ext.IsDone() and (best is None or ext.Value() < best):
            q = ext.PointOnShape2(1)
            best, pt = ext.Value(), (q.X(), q.Y(), q.Z())
    if best is None:
        return None, None
    cand = [n for n in news if bb_gap(bb(n.shape), (pt[0], pt[0], pt[1], pt[1], pt[2], pt[2])) < 0.5]
    vx = cq.Vertex.makeVertex(*pt)
    who = min(cand, key=lambda n: dist(vx, n.shape)).name if cand else None
    return best, who


def watch_table(news, ctx):
    rows = []
    for label, key in WATCH:
        hits = find(ctx, key)
        if not hits:
            rows.append(dict(part=label, found=False))
            continue
        best = (None, None, None)
        for h in hits:
            d, who = nearest_new(h, news)
            if d is not None and (best[0] is None or d < best[0]):
                best = (d, who, h.name)
        rows.append(dict(part=label, model_name=best[2], clearance_mm=r1(best[0]), nearest_new_part=best[1]))
    return rows


def internal(end, news):
    """The moving new parts against the static new parts at one end of the stroke."""
    mov = [p for p in news if p.role == "moving"]
    sta = [p for p in news if p.role != "moving"]
    rows = clashes_against(mov, sta, joint)
    pairs = {}
    for m in mov:
        d, who = nearest(m, [s for s in sta if not joint(m.name, s.name)], limit=80.0)
        pairs[m.name] = dict(nearest_static_new_part=who, clearance_mm=r1(d))
    return rows, pairs


def lowest(parts):
    return min(bb(p.shape)[4] for p in parts)


def bench_options(news_by_end, ctx):
    bench = find(ctx, "Bench top")[0]
    frame = find(ctx, "Bench frame")[0]
    res = {}
    allnew = [(e, p) for e, ps in news_by_end.items() for p in ps]
    under = [(e, p) for e, p in allnew if bb(p.shape)[4] < Z_BENCH]
    res["below_bench_top"] = [dict(end=e, part=p.name, lowest_z=r1(bb(p.shape)[4]),
                                   depth_below_bench_top=r1(Z_BENCH - bb(p.shape)[4])) for e, p in under]

    def hits(top, fr, label):
        rows = []
        for e, p in allnew:
            bp = bb(p.shape)
            for b_ in (top, fr):
                if bb_gap(bp, bbc(b_)) > 0:
                    continue
                v = sum(overlap_vol(p.shape, x) for x, bx in solids(b_) if bb_gap(bp, bx) <= 0.0)
                if v > VOL_TOL:
                    rows.append(dict(end=e, part=p.name, bench_part=label + (" top" if b_ is top else " frame"),
                                     volume_mm3=r1(v)))
        return rows

    res["as_modeled"] = hits(bench.shape, frame.shape, "bench")
    hole = bench.shape.cut(cyl(37.5, (0, 0, Z_BENCH - 60), "z", 70))
    res["d75_hole"] = hits(hole, frame.shape, "bench with a Ø75 hole:")
    up = V(0, 0, -60.0)
    res["risers_60"] = hits(bench.shape.translate(up), frame.shape.translate(up), "bench 60 mm lower (risers):")
    # the opening the drawn parts need: their footprint below the bench top, both ends, plus 5 mm all round
    slab = box(-2000, 2000, -2000, 2000, -2000, Z_BENCH)
    fp = [bb(p.shape.intersect(slab)) for e, p in under]
    x0, x1 = min(f[0] for f in fp) - 5, max(f[1] for f in fp) + 5
    y0, y1 = min(f[2] for f in fp) - 5, max(f[3] for f in fp) + 5
    cut = bench.shape.cut(box(x0, x1, y0, y1, Z_BENCH - 60, Z_BENCH + 10))
    res["fitted_opening"] = dict(x=(r1(x0), r1(x1)), y=(r1(y0), r1(y1)), size_mm=(r1(x1 - x0), r1(y1 - y0)),
                                 clashes=hits(cut, frame.shape, "bench with the fitted opening:"))
    lo = min(bb(p.shape)[4] for e, p in allnew)
    res["frame_clearance_below_top"] = r1(min(nearest(p, [frame], limit=2000.0)[0] for e, p in under))
    res["riser_needed_for_no_cut_mm"] = r1(Z_BENCH - lo + 5.0)
    res["lowest_screw_and_supports_z"] = Z_SCREW_BOT        # the BF10's underside: the drive's bottom without the
    res["riser_needed_without_the_coaxial_motor_mm"] = r1(Z_BENCH - Z_SCREW_BOT + 5.0)   # coaxial motor under it
    return res, (x0, x1, y0, y1)


def lift_out(step=10.0, top=140.0):
    """The tall module lifted straight up out of the port with the box door open (build(lid_open=True)): the first
    lift at which it touches a fixed part. The module: well top and tube, gland cap and fitting, plate stack at the
    top of its stroke, rod. The collar is opened and stays on the drive; port plate T stays under the box."""
    ctx, _ = context(lid_open=True)
    own = ("Slot nozzle", "Exhaust collector", "Overflow cup", "Hopper", "Cord clamp", "Silicone-cord blade",
           "Well-block", "Carriage bracket and arm", "Arm screws", "Bracket screws to the carriage", "Vibration motor",
           "DDR-30G-12", "Cord-clamp", "Exhaust ")
    ctx = [p for p in ctx if not p.name.startswith(own)]
    mods = [p for p in module_static() if p.role == "module"] + [p for p in module_moving("top")]
    comp_ = comp([p.shape for p in mods])
    cb = bb(comp_)
    rows, first = [], None
    stat = ctx
    z = 0.0
    while z <= top + 1e-6:
        s = comp_.translate(V(0, 0, z))
        b = (cb[0], cb[1], cb[2], cb[3], cb[4] + z, cb[5] + z)
        hit = []
        for o in stat:
            if bb_gap(b, bbc(o.shape)) > 0:
                continue
            v = sum(overlap_vol(s, x) for x, bx in solids(o.shape) if bb_gap(b, bx) <= 0.0)
            if v > VOL_TOL:
                hit.append(dict(part=o.name, volume_mm3=r1(v)))
        rows.append(dict(lift_mm=z, module_bottom_z=r1(cb[4] + z), module_top_z=r1(cb[5] + z), hits=hit))
        if hit and first is None:
            first = z
        z += step
    need = r1(Z_DECK_TOP - cb[4])
    return dict(module_length_mm=r1(cb[5] - cb[4]), lift_to_clear_deck_mm=need, first_contact_lift_mm=first,
                steps=rows)


# ------------------------------------------------------------------------------------------------------------------
# Renders
# ------------------------------------------------------------------------------------------------------------------
def section_png(ctx, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    win = (-190.0, 120.0, -445.0, 145.0)                     # x0, x1, z0, z1
    plane = cq.Face.makePlane(4000.0, 4000.0, V(0, 0, 0), V(0, 1, 0))
    keep = [p for p in ctx if bb(p.shape)[2] <= 0.0 <= bb(p.shape)[3] and bb(p.shape)[1] > win[0]
            and bb(p.shape)[0] < win[1] and bb(p.shape)[5] > win[2] and bb(p.shape)[4] < win[3]]
    fig, axs = plt.subplots(1, 2, figsize=(15.5, 15.0), sharey=True)

    def draw(ax, p, alpha):
        try:
            sec = p.shape.intersect(plane)
        except Exception:                                   # noqa: BLE001
            return
        for f in sec.Faces():
            vs, ts = f.tessellate(0.2)
            if not ts:
                continue
            xy = [[(vs[i].x, vs[i].z) for i in t] for t in ts]
            ax.add_collection(PolyCollection(xy, facecolors=p.color, edgecolors="none", alpha=alpha))
            for e in f.Edges():
                n = 2 if e.geomType() == "LINE" else 24
                pts = [e.positionAt(t / (n - 1)) for t in range(n)]
                ax.plot([q.x for q in pts], [q.z for q in pts], color="#222222", lw=0.5, alpha=min(1.0, alpha + 0.2))

    for ax, end in zip(axs, ("top", "bottom")):
        for p in keep:
            draw(ax, p, 0.55)
        for p in new_parts(end):
            draw(ax, p, 1.0)
        za = Z_CLAMP_TOP[end]
        lv = [(0.0, "powder plane z 0"), (Z_BOX_UNDER, f"box underside {Z_BOX_UNDER:.1f}"),
              (Z_TUBE_BOT, f"tube bottom {Z_TUBE_BOT:g}"), (Z_GLAND_BOT, f"gland cap bottom {Z_GLAND_BOT:g}"),
              (Z_BENCH, f"bench top {Z_BENCH:g}"), (za, f"clamp top {za:g}"), (za - CLAMP_H, f"clamp bottom {za - CLAMP_H:g}")]
        for z_, lab in lv:
            ax.axhline(z_, color="#777777", lw=0.6, ls="--")
            below = lab.startswith("clamp") or lab.startswith("gland")
            ax.text(win[1] - 2, z_ - 1.5 if below else z_ + 1.5, lab, ha="right", va="top" if below else "bottom",
                    fontsize=8.5, color="#333333")
        labels = [("well top + Ø52 tube (MK-40)", (30, -100), (45, -20)), ("port plate T", (50, -75), (75, -90)),
                  ("gland cap", (26, -153), (70, -135)), ("BK10", (-60, -92), (-180, -70)),
                  ("SFU1204", (-72, -200), (-180, -200)), ("BF10", (-60, -312), (-180, -300)),
                  ("coupler", (-60, -340), (-180, -335)), ("NEMA 17 closed-loop", (-60, -395), (-180, -390)),
                  ("tower plate", (-100, -240), (-180, -250)), ("hanger", (-130, -101), (-180, -115)),
                  ("carriage arm", (-30, za - 6), (-120, za - 40)), ("split collar", (0, za - 10), (60, za - 35)),
                  ("bench top", (60, Z_BENCH - 20), (90, Z_BENCH - 45))]
        for txt, xy, xyt in labels:
            ax.annotate(txt, xy=xy, xytext=xyt, fontsize=8.5, color="#111111",
                        arrowprops=dict(arrowstyle="-", color="#555555", lw=0.6))
        ax.set_xlim(win[0], win[1])
        ax.set_ylim(win[2], win[3])
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm)")
        ax.set_title(f"{'Top' if end == 'top' else 'Bottom'} of the 120 mm stroke: plate top at "
                     f"z {Z_PLATE_TOP[end]:+g}", fontsize=11)
        ax.grid(False)
    axs[0].set_ylabel("z (mm), powder plane = 0")
    fig.suptitle("Tall Ø40 module and BYU screw drive in FT-1: section y = 0 (through the well's and the screw's axes)",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def _rgb(hexs):
    h = hexs.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def iso_png(ctx, opening, path):
    import numpy as np
    keys = {"Saginaw SCE-16EL1208SSLP 304 box": 0.18, "Deck plate, 306": 1.0, "T-slot base and support rails": 1.0,
            "Gantry uprights": 1.0, "Front-post foot plates": 1.0, "Base-frame knee braces:": 1.0, "Bench top": 0.45,
            "Macor standoffs": 1.0, "Overflow cup (MK-16)": 1.0}
    keys["Bench top"] = 0.3
    items = []
    x0, x1, y0, y1 = opening
    for p in ctx:
        k = next((k for k in keys if p.name.startswith(k)), None)
        if k is None:
            continue
        s = p.shape
        if k == "Bench top":                                 # trim it to the region and cut the fitted opening
            s = s.intersect(box(-330, 200, -220, 220, -330, -260)).cut(box(x0, x1, y0, y1, -330, -250))
        items.append((s, p.color, keys[k]))
    for p in new_parts("bottom"):
        items.append((p.shape, p.color, 1.0))
    for p in drive_moving("top") + module_moving("top"):
        items.append((p.shape, p.color, 0.22))
    arrs, cols, ops = {}, [], []
    for i, (s, c, o) in enumerate(items):
        vs, ts = s.tessellate(0.4, 0.3)
        arrs[f"v{i}"] = np.array([(v.x, v.y, v.z) for v in vs], dtype=float)
        arrs[f"t{i}"] = np.array(ts, dtype=np.int64).reshape(-1, 3)
        cols.append(_rgb(c))
        ops.append(o)
    tmp = tempfile.NamedTemporaryFile(suffix=".npz", delete=False)
    tmp.close()
    title = (f"FT-1 from below, front left: the tall Ø40 module and the BYU drive at the bottom of the stroke (moving parts "
             f"at the top ghosted).\nThe bench top (translucent) is cut with the {x1 - x0:.0f} x {y1 - y0:.0f} mm opening "
             f"the drive needs; the motor hangs {Z_BENCH - lowest(drive_static()):.0f} mm under the bench top.")
    np.savez(tmp.name, colors=np.array(cols), opac=np.array(ops), focus=np.array([-45.0, 0.0, -250.0]),
             eye=np.array([-520.0, -700.0, -560.0]), title=np.array(title), **arrs)
    cmd = [sys.executable, str(pathlib.Path(__file__).resolve()), "iso", tmp.name, str(path)]
    if not os.environ.get("DISPLAY"):
        if not shutil.which("xvfb-run"):
            print("iso render skipped: no display and no xvfb-run")
            return False
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1600x1200x24"] + cmd
    r = subprocess.run(cmd, capture_output=True, text=True)
    os.unlink(tmp.name)
    if r.returncode != 0:
        print("iso render failed:", r.stderr[-400:])
        return False
    return True


def step_out(path):
    a = cq.Assembly(name="tall_v40_interface_byu_drive")
    for p in module_static() + drive_static():
        a.add(p.shape, name=p.name, color=cq.Color(*_rgb(p.color)))
    for end in ("top", "bottom"):
        for p in module_moving(end) + drive_moving(end):
            a.add(p.shape, name=f"{p.name} [{end} of stroke]", color=cq.Color(*_rgb(p.color)))
    a.save(str(path), "STEP")
    return path.stat().st_size


# ------------------------------------------------------------------------------------------------------------------
def main(quick=False):
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    ctx, dropped = context()
    print(f"context: {len(ctx)} parts, {len(dropped)} replaced ({time.time() - t0:.0f} s)", flush=True)
    res = dict(about="tall_module.py: the tall Ø40 module, port plate T and the BYU screw drive in FT-1 (issue 544, "
                     "PR 562); mm; z = 0 the powder plane", replaced_parts=dropped, vol_tol_mm3=VOL_TOL)
    news = {end: new_parts(end) for end in ("top", "bottom")}
    res["levels"] = dict(box_floor_inside=Z_FLOOR, box_underside=round(Z_BOX_UNDER, 3), deck_top=Z_DECK_TOP,
                         bench_top=Z_BENCH, plate_top=Z_PLATE_TOP, clamp_top=Z_CLAMP_TOP)
    # 1. clashes with FT-1 and the clearances to the parts the brief names
    for end in ("top", "bottom"):
        cl = clashes_against(news[end], ctx)
        wt = watch_table(news[end], ctx)
        ic, ip = internal(end, news[end])
        near = {}
        for n in news[end]:
            d, who = nearest(n, ctx, limit=10.0)
            near[n.name] = dict(nearest_ft1_part=who, clearance_mm=r1(d))
        res[f"stroke_{end}"] = dict(clashes_with_ft1=cl, clearances_to_named_parts=wt, moving_vs_static_new=ic,
                                    moving_parts_nearest_static_new=ip, each_new_part_nearest_ft1_part=near)
        print(f"{end}: {len(cl)} clashes with FT-1, {len(ic)} internal ({time.time() - t0:.0f} s)", flush=True)
    # 2. under the bench top
    bo, opening = bench_options(news, ctx)
    res["bench"] = bo
    print(f"bench options done ({time.time() - t0:.0f} s)", flush=True)
    # 3. the rod, travel and the drive's own numbers
    zt, zb = Z_PLATE_TOP["top"], Z_PLATE_TOP["bottom"]
    under_plate = zt - SUB_T - HP_T
    free = under_plate - Z_CLAMP_TOP["top"]
    rod_below = under_plate - (Z_CLAMP_TOP["top"] - CLAMP_H)
    rod = [p for p in news["top"] if p.name.startswith("Rod, 1/2")][0]
    za_hi = min(Z_BK_BOT - NUT["flange"][1] - NUT["body"][1], Z_BK_BOT - CAR_DZ - 22.7)   # nut, carriages at the BK10
    za_lo = Z_BF_TOP + ARM_T                                                              # nut bracket on the BF10
    res["rod"] = dict(length_mm=r1(bb(rod.shape)[5] - bb(rod.shape)[4]),
                      free_plate_underside_to_clamp_top_mm=r1(free), below_plate_through_the_collar_mm=r1(rod_below),
                      readme_free_mm=MOD.stackup()["rod_below_plate"],
                      modules_py_collar_rod_below_plate_mm=SU["rod_below_plate"],
                      buckling_at_drawn_free_length=MOD.rod_checks(round(free, 1)),
                      buckling_readme=MOD.rod_checks(MOD.stackup()["rod_below_plate"]))
    res["drive"] = dict(screw_axis_xy=(XS, 0.0), screw_axis_to_tube_axis_mm=abs(XS),
                        bk10_z=(Z_BK_BOT, Z_BK_TOP), bk10_locknut_top_z=Z_SCREW_TOP,
                        bk10_locknut_below_box_underside_mm=r1(Z_SCREW_TOP - Z_BOX_UNDER) * -1,
                        bf10_z=(Z_SCREW_BOT, Z_BF_TOP), thread_z=(Z_BF_TOP, Z_BK_BOT),
                        arm_top_range_between_hard_stops=(r1(za_lo), r1(za_hi)),
                        travel_between_hard_stops_mm=r1(za_hi - za_lo),
                        over_travel_top_mm=r1(za_hi - Z_CLAMP_TOP["top"]),
                        over_travel_bottom_mm=r1(Z_CLAMP_TOP["bottom"] - za_lo),
                        top_stop_set_by="carriages against the BK10" if za_hi == Z_BK_BOT - CAR_DZ - 22.7 else "nut",
                        lowest_static_z=r1(min(bb(p.shape)[4] for p in drive_static())),
                        lowest_moving_z_bottom=r1(min(bb(p.shape)[4] for p in drive_moving("bottom") +
                                                      module_moving("bottom"))))
    # 4. the port and the swap
    deck = find(ctx, "Deck plate, 306")[0]
    boxb = find(ctx, "Saginaw SCE-16EL1208SSLP 304 box")[0]
    cup = find(ctx, "Overflow cup (MK-16)")[0]
    mk40 = news["top"][0]
    gl = [p for p in news["top"] if p.name.startswith("Tall Ø40 gland cap")][0]
    floor_under_cup = boxb.shape.intersect(box(M.P["ovf_x"][0] - 0.5, M.P["ovf_x"][1] + 0.5, -24, 24, Z_BOX_UNDER - 1,
                                               Z_FLOOR + 0.01))
    cup_foot = (M.P["ovf_x"][1] - M.P["ovf_x"][0] + 1.0) * 48.0
    slot_on_wall = max(0.0, TUBE_OD / 2 - M.P["ovf_x"][0])
    res["port"] = dict(
        port_d=PORT_D, tube_od=TUBE_OD, tube_radial_clearance=r1((PORT_D - TUBE_OD) / 2),
        tube_to_deck_mm=r1(dist(mk40.shape, deck.shape)), tube_to_box_floor_mm=r1(dist(mk40.shape, boxb.shape)),
        gland_cap_od=TUBE_OD, gland_cap_passes_up=TUBE_OD < PORT_D,
        tall_plate_d=PLATE_D, tall_plate_radial_in_port=r1((PORT_D - PLATE_D) / 2),
        shallow_plate_d=M.P["plate_d"], shallow_plate_radial_in_port=r1((PORT_D - M.P["plate_d"]) / 2),
        port_plate_T_od=PT["od"], port_plate_T_passes_port=PT["od"] < PORT_D,
        overflow_cup_MK16_vs_tube_volume_mm3=r1(overlap_vol(mk40.shape, cup.shape)),
        overflow_cup_floor_left_mm2=r1(floor_under_cup.Volume() / M.P["box_t"]), overflow_cup_footprint_mm2=r1(cup_foot),
        mk03_overflow_slot_x=M.P["ovf_x"], slot_width_landing_on_tube_wall_mm=r1(slot_on_wall),
        gland_cap_to_clamp_top_at_top_mm=r1(Z_GLAND_BOT - Z_CLAMP_TOP["top"]),
        plate_to_gland_cap_at_bottom_mm=r1((zb - SUB_T - HP_T) - Z_TUBE_BOT),
        gland_cap_dist_to_arm_at_top=r1(dist(gl.shape, [p for p in news["top"] if p.name.startswith("Carriage arm")][0].shape)))
    cav = cyl(BORE_D / 2, (0, 0, Z_TUBE_BOT), "z", under_plate - Z_TUBE_BOT).cut(
        cyl(ROD_OD / 2, (0, 0, Z_TUBE_BOT - 1), "z", under_plate - Z_TUBE_BOT + 2))
    z_plug_top = Z_CLAMP_TOP["top"] - CLAMP_H + M.P["plug_l"]
    bore_v = math.pi / 4 * (ROD_OD - 2 * ROD_WALL) ** 2 * (under_plate - z_plug_top)
    res["dead_leg"] = dict(height_mm=r1(under_plate - Z_TUBE_BOT), annulus_L=round(cav.Volume() / 1e6, 3),
                           rod_bore_to_potted_plug_L=round(bore_v / 1e6, 4),
                           total_L=round((cav.Volume() + bore_v) / 1e6, 3), readme_L=MOD.dead_leg()["volume_L"],
                           note="the rod's bore is open at its top through the heater plate's lead grooves and closed "
                                "by the potted plug at its lower end: a blind pocket the gland-cap purge does not sweep")
    if not quick:
        res["lift_out_upward"] = lift_out()
        print(f"lift-out done ({time.time() - t0:.0f} s)", flush=True)
    # 5. the README's stack-up against the drawing
    tube_part = mk40.shape.intersect(box(-30, 30, -30, 30, -1000, -WELL[2]))
    tb = bb(tube_part)
    readme = [("tube bottom", SU["tube_bottom"], tb[4]),
              ("gland cap bottom", SU["gland_bottom"], bb(gl.shape)[4]),
              ("tube + gland cap under the box underside (README: '94 mm of tube')", SU["tube_below_box"],
               Z_BOX_UNDER - bb(gl.shape)[4]),
              ("tube alone under the box underside", None, Z_BOX_UNDER - tb[4]),
              ("clamp top, top of stroke", SU["block_top_at_top"], Z_CLAMP_TOP["top"]),
              ("clamp bottom, bottom of stroke", SU["block_bottom_at_bottom"], Z_CLAMP_TOP["bottom"] - CLAMP_H),
              ("clamp below the bench top", SU["below_bench_top"], Z_BENCH - (Z_CLAMP_TOP["bottom"] - CLAMP_H)),
              ("deepest moving part below the bench top (arm, nut bracket, collar, rod end)", None,
               Z_BENCH - res["drive"]["lowest_moving_z_bottom"]),
              ("deepest drive part below the bench top (motor)", None, Z_BENCH - res["drive"]["lowest_static_z"]),
              ("rod free under the plate (README checks: 159)", MOD.stackup()["rod_below_plate"], free),
              ("rod under the plate, collar case (modules.py)", SU["rod_below_plate"], rod_below),
              ("drive travel (README: about 150)", 150.0, za_hi - za_lo, 5.0),
              ("dead leg round the rod, L", MOD.dead_leg()["volume_L"], cav.Volume() / 1e6),
              ("dead leg with the rod's bore, L", None, res["dead_leg"]["total_L"]),
              ("plate radial gap, cold (µm)", MOD.clearance_um(PLATE_D, BORE_D, 20, 20), (BORE_D - PLATE_D) / 2 * 1000),
              ("blanks' edge margin on the Ø39.6 plate", MOD.layout()["edge_margin_on_39_6"],
               PLATE_D / 2 - math.hypot(15.0, 6.5))]
    res["readme_vs_cad"] = []
    for a, b, c, *tol in readme:
        t = tol[0] if tol else (0.6 if b is not None and abs(b) >= 10 else 0.02 * abs(b or 0.0))
        res["readme_vs_cad"].append(dict(item=a, readme=b, cad=round(c, 3) if isinstance(c, float) else c,
                                         agrees=None if b is None else abs(b - c) <= t))
    (OUT / "fit.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str) + "\n")
    print(f"wrote out/fit.json ({time.time() - t0:.0f} s)", flush=True)
    size = step_out(OUT / "tall-module.step")
    if size > 5e6:
        (OUT / "tall-module.step").unlink()
        print(f"STEP {size / 1e6:.1f} MB: over 5 MB, not kept")
    else:
        print(f"wrote out/tall-module.step ({size / 1e6:.2f} MB)")
    if not quick:
        section_png(ctx, OUT / "section-y0.png")
        print(f"wrote out/section-y0.png ({time.time() - t0:.0f} s)", flush=True)
        if iso_png(ctx, opening, OUT / "iso-below.png"):
            print(f"wrote out/iso-below.png ({time.time() - t0:.0f} s)", flush=True)
    return res


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
