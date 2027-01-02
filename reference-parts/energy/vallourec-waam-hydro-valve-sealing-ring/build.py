"""Vallourec WAAM sealing ring for a hydroelectric valve: 900 mm diameter, 180 kg, 13Cr-4Ni (Vallourec's WAAM part
examples). Reconstruction for issue 578 (grade C): the ring's bore and width are read from the company photo (S1) of the
machined ring, scaled to the stated 900 mm diameter by its vertical extent; the groove and chamfers are as seen, their
depths plausible. The model weighs about 74 kg in 13Cr-4Ni, well under the stated 180 kg (see grade_reason). Run through
the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing solutions (WAAM part examples: sealing ring)", "Vallourec", "c. 2024",
           "https://solutions.vallourec.com/oil-gas/octg/products/additive-manufacturing-solutions", "copyrighted, cited only",
           "'Sealing ring for hydroelectric valve', dimensions 900 mm diameter, weight 180 kg, grade 13Cr-4Ni, made by WAAM; one studio "
           "photo (1536 x 1152 px) of the machined ring standing on edge and turned about 59 deg from the camera: outer extent 836 px tall "
           "and 485 px wide, the bore 735 px tall and 325 px wide, a groove about 13 px wide around the outer face, a chamfer or step at "
           "the inner edge and a few small holes on the outer face"),
]
PX = 900.0 / 836.0  # mm per px: the ring's vertical extent is the stated 900 mm diameter
d = {
    "od": Dim(900.0, "S1 (stated: 900 mm diameter; 836 px tall in the photo)", "+-3"),
    "id": Dim(round(735 * PX, 0), "S1 photo: the bore is 735 px tall (top and bottom bands 47 to 57 px)", "+-3 %"),
    "width": Dim(68.0, "S1 photo: from the outer and bore widths (485 and 325 px) of a ring turned 59 deg: (OD + ID) cos t = 872 mm and (OD - ID) cos t + 2 w sin t = 172 mm", "+-15 %"),
    "groove_w": Dim(round(13 * PX, 0), "S1 photo: about 13 px across the outer face", "+-4"),
    "groove_z": Dim(26.0, "S1 photo: the groove sits a little off center, about 0.4 of the width from one face", "+-8"),
    "groove_d": Dim(5.0, "plausible: depth not visible", "+-3"),
    "inner_chamfer": Dim(6.0, "S1 photo shows a chamfer or step at the inner edge; size plausible", "+-3"),
    "edge_chamfer": Dim(2.0, "plausible", "+-1"),
    "mass_kg": Dim(180.0, "S1 (stated); the measured ring weighs about 74 kg in 13Cr-4Ni, so this may be the as-printed weight or a different ring", "unknown", unit="kg"),
}
v = {k: float(x.value) for k, x in d.items()}
RO, RI, W = v["od"] / 2, v["id"] / 2, v["width"]
GW, GZ, GD = v["groove_w"], v["groove_z"], v["groove_d"]
CI, CE = v["inner_chamfer"], v["edge_chamfer"]
prof = [(RI + CI, 0.0), (RO - CE, 0.0), (RO, CE), (RO, GZ), (RO - GD, GZ), (RO - GD, GZ + GW), (RO, GZ + GW), (RO, W - CE),
        (RO - CE, W), (RI + CE, W), (RI, W - CE), (RI, CI)]
ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))

part = Part(
    slug="vallourec-waam-hydro-valve-sealing-ring",
    name="Vallourec WAAM sealing ring for a hydroelectric valve, 13Cr-4Ni, 900 mm",
    catalog_id="vallourec-waam-hydro-valve-sealing-ring",
    material="13Cr-4Ni (CA6NM)",
    process="WAAM (wire-arc DED), machined",
    grade="C",
    grade_reason="The 900 mm diameter and the alloy are stated (S1); the bore (791 mm) and the axial width (68 mm) are read from S1's photo "
                 "of the machined ring, scaled to the stated diameter, with the ring's turn (59 deg) solved from its outer and bore "
                 "outlines. The groove is as seen; its depth and the chamfers are plausible. The stated 180 kg does not match: the "
                 "measured ring weighs about 74 kg, so the 180 kg may be the as-printed blank or another ring of the series.",
    sources=S,
    dims=d,
    plausible=["a plain rectangular section with one outer groove 5 mm deep (the seal face profile is not visible)", "a 6 mm inner chamfer and 2 mm edge chamfers",
               "no holes (the photo shows a few small ones on the outer face)"],
    pins_down=["a sealing ring for a hydroelectric valve, 900 mm diameter, 13Cr-4Ni, made by WAAM (S1)",
               "a narrow machined ring: bore about 791 mm, about 68 mm wide, with a groove around the outer face (S1 photo)"],
    still_guessed=["the seal-face profile and any seal seats", "the groove depth", "the holes", "why the stated mass is 2.4 times the measured ring's"],
    min_wall=round(RO - GD - RI, 1),
    min_hole=round(2 * RI, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.9),
    role="Sealing ring for a valve in a hydroelectric plant (for example a penstock or turbine inlet valve, our reading; S1 names only "
         "a hydroelectric valve). Made by wire-arc AM in 13Cr-4Ni, the soft martensitic stainless steel of hydro turbines and valves (S1).",
    method="""
1. S1 states a 900 mm diameter and 13Cr-4Ni. Its photo shows the machined ring on edge, turned away from the camera, so
   its vertical extent (836 px) is the diameter: 1.077 mm per px.
2. The bore is 735 px tall (791 mm). The outer and bore outlines are 485 and 325 px wide; for a ring of width w turned by
   t, (OD + ID) cos t and (OD - ID) cos t + 2 w sin t give t = 59 deg and w = 68 mm.
3. A rectangular section with a 14 mm groove around the outer face, a 6 mm inner chamfer and 2 mm edge chamfers.
""",
    section_suggestion="print/section-slice-0p65x, an 11 mm thick radial slice of the 55 x 68 mm section at 0.65x on T3 (36 x 44 mm)",
    print_note="""
The ring is 900 mm across with a 55 x 68 mm section. FT-1 can print its section as a slice (0.65x on T3) or a scale
model; it has no fine features, so it is not a useful FT-1 resolution piece. 13Cr-4Ni (CA6NM-type) is a hydro alloy
worth noting for powder qualification.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(ring.val()), HERE, tol=0.3, angtol=0.2)
