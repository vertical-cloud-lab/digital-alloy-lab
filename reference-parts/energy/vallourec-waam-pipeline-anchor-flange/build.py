"""Vallourec WAAM pipeline anchor flange: a collar on a length of linepipe that anchors a pipeline against thrust forces,
2,500 x 470 mm, 330 kg, grade X65 (Vallourec's WAAM part examples). Reconstruction for issue 578 (grade C): the length,
collar diameter and mass are stated; the pipe diameter and the collar's position and hub are read from the company photo
(S1), whose stencil cites DNVGL-ST-F101; the wall and collar length are set so the model weighs the stated 330 kg. Run
through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing solutions (WAAM part examples: anchor flange)", "Vallourec", "c. 2024",
           "https://solutions.vallourec.com/oil-gas/octg/products/additive-manufacturing-solutions", "copyrighted, cited only",
           "'Component used to anchor the pipeline in order to contrast thrust forces', dimensions 2500 x 470 mm, weight 330 kg, grade "
           "X65, made by WAAM; one studio photo (1536 x 1152 px) of the part: a linepipe with a machined collar near one end and a "
           "conical hub on the long side, stenciled 'PIPE ANCHOR - WAAM - VALLOUREC', 'WAAM BY VALLOUREC', 'LINEPIPE' and a line, upside "
           "down in the photo, citing DNVGL-ST-F101 (edition year not legible). The pipe recedes toward the collar end, so diameters are "
           "compared at the same depth and lengths are corrected for the view (about 26 deg)"),
    Source("S2", "Vallourec WAAM brochure and success stories (material families and part examples)", "Vallourec", "2023-2024",
           "https://www.vallourec.com/app/uploads/sites/2/2024/07/Vallourec_Additive_Manufacturing_Brochure.pdf", "copyrighted, cited only",
           "WAAM low-yield and high-yield carbon steels for pipes, accessories and valves; context only"),
]
d = {
    "length": Dim(2500.0, "S1 (stated: 2500 x 470 mm)", "+-10"),
    "collar_od": Dim(470.0, "S1 (stated: 2500 x 470 mm, taken as the collar, the largest diameter)", "+-5"),
    "pipe_od": Dim(273.1, "S1 photo: the pipe is 0.57 of the collar at the same depth (137 of 240 px), 268 mm; NPS 10 linepipe (273.1 mm) is the nearest size", "+-5 %"),
    "pipe_wall": Dim(9.27, "plausible: NPS 10 Sch 40; with the collar length it gives the stated 330 kg", "+-3"),
    "collar_z0": Dim(420.0, "S1 photo: the short end, 136 px at the far end of the pipe, corrected for the view angle and for the collar face's oblique outline", "+-25 %"),
    "collar_len": Dim(127.0, "est.: set so the model's mass in steel is the stated 330 kg; consistent with the photo's collar outline (470 sin 26 deg + 127 cos 26 deg = 320 mm, measured 317 mm)", "+-20"),
    "hub_len": Dim(160.0, "S1 photo: conical hub from the collar down to the pipe on the long side, ending at a girth weld", "+-30 %"),
    "bevel_angle": Dim(37.5, "plausible: standard pipeline weld bevel at both ends", "+-2.5", unit="deg"),
    "mass_kg": Dim(330.0, "S1 (stated)", "+-5", unit="kg"),
}
v = {k: float(x.value) for k, x in d.items()}
L, RC, RP = v["length"], v["collar_od"] / 2, v["pipe_od"] / 2
RI = RP - v["pipe_wall"]
z0, LC, LH = v["collar_z0"], v["collar_len"], v["hub_len"]
z1 = z0 + LC
z2 = z1 + LH
c = 8.0  # collar chamfers
land = 1.6
bev = (RP - RI - land) * math.tan(math.radians(v["bevel_angle"]))  # axial run of the weld bevel
outer = [(RI + land, 0.0), (RP, bev), (RP, z0), (RC - c, z0), (RC, z0 + c), (RC, z1), (RP, z2), (RP, L - bev), (RI + land, L)]
inner = [(RI, L), (RI, 0.0)]
body = cq.Workplane("XZ").polyline(outer + inner).close().revolve(360, (0, 0, 0), (0, 1, 0))

part = Part(
    slug="vallourec-waam-pipeline-anchor-flange",
    name="Vallourec WAAM pipeline anchor flange, X65, 2,500 x 470 mm, 330 kg",
    catalog_id="vallourec-waam-pipeline-anchor-flange",
    material="Steel X65",
    process="WAAM (wire-arc DED), machined",
    grade="C",
    grade_reason="The length (2,500 mm), the collar diameter (470 mm), the mass (330 kg) and the grade (X65) are stated (S1). The pipe "
                 "diameter is read from S1's photo against the collar at the same depth and set to the nearest linepipe size (NPS 10); the "
                 "collar's position and the hub are read from the photo with a correction for the view angle. The wall (Sch 40) and the "
                 "collar length are set so the model weighs the stated 330 kg; which parts are printed and which are linepipe is not stated.",
    sources=S,
    dims=d,
    plausible=["NPS 10 Sch 40 pipe (273.1 x 9.27 mm) and a uniform, piggable bore", "the collar length (127 mm), set to the stated mass",
               "37.5 deg weld bevels at both ends", "a straight conical hub (the photo shows a curved one)", "no weld beads or WAAM texture"],
    pins_down=["a pipeline anchor that resists thrust forces, 2,500 x 470 mm, 330 kg, grade X65, made by WAAM (S1)",
               "the shape: a collar near one end with a flat face on the short side and a conical hub on the long side, on a linepipe (S1 photo)",
               "a stencil on the part citing DNVGL-ST-F101, DNV's submarine pipeline standard (S1 photo)"],
    still_guessed=["the pipe size and wall", "the collar's length and position to within about 20%", "which parts were printed (collar only, or the whole piece)", "whether it was installed"],
    min_wall=round(v["pipe_wall"], 2),
    min_hole=round(2 * RI, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.5),
    role="Pipeline anchor flange: a collar on a length of linepipe that is cast into or clamped to an anchor block so the pipeline's "
         "thrust forces (from pressure and temperature) are carried into the ground or seabed (S1 describes it as anchoring the pipeline "
         "against thrust forces). Made by wire-arc AM in X65 by Vallourec (S1).",
    method="""
1. S1 states 2,500 x 470 mm, 330 kg and X65. Its photo shows a linepipe with a machined collar near one end: a flat face
   on the short side and a conical hub on the long side ending at a girth weld; a stencil cites DNVGL-ST-F101.
2. The pipe recedes from the camera toward the collar end, so its diameter was compared with the collar's at the same
   depth: 0.57 of 470 mm, 268 mm, set to NPS 10 (273.1 mm). The short end (136 px) was corrected for the view angle
   (about 26 deg, from the collar's outline) to put the collar face 420 mm from that end.
3. A Sch 40 wall (9.27 mm) and a 127 mm collar put the model's mass in steel at the stated 330 kg; a 160 mm conical hub
   and 37.5 deg weld bevels finish it.
""",
    section_suggestion="print/collar-slab-0p35x, an axial slab 11 mm thick through the collar and hub wall (the 470 mm collar stepping down to the 9.3 mm pipe wall), at 0.35x on T3 (about 100 x 38 mm)",
    print_note="""
The anchor is 2.5 m long and 470 mm across, a WAAM part. FT-1 can only take a scale model or a slab through the collar;
the collar-to-pipe step is the one feature of interest, and it has no fine detail, so it is not a useful FT-1 print.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)), HERE, tol=0.5, angtol=0.3)
