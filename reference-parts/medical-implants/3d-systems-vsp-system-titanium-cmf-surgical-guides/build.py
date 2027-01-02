"""3D Systems VSP System patient-specific titanium cutting guide, represented by a fibula-flap cutting guide (Ti-6Al-4V,
Direct Metal Printing, 3D Systems' laser powder bed fusion; FDA 510(k) K192192, K210347).
Reconstruction for issue 579 (grade D): the 510(k) summaries (S1, S2) list Ti-6Al-4V cutting, drilling, marking and
positioning guides made from the surgeon-approved virtual plan for maxillofacial and graft bone, and give no
dimensions. One representative guide is drawn at typical sizes (est.): a thin saddle that sits on the fibula (a
cylinder stands in for the patient's bone), two raised flanges whose slots steer the saw for the two osteotomies of
one graft segment, and three drill barrels for the fixation screws. It is an instrument, not an implant, kept in
scope as a patient-specific metal cutting guide. Solid: no lattice.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "510(k) summary K192192: Ti-6Al-4V cutting, marking and positioning guides from the virtual plan",
    "S2": "510(k) summary K210347: materials and processes, Direct Metal Printing of Ti-6Al-4V",
    "S3": "510(k) summary K261826: titanium palatal splint (not modeled)"})
d = {
    "L": Dim(40.0, "est.: guide length along the fibula (research hints)", "+-15"),
    "bone_r": Dim(7.5, "est.: radius of the cylinder standing in for the fibula (about 15 mm across)", "+-2"),
    "t": Dim(2.0, "est.: saddle thickness (research hints)", "+-1"),
    "wrap": Dim(140.0, "est.: angle the saddle wraps round the bone", "+-30", unit="deg"),
    "slot_w": Dim(1.0, "est.: slot for a thin maxillofacial saw blade (research hints)", "+-0.3"),
    "flange_t": Dim(5.0, "est.: flange thickness along the bone (the blade's guided depth)", "+-2"),
    "flange_h": Dim(3.5, "est.: flange height above the saddle", "+-2"),
    "seg": Dim(20.0, "est.: graft segment length between the two cuts", "+-8"),
    "slot_wrap": Dim(100.0, "est.: angle each slot spans, leaving the saddle's edges whole so the guide is one piece",
                     "+-20", unit="deg"),
    "barrel_od": Dim(3.6, "est.: drill barrel", "+-0.8"),
    "barrel_h": Dim(3.0, "est.: barrel height above the saddle", "+-1"),
    "drill_d": Dim(1.6, "est.: drill hole for 1.5-2.0 mm screws", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
L, rb, t = D["L"], D["bone_r"], D["t"]


def sector(angle_deg, r, length, x0=0.0):
    """Wedge-shaped prism along x, centered on +z, spanning `angle_deg`, out to radius r."""
    h = math.radians(angle_deg / 2)
    pts = [(0, 0)] + [(r * math.sin(a), r * math.cos(a)) for a in [-h + 2 * h * i / 24 for i in range(25)]]
    return cq.Workplane("YZ").workplane(offset=x0 - length / 2).polyline(pts).close().extrude(length)


def ring(r_out, r_in, length, x0=0.0):
    return cq.Workplane("YZ").workplane(offset=x0 - length / 2).circle(r_out).circle(r_in).extrude(length)


guide = ring(rb + t, rb, L).intersect(sector(D["wrap"], 3 * rb, L + 2))
xs = (-D["seg"] / 2, D["seg"] / 2)
for x in xs:
    fl = ring(rb + t + D["flange_h"], rb, D["flange_t"], x).intersect(sector(D["wrap"], 4 * rb, D["flange_t"] + 2, x))
    guide = guide.union(fl)
for x in xs:
    guide = guide.cut(sector(D["slot_wrap"], 4 * rb, D["slot_w"], x))
r_top = rb + t
for x in (-L / 2 + 2.5, 0.0, L / 2 - 2.5):
    barrel = cq.Workplane("XY").circle(D["barrel_od"] / 2).extrude(t / 2 + D["barrel_h"]).translate((x, 0, rb + t / 2))
    guide = guide.union(barrel)
    guide = guide.cut(cq.Workplane("XY").circle(D["drill_d"] / 2).extrude(3 * rb).translate((x, 0, 0)))
part = Part(
    slug=SLUG, name="3D Systems VSP titanium fibula cutting guide (typical shape; Ti-6Al-4V, Direct Metal Printing)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="LPBF (3D Systems Direct Metal Printing)", grade="D",
    grade_reason="each guide is patient specific and the sources give no dimensions; the envelope is a typical fibula "
                 "cutting guide and the shape a plausible one",
    sources=S, dims=d,
    plausible=["fibula guide chosen as the representative", "saddle, flange and barrel sizes",
               "two cuts 20 mm apart", "a cylinder in place of the patient's bone surface"],
    pins_down=["patient-specific Ti-6Al-4V cutting, drilling, marking and positioning guides for maxillofacial and "
               "graft bone, made by Direct Metal Printing (S1, S2)"],
    still_guessed=["every dimension and the layout of slots and barrels"],
    min_wall=1.5, min_hole=1.0, section_axis="y", section_at=0.0,
    method="A cylindrical saddle (wrapping 140 deg round a 15 mm bone stand-in), two flanges with 1.0 mm slots that "
           "stop short of the saddle's edges so the guide stays one piece, and three drill barrels.",
    print_note="{fit} Print the whole guide standing on its saddle edges, with supports only under the flanges' "
               "overhangs, and check that a 1.0 mm slot stays open.",
    section_suggestion="The whole guide.",
    role="Screwed onto the patient's fibula (or jaw) during a free-flap reconstruction, it guides the saw so the bone "
         "graft is cut to the planned segment lengths and angles, then is removed.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, guide, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
