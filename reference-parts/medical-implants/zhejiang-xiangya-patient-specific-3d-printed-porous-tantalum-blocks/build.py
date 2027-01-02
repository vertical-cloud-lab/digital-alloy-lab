"""Patient-specific 3D-printed porous tantalum block for hip revision (Paprosky III acetabular defects), Zhejiang
University First Affiliated Hospital with Xinjiang Medical University; a related customized tantalum knee augment
from Xiangya Hospital (custom devices in clinical case series, China; no registration stated).
Reconstruction for issue 579 (grade D). The abstracts (S1, S2) give the use, the material and the outcomes but no
dimensions or lattice numbers, and every block is patient-specific. One acetabular defect block is drawn as a
typical augment: a wedge-shaped block with a spherical seat for the revision cup on one face, rounded corners, and
two screw holes through it into the pelvis. The porous tantalum is drawn as a solid envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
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
    "S1": "patient-specific printed porous tantalum blocks for Paprosky III acetabular defects under a revision cup, 17 hips (no dimensions)",
    "S2": "a customized printed tantalum knee augment for a Charcot knee (not modeled)",
})
d = {
    "L": Dim(45.0, "est.: block length along the acetabular rim (patient-specific)", "+-15"),
    "W": Dim(35.0, "est.: block depth from the cup seat to the bone face at its thick end", "+-10"),
    "T": Dim(25.0, "est.: block height (patient-specific)", "+-10"),
    "taper_deg": Dim(12.0, "est.: the bone face slopes so the block thins toward one end, like a wedge augment", "+-8", unit="deg"),
    "cup_od": Dim(62.0, "est.: a revision cup typical of Paprosky III reconstructions (58-66 mm)", "+-4"),
    "seat_depth": Dim(8.0, "est.: depth of the spherical cup seat at its center", "+-3"),
    "corner_r": Dim(5.0, "est.: corner rounding", "+-2"),
    "n_screws": Dim(2, "est.: augments of this kind take two or three screws", "+-1", unit="count"),
    "hole_d": Dim(6.5, "est.: clearance for 6.5 mm cancellous screws", "+-1"),
    "hole_x": Dim(10.0, "est.: screw holes 10 mm either side of the middle", "+-4"),
}
D = {k: float(v.value) for k, v in d.items()}
L, W, T = D["L"], D["W"], D["T"]
# block: x along the rim, y from the cup seat (y = 0) to the bone face, z height
block = cq.Workplane("XY").box(L, W, T).translate((0, W / 2, T / 2)).edges("|Z").fillet(D["corner_r"])
# wedge: the bone face slopes down toward +x, so the block is thinnest at the +x end
cutter = (cq.Workplane("XY").box(3 * L, W, 3 * T).translate((0, W + W / 2, T / 2))
          .rotate((-L / 2, W, 0), (-L / 2, W, 1), -D["taper_deg"]))
block = block.cut(cutter)
# spherical seat for the cup on the y = 0 face
R = D["cup_od"] / 2
block = block.cut(cq.Workplane("XY").sphere(R).translate((0, -(R - D["seat_depth"]), T / 2)))
for sx in (-1, 1):
    hole = cq.Workplane("XZ").circle(D["hole_d"] / 2).extrude(-(W + 10)).translate((sx * D["hole_x"], -5, T / 2))
    block = block.cut(hole)

part = Part(
    slug=SLUG,
    name="Patient-specific porous tantalum acetabular block (Paprosky III), about 45 x 35 x 25 mm (estimated envelope)",
    catalog_id=SLUG, material="Ta", process="powder bed fusion (AM; process not named)", grade="D",
    grade_reason="the blocks are patient-specific and the abstracts (S1, S2) give no dimensions; the envelope and shape are a typical acetabular augment",
    sources=S, dims=d,
    plausible=["a wedge block about 45 x 35 x 25 mm", "spherical seat for a 62 mm revision cup", "two screw holes", "the porous tantalum drawn solid"],
    pins_down=["printed porous tantalum blocks fill Paprosky III acetabular defects under a revision cup (S1)"],
    still_guessed=["the whole shape (patient-specific)", "the screw count and positions", "the lattice", "the knee augment of S2 (not modeled)"],
    min_wall=3.0, min_hole=None, section_axis="z",
    method="A box with rounded vertical corners, cut by a sloped plane into a wedge, with a spherical seat for the cup cut into one face and two screw holes through to the bone face, in plain CadQuery.",
    print_note="{fit} Worth printing at full size: an 11 mm slice across the screw holes, laid flat, which shows the cup seat and the wedge.",
    section_suggestion="an 11 mm slice of the block across its screw holes (about 45 x 35 x 11 mm) fits T3 at full size",
    role="Fills a massive acetabular bone defect in revision hip surgery: screwed to the pelvis, it restores support for the revision cup, which is cemented or pressed against its seat, and bone grows into its porous tantalum.",
    view=(1, -1.2, 0.8),
)
medlib.finish_implant(part, block, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
