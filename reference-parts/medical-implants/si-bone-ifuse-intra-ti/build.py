"""SI-BONE iFuse INTRA Ti intra-articular SI joint implant (AM Ti-6Al-4V ELI per ASTM F3001, FDA 510(k) K253488).
Reconstruction for issue 579 (grade D): S1 gives only material, process and that the implant is porous and sits in the joint;
no dimension is published. GUDID lists a single implant record, 6030K (S3), with no size in its description or size
fields. A typical small intra-articular block (about 25 x 12 x 8 mm) with a graft window is drawn.
No pore size is published, so no lattice section.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import refpart  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, extra=(
    refpart.Source("S3", "GUDID record 6030K: iFuse INTRA Ti Implant", "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=brand_name:%22iFuse%20INTRA%20Ti%20Implant%22",
                   "US-gov public record",
                   "confirms one sterile implant record; it states no size, so no dimension is taken from it"),
))
d = {
    "L": Dim(25.0, "est.: the SI joint's articular part is a few tens of mm long; none stated (S1)", "+-8"),
    "W": Dim(12.0, "est.", "+-4"),
    "H": Dim(8.0, "est.: the joint space is narrow, so the implant is thin", "+-3"),
    "window_l": Dim(12.0, "est.: graft window", "+-4"),
    "window_w": Dim(5.0, "est.", "+-2"),
    "tooth_pitch": Dim(1.5, "est.", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], D["H"], D["H"], lord_axis="x", nose=8.0, tip_w=5.0,
    windows=[(-2.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="SI-BONE iFuse INTRA Ti intra-articular implant, typical size (AM Ti-6Al-4V ELI, K253488)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named in S1)", grade="D",
    grade_reason="no dimension is published; only the class (a porous intra-articular block) is known",
    sources=S, dims=d,
    plausible=["bullet-shaped block", "one graft window", "surface teeth", "every dimension"],
    pins_down=["Ti-6Al-4V ELI, additively manufactured, intra-articular placement (S1)",
               "a single implant catalog entry, 6030K, with no stated size (S3)"],
    still_guessed=["all dimensions", "shape", "pore structure"],
    min_wall=1.0, min_hole=2.0, section_axis="y",
    method="Bullet outline extruded to a constant height; a window and teeth are cut.",
    print_note="Fits FT-1 at full size lying flat on a T3 or D40 plate (25 x 12 x 8 mm), but every dimension is a "
               "guess.",
    role="Placed inside the sacroiliac joint space (between the sacrum and ilium) rather than across it, it holds the joint and lets bone grow through it to fuse it.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
