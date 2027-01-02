"""MedCAD AccuPlan and AccuStride patient-specific titanium cutting guides, represented by a mandibular resection guide
(additively manufactured Ti-6Al-4V ELI; FDA 510(k) K223024, K223421, K241811).
Reconstruction for issue 579 (grade D): the 510(k) summaries (S1-S3) add titanium cutting and drilling guides, made
additively from the surgeon-approved virtual plan, to the AccuPlan maxillofacial system (S1) and to its orthopedic and
foot and ankle versions (S2, S3), and give no dimensions. One representative maxillofacial guide is drawn at typical
sizes (est.): a thin strip that follows the outer face of the mandible body (an arc in plan stands in for the patient's
bone), with a lip that hooks under its lower border, two flanged 1.0 mm saw slots for the two cuts of a segmental
resection, and two screw holes beyond each slot. It is an instrument, not an implant, kept in scope as a
patient-specific metal cutting guide. Solid: no lattice.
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
    "S1": "510(k) summary K223024: AM Ti-6Al-4V ELI cutting and drilling guides for maxillofacial and graft bone; "
          "cutting and drilling only through titanium guides",
    "S2": "510(k) summary K223421: the same titanium guide outputs for orthopedic osteotomies",
    "S3": "510(k) summary K241811: foot and ankle guides, Ti-6Al-4V ELI, AM equipment"})
d = {
    "L": Dim(45.0, "est.: arc length along the mandible body (research hints)", "+-15"),
    "H": Dim(15.0, "est.: height on the outer face of the mandible (research hints)", "+-5"),
    "t": Dim(2.0, "est.: guide thickness (research hints)", "+-1"),
    "Rm": Dim(40.0, "est.: plan radius of the mandible's outer face, standing in for the patient's bone", "+-15"),
    "lip": Dim(9.0, "est.: how far the lip reaches under the lower border (about the mandible's thickness)", "+-3"),
    "slot_w": Dim(1.0, "est.: slot for a thin maxillofacial saw blade (research hints)", "+-0.3"),
    "slot_top": Dim(12.0, "est.: the slots stop 3 mm below the top edge, whose band keeps the guide in one piece",
                    "+-2"),
    "seg": Dim(24.0, "est.: resected segment length between the two cuts", "+-10"),
    "flange_w": Dim(5.0, "est.: flange width along the bone", "+-2"),
    "flange_h": Dim(3.0, "est.: flange standing out from the guide (guides the blade's depth)", "+-1.5"),
    "hole_d": Dim(1.6, "est.: screw holes for 1.5-2.0 mm screws", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
L, H, t, Rm = D["L"], D["H"], D["t"], D["Rm"]


def sector(s0, s1, r):
    """Prism (tall in z) over the plan sector between arc positions s0 and s1 (mm along radius Rm), out to r."""
    a0, a1 = s0 / Rm, s1 / Rm
    pts = [(0, 0)] + [(r * math.sin(a0 + (a1 - a0) * i / 32), r * math.cos(a0 + (a1 - a0) * i / 32)) for i in range(33)]
    return cq.Workplane("XY").workplane(offset=-H).polyline(pts).close().extrude(3 * H)


def ring(r_out, r_in, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r_out).circle(r_in).extrude(z1 - z0)


# the bone's outer face is the cylinder r = Rm, its lower border z = 0; the guide is outside it and under it
guide = ring(Rm + t, Rm, 0.0, H).union(ring(Rm + t, Rm - D["lip"], -t, 0.0)).intersect(sector(-L / 2, L / 2, 2 * Rm))
for s in (-D["seg"] / 2, D["seg"] / 2):
    fw = D["flange_w"]
    guide = guide.union(ring(Rm + t + D["flange_h"], Rm + t - 0.2, -t, H).intersect(sector(s - fw / 2, s + fw / 2, 2 * Rm)))
for s in (-D["seg"] / 2, D["seg"] / 2):
    z0, z1 = -t - 1.0, D["slot_top"]
    cut = (cq.Workplane("XY").box(D["slot_w"], D["lip"] + t + D["flange_h"] + 4, z1 - z0)
           .translate((0, Rm + t + D["flange_h"] + 2 - (D["lip"] + t + D["flange_h"] + 4) / 2, (z0 + z1) / 2))
           .rotate((0, 0, 0), (0, 0, 1), -math.degrees(s / Rm)))
    guide = guide.cut(cut)
for s in (-L / 2 + 3.5, L / 2 - 3.5):
    for z in (4.0, 10.5):
        a = s / Rm
        u = (math.sin(a), math.cos(a), 0.0)
        p0 = (u[0] * (Rm - 1.0), u[1] * (Rm - 1.0), z)
        p1 = (u[0] * (Rm + t + 1.0), u[1] * (Rm + t + 1.0), z)
        guide = guide.cut(medlib.wp(medlib.cyl_between(p0, p1, D["hole_d"] / 2)))
part = Part(
    slug=SLUG, name="MedCAD AccuPlan titanium mandibular resection guide (typical shape; AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (process not named)", grade="D",
    grade_reason="each guide is patient specific and the sources give no dimensions; the envelope is a typical "
                 "mandibular resection guide and the shape a plausible one",
    sources=S, dims=d,
    plausible=["mandibular guide chosen as the representative", "arc-shaped strip with a lip under the lower border",
               "two flanged slots 24 mm apart", "four screw holes", "an arc in place of the patient's bone surface"],
    pins_down=["patient-specific AM Ti-6Al-4V ELI cutting and drilling guides from the surgeon-approved plan, for "
               "maxillofacial bone (S1) and orthopedic and foot and ankle osteotomies (S2, S3)"],
    still_guessed=["every dimension and the layout of slots and holes"],
    min_wall=1.5, min_hole=1.0, section_axis="x", section_at=0.0,
    method="A strip on a 40 mm plan arc with a lip under the bone's lower border, two flanges with radial 1.0 mm slots "
           "that stop below the top band so the guide stays one piece, and radial screw holes beyond each slot.",
    print_note="{fit} Worth printing at full size: one flanged slot with about 10 mm of strip on each side, cut off "
               "just above the lip and standing on the flange's outer face, to check that the 1.0 mm slot stays open.",
    section_suggestion="One flanged slot with 10 mm of strip either side, above the lip, standing on the flange.",
    role="Screwed onto the patient's jaw (or, in the AccuStride version, a foot or ankle bone) during surgery, it "
         "guides the saw along the planned resection cuts so the reconstruction plate and graft fit as planned, then "
         "is removed.",
    view=(1, 1.4, 0.8),
)
medlib.finish_implant(part, guide, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
