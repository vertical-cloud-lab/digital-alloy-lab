"""OMX Solutions 3D printed TMJ total joint replacement (the "Melbourne" prosthetic TMJ): the condylar component, typical
adult case (3D printed; material taken as Ti-6Al-4V; Australian device, regulatory status not verified).
Reconstruction for issue 579 (grade D): the papers (S1-S3) describe a print-on-demand total TMJ, patient matched or fully
customized, whose condylar component is screwed to the ramus with its screws placed to avoid the mandibular nerve, and
whose condyle geometry (neck length, thickness, head shape) was studied for stress (S2); they publish no dimensions or
material in the parts read. A typical condylar component is modeled: a ramus plate 3 mm thick and 55 mm long that widens
toward the angle of the mandible, with seven screw holes kept toward the posterior border (away from the nerve's canal),
and a round neck carrying an integral 9 mm condylar head. The fossa component is not modeled. No lattice: none is
described.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "personalized 3D printed TMJ prosthesis: design, chewing-load stresses in the condylar component and screws, "
          "first implantation",
    "S2": "condyle geometry studied (neck length, thickness, head shape); 3D printed and implanted",
    "S3": "50 devices in 38 patients; patient-matched (80 %) or fully customized (20 %); screws placed to avoid the "
          "mandibular nerve",
})
d = {
    "plate_len": Dim(55.0, "est.: ramus plate length below the neck", "+-10"),
    "plate_t": Dim(3.0, "est.: plate thickness", "+-1"),
    "w_bottom": Dim(16.0, "est.: plate width near the angle of the mandible", "+-4"),
    "w_top": Dim(9.0, "est.: plate width under the neck", "+-2"),
    "neck_len": Dim(9.0, "est.: neck length (S2 studied it as a design variable)", "+-3"),
    "neck_d": Dim(6.0, "est.: neck diameter", "+-1.5"),
    "head_d": Dim(9.0, "est.: condylar head diameter", "+-2"),
    "hole_n": Dim(7, "est.: screw holes", "+-2", unit="count"),
    "hole_d": Dim(2.2, "est.: clearance for 2.0 mm screws", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
L, T = D["plate_len"], D["plate_t"]
wb, wt = D["w_bottom"], D["w_top"]
# plate in the x-z plane (x anterior-posterior, +x anterior; z up the ramus), thickness along y; the posterior border is
# straight (x = -wt/2 all the way), the plate widens forward toward the angle
outline = [(-wt / 2, 0.0), (-wt / 2 + wb, 0.0), (wt / 2, L * 0.62), (wt / 2, L), (-wt / 2, L)]
plate = cq.Workplane("XZ").polyline(outline).close().extrude(-T)
try:
    plate = plate.edges("|Y").fillet(2.5)
except Exception:  # keep the sharp outline if the fillet fails
    pass
neck = medlib.wp(cq.Solid.makeCylinder(D["neck_d"] / 2, D["neck_len"] + 1.5, cq.Vector(0, T / 2, L - 1.5),
                                       cq.Vector(0, 0, 1)))
head = cq.Workplane("XY").sphere(D["head_d"] / 2).translate((0, T / 2, L + D["neck_len"] + D["head_d"] / 2 - 1.0))
body = plate.union(neck).union(head)
# holes: three along the posterior border and four in the wider lower part, staggered (the anterior-inferior region,
# over the nerve's canal, is left free)
holes = [(-wt / 2 + 3.0, z) for z in (L - 10.0, L - 17.0, L - 24.0)]
holes += [(-wt / 2 + 3.0, 6.0), (-wt / 2 + 3.0, 14.0), (-wt / 2 + 8.5, 5.0), (-wt / 2 + 8.5, 13.0)]
assert len(holes) == int(D["hole_n"])
for (x, z) in holes:
    body = body.cut(cq.Workplane("XZ").center(x, z).circle(D["hole_d"] / 2).extrude(T + 2, both=True))
pair_gap = min(math.dist(a, b) for i, a in enumerate(holes) for b in holes[i + 1:]) - D["hole_d"]
edge_gap = 3.0 - D["hole_d"] / 2
assert min(pair_gap, edge_gap) >= 1.5, (pair_gap, edge_gap)
part = Part(
    slug=SLUG,
    name="OMX Solutions 3D printed TMJ total joint replacement, condylar component, typical adult case (taken as "
         "Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printing (S1-S3; process not named)", grade="D",
    grade_reason="the component is patient matched or custom and the papers read give no dimensions or material; this "
                 "is a typical condylar component of its class",
    sources=S, dims=d,
    plausible=["a 55 mm ramus plate, 3 mm thick, widening from 9 to 16 mm toward the angle", "seven 2.2 mm screw holes "
               "kept toward the posterior border", "a 6 mm neck and an integral 9 mm round condylar head", "the alloy "
               "(Ti-6Al-4V is the usual choice; not named in the abstracts)"],
    pins_down=["3D printed, patient-matched or custom TMJ prosthesis with a condylar component screwed to the ramus "
               "(S1, S3)", "screws placed to avoid the mandibular nerve (S3)", "neck length, thickness and head shape "
               "are design variables (S2)"],
    still_guessed=["every dimension and the material", "the head's shape (S2 studied sphericity)", "hole count and "
                   "positions", "whether the head is integral or a separate part"],
    min_wall=1.9, min_hole=2.2, section_axis="x",
    method="Plate outline (straight posterior border, widening forward toward the angle) extruded 3 mm and filleted; a "
           "cylindrical neck and a sphere for the head; seven through holes (plain CadQuery). The build checks 1.5 mm "
           "of metal between holes and to the posterior border.",
    print_note="{fit} Lay it flat, bone face down; the neck and head then print lying along the bed, and the head needs "
               "support under it.",
    section_suggestion="the plate alone, without the neck and head, fits T3 at full size laid flat",
    role="The mandibular half of a total temporomandibular joint replacement: screwed to the ramus, it replaces the "
         "condyle, and its head articulates in the fossa component fixed to the skull base.",
    view=(1, -1.4, 0.5),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
