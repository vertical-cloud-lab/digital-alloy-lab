"""3D Medical equine cervical plate and spacer (Clinique equine de Grosbois), adult spine system: 100 mm plate with
three 6.5 mm cancellous screws at each end and an 11 mm-drilled cage. Reconstruction for digital-alloy-lab issue 580
(medical instruments, dental and other devices). The plate length and screws are stated by the biomechanical study;
the plate's width, thickness and the cage's size are estimated (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Ex vivo biomechanical testing of a three-dimensional printed titanium plate and spacer construct and "
           "4.5 mm locking compression plate for ventral cervical fusion of C4-C5 in the horse (Vet Surg 54(7):1344-1352)",
           "Zedler S, Jukic C, van Eps A, Stefanovski D, Genton M, Rossignol F", "2025",
           "https://doi.org/10.1111/vsu.70014", "open access (PMC12528816); cited only, no figure reproduced",
           "Methods: 100 mm adult spine plate; three 45 mm partially self-drilling cancellous screws (6.5 mm, 4.0 mm "
           "core) at each end in a triangular pattern, held by a locking cap; cage secured by two 35 mm screws; disc "
           "space cleared with three parallel overlapping 11 mm drill holes through the drill guide; HIP-treated titanium"),
    Source("S2", "Metal 3D-printed implants are helping injured racehorses (GE Additive / Colibrium release)",
           "GE Additive", "2023", "https://www.pressreleasefinder.com/Colibrium_Additive/GEADPR059/en/",
           "copyrighted, cited only", "implants made by 3D Medical on GE Additive Mlab printers, titanium, cage in the "
           "ventral disc space"),
    Source("S3", "3D-printed titanium cervical integrated spacer for C6-C7 fusion in a horse with discospondylitis "
           "(Vet Surg)", "Vercherin et al.", "2025", "https://doi.org/10.1111/vsu.14284", "copyrighted, cited only",
           "the family includes a plate-and-spacer set (C2-C6) and a zero-profile anchored spacer (C6-T1)"),
]
d = {
    "plate_len": Dim(100.0, "S1 Methods (stated): 100 mm adult spine plate", "exact"),
    "plate_w": Dim(22.0, "est.: wide enough for a triangular three-screw pattern with 6.5 mm screws", "+-30 %"),
    "plate_t": Dim(3.0, "est.: contoured with a bending press (S1), so a few mm thick", "+-40 %"),
    "screw_dia": Dim(6.5, "S1 Methods (stated): 6.5 mm cancellous screws (4.0 mm core)", "exact"),
    "hole_dia": Dim(7.0, "est.: screw head clearance, 6.5 mm screw", "+-0.5 mm"),
    "screw_end_x": Dim(42.0, "est.: end screw pair about 8 mm from the plate end", "+-4 mm"),
    "screw_in_x": Dim(30.0, "est.: third screw of each triangle, 12 mm inboard", "+-5 mm"),
    "screw_y": Dim(5.5, "est.: pair offset from the center line", "+-1.5 mm"),
    "cage_len": Dim(28.0, "est.: three overlapping 11 mm drill holes (S1) cleared an 11 mm x ~28 mm slot", "+-5 mm"),
    "cage_w": Dim(11.0, "S1 Methods (stated, by inference): 11 mm drill bit diameter sets the cage width", "+-1 mm"),
    "cage_h": Dim(14.0, "est.: equine C4-C5 disc space depth taken as about the cage's depth, not stated", "+-30 %"),
    "pore_dia": Dim(4.0, "est.: three vertical fusion windows in the cage", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
L, Wp, T = v("plate_len"), v("plate_w"), v("plate_t")
# x along the neck (plate length), y across, z up (ventral face up, plate at z = 0..T, cage hangs below at z < 0)
plate = cq.Workplane("XY").box(L, Wp, T, centered=(True, True, False)).edges("|Z").fillet(6.0)
pts = []
for sx in (-1, 1):
    pts += [(sx * v("screw_end_x"), v("screw_y")), (sx * v("screw_end_x"), -v("screw_y")), (sx * v("screw_in_x"), 0.0)]
plate = plate.cut(cq.Workplane("XY").pushPoints(pts).circle(v("hole_dia") / 2).extrude(T + 2).translate((0, 0, -1)))
cl, cw, ch = v("cage_len"), v("cage_w"), v("cage_h")
cage = cq.Workplane("XY").box(cl, cw, ch, centered=(True, True, False)).translate((0, 0, -ch))
pr = v("pore_dia") / 2
cage = cage.cut(cq.Workplane("XY").pushPoints([(-8.5, 0), (0, 0), (8.5, 0)]).circle(pr).extrude(ch + 2)
                .translate((0, 0, -ch - 1)))
shape = cq.Workplane("XY").add(plate.union(cage).val())

part = Part(
    slug="grosbois-3d-medical-racehorse-cervical-plate-and-cage",
    name="3D Medical equine cervical plate and cage (Clinique equine de Grosbois; 100 mm adult spine plate, "
         "porous-window titanium cage)",
    catalog_id="grosbois-3d-medical-racehorse-cervical-plate-and-cage", material="Ti-6Al-4V", process="LPBF (GE Additive Mlab)",
    grade="D",
    grade_reason="S1 states the plate's length (100 mm), the six 6.5 mm screws in a three-per-end triangular pattern and "
                 "an 11 mm drill diameter; no drawing is published. The plate's width and thickness, the hole "
                 "positions, the cage size and its window pattern are estimated, so grade D. The implants fit the "
                 "horse's vertebrae by 3D modeling (S1); this is a flat mean-size plate, not a contoured one.",
    sources=S, dims=d,
    plausible=["a 22 x 3 mm flat plate; the real plate is contoured and pressed to each neck (S1)",
               "triangular hole pattern positions", "a 28 x 11 x 14 mm cage with three round fusion windows; the real "
               "cage is porous and has two 35 mm screw holes (not drawn)",
               "alloy Ti-6Al-4V (S1 says 'titanium', HIP-treated)"],
    pins_down=["100 mm plate, six 6.5 mm screws in two triangular patterns, a cage on 11 mm drilled disc space (S1)"],
    still_guessed=["plate width and thickness", "cage size and porosity", "the cage screws and the locking cap",
                   "the plate's contour"],
    min_wall=(cw - 2 * pr) / 2, min_hole=v("pore_dia"), section_axis="y",
    view=(1, -1.3, 0.9),
    role="Fuses two cervical vertebrae in a horse (wobbler syndrome, fracture, discospondylitis): the cage keeps the disc "
         "space open and carries bone growth, and the plate screwed to both vertebrae holds them rigid while it fuses. "
         "S1 found it stiffer than the standard 4.5 mm broad locking plate.",
    method="""
1. S1 states the 100 mm plate, the six 45 mm 6.5 mm cancellous screws (three per end, triangular) and that the disc
   space was cleared by three overlapping 11 mm drill holes. The plate is drawn as a 100 x 22 x 3 mm flat plate with
   six 7 mm screw holes in two triangles (a mean-size, flat version; the real plate is bent to each neck).
2. The cage is a 28 x 11 x 14 mm block with three 4 mm windows, hanging below the plate on its center line.
3. The cage screws, locking cap and cage porosity are not drawn.
""",
    section_suggestion="the plate alone at full size (100 x 22 x 3 mm) on the T3 plate, and the 28 x 11 x 14 mm cage printed separately; the joined part is 17 mm tall, over T3's 11 mm",
    print_note="""
Print the plate and the cage separately (joined they are 17 mm tall, over T3's 11 mm): the plate flat, the cage standing with its windows vertical. The
7 mm screw holes and 4 mm windows are well above FT-1's limits. The 3 mm plate is above the 0.4 mm wall line.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
