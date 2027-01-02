"""ADNOC Gas printed air compressor impellers at Das Island, installed in place of conventionally made ones (reported October
2024), from a program with Immensa that has scanned more than 3,500 items into a digital warehouse. Reconstruction for
issue 578 (grade D): S1 names the part, the site, the partner and the program, with no dimensions, alloy or process. The
model is a plausible semi-open centrifugal impeller of a plant (instrument and utility) air compressor, with backward-swept
full blades and splitters. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from impeller import open_compressor_impeller  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "ADNOC Gas 3D prints critical replacement parts on demand", "VoxelMatters", "2024-10",
           "https://www.voxelmatters.com/adnoc-gas-3d-prints-critical-replacement-parts-on-demand/", "copyrighted, cited only",
           "air compressor impellers at Das Island replaced by printed ones; made with Immensa; more than 3,500 items scanned into a digital "
           "warehouse; savings of about 50% (catalog row; the page did not load for this reconstruction)"),
]
d = {
    "od": Dim(260.0, "est.: first-stage impeller of an integrally geared plant air compressor (S1 gives no size)", "+-80"),
    "height": Dim(95.0, "est.", "+-25"),
    "eye_dia": Dim(150.0, "est.", "+-30"),
    "bore": Dim(50.0, "est.", "+-12"),
    "n_blades": Dim(9, "est.: full blades, with as many splitters", "+-3", unit="count"),
    "blade_t": Dim(2.5, "est.", "+-1"),
    "wrap": Dim(55.0, "est.: blade wrap angle", "+-15", unit="deg"),
}
v = {k: float(x.value) for k, x in d.items()}
body = open_compressor_impeller(v["od"], v["n_blades"], v["height"], v["bore"], v["blade_t"], v["eye_dia"], wrap=v["wrap"], splitters=True)

part = Part(
    slug="adnoc-gas-das-island-air-compressor-impellers",
    name="ADNOC Gas printed air compressor impeller, Das Island (with Immensa, 2024)",
    catalog_id="adnoc-gas-das-island-air-compressor-impellers",
    material="Steel (grade not stated)",
    process="Metal AM (process not stated)",
    grade="D",
    grade_reason="S1 names the part, the site, the partner and the program, with no dimensions, photo of the impeller, alloy or process. "
                 "The model is a plausible semi-open plant-air compressor impeller.",
    sources=S,
    dims=d,
    plausible=["260 mm semi-open impeller, 95 mm tall, 150 mm eye", "nine backward-swept 2.5 mm full blades and nine splitters, 55 degrees "
               "of wrap", "50 mm bore"],
    pins_down=["printed air compressor impellers installed at Das Island in place of conventionally made ones (S1)", "made with Immensa in a "
               "program that scanned more than 3,500 items into a digital warehouse (S1)"],
    still_guessed=["every dimension", "open or shrouded", "the blade count and shape", "the alloy and process"],
    min_wall=v["blade_t"],
    min_hole=v["bore"],
    section_axis="y",
    section_at=0.3,
    view=(1.0, -1.1, 1.1),
    role="Impeller of a utility air compressor on ADNOC Gas's Das Island processing site: replaced by a printed one from a digital "
         "spares warehouse rather than a long-lead OEM spare (S1).",
    method="""
1. S1 names the part and the program; no geometry is public.
2. The model uses this folder's semi-open compressor generator (`_lib/impeller.py`): a revolved hub with a curved gas path, nine backward-swept full blades and nine splitters trimmed to a shroud contour, and a bore.
""",
    section_suggestion="a full-size 11 mm slab through the hub and two blades on T3; or a 0.14x scale model on D40",
    print_note="""
The impeller is about 260 mm across and 95 mm tall: a 0.14x model on D40, or a full-size slab through the hub and blades on T3.
The thin (2.5 mm) blades leaning out from the hub are the printing test; a rotating part like this also needs balancing and
overspeed testing that FT-1 coupons can't stand in for.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
