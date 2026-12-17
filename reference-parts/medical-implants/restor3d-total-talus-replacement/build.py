"""restor3d Total Talus Replacement (CoCr, ASTM F3213 from F75 powder, LPBF, FDA HDE H230003).
Reconstruction for issue 579 (grade D): a near replica of the patient's own talus, so no dimensions are published; the
envelope is a typical adult talus (est., published adult anatomy ranges). GUDID (S3) lists the implant in five sizes
(90, 95, 100, 105 and 110 % of the patient's talus), with or without a suture hole; this models the 100 % size with a
suture hole (1102-13). The shape is a generic talus: a cylindrical trochlear dome on top with flat malleolar facets on
both sides, a neck turned medially, a convex ellipsoidal head forward (the navicular joint), a rounded posterior
process at the back, a lateral process, and a concave posterior calcaneal facet and a sulcus underneath. The porous
suture-attachment regions (type and size unpublished) are not modeled.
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
    used_for={"S1": "FDA HDE summary: CoCr LPBF, patient-matched near replica of the talus, polished articular "
                    "surfaces, porous suture-attachment regions, 4,500 N fatigue",
              "S2": "approval record"},
    extra=(refpart.Source(
        "S3", "GUDID record 1102-13: Total Talus, With Suture Hole, 100%", "US FDA (GUDID, via openFDA)", "2026-12",
        "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221102-13%22", "US-gov public record",
        "the modeled variant (100 % size, with a suture hole); the brand's records 1102-01 to 1102-05 and 1102-11 to "
        "1102-15 give the size set 90, 95, 100, 105 and 110 %, with and without the suture hole"),),
)
d = {
    "L": Dim(54.0, "est.: typical adult talus length, 50-60 mm in published adult anatomy (not in the catalog "
                   "sources; patient specific)", "+-6"),
    "W": Dim(38.0, "est.: typical adult talus width with the lateral process, about 38-42 mm", "+-5"),
    "H": Dim(29.0, "est.: typical adult talus height, about 28-32 mm from the dome to the underside", "+-4"),
    "dome_r": Dim(21.0, "est.: sagittal radius of the trochlear dome, about 20-22 mm in adults", "+-3"),
    "troch_w": Dim(30.0, "est.: width of the talar body between the malleolar facets (raw model, before scaling)",
                   "+-3"),
    "head_w": Dim(30.0, "est.: medial-lateral width of the talar head (oval about 30 x 21 mm), turned 20 deg "
                        "medially on the neck", "+-4"),
    "neck_turn": Dim(20.0, "est.: medial deviation of the neck and head in plan (adult range about 15-25 deg)",
                     "+-5", unit="deg"),
    "suture_d": Dim(2.5, "est.: diameter of the suture hole (S3 states the hole, not its size or place); drawn "
                         "medial to lateral through the talar neck", "+-1"),
    "size_step": Dim(5.0, "S3 (stated): sizes 90, 95, 100, 105 and 110 % of the patient's talus", "exact", unit="%"),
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
scaled = raw.val().transformGeometry(cq.Matrix([[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0]]))
shape = cq.Workplane("XY").add(scaled)
# the suture hole, cut after scaling so it stays round: medial to lateral through the talar neck
hole = (cq.Workplane("XZ").center(11 * sx, -3.5 * sz).circle(D["suture_d"] / 2).extrude(40, both=True))
shape = shape.cut(hole)
part = Part(
    slug=SLUG, name="restor3d Total Talus Replacement, 100 % size with suture hole (generic adult talus shape, CoCr)",
    catalog_id=SLUG, material="CoCrMo", process="LPBF (laser powder bed fusion)", grade="D",
    grade_reason="the sources give no dimensions (each implant replicates the patient's talus, and GUDID states sizes "
                 "only as a percentage of it); the envelope is a typical adult talus and the shape a plausible one",
    sources=S, dims=d,
    plausible=["generic talus shape: cylindrical trochlear dome, flat malleolar facets, neck turned medially, convex "
               "oval head, rounded posterior process, lateral process, concave posterior calcaneal facet and sulcus",
               "suture hole size and place (S3 states only that the variant has one)",
               "porous suture pads are left out (no pore data in S1)"],
    pins_down=["CoCr (ASTM F75 powder) made by laser powder bed fusion, polished articulating surfaces (S1)",
               "sizes 90, 95, 100, 105 and 110 % of the patient's talus, with or without a suture hole (S3)"],
    still_guessed=["every dimension (a generic adult talus, 54 x 38 x 29 mm +-5) and the facet shapes",
                   "suture hole size and position", "the porous regions"],
    min_wall=3.0, min_hole=D["suture_d"], section_axis="y",
    method="Talar body as the intersection of two rounding ellipsoids, a cylindrical trochlear dome and two flat "
           "malleolar facets; ellipsoids added for the neck, the oval head (turned 20 deg medially), the posterior "
           "and lateral processes; a cylinder cut for the concave posterior calcaneal facet and a groove for the "
           "sulcus; scaled to the stated envelope, then a 2.5 mm suture hole drilled through the neck.",
    print_note="About 54 x 38 x 29 mm, too tall for FT-1 at full size in any orientation that fits a bed (the "
               "lowest is 29 mm against 11 or 15 mm). Print the whole talus at 0.5x on D40, or the 11 mm slab of the "
               "lower body at full size flat on T3 (print/lower-slab-11mm.stl).",
    section_suggestion="A 10 mm thick horizontal slab of the lower body, printed flat.",
    role="Replaces a collapsed or necrotic talus between the tibia, calcaneus and navicular, with polished joint "
         "surfaces and porous regions where soft tissue is sutured on.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
