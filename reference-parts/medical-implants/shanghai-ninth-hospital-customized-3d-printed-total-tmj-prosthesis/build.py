"""Shanghai Ninth People's Hospital customized total TMJ prosthesis: the 3D printed Ti-6Al-4V mandibular handle (printed
on an Arcam A1; custom device in clinical study ChiCTR-ONC-16009712).
Reconstruction for issue 579 (grade D): in the prosthesis (S1) a patient-specific Ti-6Al-4V mandibular handle, printed on
an Arcam A1 and sandblasted on its bone face, is screwed to the ramus and carries a CoCrMo condylar head on a machine
taper; the UHMWPE fossa sits on the zygomatic arch. Only the printed handle is modeled. S1 shows the parts but gives no
dimensions, so a typical adult handle is drawn: a 3 mm plate, 12 mm wide and 45 mm long, lying along the ramus's
posterior border with six staggered screw holes, narrowing to a round neck that ends in a male taper for the condylar
head. The plate is drawn flat (it is contoured to the patient's ramus). No lattice: the handle is solid.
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
    "S1": "three components (UHMWPE fossa, CoCrMo condylar head on a machine taper, Ti-6Al-4V mandibular handle printed "
          "on an Arcam A1, bone face sandblasted); screws to the ramus; figures of the parts, no dimensions",
})
d = {
    "plate_len": Dim(45.0, "est.: handle length along the adult ramus, below the neck", "+-8"),
    "plate_w": Dim(12.0, "est.: handle width", "+-3"),
    "plate_t": Dim(3.0, "est.: handle thickness", "+-1"),
    "neck_len": Dim(8.0, "est.: neck from the plate's top to the taper", "+-3"),
    "neck_d": Dim(7.0, "est.: round neck diameter", "+-1.5"),
    "taper_len": Dim(7.0, "est.: male taper for the CoCrMo condylar head (S1: machine taper)", "+-2"),
    "taper_d0": Dim(6.0, "est.: taper diameter at its base", "+-1"),
    "taper_angle": Dim(3.0, "est.: taper half-angle", "+-1.5", unit="deg"),
    "hole_n": Dim(6, "est.: screw holes (TMJ handles usually take five to eight)", "+-2", unit="count"),
    "hole_d": Dim(2.3, "est.: clearance for 2.0 mm screws", "+-0.3"),
    "hole_pitch": Dim(6.0, "est.: hole spacing along the plate", "+-1.5"),
}
D = {k: float(v.value) for k, v in d.items()}
W, L, T = D["plate_w"], D["plate_len"], D["plate_t"]
# the plate lies in the x-z plane (x anterior-posterior, z up the ramus), thickness along y (bone face at y = 0)
neck_w = D["neck_d"] + 1.0
outline = [(-W / 2, 0.0), (W / 2, 0.0), (W / 2, L - 9.0), (neck_w / 2, L), (-neck_w / 2, L), (-W / 2, L - 9.0)]
plate = cq.Workplane("XZ").polyline(outline).close().extrude(-T)
try:
    plate = plate.edges("|Y").fillet(2.0)
except Exception:  # keep the sharp outline if the fillet fails
    pass
zc = L - 1.0
neck = medlib.wp(cq.Solid.makeCylinder(D["neck_d"] / 2, D["neck_len"] + 1.0, cq.Vector(0, T / 2, zc), cq.Vector(0, 0, 1)))
z_t = zc + D["neck_len"] + 1.0
r1 = D["taper_d0"] / 2 - D["taper_len"] * math.tan(math.radians(D["taper_angle"]))
taper = medlib.wp(cq.Solid.makeCone(D["taper_d0"] / 2, r1, D["taper_len"], cq.Vector(0, T / 2, z_t - 0.01),
                                    cq.Vector(0, 0, 1)))
taper = taper.faces(">Z").edges().chamfer(0.4)
body = plate.union(neck).union(taper)
# six holes in two staggered columns along the plate
holes = []
for i in range(int(D["hole_n"])):
    x = (-1 if i % 2 == 0 else 1) * W * 0.22
    z = 4.0 + i * D["hole_pitch"]
    holes.append((x, z))
for (x, z) in holes:
    body = body.cut(cq.Workplane("XZ").center(x, z).circle(D["hole_d"] / 2).extrude(T + 2, both=True))
edge_gap = W / 2 - W * 0.22 - D["hole_d"] / 2
pair_gap = min(math.dist(holes[i], holes[i + 1]) for i in range(len(holes) - 1)) - D["hole_d"]
assert min(edge_gap, pair_gap) >= 1.5 and holes[-1][1] + D["hole_d"] / 2 < L - 9.0, (edge_gap, pair_gap)
part = Part(
    slug=SLUG,
    name="Shanghai Ninth People's Hospital customized total TMJ prosthesis, printed Ti-6Al-4V mandibular handle, typical "
         "adult case (Arcam A1)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printed on an Arcam A1 (an EBM machine; S1 does not name the "
    "process)", grade="D",
    grade_reason="the handle is patient specific and S1 gives no dimensions; this is a typical adult handle of its class",
    sources=S, dims=d,
    plausible=["a flat 45 x 12 x 3 mm plate along the ramus's posterior border", "six staggered 2.3 mm screw holes",
               "a 7 mm round neck ending in a 3 deg male taper for the condylar head"],
    pins_down=["printed Ti-6Al-4V handle (Arcam A1), sandblasted bone face, screwed to the ramus (S1)", "CoCrMo "
               "condylar head on a machine taper, UHMWPE fossa (S1, not modeled)"],
    still_guessed=["every dimension (patient specific)", "the plate's contour on the ramus", "hole count and pattern",
                   "the taper's size"],
    min_wall=1.5, min_hole=2.3, section_axis="x",
    method="Plate outline (rectangle narrowing to the neck) extruded 3 mm and filleted, a cylindrical neck and a short "
           "cone with a chamfered end (the male taper), and six through holes in two staggered columns (plain CadQuery). "
           "The build checks 1.5 mm of metal between holes and to the edges.",
    print_note="{fit} Lay it flat, bone face down; the round neck and taper then print lying along the bed.",
    section_suggestion="the whole handle fits FT-1 at full size laid flat",
    role="The mandibular half of a total temporomandibular joint replacement: screwed to the ramus, it replaces the "
         "condyle and carries the CoCrMo condylar head that articulates in the polyethylene fossa.",
    view=(1, -1.4, 0.5),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
