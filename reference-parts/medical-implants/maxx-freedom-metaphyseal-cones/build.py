"""Maxx Orthopedics Freedom Knee Metaphyseal Cone (Ti-6Al-4V ELI per ASTM F3001, additively manufactured, not
machined afterwards; FDA 510(k) K252777).
Reconstruction for issue 579 (grade B). The summary (S1) states the envelope: elliptical cones 25-60 mm wide (ML) and
29-36 mm deep (AP), all 30 mm long, with a stepped outside, a large internal bore with cement pockets, 12 mm wide
relief slots for the baseplate's fins/keel, and a 1 mm scaffold on the AP and ML faces. The smallest size is drawn,
taking the two stated minima (25 mm ML, 29 mm AP) as the same size. Step count and heights, the bore, the slot depth
and the pockets are estimates; the scaffold is drawn solid (no pore size or porosity is published).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "elliptical stepped cone, ML 25-60 mm, AP 29-36 mm, 30 mm long, large internal bore with cement pockets, 12 mm wide relief slots for the baseplate fins/keel, 1 mm scaffold on the AP and ML faces, Ti-6Al-4V ELI F3001, no machining",
})
d = {
    "ML": Dim(25.0, "S1 (stated: smallest ML of the 25-60 mm range); the top (widest) step", "+-0.5"),
    "AP": Dim(29.0, "S1 (stated: smallest AP of the 29-36 mm range), paired with the 25 mm ML as the smallest size (est.: AP grows with ML)", "+-0.5"),
    "height": Dim(30.0, "S1 (stated: all cones 30 mm long)", "+-0.5"),
    "n_steps": Dim(3, "est.: S1 states a stepped design, not the step count", "+-1", unit="count"),
    "step_in": Dim(1.0, "est.: each step sets the outside in by 1 mm per side", "+-0.5"),
    "bore_top_ML": Dim(19.0, "est.: bore at the top, leaving a 3 mm wall (S1: a large internal bore for the stemmed baseplate and stem)", "+-2"),
    "bore_top_AP": Dim(23.0, "est.: as above", "+-2"),
    "bore_bot_ML": Dim(15.0, "est.: bore at the bottom, still wider than a 12-14 mm stem extension", "+-2"),
    "bore_bot_AP": Dim(19.0, "est.: as above", "+-2"),
    "slot_w": Dim(12.0, "S1 (stated: 12 mm wide relief slots for the baseplate fins/keel)", "+-0.5"),
    "slot_depth": Dim(12.0, "est.: slot depth from the top", "+-4"),
    "scaffold": Dim(1.0, "S1 (stated: 1 mm scaffold on the AP and ML faces; recorded only, drawn solid)", "+-0.2"),
    "pocket": Dim(0.8, "est.: depth of the cement pockets in the bore (S1 states the pockets, not their size); 6 x 7 mm each, two on each AP wall", "+-0.4"),
}
D = {k: float(v.value) for k, v in d.items()}
H, n = D["height"], int(D["n_steps"])
hs = H / n
outer = None
for i in range(n):  # tier 0 at the bottom (distal), the widest tier at the top (proximal)
    inset = (n - 1 - i) * D["step_in"]
    tier = cq.Workplane("XY").ellipse(D["ML"] / 2 - inset, D["AP"] / 2 - inset).extrude(hs + (0.01 if i < n - 1 else 0)).translate((0, 0, i * hs))
    outer = tier if outer is None else outer.union(tier)
bore = (cq.Workplane("XY").workplane(offset=-1).ellipse(D["bore_bot_ML"] / 2 - 0.13, D["bore_bot_AP"] / 2 - 0.13)
        .workplane(offset=H + 2).ellipse(D["bore_top_ML"] / 2 + 0.13, D["bore_top_AP"] / 2 + 0.13).loft(combine=True))
cone = outer.cut(bore)
# relief slots in the medial and lateral walls, open at the top
cone = cone.cut(cq.Workplane("XY").box(D["ML"] + 4, D["slot_w"], D["slot_depth"] + 1, centered=(True, True, False))
                .translate((0, 0, H - D["slot_depth"])))
# cement pockets: two shallow recesses on each AP wall of the bore


def b_in(z):
    return (D["bore_bot_AP"] + (D["bore_top_AP"] - D["bore_bot_AP"]) * z / H) / 2


for zc in (7.0, 19.0):
    for sy in (-1, 1):
        pk = cq.Workplane("XY").box(6.0, 2.0, 7.0).translate((0, sy * (b_in(zc) + D["pocket"] - 1.0), zc))
        cone = cone.cut(pk)

part = Part(
    slug=SLUG,
    name="Maxx Freedom tibial metaphyseal cone, smallest size (25 x 29 x 30 mm stepped ellipse, printed Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="additive manufacturing (process not named), no machining afterwards", grade="B",
    grade_reason="the ML and AP widths and the 30 mm length are stated (S1), as are the stepped design, the 12 mm slots and the 1 mm scaffold; the step heights, bore, slot depth and pockets are estimates",
    sources=S, dims=d,
    plausible=["three 10 mm steps, each 1 mm per side smaller toward the bottom", "elliptical bore tapering from 19 x 23 to 15 x 19 mm",
               "12 mm deep slots", "two cement pockets on each AP wall", "the 1 mm scaffold is drawn solid"],
    pins_down=["25 mm ML x 29 mm AP x 30 mm long (S1, the range minima)", "stepped elliptical shape (S1)", "12 mm wide relief slots (S1)",
               "1 mm scaffold on the AP and ML faces (S1)"],
    still_guessed=["the pairing of the two minima as one size", "step count and heights", "bore size", "slot depth", "pocket size and number",
                   "the scaffold's pore size and porosity"],
    min_wall=1.5, min_hole=None, section_axis="y",
    method="Three elliptical tiers stacked into a stepped cone, minus a lofted elliptical bore; two 12 mm slots through the medial and lateral walls from the top, and four shallow cement pockets in the bore, in plain CadQuery. The slots remove the ML ends of the top step, so the bounding box is 23 mm wide although the top ellipse is 25 mm.",
    print_note="{fit} Worth printing at full size: the cone cut through its middle, laid on the cut face, so the steps, a slot and the pockets show in one piece.",
    section_suggestion="the bottom 15 mm of the cone (about 23 x 27 x 15 mm: the lowest step and half the next) fits D40 at full size",
    role="A tibial metaphyseal cone for revision knee surgery: it is pressed into the prepared proximal tibia to fill a bone void, bone grows onto its scaffold faces, and the stemmed Freedom baseplate is cemented into its bore with the keel fins passing through the slots.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cone, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
