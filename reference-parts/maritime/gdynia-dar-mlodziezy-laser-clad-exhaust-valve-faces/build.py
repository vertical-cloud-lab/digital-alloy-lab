"""Exhaust valves with laser-clad cobalt-base faces run in the 8-cylinder AL 20/24 diesel engine of the Polish sail training
ship Dar Młodzieży from October 2007: the face of valve L12 (a Stellite 12 type powder) was still sound after 3,000 hours,
while valve N (a Stellite 21 type alloy) was destroyed after 2,000 hours. Gdańsk University of Technology and Gdynia Maritime
University clad the faces with a 2.3 kW diode laser on X40CrSiMo10-2 valve steel and ground them to a 1.2 mm layer at 30
degrees (2010 failure analysis and 2020 case study). Grade D: the papers give the engine's 200 mm bore, the face angle and
the layer thickness but not the valve's size, so a typical exhaust valve for that bore is drawn. Issue 574. Run with the
CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The Impact of Material Selection on Durability of Exhaust Valve Faces of a Ship Engine – A Case Study "
           "(Bazychowska, Smoleńska and Kończewicz)", "Advances in Science and Technology Research Journal 14 (3)", "2020",
           "https://doi.org/10.12913/22998624/124074", "open access; cited only",
           "valve faces clad with two cobalt-base alloys (L12, Stellite 12 type; N, similar to Stellite 21) by the HPDL ROFIN DL020 "
           "diode laser; faces ground at 30 degrees; 'The thickness of the welded layer after grinding was 1.2 mm'; 'Both valves were "
           "installed in the ship's engine'; the engine 'AL 20/24 on the ship Dar Młodzieży': 'in-line engine, 8-cyliners; cylinder "
           "diameter 200 mm; piston stroke 240 mm', 136 kW per cylinder; installed 27 October 2007 (engine log books 102 to 113); "
           "'After 2000 hours of operation, the valve marked N was damaged. The valve marked L12 showed no damage and was in "
           "operation for the next 1000 hours'"),
    Source("S2", "Failure analysis of the exhaust valve face in diesel marine engine (Smoleńska and Kończewicz)",
           "Advances in Materials Science 10 (2)", "2010", "https://doi.org/10.2478/v10077-010-0006-0", "open access; cited only",
           "the failed valve 'was damaged after 2000 hours of service'; valve head of X40CrSiMo10-2 steel; cladding by a high power "
           "diode laser at 1.0 kW, three sublayers of two tracks each, about 6 mm wide; cobalt-base powder"),
]
d = {
    "bore": Dim(200.0, "S1 stated: cylinder diameter 200 mm (the engine's bore; not drawn)", "stated"),
    "face_angle": Dim(30.0, "S1 stated: faces ground at 30 degrees", "stated", unit="deg"),
    "clad_t": Dim(1.2, "S1 stated: clad layer 1.2 mm thick after grinding (not drawn separately)", "stated"),
    "head_d": Dim(66.0, "est.: about a third of the 200 mm bore, for a four-valve head", "+-15 %"),
    "margin": Dim(3.0, "est.: margin (edge) thickness of the head", "+-40 %"),
    "face_w": Dim(8.0, "est.: width of the seat face along its slope", "+-30 %"),
    "stem_d": Dim(14.0, "est.: stem diameter", "+-20 %"),
    "neck_z": Dim(35.0, "est.: where the tulip neck meets the stem, from the head's bottom face", "+-30 %"),
    "L": Dim(300.0, "est.: overall valve length", "+-20 %"),
}
v = lambda k: float(d[k].value)
R = v("head_d") / 2
a = math.radians(v("face_angle"))
r_face_in = R - v("face_w") * math.cos(a)
z_face_top = v("margin") + v("face_w") * math.sin(a)
# one profile in the XZ plane (x = radius, z along the valve from the combustion face), revolved about Z: no booleans
prof = [(0.0, 0.0), (R, 0.0), (R, v("margin")), (r_face_in, z_face_top), (v("stem_d") / 2, v("neck_z")),
        (v("stem_d") / 2, v("L")), (0.0, v("L"))]
SHAPE = cq.Workplane("XZ").polyline(prof).close().revolve(360.0, (0, 0, 0), (0, 1, 0))

part = Part(
    slug="gdynia-dar-mlodziezy-laser-clad-exhaust-valve-faces", sources=S, dims=d,
    name="Exhaust valves with laser-clad cobalt-base faces in the AL 20/24 engine of the sail training ship Dar Młodzieży "
         "(L12 sound after 3,000 h; N failed after 2,000 h; 2007-2009)",
    catalog_id="gdynia-dar-mlodziezy-laser-clad-exhaust-valve-faces",
    material="HSLA steel",
    process="Laser cladding (DED) of cobalt-base powder on the valve face with a 2.3 kW diode laser (three sublayers of two tracks), "
            "ground to 1.2 mm at 30 degrees",
    grade="D",
    grade_reason="S1 and S2 give the engine's 200 mm bore, the 30 degree face and the 1.2 mm layer but no size of the valve itself, "
                 "so a typical exhaust valve for that bore is drawn (a plausible shape).",
    plausible=["a 66 mm head with a 3 mm margin, an 8 mm face, a tulip neck and a 14 mm stem, 300 mm long (not stated)",
               "valve steel X40CrSiMo10-2 drawn at steel density (7.85 g/cm3)", "the 1.2 mm clad layer drawn as part of the face"],
    pins_down=["two exhaust valves with laser-clad cobalt-base faces installed in the 8-cylinder AL 20/24 engine of the Dar "
               "Młodzieży on 27 October 2007 (S1)", "L12 (Stellite 12 type) sound after 3,000 h; N failed after 2,000 h (S1, S2)",
               "faces clad with a high power diode laser on X40CrSiMo10-2 and ground to 1.2 mm at 30 degrees (S1, S2)",
               "the engine's 200 mm bore and 240 mm stroke (S1)"],
    still_guessed=["every size of the valve", "the seat insert it runs against"],
    min_wall=3.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.5),
    role="Exhaust valve of a ship's four-stroke diesel engine: its face seals against the seat insert in the cylinder head and "
         "runs in hot, corrosive exhaust gas, which wears and burns it (S1, S2).",
    method="One profile revolved about the valve axis: flat combustion face, margin, a 30 degree seat face (the stated angle), a "
           "straight tulip neck and the stem. Every size is scaled from the stated 200 mm bore. The clad layer (1.2 mm after "
           "grinding) is part of the drawn face.",
    section_suggestion="the whole valve head fits FT-1: an 11 mm radial slab through the head and clad face (about 33 x 35 x 11 mm) fits T3",
    print_note="The valve (66 x 300 mm) is too long for FT-1's beds at full size, but its head is not: a full-size slab or the head "
               "cut off at the neck (66 mm across, about 35 mm tall) fits T3 or, cut down, the D40 plate. The clad face itself is "
               "a 1.2 mm cobalt layer.",
    notes="The same 2020 paper reports remanufactured exhaust valve trims run 210 hours in an L22 engine and a 3AL.25 engine, without "
          "naming their installations; they are not cataloged. A research field trial, not a class-approved repair.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
