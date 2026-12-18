"""restor3d MTP Implant (CoCr, Co28Cr6Mo, laser powder bed fusion as a single printed part; FDA 510(k) K201393,
2022-05-25).
Reconstruction for issue 579 (grade B): a first metatarsal head resurfacing (hemiarthroplasty) implant: a thin domed
head whose phalanx-facing surface is mirror polished (S1), on a press-fit stem into the metatarsal. GUDID (S2) lists
three sizes (small, medium, large); restor3d's brochure (S3) tabulates them. This models the medium, 1103-161420: head
width 16 mm, head height 14 mm, a 20 mm reamer, a 20 mm stem and a 5.5 mm drill, with a head 0.75 mm thick (S3). The
head is drawn as a 0.75 mm spherical shell seated on the 20 mm reamed sphere and trimmed to the 16 x 14 mm oval; the
stem diameter is taken from the drill (est.). The porous TIDAL stem and the plantar lip are not modeled.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
EXTRA = (
    refpart.Source("S2", "GUDID record 1103-161420: CoCr MTP Implant, Medium (restor3d MTP, K201393)",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221103-161420%22",
                   "US-gov public record", "three sizes (small, medium, large); modeled: medium"),
    refpart.Source("S3", "MTP Hemiarthroplasty Implant brochure (sizing options table)", "restor3d", "2024",
                   "https://www.restor3d.com/wp-content/uploads/2024/07/MTP-Hemiarthroplasty-Brochure.pdf",
                   "copyrighted, cited only",
                   "medium: head width 16, head height 14, reamer diameter 20, stem length 20, drill diameter 5.5 mm; "
                   "0.75 mm thick head; porous TIDAL stem; plantar lip"),
)
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "metatarsal head resurfacing, CoCr (Co28Cr6Mo) printed by LPBF as one part, mirror-polished phalanx-facing "
          "surface, press fit in the metatarsal",
}, extra=EXTRA)
d = {
    "head_w": Dim(16.0, "S3 sizing table, medium (stated: head width 16 mm)", "exact"),
    "head_h": Dim(14.0, "S3 sizing table, medium (stated: head height 14 mm)", "exact"),
    "reamer_d": Dim(20.0, "S3 sizing table, medium (stated: reamer diameter 20 mm); taken as the head's inner sphere", "exact"),
    "head_t": Dim(0.75, "S3 (stated: 0.75 mm thick head)", "exact"),
    "stem_len": Dim(20.0, "S3 sizing table (stated: stem length 20 mm), measured here from the underside of the head at its center", "exact"),
    "stem_d": Dim(5.5, "est.: stem diameter taken equal to the 5.5 mm drill (S3); a press fit would be slightly larger", "+-0.5"),
    "tip_chamfer": Dim(1.0, "est.: chamfer on the stem tip", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
Ri = D["reamer_d"] / 2.0          # inner (bone-side) sphere: the reamed metatarsal head
Ro = Ri + D["head_t"]             # outer, polished articular sphere
a, b = D["head_w"] / 2.0, D["head_h"] / 2.0
# spherical shell, kept on the +z side, trimmed to the 16 x 14 mm oval seen along the stem axis
shell = cq.Workplane("XY").sphere(Ro).cut(cq.Workplane("XY").sphere(Ri))
oval = cq.Workplane("XY").ellipse(a, b).extrude(Ro + 1)
head = shell.intersect(oval)
# the stem runs from the underside of the head at its center (z = Ri) down the metatarsal (-z)
stem = (cq.Workplane("XY").circle(D["stem_d"] / 2).extrude(D["stem_len"] + 0.2)
        .faces("<Z").edges().chamfer(D["tip_chamfer"]).translate((0, 0, Ri - D["stem_len"])))
body = head.union(stem)
part = Part(
    slug=SLUG, name="restor3d MTP Implant, medium 1103-161420: 16 x 14 mm head, 20 mm stem (LPBF CoCrMo, K201393)",
    catalog_id=SLUG, material="CoCrMo", process="LPBF (S1: laser powder bed fusion, one printed part)",
    grade="B",
    grade_reason="restor3d's sizing table (S3) states the medium head width and height, reamer, stem length and drill, "
                 "and the 0.75 mm head thickness; the stem diameter and the head's exact curvature are est.",
    sources=S, dims=d,
    plausible=["head as a uniform 0.75 mm shell on the 20 mm reamed sphere", "round stem the size of the drill",
               "porous TIDAL stem and the plantar lip drawn as plain solid / left out"],
    pins_down=["metatarsal head resurfacing implant in Co28Cr6Mo, LPBF as one part, polished articular surface (S1)",
               "three sizes; medium head 16 x 14 mm, 20 mm reamer, 20 mm stem, 5.5 mm drill, 0.75 mm head (S2, S3)"],
    still_guessed=["stem diameter and tip", "the head's exact curvature and outline (an oval trimmed from a sphere)",
                   "the plantar lip and the porous stem structure"],
    min_wall=0.75, min_hole=None, section_axis="y",
    method="A 0.75 mm spherical shell (inner radius 10 mm from the 20 mm reamer) trimmed to the 16 x 14 mm head oval, "
           "with a 5.5 mm round stem running 20 mm from the underside of the head (plain CadQuery).",
    print_note="{fit} Lay it on its side, with the head's 14 mm height vertical; the polished dome is a post-processing "
               "step that a test print can skip.",
    section_suggestion="The whole implant, on its side.",
    role="Resurfaces the arthritic head of the first metatarsal (big-toe joint, hallux rigidus): the polished dome "
         "articulates against the base of the proximal phalanx, and the stem is pressed into the metatarsal.",
    view=(1, -1, 0.6),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
