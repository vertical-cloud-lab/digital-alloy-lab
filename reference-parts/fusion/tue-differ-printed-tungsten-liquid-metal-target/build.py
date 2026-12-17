"""TU Eindhoven / DIFFER 3D-printed tungsten liquid-metal divertor target, "tree-type" design (S1 fig. 1, left): a
square printed W body whose vertical slots narrow from 2-4 mm cavities at the bottom to 0.1 mm wicking channels at the
plasma-facing surface; filled with lithium (or tin) and tested in Magnum-PSI. Grade B/C: outer size, height and slot
widths are stated in S1 fig. 1 (quarter section, dimensions in mm); the branch layout is read from the photo.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Using 3D-printed tungsten to optimize liquid metal divertor targets for flow and thermal stresses "
            "(Nucl. Fusion 59, 054001; preprint WPEDU-PR(18)21367)", "TU Eindhoven, DIFFER", "2019",
            "https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPEDUPR18_21367_submitted.pdf",
            "copyrighted, cited only", "fig. 1: quarter sections with 12.25 mm half width, 17 mm height, 2 and 4 mm "
            "cavities, 0.1 +- 0.01 mm channels at the plasma-facing surface")]
d = {
    "half_w": Dim(12.25, "S1 fig. 1: quarter section 12.25 mm wide (so the body is 24.5 mm square)", "+-0.1"),
    "height": Dim(17.0, "S1 fig. 1: 17 mm from the base step to the plasma-facing surface", "+-0.2"),
    "base_h": Dim(3.0, "S1 fig. 1 photo: stepped base under the slotted body (est. from the 17 mm dimension)", "+-1"),
    "base_overhang": Dim(1.5, "S1 fig. 1 photo: base steps out about 1.5 mm (est.)", "+-1"),
    "slot_top": Dim(0.1, "S1 fig. 1: channel width 0.1 +- 0.01 mm at the plasma-facing surface", "+-0.01"),
    "cavity_w": Dim(2.0, "S1 fig. 1: 2 mm cavities (and 4 mm ones) at the bottom", "+-0"),
    "cavity_w2": Dim(4.0, "S1 fig. 1: 4 mm cavities at the bottom", "+-0"),
    "pitch": Dim(4.1, "S1 fig. 1 photo: six slotted fins across the 24.5 mm face (est.)", "+-0.5"),
    "cavity_h": Dim(9.0, "S1 fig. 1 photo: the wide cavities reach a little over half the height (est.)", "+-2"),
}
hw, Ht, hb = d["half_w"].value, d["height"].value, d["base_h"].value
Wb = 2 * hw
body = cq.Workplane("XY").box(Wb, Wb, Ht, centered=(True, True, False)).translate((0, 0, hb))
base = cq.Workplane("XY").box(Wb + 2 * d["base_overhang"].value, Wb + 2 * d["base_overhang"].value, hb, centered=(True, True, False))
target = base.union(body)
p = d["pitch"].value
n = int(Wb / p)
xs = [(-(n - 1) / 2 + i) * p for i in range(n)]
ch = d["cavity_h"].value
for i, x in enumerate(xs):  # slots in x, through the full depth in y: wide cavity at the bottom tapering to 0.1 mm
    wbot = d["cavity_w2"].value if i % 2 else d["cavity_w"].value
    prof = (cq.Workplane("XZ").polyline([(x - wbot / 2, hb), (x + wbot / 2, hb), (x + wbot / 2, hb + ch),
                                         (x + d["slot_top"].value / 2, hb + Ht + 0.2), (x - d["slot_top"].value / 2, hb + Ht + 0.2),
                                         (x - wbot / 2, hb + ch)]).close().extrude(Wb / 2 + 1, both=True))
    target = target.cut(prof)
# cross slots in y (tree branches) so each fin splits into posts: narrower, from mid-height (est.)
for y in xs:
    prof = (cq.Workplane("YZ").polyline([(y - 0.6, hb + ch * 0.5), (y + 0.6, hb + ch * 0.5),
                                         (y + 0.05, hb + Ht + 0.2), (y - 0.05, hb + Ht + 0.2)]).close()
            .extrude(Wb / 2 + 1, both=True))
    target = target.cut(prof)

part = Part(
    slug="tue-differ-printed-tungsten-liquid-metal-target",
    name="TU/e - DIFFER 3D-printed tungsten liquid-metal divertor target (tree-type, lithium-filled in Magnum-PSI)",
    catalog_id="tue-differ-printed-tungsten-liquid-metal-target", material="W", process="LPBF (3D-printed tungsten)",
    grade="C",
    grade_reason="outer size (24.5 mm square), 17 mm height and the 2/4 mm cavity and 0.1 mm channel widths are dimensioned "
                 "in S1 fig. 1, but the slot count, branch layout and base are read from the photo.",
    sources=S, dims=d,
    plausible=["six slotted fins across the face", "cross slots splitting fins into posts", "the stepped base"],
    pins_down=["a 24.5 mm square, 17 mm tall printed W body (S1 fig. 1)",
               "vertical cavities 2-4 mm wide at the bottom narrowing to 0.1 +- 0.01 mm channels at the plasma-facing surface (S1)",
               "filled with Li (tested in Magnum-PSI) to wick liquid metal to the surface and cut thermal stresses (S1)"],
    still_guessed=["the branch geometry of the 'tree' (S1 fig. 1 left)", "the base and mounting to the Magnum-PSI holder"],
    min_wall=0.4, min_hole=d["slot_top"].value, section_axis="y",
    method="Square W body on a stepped base; vertical slots cut as tapered profiles from a wide cavity at the bottom to a "
           "0.1 mm channel at the top, plus narrower cross slots that make the branches. The 0.1 mm channels are drawn at "
           "their stated width.",
    print_note="27.5 x 27.5 x 20 mm. Above the base the slots split the body into fins and posts, so a slice of the top "
               "would come off the plate as loose posts. Instead print an 11 mm slab through the middle, base included, "
               "laid on its cut face on the T3 plate: every layer then holds the whole slot profile, from the 2-4 mm "
               "cavities to the 0.1 mm gap, so one print shows how narrow a slot FT-1 keeps open. The 0.1 mm gaps "
               "themselves are below FT-1's resolution (they need a ~25 um process).",
    section_suggestion="an 11 mm slab through the middle, base included, laid on its cut face on T3",
    role="Printed tungsten capillary structure that holds liquid lithium or tin as a self-replenishing divertor surface.",
    view=(1, -1, 0.9),
)
finish(part, target, HERE)
