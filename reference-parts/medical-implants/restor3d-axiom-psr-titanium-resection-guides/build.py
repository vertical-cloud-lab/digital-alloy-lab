"""restor3d Axiom PSR System, patient-specific titanium tibial resection guide for the Kinos Axiom total ankle
(3D-printed Ti-6Al-4V; FDA 510(k) K223326).
Reconstruction for issue 579 (grade D): the 510(k) summary (S1) describes CT-planned, patient-specific titanium tibia
and talus resection guides that the saw blade cuts through directly, fixed with pins, and gives no dimensions. One
representative tibial guide is drawn at typical sizes (est.): a block on the front of the distal tibia with a concave,
bone-matched back (a cylinder stands in for the patient's bone surface), a horizontal slot for the distal tibial cut,
a vertical slot for the medial (malleolar) cut, and four pin holes. It is an instrument, not an implant, kept in scope
as a patient-specific metal cutting guide. Solid: no lattice.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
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
    "S1": "510(k) summary: patient-specific Ti-6Al-4V tibia and talus resection guides, 3D printed from the CAD plan, "
          "saw cuts made through the guide, pinned to bone; no dimensions"})
d = {
    "W": Dim(45.0, "est.: medial-lateral width across the front of the distal tibia (research hints)", "+-10"),
    "H": Dim(30.0, "est.: proximal-distal height (research hints)", "+-8"),
    "T": Dim(15.0, "est.: front-to-back thickness, deep enough to steer the blade (research hints)", "+-5"),
    "slot_w": Dim(1.3, "est.: saw-blade slot for a sagittal saw blade (research hints)", "+-0.2"),
    "slot_len": Dim(32.0, "est.: distal tibial cut slot length, about the tibial component's width", "+-6"),
    "slot_z": Dim(6.0, "est.: height of the cut slot above the guide's distal edge", "+-3"),
    "med_slot_len": Dim(14.0, "est.: medial malleolar cut slot length", "+-5"),
    "pin_d": Dim(2.5, "est.: pin holes for 2.4 mm pins", "+-0.3"),
    "bone_R": Dim(25.0, "est.: radius of the cylinder standing in for the anterior distal tibia surface", "+-8"),
    "bone_depth": Dim(4.0, "est.: depth of the concave bone-matched back at its center", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
W, H, T, sw = D["W"], D["H"], D["T"], D["slot_w"]
# x medial (-) to lateral (+), y from the bone face (y = 0, back) to the front (y = T), z proximal; distal edge z = 0
block = cq.Workplane("XY").box(W, T, H, centered=(True, False, False)).edges("|Y").fillet(4.0)
bone = cq.Workplane("XY").circle(D["bone_R"]).extrude(H + 10).translate((0, D["bone_depth"] - D["bone_R"], -5))
block = block.cut(bone)


def slot(cx, cz, length, along):
    """A saw slot through the guide's thickness (y): `length` along x or z, `sw` wide, rounded ends."""
    lx, lz = (length, sw) if along == "x" else (sw, length)
    return (cq.Workplane("XZ").rect(lx, lz).extrude(-(T + 4)).edges("|Y").fillet(sw / 2 - 0.01)
            .translate((cx, -2, cz)))


block = block.cut(slot(0.0, D["slot_z"], D["slot_len"], "x"))
x_med = -D["slot_len"] / 2 - 2.0
block = block.cut(slot(x_med, D["slot_z"] + 1.5 + D["med_slot_len"] / 2, D["med_slot_len"], "z"))
for (x, z) in ((-11.0, 13.0), (11.0, 13.0), (-7.0, 23.0), (14.0, 23.0)):
    block = block.cut(cq.Workplane("XZ").circle(D["pin_d"] / 2).extrude(-(T + 4)).translate((x, -2, z)))
part = Part(
    slug=SLUG, name="restor3d Axiom PSR patient-specific tibial resection guide (typical shape; 3D-printed Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="3D printing (process not named)", grade="D",
    grade_reason="each guide is patient specific and S1 gives no dimensions; the envelope is a typical total ankle "
                 "tibial cutting block and the shape a plausible one",
    sources=S, dims=d,
    plausible=["block size", "slot positions and lengths", "pin-hole layout",
               "a cylinder in place of the patient's bone surface"],
    pins_down=["patient-specific Ti-6Al-4V tibia and talus guides, printed from the plan, blade cuts through the guide, "
               "pinned to bone (S1)"],
    still_guessed=["every dimension", "which cuts the tibial guide carries", "the bone-matched surface"],
    min_wall=1.5, min_hole=1.3, section_axis="x", section_at=0.0,
    method="Rounded block with a concave back cut by a cylinder (the bone stand-in); a horizontal and a vertical "
           "1.3 mm saw slot and four 2.5 mm pin holes cut through front to back.",
    print_note="{fit} Worth printing at full size: a 10 mm slab of the guide through the horizontal slot, lying on its "
               "cut face, to check the 1.3 mm slot and the pin holes.",
    section_suggestion="A 10 mm slab through the horizontal saw slot, lying flat.",
    role="Pinned onto the front of the patient's distal tibia during a total ankle replacement, it holds the saw blade "
         "on the planned cuts so the Kinos Axiom tibial component seats as planned; it is removed afterwards.",
    view=(0.9, 1.4, 0.8),
)
medlib.finish_implant(part, block, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
