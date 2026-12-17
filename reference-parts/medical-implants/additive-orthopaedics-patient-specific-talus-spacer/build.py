"""Additive Orthopaedics Patient Specific Talus Spacer (CoCr ASTM F75, laser powder bed fusion, FDA HDE H200001).
Reconstruction for issue 579 (grade D): the product is a polished solid replica of the patient's own talus with no
holes or fixation features, so no dimensions are published; the envelope is a typical adult talus (est., published
adult anatomy ranges; 50 x 38 x 30 mm as in the research hints). GUDID (S3) lists the spacer in Small, Nominal and Large
sizes (S1: 90, 100 and 110 %), in CoCr and in titanium; this models the nominal CoCr spacer (AOPSTSXXXXN). The shape is
a generic talus: a cylindrical trochlear dome on top with flat malleolar facets on both sides, a neck turned medially,
a convex ellipsoidal head forward (the navicular joint), a rounded posterior process at the back, a lateral process,
and a concave posterior calcaneal facet and a sulcus underneath. Unlike the restor3d Total Talus Replacement it has no
suture hole and no porous pads.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(
    SLUG,
    used_for={"S1": "FDA HDE summary: CoCr, laser powder bed fusion, polished replica of the patient's talus, three "
                    "builds per case at 100, 90 and 110 %",
              "S2": "approval record"},
    extra=(refpart.Source(
        "S3", "GUDID record AOPSTSXXXXN: Patient Specific Talus Spacer, Nominal, CoCr", "US FDA (GUDID, via openFDA)",
        "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number.exact:%22AOPSTSXXXXN%22",
        "US-gov public record",
        "the modeled variant (nominal size, CoCr); the brand's other records give Small and Large sizes and titanium "
        "versions (-TI), plus nylon trials"),),
)
d = {
    "L": Dim(50.0, "est.: typical adult talus length, 50-60 mm in published adult anatomy (research hints: 50 +-8; "
                   "not in the catalog sources; patient specific)", "+-8"),
    "W": Dim(38.0, "est.: typical adult talus width with the lateral process (research hints)", "+-6"),
    "H": Dim(30.0, "est.: typical adult talus height from the dome to the underside (research hints)", "+-5"),
    "dome_r": Dim(21.0, "est.: sagittal radius of the trochlear dome, about 20-22 mm in adults", "+-3"),
    "troch_w": Dim(30.0, "est.: width of the talar body between the malleolar facets (raw model, before scaling)",
                   "+-3"),
    "head_w": Dim(30.0, "est.: medial-lateral width of the talar head (oval about 30 x 20 mm), turned 20 deg "
                        "medially on the neck", "+-4"),
    "neck_turn": Dim(20.0, "est.: medial deviation of the neck and head in plan (adult range about 15-25 deg)",
                     "+-5", unit="deg"),
    "size_set": Dim(10.0, "S1 (stated): three builds per case at 100, 90 and 110 %; S3 lists them as Nominal, Small "
                          "and Large", "exact", unit="%"),
}
D = {k: float(v.value) for k, v in d.items()}


def ellipsoid(c, r, rx_deg=0.0, rz_deg=0.0):
    """Tri-axial ellipsoid with semi-axes r, rotated about x then z, then moved to center c."""
    s = cq.Workplane("XY").sphere(1.0).val().transformGeometry(
        cq.Matrix([[r[0], 0, 0, 0], [0, r[1], 0, 0], [0, 0, r[2], 0]]))
    w = cq.Workplane("XY").add(s)
    if rx_deg:
        w = w.rotate((0, 0, 0), (1, 0, 0), rx_deg)
    if rz_deg:
        w = w.rotate((0, 0, 0), (0, 0, 1), rz_deg)
    return w.translate(c)


def tight_size(shape):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, b, False, False)
    x0, y0, z0, x1, y1, z1 = b.Get()
    return (x0, y0, z0), (x1 - x0, y1 - y0, z1 - z0)


def talus(dome_r, troch_w, head_w, neck_turn):
    """Generic right talus, raw size about 57 x 40 x 30 mm: x anterior (head at +x), y medial (+y), z up."""
    hw = troch_w / 2
    # talar body: two rounding ellipsoids, the trochlear cylinder (axis medial-lateral) and the two malleolar facets
    e_top = ellipsoid((-5, 0, -5), (19.5, 19, 26))
    e_bot = ellipsoid((-5, 0, 9), (19.5, 19, 24))
    troch = cq.Workplane("XZ").center(-5, 14 - dome_r).circle(dome_r).extrude(25, both=True)
    facets = cq.Workplane("XY").box(80, 2 * hw, 80)
    body = e_top.intersect(e_bot).intersect(troch).intersect(facets)
    # neck and head, turned medially; the head is an oval convex cap facing the navicular
    neck = ellipsoid((11, 2, -2.5), (10, 12.5, 9), rz_deg=neck_turn)
    neck_loft = (cq.Workplane("YZ").workplane(offset=4).center(0.5, -1).ellipse(13, 9.5)
                 .workplane(offset=14).center(3.5, -1.5).ellipse(12.5, 9).loft())
    head = ellipsoid((19, 4.5, -2.5), (8, head_w / 2, 10), rx_deg=-25, rz_deg=neck_turn)
    # posterior process (rounded back, below the end of the dome) and lateral process (under the lateral facet)
    post = ellipsoid((-20, -2, -5), (7, 9, 6))
    lat = ellipsoid((-5, -hw + 2, -7), (7.5, 5, 5), rz_deg=-15)
    t = body.union(neck_loft).union(neck).union(head).union(post).union(lat)
    # underside: a concave posterior calcaneal facet (a cylinder cut along the facet) and the sulcus tali groove
    # (the trough's axis runs anteromedial to posterolateral, so the facet is concave along its long axis)
    trough = (cq.Workplane("XZ").center(0, -10 - 16).circle(16).extrude(30, both=True)
              .rotate((0, 0, 0), (0, 0, 1), -50).translate((-8, -2, 0)))
    t = t.cut(trough)
    sulcus = (cq.Workplane("XZ").circle(3.5).extrude(30, both=True)
              .rotate((0, 0, 0), (0, 0, 1), 35).translate((7, 0, -12.5)))
    t = t.cut(sulcus)
    return t


raw = talus(D["dome_r"], D["troch_w"], D["head_w"], D["neck_turn"])
(x0, y0, z0), (lx, ly, lz) = tight_size(raw.val())
sx, sy, sz = D["L"] / lx, D["W"] / ly, D["H"] / lz
shape = cq.Workplane("XY").add(raw.val().transformGeometry(cq.Matrix([[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0]])))
part = Part(
    slug=SLUG, name="Additive Orthopaedics Patient Specific Talus Spacer, nominal CoCr (generic adult talus shape)",
    catalog_id=SLUG, material="CoCrMo", process="LPBF (laser powder bed fusion)", grade="D",
    grade_reason="the sources give no dimensions (each spacer replicates the patient's talus, and GUDID states only "
                 "Small, Nominal and Large); the envelope is a typical adult talus and the shape a plausible one",
    sources=S, dims=d,
    plausible=["generic talus shape: cylindrical trochlear dome, flat malleolar facets, neck turned medially, convex "
               "oval head, rounded posterior process, lateral process, concave posterior calcaneal facet and sulcus"],
    pins_down=["CoCr (ASTM F75 powder) made by laser powder bed fusion, a polished replica of the patient's talus with "
               "no fixation (S1)",
               "three sizes per case, 90, 100 and 110 % (S1), listed as Small, Nominal and Large in CoCr or titanium "
               "(S3)"],
    still_guessed=["every dimension (a generic adult talus, 50 x 38 x 30 mm +-6) and the facet shapes"],
    min_wall=3.0, min_hole=None, section_axis="y",
    method="Talar body as the intersection of two rounding ellipsoids, a cylindrical trochlear dome and two flat "
           "malleolar facets; ellipsoids added for the neck, the oval head (turned 20 deg medially), the posterior "
           "and lateral processes; a cylinder cut for the concave posterior calcaneal facet and a groove for the "
           "sulcus; then scaled to the stated envelope. No holes: the spacer has no fixation.",
    print_note="About 50 x 38 x 30 mm, too tall for FT-1 at full size in any orientation that fits a bed (the "
               "lowest is 30 mm against 11 or 15 mm). Print the whole spacer at 0.5x on D40, or the 11 mm slab of "
               "the lower body at full size flat on T3 (print/lower-slab-11mm.stl).",
    section_suggestion="A 10 mm thick horizontal slab of the lower body, printed flat.",
    role="Replaces a collapsed talus in the ankle, between the tibia above and the calcaneus and navicular below and "
         "in front, as a polished spacer with no fixation, so the joint keeps motion.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
