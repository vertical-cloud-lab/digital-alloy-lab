#!/usr/bin/env python3
"""MK-22b, the collimator adapter: its STEP, its drawing and its checks, from one set of numbers.

    python3 mk22b.py        # writes MK-22b.step, MK-22b.pdf and checks.json beside this file

Needs CadQuery and matplotlib:  python3 -m pip install cadquery matplotlib
The collar screws' torque comes from fea.json, which sleeve_fea.py writes (CalculiX; see that file).

Redrawn Dec 29 (Sterling, PR 294): a plain round sleeve, one straight saw cut across both walls, closed by a bought
two-piece clamp collar. The side boss, the cross-drilled M4 clamp screw and setup C are gone: two mill setups and one
saw cut.

Two dimensions wait on a measurement (measuring sheet: ../../audit-dec26/fixes/measuring-sheet.md). While a line
below says None, the drawing shows a marked blank and the STEP carries the placeholder named on that line. Put the
number in, run the command again, and the drawing, the STEP and checks.json are rewritten to it.
"""
# ---------------------------------------------------------------------------------------------------------------
# THE TWO BLANKS. Edit these two lines only, then run:  python3 mk22b.py
BLANK_A = None  # row L8: collimator barrel OD where MK-22b clamps it, mm, the LARGEST of the three readings. e.g. 27.38
BLANK_B = None  # row H1: input plate's M4 holes (spacing along x, spacing along y, thread depth), mm. e.g. (70.10, 69.90, 7.0)
# ---------------------------------------------------------------------------------------------------------------
# Until they are filled: the bore is modeled for a 27.00 mm barrel (the photo says 27.4 +2.1/-1.8) and the four
# holes 70.00 mm apart both ways (the photos say 70 +-0.5). Neither is good enough to cut metal to.

import argparse
import datetime
import json
import math
import pathlib
import sys

sys.dont_write_bytecode = True

import cadquery as cq  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import PathPatch, Rectangle  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Surface  # noqa: E402
from OCP.BRepExtrema import BRepExtrema_DistShapeShape  # noqa: E402
from OCP.BRepTools import BRepTools_WireExplorer  # noqa: E402
from OCP.GCPnts import GCPnts_QuasiUniformDeflection  # noqa: E402
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane  # noqa: E402
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt  # noqa: E402
from OCP.HLRAlgo import HLRAlgo_Projector  # noqa: E402
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape  # noqa: E402
from OCP.IFSelect import IFSelect_RetDone  # noqa: E402
from OCP.Interface import Interface_Static  # noqa: E402
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer  # noqa: E402
from OCP.TopAbs import TopAbs_EDGE, TopAbs_REVERSED  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopoDS import TopoDS  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
V = cq.Vector

# Part frame: z 0 = the face that sits on the input plate (datum A), the sleeve up (+z); the bore's axis is the z
# axis (datum B); x along the stack's s (away from the scan head), y along v. The saw cut lies in the plane y = 0.
FLANGE, FLANGE_T, CORNER_R = 84.0, 8.0, 4.0
SLEEVE_D, SLEEVE_TOL, HEIGHT = 35.0, (-0.02, -0.06), 36.0   # sized to the collar's 35 mm bore
LIP, BEAM_D = 3.0, 18.0                    # the collimator's front face rests on the lip; the beam passes the hole
SAW_W, SAW_W_RANGE, SAW_Z0 = 1.5, (1.0, 2.5), 10.0   # one cut, both walls, from the open end down to 2 above the flange
# (kerf 1.0 to 1.6 until Jan 1; recheck/kerf_sweep.py passes grip and stress up to 3.0 at every barrel, so any bandsaw
#  blade does: a 0.035 in. blade cuts about 1.6 to 2.0)
BAR_IN, BAR_MIN, FACE_A_IN = 1.5625, 38.5, 0.048       # the shop's bar (Dec 31): sawn 1-9/16 in., 38.5 at the shortest;
                                                       # setup A faces 0.048 in. in one pass (Michael)
HOLE_A_D, HOLE_A_TOL = 4.5, (0.4, 0.0)     # M4 clearance, ISO 273 medium (4.5) to past coarse (4.8): the +0.4 lets
#   T1, the DM-1's standing 3/16 in. drill (4.76), cut them (Dec 30 recheck; the DM-1 has no 4.5 mm drill)
BEAM_PAST_LIP = (0.5, 2.0)                 # the beam hole may go this far past the lip: it is inside the bore's diameter.
#   The shop's setup A sheet (shop-exchange, Dec 29) cuts it 5.0 deep from A, 2.0 past the lip
SLEEVE_BASE_R = 1.6                        # fillet allowed at the sleeve's base: T6, the DM-1's 1/2 in. bull nose, leaves R1.52
LIP_CORNER_R = 0.2                         # the bore's corner at the lip, max: the collimator's face must sit on the lip


def mid(nom, tol):
    """the middle of a toleranced size: the STEP is drawn there, so a program cut to the model lands in the band"""
    return round(nom + (tol[0] + tol[1]) / 2.0, 3)
M4_HEAD = (7.0, 4.0)                       # socket head cap screw: head dia, height
KEY_M4, KEY_M6 = 3.0, 5.0                  # hex keys across flats

# The bought collar (Jan 4 list, Motion): Climax Metal Products GM2C-35-B, steel, black oxide, two-piece, read live
# Dec 29 (motion.com item 06174378: 35 mm bore, 57 mm OD, 15 mm wide, M6 x 16 screws, the maker's equal of Ruland's
# MSP-35-F). It sits with its split on the saw cut and its top face flush with the sleeve's end.
COLLAR = dict(name="Climax GM2C-35-B", bore=35.0, od=57.0, width=15.0, screws="2 x M6 x 16 socket head (supplied)",
              screw_x=23.0)            # screw axes: along y, about 23 mm either side of center (est., between bore and OD)
COLLAR_Z = (HEIGHT - COLLAR["width"], HEIGHT)

PLACEHOLDER_A = 27.00                      # the barrel diameter the repo's model and programs assume
PLACEHOLDER_B = (70.0, 70.0)
PHOTO_BAND_A = (25.6, 29.5)                # 27.4 +2.1/-1.8 from the calibrated photo (lo_parts.py, COLL)
BORE_OVER, BORE_TOL = 0.03, (0.02, 0.0)    # bore = barrel + 0.03, tolerance +0.02/0: a hand-sliding fit (H7/f7-like).
#   Was + 0.10 +0.05/0 under the M4 boss. sleeve_fea.py: with that much, closing the gap takes 1.9 to 2.8 kN per finger
#   and 108 to 161 MPa in the finger's body (on a 27.0 barrel; the limit is 140) before the collar grips at all.
ROUGH_BORE_MAX = 25.0                      # safe before Blank A is known: under the photo band's 25.6
SPACING_OK = (66.0, 74.0)                  # what the 84 mm flange and an M4 head (dia 7) allow
DENSITY = 2.70e-3                          # g/mm3, 6061


def resolve(a, b):
    """-> dict of the numbers the solid and the drawing use, and which of them are placeholders"""
    if a is not None and not PHOTO_BAND_A[0] <= a <= PHOTO_BAND_A[1]:
        sys.exit("BLANK_A = %s is outside %.1f to %.1f mm, the band the photo gives. Check the reading; if it is "
                 "right, the sleeve and its collar need redrawing." % ((a,) + PHOTO_BAND_A))
    if b is not None:
        if len(b) != 3:
            sys.exit("BLANK_B takes three numbers: (spacing along x, spacing along y, thread depth)")
        for s in b[:2]:
            if not SPACING_OK[0] <= s <= SPACING_OK[1]:
                sys.exit("BLANK_B spacing %s is outside %.0f to %.0f mm: the flange needs redrawing." % ((s,) + SPACING_OK))
        if not 2.0 <= b[2] <= 30.0:
            sys.exit("BLANK_B thread depth %s mm does not look like an M4 hole's depth" % b[2])
    barrel = PLACEHOLDER_A if a is None else float(a)
    sx, sy = PLACEHOLDER_B if b is None else (float(b[0]), float(b[1]))
    bore = round(barrel + BORE_OVER, 3)
    return dict(a_open=a is None, b_open=b is None, barrel=barrel, bore=bore, bore_model=mid(bore, BORE_TOL), sx=sx,
                sy=sy, depth=None if b is None else float(b[2]))


def screw_for(depth):
    """longest standard M4 socket head that stops 1 mm short of the thread's end, through the 8 mm flange"""
    fits = [L for L in (10, 12, 14, 16, 20) if L - FLANGE_T <= depth - 1.0]
    return (fits[-1], fits[-1] - FLANGE_T) if fits else (None, None)


def torque_at(barrel):
    """set and never-over torque for the collar screws at this barrel diameter, interpolated from fea.json"""
    p = HERE / "fea.json"
    if not p.exists():
        return None
    f = json.loads(p.read_text())
    if abs(f["bore"]["over_barrel_mm"] - BORE_OVER) > 1e-9 or abs(f["bore"]["tolerance_mm"][0] - BORE_TOL[0]) > 1e-9:
        sys.exit("fea.json was run for another bore fit: run python3 sleeve_fea.py again")
    rows = sorted(f["torque"]["by_barrel"], key=lambda r: r["barrel_mm"])
    xs = [r["barrel_mm"] for r in rows]
    def interp(key):
        return float(np.interp(barrel, xs, [r[key] for r in rows]))
    hold, lim = interp("hold_needs_Nm"), interp("body_limit_Nm")
    out = dict(set_Nm=math.ceil(hold * 4) / 4.0, never_over_Nm=math.floor(lim * 4) / 4.0, hold_needs_Nm=round(hold, 2),
               body_limit_Nm=round(lim, 2), table=rows, fea=f, source="fea.json")
    # Dec 30 re-check: the torque rule from recheck/torque.json (its own FE model, with the barrel's contact in it,
    # a dry screw and the tool's 6 % allowed for). It replaces fea.json's set and never-over figures.
    rc = HERE / "recheck" / "torque.json"
    if rc.exists():
        use = json.loads(rc.read_text())["use"]
        band = use["bands"][0] if barrel < use["bands"][0]["below_mm"] else use["bands"][1]
        out.update(set_Nm=band["set_Nm"], never_over_Nm=band["never_over_Nm"], rule=use["rule"], bands=use["bands"],
                   source="recheck/torque.json (Dec 30)")
    return out


# ---------------------------------------------------------------------------------------------------------------
# the solid
# ---------------------------------------------------------------------------------------------------------------
def cyl(r, p, d, length):
    return cq.Solid.makeCylinder(r, length, V(*p), V(*d))


SLEEVE_MODEL, HOLE_A_MODEL = mid(SLEEVE_D, SLEEVE_TOL), mid(HOLE_A_D, HOLE_A_TOL)


def build(n):
    """the machined piece, saw cut included; every toleranced size at the middle of its band (mid())"""
    s = cq.Workplane("XY").rect(FLANGE, FLANGE).extrude(FLANGE_T).edges("|Z").fillet(CORNER_R).val()
    s = s.fuse(cyl(SLEEVE_MODEL / 2, (0, 0, FLANGE_T - 0.01), (0, 0, 1), HEIGHT - FLANGE_T + 0.01)).clean()
    s = s.cut(cyl(n["bore_model"] / 2, (0, 0, LIP), (0, 0, 1), HEIGHT - LIP + 1.0))          # collimator bore to the lip
    s = s.cut(cyl(BEAM_D / 2, (0, 0, -1.0), (0, 0, 1), LIP + 1.5))                            # beam hole through the lip
    for x, y in ((n["sx"] / 2, 0.0), (-n["sx"] / 2, 0.0), (0.0, n["sy"] / 2), (0.0, -n["sy"] / 2)):
        s = s.cut(cyl(HOLE_A_MODEL / 2, (x, y, -1.0), (0, 0, 1), FLANGE_T + 2.0))             # holes A
    s = s.cut(cq.Solid.makeBox(SLEEVE_D + 2.0, SAW_W, HEIGHT + 1.0 - SAW_Z0,
                               V(-SLEEVE_D / 2 - 1.0, -SAW_W / 2, SAW_Z0)))                   # the saw cut, both walls
    return s.clean()


def collar_solid():
    """the collar as a plain ring in its place (its split and counterbores left out): for the checks and the drawing"""
    r = cyl(COLLAR["od"] / 2, (0, 0, COLLAR_Z[0]), (0, 0, 1), COLLAR["width"])
    return r.cut(cyl(COLLAR["bore"] / 2, (0, 0, COLLAR_Z[0] - 1), (0, 0, 1), COLLAR["width"] + 2))


def write_step(solid, path, name):
    w = STEPControl_Writer()
    Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
    Interface_Static.SetCVal_s("write.step.product.name", name)
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    w.Transfer(solid.wrapped, STEPControl_AsIs)
    if w.Write(str(path)) != IFSelect_RetDone:
        sys.exit("could not write " + str(path))


def measure(shape):
    """bounding box, volume, and every cylinder's diameter, direction and axis position"""
    bb = shape.BoundingBox()
    cyls = {}
    for f in shape.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() != GeomAbs_Cylinder:
            continue
        c = a.Cylinder()
        d, p = c.Axis().Direction(), c.Axis().Location()
        ax = max(range(3), key=lambda i: abs((d.X(), d.Y(), d.Z())[i]))
        q = [round(v, 3) + 0.0 for i, v in enumerate((p.X(), p.Y(), p.Z())) if i != ax]
        cyls.setdefault("D%.3f along %s" % (2 * c.Radius(), "xyz"[ax]), set()).add(tuple(q))
    planes = {}                                  # flat faces square to each axis: their levels (z 3 the lip, 8 the
    for f in shape.Faces():                      # flange's top, 10 the cut's end; y +-0.75 the kerf's faces)
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() != GeomAbs_Plane:
            continue
        d, p = a.Plane().Axis().Direction(), a.Plane().Axis().Location()
        ax = max(range(3), key=lambda i: abs((d.X(), d.Y(), d.Z())[i]))
        planes.setdefault("xyz"[ax], set()).add(round((p.X(), p.Y(), p.Z())[ax], 3) + 0.0)
    return dict(bbox=[round(v, 3) + 0.0 for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                volume_mm3=round(shape.Volume(), 1), cylinders={k: sorted(v) for k, v in sorted(cyls.items())},
                planes={k: sorted(v) for k, v in sorted(planes.items())})

# ---------------------------------------------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------------------------------------------
def gap(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    return round(d.Value(), 2) if d.IsDone() else float("nan")


def collar_check(solid, n):
    """the collar against the flange, the four M4 heads and a 3 mm key straight down into each, and the sleeve"""
    c = collar_solid()
    heads, keys = [], []
    for x, y in ((n["sx"] / 2, 0.0), (-n["sx"] / 2, 0.0), (0.0, n["sy"] / 2), (0.0, -n["sy"] / 2)):
        heads.append(cyl(M4_HEAD[0] / 2, (x, y, FLANGE_T), (0, 0, 1), M4_HEAD[1]))
        keys.append(cyl(KEY_M4 / math.sqrt(3), (x, y, FLANGE_T + 1.5), (0, 0, 1), 80.0))   # across corners
    rmin = min(n["sx"], n["sy"]) / 2
    return dict(
        collar=COLLAR,
        sits_at_z_mm=list(COLLAR_Z),
        sleeve_od_mm="%.2f %+.2f/%+.2f in the collar's %.1f bore" % (SLEEVE_D, SLEEVE_TOL[0], SLEEVE_TOL[1], COLLAR["bore"]),
        collar_bore_tolerance="not published by Climax (product page and catalog read 2026-12-30). Ruland's MSP-35 "
                              "(the equal Motion names) gives +0.012/+0.050 and its screw location R 23.24, so the "
                              "sleeve has 0.032 to 0.110 mm of diametral clearance in it",
        to_flange_top_mm=round(COLLAR_Z[0] - FLANGE_T, 2),
        to_m4_heads_mm=min(gap(c, h) for h in heads),
        to_m4_heads_radially_mm=round(rmin - M4_HEAD[0] / 2 - COLLAR["od"] / 2, 2),
        to_a_3mm_key_straight_down_mm=min(gap(c, k) for k in keys),
        m4_heads_above_flange_top_mm=M4_HEAD[1],
        collar_bottom_above_m4_heads_mm=round(COLLAR_Z[0] - FLANGE_T - M4_HEAD[1], 2),
        collar_screws="along y, at x about +-%.0f, %.1f above A; a %.0f mm key comes in from the side over the "
                      "flange, %.0f mm above its top face" % (COLLAR["screw_x"], sum(COLLAR_Z) / 2, KEY_M6,
                                                              sum(COLLAR_Z) / 2 - KEY_M6 / math.sqrt(3) - FLANGE_T),
        order="M4 screws first (collar off), then the collar, then the collimator; the M4 heads stay reachable "
              "with the collar on, so the adapter can come off the plate without loosening the collimator")


def saw_check(solid):
    """the cut goes through both walls above SAW_Z0 and nowhere below it"""
    def pieces(z):
        sec = solid.intersect(cq.Solid.makeBox(200, 200, 0.2, V(-100, -100, z - 0.1)))
        return len(sec.Solids()) if sec is not None else 0
    return dict(pieces_at_z_20=pieces(20.0), pieces_at_z_30=pieces(30.0), pieces_at_z_9=pieces(9.0),
                ok=pieces(20.0) == 2 and pieces(30.0) == 2 and pieces(9.0) == 1,
                note="two fingers above the cut's end (z %.1f), one ring below it" % SAW_Z0)


def grip_check(n, tq):
    """closing, holding, evenness and squareness, from fea.json and the fit"""
    if tq is None:
        return "fea.json missing: run python3 sleeve_fea.py"
    f = tq["fea"]
    near = min(f["barrels"], key=lambda r: abs(r["barrel_mm"] - n["barrel"]))
    a = near["case_A_one_kN_per_finger_free_to_rock"]
    runs = sorted(f["barrels"], key=lambda r: r["barrel_mm"])
    body_kN = float(np.interp(n["barrel"], [r["barrel_mm"] for r in runs],
                              [r["case_A_one_kN_per_finger_free_to_rock"]["mises_MPa_per_kN"]["finger_body"] for r in runs]))
    kk = f["torque_rule"]["K"]

    def at(torque, k):                      # finger body MPa at this torque: squeeze = 2 x T / (K d)
        return round(body_kN * 2 * torque / (k * f["torque_rule"]["screw_mm"] / 1000) / 1000)
    c_lo, c_hi = BORE_OVER / 2, (BORE_OVER + BORE_TOL[0]) / 2
    eng = HEIGHT - LIP
    return dict(
        model="sleeve_fea.py (CalculiX, linear, a quarter of the piece, the collar half as a rigid ring free to rock "
              "and to slide along the sleeve)",
        nearest_run_barrel_mm=near["barrel_mm"],
        radial_clearance_mm=[c_lo, c_hi],
        finger_stiffness="%.0f kN of squeeze per mm the crown closes, mid-band" % (1.0 / a["crown_closure_mm"]["crown_middle"]),
        torque=dict(set_Nm=tq["set_Nm"], never_over_Nm=tq["never_over_Nm"], hold_needs_Nm=tq["hold_needs_Nm"],
                    body_limit_Nm=tq["body_limit_Nm"], rule=f["torque"]["rule"], table=tq["table"],
                    source=tq.get("source"), rule_dec30=tq.get("rule"),
                    tool="a torque screwdriver whose range takes 1.00 to 1.50 N m (an adjustable 0.8 to 5 N m one "
                         "does; a 0.3 to 1.2 N m one does not reach 1.25), with a 5 mm hex bit no wider than 8 mm: on "
                         "the machine one collar screw sits 4 to 5 mm from MK-09's flange (recheck-dec30.md). Not on "
                         "the Jan 4 list: check 117 EB first"),
        holds=dict(contact_each_finger_N=f["holding"]["contact_each_finger_N"],
                   axial_N=round(f["holding"]["friction"] * 2 * f["holding"]["contact_each_finger_N"]),
                   against="the fiber cable snagged with %d N, safety %.0f, friction %.2f; clamp the cable to the "
                           "frame within 300 mm of the collimator so a pull on it stops there"
                           % (f["holding"]["fiber_pull_N"], f["holding"]["safety"], f["holding"]["friction"]),
                   turning_Nm=round(f["holding"]["friction"] * 2 * f["holding"]["contact_each_finger_N"] * n["barrel"] / 2000, 2),
                   fiber="the clamp is on the barrel's front %.0f mm; nothing touches the fiber or its boot" % eng),
        evenness=dict(
            fingers="the two fingers close the same (symmetry), as long as the two screws are brought up together in "
                    "steps; check the collar's two split gaps match within 0.1 mm",
            along_the_band="not even, a departure from the brief: free to rock, the band's top closes %.2f x its "
                           "bottom, so the grip is two line contacts on the crowns (the middle of each finger, on +-y) "
                           "just under the bore's top edge break, spreading down as the screws come up; full-length "
                           "contact would take %s N m, past the limit" % (a["top_over_bottom"], "/".join("%.1f" % c["full_length_contact"]["torque_Nm"]
                                                                       for c in near["clearances"].values())),
            around="the crowns close, the edges at the cut hardly move (%.4f against %.4f mm at 1 kN): the barrel is "
                   "held on two lines along y and kept within the clearance along x" % (
                       a["crown_closure_mm"]["cut_edge_top"], a["crown_closure_mm"]["crown_top"])),
        square=dict(
            how="push the collimator down until its front face sits on the lip, and hold it there while the screws "
                "come up: the lip face (parallel to A within 0.02, cut with the bore) sets its angle",
            loose_fit_tilt_mrad=round((BORE_OVER + BORE_TOL[0]) / eng * 1000, 2),
            note="if the face did not sit, the bore's clearance alone would let it lean at most this much over the "
                 "%.0f mm the bore holds it; at the work plane that moves the field by f x tilt (%.2f mm at f 254), "
                 "which the calibration grid takes out" % (eng, 254 * (BORE_OVER + BORE_TOL[0]) / eng)),
        stress=dict(per_kN_of_squeeze_MPa=a["mises_MPa_per_kN"],
                    finger_body_MPa_per_kN_here=round(body_kN, 1),
                    at_set_torque_finger_body_MPa=at(tq["set_Nm"], kk),
                    at_never_over_finger_body_MPa=dict(dry=at(tq["never_over_Nm"], kk),
                                                       oiled=at(tq["never_over_Nm"], f["torque_rule"]["K_if_oiled"])),
                    note="fea.json's figures are for a finger with no barrel in the bore (case A), so they are the "
                         "empty-sleeve case: the collar is never tightened without the collimator in. The saw cut's "
                         "square end is a stress raiser: the model's sharp corner reads about %.1f x the body, a flag "
                         "rather than a number in a linear model. Clamp it a few times, not hundreds"
                         % (a["mises_MPa_per_kN"]["saw_cut_root"] / a["mises_MPa_per_kN"]["finger_body"])),
        stress_dec30=_recheck_stress(n["barrel"]),
    )


def _recheck_stress(barrel):
    """the Dec 30 re-check's own model (recheck/fe_model.py): the nearest barrel's figures at its set and never-over"""
    p = HERE / "recheck" / "torque.json"
    if not p.exists():
        return None
    rows = json.loads(p.read_text())["by_barrel"]
    r = min(rows, key=lambda r: abs(r["barrel_mm"] - barrel))
    return dict(model="recheck/fe_model.py (scikit-fem, 27-node hexes, a quarter of the piece; the collar half rigid, "
                      "free to move in y and rock; the barrel a rigid cylinder; both contacts solved in the model)",
                nearest_barrel_mm=r["barrel_mm"], barrel_N_at_set_dry_tool_low=r["at_set"]["barrel_N_dry_low"],
                barrel_N_at_set_K020=r["at_set"]["barrel_N_K020"],
                body_MPa_with_collimator_at_never_over_oiled=r["at_never"]["body_MPa_tight"],
                body_MPa_empty_sleeve_per_kN_squeeze=r["body_MPa_per_kN_squeeze_no_barrel"],
                note="its own rule's figures; recheck/torque.json has the rule and recheck-dec30-torque.md the comparison")


def _differs(solid, ref):
    d = [x for x in (solid.cut(ref), ref.cut(solid)) if x.Volume() > 1e-6]
    out = dict(volume_mm3=round(ref.Volume(), 1), only_in_one_mm3=round(sum(x.Volume() for x in d), 3))
    if d:
        bb = [x.BoundingBox() for x in d]
        out["where"] = "x %.2f to %.2f, y %.2f to %.2f, z %.2f to %.2f" % (
            min(b.xmin for b in bb), max(b.xmax for b in bb), min(b.ymin for b in bb), max(b.ymax for b in bb),
            min(b.zmin for b in bb), max(b.zmax for b in bb))
    return out




def stock_check():
    """Does the shop's bar (1-9/16 in., 38.5 at the shortest; setup A faces 0.048 in. in one pass) clean up both ends
    to HEIGHT? Setup A's Z0 is the raw top's lowest reading, so the plate end always loses at least 0.048 in. The
    sleeve end has to stand HEIGHT or more above datum A over the sleeve's Ø (the rest of it is cut down to the
    flange anyway). Worst case: both sawn ends tilted the same way (one saw setting), so the bar is the same length
    everywhere and A, cut square to the bar, sits below the top's low edge: over the sleeve's far edge the top stands
    e (0.5 + r_sleeve / bar) above that edge, for an end e out of square across the bar. A wedge (ends tilted
    opposite ways) or one square end does better."""
    bar, face = 88.9, FACE_A_IN * 25.4
    nominal = BAR_IN * 25.4
    spare_min = BAR_MIN - face - HEIGHT
    k = 0.5 + (SLEEVE_D / 2) / bar
    return dict(bar_mm=bar, sawn_in=BAR_IN, sawn_mm=round(nominal, 2), shortest_mm=BAR_MIN,
                over_the_flange_a_side_mm=round((bar - FLANGE) / 2, 2),
                faced_in_setup_A_mm=round(face, 3),
                faced_in_setup_B_mm=round(nominal - face - HEIGHT, 2),
                faced_in_setup_B_shortest_mm=round(spare_min, 2),
                cleans_up_both_ends_at_the_shortest=spare_min > 0,
                end_out_of_square_allowed_mm=round(spare_min / k, 2),
                end_out_of_square_allowed_note="the raw top's five readings may differ by up to this (%.3f in.) "
                                               "across the bar at the shortest bar, parallel ends; the shop's sheet "
                                               "squares the end first above 0.030 in., which leaves %.2f mm" % (
                                                   spare_min / k / 25.4, spare_min - k * 0.030 * 25.4),
                source="the shop's setup A sheet (shop-exchange from-shop/MK-22b/MK-22b-setup-A.md at 9e6ebb84, Dec 31): "
                       "1-9/16 in. long, 38.5 at the shortest, one 0.048 in. facing pass with Z0 on the raw top",
                on_the_jan4_list="line L042: 4 in. (audit 2, P-19): two %.1f mm blanks and about %.0f mm for the saw "
                                 "and squaring" % (nominal, 4 * 25.4 - 2 * nominal))


def fab_check(solid):
    """the repo's other MK-22b files are the old piece now: say how far they are from this one"""
    out = {}
    try:
        sys.path.insert(0, str(HERE.parents[1] / "fab"))
        import parts  # noqa: E402  (../../fab/parts.py)
        ref = parts.mk22_adapter().solid
        out["fab_parts_py"] = dict(_differs(solid, ref), note="the boss-and-M4 piece (PR 364): superseded by this one")
    except BaseException as e:  # parts.py calls sys.exit() on a model it does not know
        out["fab_parts_py"] = "not compared: %s" % (str(e)[:120] or type(e).__name__)
    for key, rel, note in (
            ("fab_out_xometry_step_MK-22b-pr364", ("fab", "out", "xometry", "step", "MK-22b-pr364.step"),
             "the boss-and-M4 piece (PR 364): superseded by this one"),
            ("flat_out_step-machined_MK-22b", ("flat", "out", "step-machined", "MK-22b-OUTDATED.step"),
             "the clamp block from before PR 364: superseded twice")):
        p = HERE.parents[1].joinpath(*rel)
        if p.exists():
            m = measure(cq.importers.importStep(str(p)).val())
            out[key] = dict(bbox=m["bbox"], volume_mm3=m["volume_mm3"], note=note)
    return out


# ---------------------------------------------------------------------------------------------------------------
# the drawing: views are OpenCascade hidden-line projections of the solid (as ../../fab/drawings.py does), drawn
# 1:1 on a letter sheet, so every line on it comes from the STEP's own geometry
# ---------------------------------------------------------------------------------------------------------------
PAGE = (279.4, 215.9)
RED, YEL = "#b00000", "#fff3a0"


def _edges(comp, defl=0.02):
    out = []
    if comp is None or comp.IsNull():
        return out
    ex = TopExp_Explorer(comp, TopAbs_EDGE)
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current()))
        d = GCPnts_QuasiUniformDeflection(c, defl)
        if d.IsDone() and d.NbPoints() >= 2:
            out.append(np.array([(d.Value(i).X(), d.Value(i).Y()) for i in range(1, d.NbPoints() + 1)]))
        ex.Next()
    return out


def project(shape, normal, xdir):
    """-> (visible, hidden) polylines in the view's own 2D frame: x along xdir, y along normal x xdir"""
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*normal), gp_Dir(*xdir))))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    return (_edges(h.VCompound()) + _edges(h.OutLineVCompound()), _edges(h.HCompound()) + _edges(h.OutLineHCompound()))


def cut_faces(shape, axis, at, xdir, ydir):
    """the planar faces of a sectioned solid that lie on the cutting plane, as matplotlib paths"""
    paths = []
    for f in shape.Faces():
        if f.geomType() != "PLANE" or any(abs(v.toTuple()[axis] - at) > 1e-6 for v in f.Vertices()):
            continue
        verts, codes = [], []
        for w in [f.outerWire()] + list(f.innerWires()):
            pts = []
            ex = BRepTools_WireExplorer(w.wrapped)
            while ex.More():
                e = ex.Current()
                d = GCPnts_QuasiUniformDeflection(BRepAdaptor_Curve(e), 0.02)
                p = [(d.Value(i).X(), d.Value(i).Y(), d.Value(i).Z()) for i in range(1, d.NbPoints() + 1)]
                pts += p[::-1] if e.Orientation() == TopAbs_REVERSED else p
                ex.Next()
            q = [(sum(a * b for a, b in zip(p, xdir)), sum(a * b for a, b in zip(p, ydir))) for p in pts]
            verts += q + [q[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(q) - 1) + [MPath.CLOSEPOLY]
        paths.append(MPath(verts, codes))
    return paths


class Sheet:
    def __init__(self):
        self.fig = plt.figure(figsize=(PAGE[0] / 25.4, PAGE[1] / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, PAGE[0])
        self.ax.set_ylim(0, PAGE[1])
        self.ax.set_aspect("equal")
        self.ax.axis("off")

    def lines(self, polys, ox, oy, **kw):
        for p in polys:
            self.ax.plot(p[:, 0] + ox, p[:, 1] + oy, solid_capstyle="round", **kw)

    def line(self, x0, y0, x1, y1, **kw):
        kw.setdefault("color", "k")
        kw.setdefault("lw", 0.25)
        self.ax.plot([x0, x1], [y0, y1], **kw)

    def text(self, x, y, s, blank=False, **kw):
        kw.setdefault("fontsize", 6.0)
        kw.setdefault("ha", "center")
        kw.setdefault("va", "center")
        if blank:
            kw.update(color=RED, fontweight="bold",
                      bbox=dict(boxstyle="round,pad=0.25", fc=YEL, ec=RED, lw=0.7))
        else:
            kw.setdefault("bbox", dict(boxstyle="square,pad=0.08", fc="white", ec="none"))
        return self.ax.text(x, y, s, **kw)

    def arrow(self, p0, p1, both=True):
        self.ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(
            arrowstyle="<|-|>" if both else "-|>", mutation_scale=4.5, lw=0.3, color="k", shrinkA=0, shrinkB=0))

    def hdim(self, x0, x1, y, s, from0, from1=None, blank=False, dy=1.7):
        from1 = from0 if from1 is None else from1
        for x, f in ((x0, from0), (x1, from1)):
            sg = 1 if y > f else -1
            self.line(x, f + sg * 0.8, x, y + sg * 1.3)
        self.arrow((x0, y), (x1, y))
        self.text((x0 + x1) / 2, y + dy, s, blank=blank)

    def vdim(self, y0, y1, x, s, from0, from1=None, blank=False, dx=-1.7):
        from1 = from0 if from1 is None else from1
        for y, f in ((y0, from0), (y1, from1)):
            sg = 1 if x > f else -1
            self.line(f + sg * 0.8, y, x + sg * 1.3, y)
        self.arrow((x, y0), (x, y1))
        self.text(x + dx, (y0 + y1) / 2, s, blank=blank, rotation=90)

    def leader(self, tip, at, s, blank=False, ha="left"):
        self.ax.annotate("", xy=tip, xytext=at, arrowprops=dict(arrowstyle="-|>", mutation_scale=4.5, lw=0.3,
                                                                color="k", shrinkA=0, shrinkB=0))
        self.text(at[0] + (0.8 if ha == "left" else -0.8), at[1], s, blank=blank, ha=ha)

    def cline(self, x0, y0, x1, y1):
        self.line(x0, y0, x1, y1, color="0.35", lw=0.22, ls=(0, (9, 2.5, 1.5, 2.5)))



def draw(solid, n, tq, path, today):
    S = Sheet()
    ax = S.ax
    plt.rcParams["hatch.linewidth"] = 0.25
    half = FLANGE / 2
    bore_txt = "Ø%.2f +%.2f/0" % (n["bore"], BORE_TOL[0])
    sleeve_txt = "Ø%.2f %+.2f/%+.2f" % (SLEEVE_D, SLEEVE_TOL[0], SLEEVE_TOL[1])
    A_TAG, BX_TAG, BY_TAG = "BLANK A", "BLANK B (x)", "BLANK B (y)"
    ro, cr = SLEEVE_D / 2, COLLAR["od"] / 2
    ph = dict(color="0.45", lw=0.35, ls=(0, (5, 1.5, 1, 1.5, 1, 1.5)))          # phantom line for the collar

    ax.add_patch(Rectangle((6, 6), PAGE[0] - 12, PAGE[1] - 12, fill=False, lw=0.7))
    S.line(6, 25, PAGE[0] - 6, 25, lw=0.7)

    # ---- PLAN: looking down on the sleeve end (+z toward the viewer); x right, y up ----
    ox, oy = 70.0, 144.0
    vis, hid = project(solid, (0, 0, 1), (1, 0, 0))
    S.lines(hid, ox, oy, color="0.5", lw=0.3, ls=(0, (3, 1.6)))
    S.lines(vis, ox, oy, color="k", lw=0.6)
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(ox + cr * np.cos(t), oy + cr * np.sin(t), **ph)
    S.cline(ox - half - 5, oy, ox + half + 5, oy)
    S.cline(ox, oy - half - 5, ox, oy + half + 5)
    S.text(ox - half, oy + half + 22.0, "PLAN, sleeve end up (1:1)", ha="left", fontsize=6.5, fontweight="bold")
    S.hdim(ox - half, ox + half, oy + half + 16.0, "%.1f ±0.1" % FLANGE, oy + half)
    S.vdim(oy - half, oy + half, ox - half - 15.5, "%.1f ±0.1" % FLANGE, ox - half)
    S.hdim(ox - n["sx"] / 2, ox + n["sx"] / 2, oy + half + 9.5,
           BX_TAG if n["b_open"] else "%.2f ±0.1" % n["sx"], oy, blank=n["b_open"])
    S.vdim(oy - n["sy"] / 2, oy + n["sy"] / 2, ox - half - 8.0,
           BY_TAG if n["b_open"] else "%.2f ±0.1" % n["sy"], ox, blank=n["b_open"])
    S.leader((ox + 1.7, oy + n["sy"] / 2 + 1.5), (ox + half + 6, oy + 45), "A: 4 x Ø%.1f +%.1f/0 through" % (HOLE_A_D, HOLE_A_TOL[0]))
    S.leader((ox + half - 1.2, oy - half + 1.2), (ox + half + 6, oy - half - 3.0), "4 x R%.0f" % CORNER_R)
    c, s_ = math.cos(math.radians(58)), math.sin(math.radians(58))
    S.leader((ox + n["bore"] / 2 * c, oy + n["bore"] / 2 * s_), (ox + half + 6, oy + 36),
             A_TAG + ": bore" if n["a_open"] else "bore " + bore_txt, blank=n["a_open"])
    c, s_ = math.cos(math.radians(36)), math.sin(math.radians(36))
    S.leader((ox + ro * c, oy + ro * s_), (ox + half + 6, oy + 27), "sleeve " + sleeve_txt)
    c, s_ = math.cos(math.radians(20)), math.sin(math.radians(20))
    S.leader((ox + cr * c, oy + cr * s_), (ox + half + 6, oy + 18), "collar, bought (phantom)")
    S.leader((ox + 15.5, oy + 0.3), (ox + half + 6, oy - 10), "saw cut, both walls, y = 0")
    S.leader((ox - 15.5, oy - 0.3), (ox + half + 6, oy - 10.2), "", ha="left")
    tx, ty = ox - 36.0, oy - 31.0
    S.arrow((tx, ty), (tx + 8, ty), both=False)
    S.arrow((tx, ty), (tx, ty + 8), both=False)
    S.text(tx + 10, ty, "x", fontsize=6.5, bbox=None)
    S.text(tx, ty + 10, "y", fontsize=6.5, bbox=None)
    for xs in (ox - half - 4.5, ox + half + 4.5):                       # cutting plane A-A on y = 0
        S.line(xs - 1.5, oy, xs + 1.5, oy, lw=0.9)
        S.arrow((xs, oy), (xs, oy + 5.5), both=False)
        S.text(xs, oy - 2.6, "A", fontsize=7, fontweight="bold")
    S.arrow((ox + half + 12.0, oy - 22.0), (ox + half + 4.0, oy - 22.0), both=False)   # view C from +x
    S.text(ox + half + 14.0, oy - 22.0, "C", fontsize=7, fontweight="bold")

    # ---- SECTION A-A: cut on y = 0, in the saw cut's plane, looking toward +y; x right, z up ----
    ax_, az = 70.0, 44.0
    sec = solid.cut(cq.Solid.makeBox(200, 100, 100, V(-100, -100, -30)))
    for p in cut_faces(sec, 1, 0.0, (1, 0, 0), (0, 0, 1)):
        ax.add_patch(PathPatch(p.transformed(matplotlib.transforms.Affine2D().translate(ax_, az)), fill=False,
                               hatch="/////", ec="0.45", lw=0))
    vis, _ = project(sec, (0, -1, 0), (1, 0, 0))
    S.lines(vis, ax_, az, color="k", lw=0.6)
    for sg in (-1, 1):                                                  # the collar, in phantom
        x0, x1 = sorted((ax_ + sg * ro, ax_ + sg * cr))
        ax.add_patch(Rectangle((x0, az + COLLAR_Z[0]), x1 - x0, COLLAR["width"], fill=False, ec="0.45", lw=0.35,
                               ls=(0, (5, 1.5, 1, 1.5, 1, 1.5))))
    S.cline(ax_, az - 4, ax_, az + HEIGHT + 4)
    S.text(ax_ - half, az + HEIGHT + 15.0, "SECTION A-A (in the saw cut's plane, y = 0)", ha="left", fontsize=6.5,
           fontweight="bold")
    S.vdim(az, az + FLANGE_T, ax_ - half - 7.0, "%.1f" % FLANGE_T, ax_ - half)
    S.vdim(az, az + HEIGHT, ax_ - half - 14.0, "%.1f ±0.1" % HEIGHT, ax_ - half, ax_ - ro)
    S.hdim(ax_ - BEAM_D / 2, ax_ + BEAM_D / 2, az - 6.5, "Ø%.1f" % BEAM_D, az, dy=-1.9)
    S.hdim(ax_ - n["bore"] / 2, ax_ + n["bore"] / 2, az + 27.0,
           A_TAG if n["a_open"] else bore_txt, az + 27.0, blank=n["a_open"], dy=2.2 if n["a_open"] else 1.7)
    bxd = ax_ - n["bore_model"] / 2 + 3.0                               # datum B on the bore's size dimension
    ax.add_patch(plt.Polygon([(bxd, az + 27.0), (bxd - 1.4, az + 24.8), (bxd + 1.4, az + 24.8)], fc="k", ec="k", lw=0.3))
    S.line(bxd, az + 24.8, bxd, az + 22.8, lw=0.4)
    S.text(bxd, az + 20.5, "B", fontsize=6.5, fontweight="bold", bbox=dict(boxstyle="square,pad=0.25", fc="white",
                                                                         ec="k", lw=0.5))
    S.hdim(ax_ - ro, ax_ + ro, az + HEIGHT + 6.0, sleeve_txt, az + HEIGHT)
    S.vdim(az + LIP, az + HEIGHT, ax_ + 7.0, "(%.1f) ref." % (HEIGHT - LIP), ax_ + 7.0, dx=1.9)
    S.leader((ax_ + 11.0, az + LIP / 2), (ax_ + 24, az - 6.5), "lip %.1f" % LIP)
    S.vdim(az, az + SAW_Z0, ax_ + half + 6.0, "%.1f +0.5/0" % SAW_Z0, ax_ + half, ax_ + ro, dx=1.9)
    S.vdim(az + COLLAR_Z[0], az + COLLAR_Z[1], ax_ + half + 13.0, "(%.0f) collar" % COLLAR["width"], ax_ + cr, dx=1.9)
    S.leader((ax_ + n["bore"] / 2 + 1.0, az + SAW_Z0 + 0.3), (ax_ + half + 1.0, az + 41.5),
             "saw cut ends here, %.1f above A" % SAW_Z0)
    S.leader((ax_ + cr - 2.0, az + COLLAR_Z[1] - 2.0), (ax_ + half + 1.0, az + 47.0), "collar, top flush (phantom)")
    ax.add_patch(plt.Polygon([(ax_ - 28, az), (ax_ - 29.4, az - 2.2), (ax_ - 26.6, az - 2.2)], fc="k", ec="k", lw=0.3))
    S.line(ax_ - 28, az - 2.2, ax_ - 28, az - 4.2, lw=0.4)
    S.text(ax_ - 28, az - 6.5, "A", fontsize=6.5, fontweight="bold", bbox=dict(boxstyle="square,pad=0.25", fc="white",
                                                                              ec="k", lw=0.5))
    S.text(ax_ - 22.5, az - 6.5, "flat 0.02", ha="left")

    # ---- VIEW C: from +x, looking toward -x; y right, z up. The cut shows as a slot through the near wall ----
    bx, bz = 186.0, 44.0
    vis, hid = project(solid, (1, 0, 0), (0, 1, 0))
    S.lines(hid, bx, bz, color="0.5", lw=0.3, ls=(0, (3, 1.6)))
    S.lines(vis, bx, bz, color="k", lw=0.6)
    for sg in (-1, 1):
        x0, x1 = sorted((bx + sg * 0.25, bx + sg * cr))
        ax.add_patch(Rectangle((x0, bz + COLLAR_Z[0]), x1 - x0, COLLAR["width"], fill=False, ec="0.45", lw=0.35,
                               ls=(0, (5, 1.5, 1, 1.5, 1, 1.5))))
    S.cline(bx, bz - 4, bx, bz + HEIGHT + 4)
    S.text(bx - half, bz + HEIGHT + 15.0, "VIEW C (from +x): the saw cut", ha="left", fontsize=6.5, fontweight="bold")
    S.hdim(bx - SAW_W / 2, bx + SAW_W / 2, bz + HEIGHT + 6.0, "%.1f to %.1f (the blade's kerf)" % SAW_W_RANGE,
           bz + HEIGHT, dy=1.8)
    S.leader((bx + 0.6, bz + COLLAR_Z[0] + 3.0), (bx + half - 2.0, bz + HEIGHT + 1.5),
             "collar's split on the cut")
    S.text(bx, bz - 6.5, "the cut crosses both walls (the far wall shows through the slot)", ha="center")

    # ---- notes panel ----
    px, py, pw = 150.0, 205.0, 121.0
    S.text(px, py, "MK-22b  Collimator adapter on the scan head's input plate", ha="left", va="top", fontsize=9,
           fontweight="bold")
    S.text(px, py - 5.2, "FT-1 desktop LPBF.  Qty 1.  Third-angle projection, mm.  Print at 100 % on letter for 1:1.",
           ha="left", va="top", fontsize=6.3)
    ya = py - 10.5
    for tag, open_, row, body_open, body_set in (
        ("BLANK A", n["a_open"], "L8",
         "collimator barrel, largest of three diameters where MK-22b clamps it:  __________ mm\n"
         "Bore = that + %.2f, +%.2f/0.  Until it is filled in, rough no larger than Ø%.1f.\n"
         "(Photo: 27.4 +2.1/−1.8.  The STEP's bore is a placeholder, Ø%.2f.)"
         % (BORE_OVER, BORE_TOL[0], ROUGH_BORE_MAX, mid(PLACEHOLDER_A + BORE_OVER, BORE_TOL)),
         "collimator barrel measured %.2f mm.  Bore = that + %.2f = %s." % (n["barrel"], BORE_OVER, bore_txt)),
        ("BLANK B", n["b_open"], "H1",
         "input plate's four M4 holes, center to center across the port:\n"
         "along x  __________ mm    along y  __________ mm    thread depth  __________ mm\n"
         "(Photos: 70 ±0.5 both ways.  The STEP's holes are placeholders, 70.00.)",
         "input plate's M4 holes measured %.2f along x, %.2f along y, thread %s deep.%s"
         % (n["sx"], n["sy"], "?" if n["depth"] is None else "%.1f mm" % n["depth"],
            "" if n["depth"] is None else
            ("\nScrews: 4 x M4 x %d socket head, %.0f mm in the thread%s." % (
                screw_for(n["depth"]) + ("" if screw_for(n["depth"])[1] >= 4 else " (under 4 mm: ask before drilling)",))
             if screw_for(n["depth"])[0] else "\nThe thread is too shallow for an M4 x 10: ask before drilling."))),
    ):
        hgt = 5.8 + 3.3 * ((body_open if open_ else body_set).count("\n") + 1)
        ax.add_patch(Rectangle((px, ya - hgt), pw, hgt, fc=YEL if open_ else "white", ec=RED if open_ else "k",
                               lw=1.2 if open_ else 0.5))
        S.text(px + 1.5, ya - 1.6, "%s%s   measuring sheet row %s" % (tag, "" if open_ else " (filled in)", row),
               ha="left", va="top", fontsize=7.2, fontweight="bold", color=RED if open_ else "k", bbox=None)
        S.text(px + 1.5, ya - 5.3, body_open if open_ else body_set, ha="left", va="top", fontsize=6.3, bbox=None,
               linespacing=1.35)
        ya -= hgt + 2.0
    if tq is None:
        tline = "run sleeve_fea.py for the torque"
    elif n["a_open"] and "bands" in tq:
        lo, hi = tq["bands"]
        tline = "set %.2f N m, never over %.2f (barrel %.1f or more); set %.2f, never over %.2f (under %.1f)" % (
            hi["set_Nm"], hi["never_over_Nm"], hi["from_mm"], lo["set_Nm"], lo["never_over_Nm"], lo["below_mm"])
    elif n["a_open"]:
        tline = "set / never over, N m, by barrel Ø: " + ",  ".join(
            "%.1f: %.2f / %.2f" % (r["barrel_mm"], r["set_Nm"], r["never_over_Nm"]) for r in tq["table"])
    else:
        tline = "set %.2f N m, never over %.2f N m (for the %.2f barrel)" % (tq["set_Nm"], tq["never_over_Nm"], n["barrel"])
    notes = [
        "1. Datum A is the face on the input plate: flat within 0.02. Datum B is the bore's axis.",
        "2. Bore: %s, down to the lip, square to A within 0.03, Ra 1.6. The lip's face, cut with the bore,"
        % ("see BLANK A" if n["a_open"] else bore_txt),
        "    parallel to A within 0.02: it sets the collimator's angle. Corner at the lip R%.1f max, so the face sits"
        % LIP_CORNER_R,
        "    (not a bull nose's R1.5: a square end mill with a corner of 0.008 in. or less; README, \"Tools\").",
        "    Stop before the finish pass (README, \"The stop\"). Measure the bore again after the saw cut (README).",
        "3. Sleeve %s, concentric with B within 0.05, from the flange to the end: it is the collar's seat."
        % sleeve_txt,
        "    Fillet at its base R%.1f max (T6's corner)." % SLEEVE_BASE_R,
        "4. Holes A: 4 x Ø%.1f +%.1f/0 through (a 3/16 in. drill is fine), on the x and y axes, centered on B within 0.1."
        % (HOLE_A_D, HOLE_A_TOL[0]),
        "    %s." % ("Spacing: see BLANK B" if n["b_open"] else "%.2f along x, %.2f along y" % (n["sx"], n["sy"])),
        "5. Saw cut: one straight cut in the plane y = 0, through both walls, from the open end down to %.1f" % SAW_Z0,
        "    (+0.5/0) above A, 2 above the flange. Bandsaw with a stop block; kerf %.1f to %.1f. Cut it last, after"
        % SAW_W_RANGE,
        "    the bore is finished. Deburr: nothing may stand proud inside the bore or on the cut's faces.",
        "6. Beam hole Ø%.1f through the %.1f lip, cut %.1f to %.1f deeper than the lip (inside the bore's Ø), so the bore"
        % ((BEAM_D, LIP) + BEAM_PAST_LIP),
        "    breaks into it.",
        "7. ISO 2768-m. Break edges 0.2 to 0.5, the bore's top edge 0.3 to 0.5. Ra 3.2 unless stated. No coating.",
        "8. Collar (bought): %s, %.0f bore, %.0f OD, %.0f wide, %s." % (
            COLLAR["name"], COLLAR["bore"], COLLAR["od"], COLLAR["width"], COLLAR["screws"].split(" (")[0]),
        "    Split on the saw cut, top face flush with the sleeve's end. Push the collimator's face down on the lip,",
        "    then bring both screws up together in 0.25 N m steps (5 mm key in a torque screwdriver) to the set torque:",
        "    " + tline + (" (interpolate)." if n["a_open"] and tq and "bands" not in tq else "."),
        "    Never tighten the collar on an empty sleeve: the collimator goes in first.",
        "9. Screws into the input plate: 4 x M4 socket head (%s)."
        % ("x 12 on the list; row H1's thread depth decides" if n["depth"] is None or not screw_for(n["depth"])[0]
           else "x %d for the measured thread" % screw_for(n["depth"])[0]),
    ]
    S.text(px, ya - 0.5, "\n".join(notes), ha="left", va="top", fontsize=5.9, linespacing=1.36, bbox=None)

    # ---- title strip ----
    state = "; ".join("%s %s" % (t_, "OPEN" if o else "filled in") for t_, o in (("Blank A", n["a_open"]),
                                                                                ("Blank B", n["b_open"])))
    cells = [
        (8, "MK-22b", dict(fontsize=13, fontweight="bold")),
        (36, "Material: 6061-T6511 (or 6061-T651)\nStock: 3-1/2 in. sq. bar, sawn 1-9/16 in. (39.7),\n"
             "38.5 min.  Mass %.0f g, collar not included" % (solid.Volume() * DENSITY), {}),
        (100, "Two mill setups and one saw cut\nGeneral tolerance: ISO 2768-m\nScale 1:1, mm, third angle", {}),
        (150, "State: %s\nSTEP: MK-22b.step, each toleranced size at mid-band; this drawing governs\nDrawn %s by script from the solid; "
              "Michael Keyes (117 EB) looks it over before cutting" % (state, today), {}),
    ]
    for x, s, kw in cells:
        kw.setdefault("fontsize", 6.3)
        S.text(x, 15.5, s, ha="left", va="center", linespacing=1.35, bbox=None,
               **dict(kw, color=RED if s.startswith("State") and (n["a_open"] or n["b_open"]) else "k"))
    for x in (33, 97, 147):
        S.line(x, 6, x, 25, lw=0.5)

    S.fig.savefig(path, metadata={"Title": "MK-22b collimator adapter", "Creator": "shop/mk-22b/mk22b.py",
                                  "CreationDate": None})
    plt.close(S.fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--a", type=float, help="try a Blank A value without editing the file")
    ap.add_argument("--b", type=float, nargs=3, metavar=("X", "Y", "DEPTH"), help="try Blank B values without editing")
    ap.add_argument("--out", default=str(HERE), help="folder to write to (default: beside this file)")
    args = ap.parse_args()
    a = BLANK_A if args.a is None else args.a
    b = BLANK_B if args.b is None else tuple(args.b)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n = resolve(a, b)
    solid = build(n)
    tq = torque_at(n["barrel"])
    today = datetime.date.today().isoformat()

    name = "MK-22b collimator adapter, sawn sleeve for a %s, bore %.2f (%s), holes A %.2f x %.2f (%s)" % (
        COLLAR["name"], n["bore"], "PLACEHOLDER, Blank A open" if n["a_open"] else "Blank A = %.2f" % n["barrel"],
        n["sx"], n["sy"], "PLACEHOLDER, Blank B open" if n["b_open"] else "Blank B filled in")
    write_step(solid, out / "MK-22b.step", name)
    draw(solid, n, tq, out / "MK-22b.pdf", today)

    back = measure(cq.importers.importStep(str(out / "MK-22b.step")).val())
    m = measure(solid)
    want = dict(bbox=[-FLANGE / 2, FLANGE / 2, -FLANGE / 2, FLANGE / 2, 0.0, HEIGHT],
                bore="D%.3f along z" % n["bore_model"], sleeve="D%.3f along z" % SLEEVE_MODEL,
                beam="D%.3f along z" % BEAM_D,
                holes_a=sorted([(n["sx"] / 2, 0.0), (-n["sx"] / 2, 0.0), (0.0, n["sy"] / 2), (0.0, -n["sy"] / 2)]),
                z_levels=[0.0, LIP, FLANGE_T, SAW_Z0, HEIGHT], kerf_y=[-SAW_W / 2, SAW_W / 2])
    saw = saw_check(solid)
    ok = (back["bbox"] == want["bbox"] and want["bore"] in back["cylinders"] and want["sleeve"] in back["cylinders"]
          and want["beam"] in back["cylinders"]
          and [tuple(p) for p in back["cylinders"].get("D%.3f along z" % HOLE_A_MODEL, [])] == want["holes_a"]
          and back["planes"].get("z") == want["z_levels"]
          and all(y in back["planes"].get("y", []) for y in want["kerf_y"])
          and abs(back["volume_mm3"] - m["volume_mm3"]) < 0.5 and saw["ok"])
    pdf = (out / "MK-22b.pdf").read_bytes()
    checks = dict(
        made_by="shop/mk-22b/mk22b.py", date=today,
        design="plain round sleeve, one saw cut across both walls, bought two-piece clamp collar (Sterling, Dec 29)",
        blanks=dict(A="open" if n["a_open"] else n["barrel"], B="open" if n["b_open"] else [n["sx"], n["sy"], n["depth"]]),
        numbers_used=dict(barrel_mm=n["barrel"], bore_mm=n["bore"], bore_tolerance_mm=list(BORE_TOL),
                          sleeve_mm=[SLEEVE_D] + list(SLEEVE_TOL), saw_cut=dict(plane="y = 0", ends_at_z_mm=SAW_Z0,
                                                                                kerf_mm=list(SAW_W_RANGE)),
                          holes_a_spacing_mm=[n["sx"], n["sy"]], placeholders=[k for k, o in (
                              ("bore", n["a_open"]), ("holes A", n["b_open"])) if o]),
        step=dict(file="MK-22b.step", bytes=(out / "MK-22b.step").stat().st_size, read_back=back,
                  matches_the_drawing=ok, mass_g=round(m["volume_mm3"] * DENSITY, 1)),
        drawing=dict(file="MK-22b.pdf", pages=pdf.count(b"/Type /Page") - pdf.count(b"/Type /Pages"), bytes=len(pdf)),
        saw_cut=saw,
        collar_fit=collar_check(solid, n),
        grip=grip_check(n, tq),
        stock=stock_check(),
        work_zeros=dict(
            rule="every zero on a surface that exists and can be probed (T19) before the setup's first cut",
            setup_A="X0 Y0 the bar's center (four sides); Z0 the raw top, lowest of five readings; datum A is "
                    "0.048 in. below it, one facing pass (the shop's sheet, Dec 31: Michael's single full-depth pass)",
            setup_B="Z0 datum A, probed on a parallel's top beside the part; X0 Y0 first on the raw bar's sides, then "
                    "again on the 84 mm edges once the 2.45 mm overhang above them is roughed off to about z 9"),
        tools_dm1=dict(
            source="shop-exchange to-shop/shop-info/cnc-tool-numbers.md and from-shop/MK-22b/HAAS-DM-1-TOOLING.csv",
            face="T15 2 in. face mill: setup A one pass of 0.048 in.; setup B two of 0.049 in. (no thin finish pass)",
            order="side A (the plate) first, then side B (Michael, Dec 31)",
            post="GENERIC HAAS 3X MILL (Michael, Dec 31)",
            roughing="Dynamic Mill, arc filter on (the shop's setup B sheet)",
            outline_rough_sleeve_flange_top_bore_rough="T6 1/2 in. bull nose, flute 31.75, reach 38.1, corner R1.52",
            beam_hole_and_outline_finish="T7 3/8 in. square, flute 25.4, reach 31.75",
            edge_breaks="T13 1/4 in. 90 deg chamfer mill",
            holes_a="T5 spot drill, T1 3/16 in. drill (the drawing allows %.1f +%.1f/0)" % (HOLE_A_D, HOLE_A_TOL[0]),
            bore_finish="Michael's 1/2 in. 3-flute carbide end mill with 1-1/2 in. (38.1) of flute (Dec 31): depth %.1f "
                        "below the sleeve's end, corner R%.1f (0.008 in.) max at the lip, so its corner must be that "
                        "sharp; at 1.5 in. (38.1) stick-out its holder stays %.1f above the sleeve's end" % (
                            HEIGHT - LIP, LIP_CORNER_R, 1.5 * 25.4 - (HEIGHT - LIP)),
            saw="sleeve slots on the bandsaw (Michael, Dec 31): kerf %.1f to %.1f, recheck/kerf_sweep.json" % SAW_W_RANGE),
        setup_c_holder_P04="moot: setup C (the cross-drilled M4) is gone with the redraw",
        bore_stop_O8=dict(rough_no_larger_than_mm=ROUGH_BORE_MAX, photo_band_mm=list(PHOTO_BAND_A),
                          finish_to="row L8's largest reading + %.2f, +%.2f/0" % (BORE_OVER, BORE_TOL[0])),
        older_files=fab_check(solid) if n["a_open"] and n["b_open"] else "skipped: a blank is filled in",
    )
    (out / "checks.json").write_text(json.dumps(checks, indent=1) + "\n")
    print("MK-22b.step  %d bytes, read back %s, bbox %s" % (checks["step"]["bytes"], "OK" if ok else "DIFFERS", back["bbox"]))
    print("MK-22b.pdf   %d page(s)" % checks["drawing"]["pages"])
    print("blanks: A %s, B %s; bore %.2f, holes A %.2f x %.2f; saw %s; collar gaps: heads %.2f, key %.2f" % (
        "open" if n["a_open"] else n["barrel"], "open" if n["b_open"] else list(b), n["bore"], n["sx"], n["sy"],
        saw, checks["collar_fit"]["to_m4_heads_mm"], checks["collar_fit"]["to_a_3mm_key_straight_down_mm"]))
    if tq:
        print("torque: set %.2f N m, never over %.2f N m" % (tq["set_Nm"], tq["never_over_Nm"]))
    if not ok or checks["drawing"]["pages"] != 1:
        sys.exit("check failed: see checks.json")


if __name__ == "__main__":
    main()
