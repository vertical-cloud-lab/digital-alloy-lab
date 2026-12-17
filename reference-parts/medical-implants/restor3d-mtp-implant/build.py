"""restor3d MTP Implant (CoCr, Co28Cr6Mo, laser powder bed fusion as a single printed part; FDA 510(k) K201393,
2022-05-25).
Reconstruction for issue 579 (grade D): a first metatarsal head resurfacing (hemiarthroplasty) implant, a domed
articular cap whose phalanx-facing surface is mirror polished (S1), on a short press-fit stem into the metatarsal.
S1 gives no dimensions, so the 14 mm cap, its curvature and thickness and the stem are a typical part of the class.
No lattice: none is described. Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
    "S1": "metatarsal head resurfacing, CoCr (Co28Cr6Mo) printed by LPBF as one part, mirror-polished phalanx-facing "
          "surface, press fit in the metatarsal",
})
d = {
    "cap_d": Dim(14.0, "est.: diameter of the articular cap for a first metatarsal head; no sizes in S1", "+-3"),
    "dome_r": Dim(9.5, "est.: radius of curvature of the domed articular surface", "+-2"),
    "rim_t": Dim(1.2, "est.: cylindrical rim under the dome", "+-0.5"),
    "stem_len": Dim(9.0, "est.: press-fit stem into the metatarsal", "+-3"),
    "stem_d0": Dim(4.5, "est.: stem diameter at the cap", "+-1"),
    "stem_d1": Dim(3.0, "est.: stem diameter at the tip", "+-1"),
    "fin_t": Dim(0.9, "est.: two anti-rotation fins along the stem", "+-0.3"),
    "fin_w": Dim(2.0, "est.: fin height off the stem surface", "+-0.8"),
}
D = {k: float(v.value) for k, v in d.items()}
a, Rc = D["cap_d"] / 2.0, D["dome_r"]
cap_h = Rc - math.sqrt(Rc ** 2 - a ** 2)  # height of the spherical cap over the 14 mm base
dome = (cq.Workplane("XY").sphere(Rc).translate((0, 0, cap_h - Rc))
        .intersect(cq.Workplane("XY").circle(a + 1).extrude(cap_h + 1)))
rim = cq.Workplane("XY").circle(a).extrude(D["rim_t"]).translate((0, 0, -D["rim_t"]))
stem = medlib.wp(cq.Solid.makeCone(D["stem_d0"] / 2, D["stem_d1"] / 2, D["stem_len"],
                                   cq.Vector(0, 0, -D["rim_t"] + 0.01), cq.Vector(0, 0, -1)))
body = dome.union(rim).union(stem)
for ang in (0.0, 90.0):
    fin = (cq.Workplane("XZ").polyline([(D["stem_d0"] / 2 - 0.3, -D["rim_t"] + 0.01),
                                        (D["stem_d0"] / 2 + D["fin_w"], -D["rim_t"] + 0.01),
                                        (D["stem_d1"] / 2 - 0.1, -D["rim_t"] - D["stem_len"] * 0.85),
                                        (D["stem_d1"] / 2 - 0.3, -D["rim_t"] - D["stem_len"] * 0.85)])
           .close().extrude(D["fin_t"] / 2, both=True))
    body = body.union(fin.rotate((0, 0, 0), (0, 0, 1), ang)).union(fin.rotate((0, 0, 0), (0, 0, 1), ang + 180.0))
part = Part(
    slug=SLUG, name="restor3d MTP Implant, first metatarsal head resurfacing, typical 14 mm size (LPBF CoCrMo, "
                    "K201393)",
    catalog_id=SLUG, material="CoCrMo", process="LPBF (S1: laser powder bed fusion, one printed part)",
    grade="D",
    grade_reason="S1 gives the type, material, process and polish but no dimensions; the cap and stem are a typical "
                 "part of the class",
    sources=S, dims=d,
    plausible=["14 mm cap with a 9.5 mm dome radius", "short tapered stem with two pairs of fins",
               "a solid underside (any porous or textured bone face is not described)"],
    pins_down=["metatarsal head resurfacing implant in Co28Cr6Mo, LPBF as one part, polished articular surface (S1)"],
    still_guessed=["all dimensions and the size range", "stem shape and fixation features",
                   "whether the bone-facing side is porous"],
    min_wall=0.9, min_hole=None, section_axis="y",
    method="Spherical cap (14 mm base, 9.5 mm radius) on a 1.2 mm rim, with a tapered stem and four fins (plain "
           "CadQuery).",
    print_note="Fits FT-1 at full size (D25 or D40, stem up or down). Print the whole implant; the polished dome is "
               "a post-processing step that a test print can skip.",
    role="Resurfaces the arthritic head of the first metatarsal (big-toe joint, hallux rigidus): the polished dome "
         "articulates against the base of the proximal phalanx, and the stem is pressed into the metatarsal.",
    view=(1, -1, 0.6),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
