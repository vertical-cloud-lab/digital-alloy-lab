"""Spinal Elements Ventana A anterior lumbar interbody (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K253559).
Reconstruction for issue 579 (grade D): a stand-alone ALIF cage with its three integrated screw holes, which are
what make it a stand-alone device (S1: three screws at 20 degrees of lordosis or less). GUDID lists no Ventana A
implant record with a size, only trials and rasps, so the envelope is the size of one Ventana A trial (S3,
14329-010, "37mm X 29mm 16mm, 12 deg, Interbody Trial/Rasp"): trials are made to the implant envelopes, but this
is an instrument record, so every size stays an estimate. The screw pattern (two lateral screws into one vertebra,
one central screw into the other), screw angles and diameters are estimates typical of three-screw stand-alone
ALIF cages.
No pore size or porosity is published in the sources read, so no lattice section is built; the porous body is
drawn solid in the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import refpart  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, extra=(
    refpart.Source("S3", "GUDID record 14329-010: 37mm X 29mm 16mm, 12 deg, Interbody Trial/Rasp (Ventana A; an "
                   "instrument, not an implant)", "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2214329-010%22",
                   "US-gov public record", "the envelope of the matching trial, taken as an estimate of the implant's"),
))
d = {
    "L": Dim(37.0, "est.: width (side to side) of Ventana A trial 14329-010 (S3); not an implant record", "+-4"),
    "W": Dim(29.0, "est.: depth (front to back) of trial 14329-010 (S3)", "+-2"),
    "H": Dim(16.0, "est.: height of trial 14329-010 (S3), taken as the anterior (tallest) height", "+-2"),
    "lordosis": Dim(12.0, "est.: angle of trial 14329-010 (S3); S1 allows three screws at 20 deg or less", "+-6",
                    unit="deg"),
    "window_l": Dim(round(37.0 * 0.55, 1), "est.: central graft window, about 55 % of the width", "+-3"),
    "window_w": Dim(round(29.0 * 0.5, 1), "est.: about 50 % of the depth", "+-2"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
    "screw_hole_d": Dim(6.0, "est.: clearance for a 5.5 mm bone screw, typical of stand-alone ALIF screws (5.0-6.0 mm)",
                        "+-0.5"),
    "screw_head_d": Dim(8.5, "est.: counterbore for the screw head", "+-1"),
    "screw_head_depth": Dim(3.0, "est.: counterbore depth into the anterior face", "+-1"),
    "screw_tilt": Dim(40.0, "est.: screw angle up or down from the endplate plane (typical 35-45 deg)", "+-8",
                      unit="deg"),
    "screw_converge": Dim(10.0, "est.: lateral screws angled toward the midline", "+-8", unit="deg"),
    "screw_x": Dim(8.5, "est.: lateral screw entry, side to side from the midline", "+-2"),
    "screw_z": Dim(2.5, "est.: entry height above or below mid-height, so the three heads clear each other", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
h_low = D["H"] - D["W"] * math.tan(math.radians(D["lordosis"]))  # posterior (flat) side
cage = medlib.interbody_cage(
    "d-shape", D["L"], D["W"], h_low, D["H"], lord_axis="y",
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])


def screw_hole(x0, z0, up):
    """Screw hole entering the convex anterior (+y) face at (x0, z0), running back (-y) and up or down."""
    t, c = math.radians(D["screw_tilt"]), math.radians(D["screw_converge"]) if x0 else 0.0
    sx = -math.copysign(1.0, x0) * math.sin(c) if x0 else 0.0
    dv = cq.Vector(sx * math.cos(t), -math.cos(c) * math.cos(t), (1 if up else -1) * math.sin(t))
    tt = math.acos(max(-1.0, min(1.0, -x0 / (D["L"] / 2))))  # medlib's d-shape outline: x = -L/2 cos t
    y_face = -D["W"] / 2 + D["W"] * math.sin(tt) ** 0.75
    start = cq.Vector(x0, y_face, z0) - dv * 6.0
    hole = cq.Solid.makeCylinder(D["screw_hole_d"] / 2, 6.0 + 45.0, start, dv)
    head = cq.Solid.makeCylinder(D["screw_head_d"] / 2, 6.0 + D["screw_head_depth"], start, dv)
    return cq.Workplane("XY").add(hole.fuse(head))


for (x0, z0, up) in ((-D["screw_x"], -D["screw_z"], True), (D["screw_x"], -D["screw_z"], True),
                     (0.0, D["screw_z"], False)):
    cage = cage.cut(screw_hole(x0, z0, up))
part = Part(
    slug=SLUG, name="Spinal Elements Ventana A stand-alone ALIF cage, 37 x 29 mm, 16 mm, 12 deg, three screw holes "
                    "(AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="D",
    grade_reason="no implant size is stated anywhere read; the envelope is a Ventana A trial's (S3, an instrument "
                 "record) and the shape and screw holes are plausible",
    sources=S, dims=d,
    plausible=["d-shape outline", "window", "teeth",
               "three screw holes: two lateral going up, one central going down, with head counterbores"],
    pins_down=["three integrated screws at 20 deg of lordosis or less (S1)",
               "trial envelope 37 x 29 mm, 16 mm, 12 deg (S3, instrument)"],
    still_guessed=["implant size (trial envelope used)", "screw positions, angles and diameters",
                   "which vertebra gets two screws", "screw locking feature (left out)", "inserter attachment"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="D-shape outline extruded with a wedge across the depth; window and teeth cut from it, then three "
           "screw holes with head counterbores cut from the anterior face with plain CadQuery.",
    print_note="{fit} Lying flat it is taller than T3 allows, and its footprint is wider across than D40 takes. "
               "Print a full-size lower slice on T3 (piece lower-half-11mm, recut for this size): it keeps the "
               "posterior wall, the window, the teeth and the lower ends of the lateral screw holes.",
    section_suggestion="A full-size slice of the lower part (posterior wall, window, teeth and the lateral screw "
                       "entries) fits T3.",
    role="Placed from the front (anterior lumbar interbody fusion) into the disc space, with three screws through "
         "the cage into the adjacent vertebrae so it can stand alone without posterior screws.",
    view=(1, 1.3, 0.6),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
