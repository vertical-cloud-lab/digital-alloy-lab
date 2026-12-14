"""Siemens SGT-700 / SGT-800 3rd-generation DLE burner tip, rebuilt by laser powder bed fusion on the retained burner
body (about 20 mm of tip on an 800 mm burner) at Finspong since about 2013. Reconstruction for issue 430 (grade D):
the rebuilt tip only; height and burner size stated (S1, S2), diameter and pilot-fuel features estimated. Run through
the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Industrialization and current field experience of additively manufactured gas turbine "
           "components", "Siemens (conference paper, as cited in the catalog row; not read for this reconstruction)",
           "2018", "", "copyrighted, cited only", "catalog row source: about 20 mm tip rebuilt on an about 800 mm burner body; "
           "Siemens-internal qualification, inspection and fleet experience"),
    Source("S2", "Streamlined frameworks for advancing metal based additive manufacturing technologies (Fu, Haberland, "
           "Klapdor, Rule, Piegert)", "Siemens, Journal of the Global Power and Propulsion Society 2:317-328",
           "2018", "https://doi.org/10.22261/JGPPS.QJLS4L", "CC BY 4.0",
           "p.325 and Fig. 6: first commercially established AM repair in industrial gas turbines; about 20 mm of the "
           "damaged tip removed and rebuilt on the burner body; machine enlarged for the 800 mm-tall burner, with "
           "optical measurement; about 10x faster; Fig. 6 schematic steps a-h (tip drawn as a short ring with a "
           "circle of small holes)"),
    Source("S3", "SGT-700 DLE combustion system extended fuel capabilities (Blomstedt, Larsson), 15-IAGT-101",
           "Siemens Industrial Turbomachinery AB, IAGT Symposium", "2015",
           "https://www.eiseverywhere.com/file_uploads/59e549711e9e08aa66e5ab3e38f144ea_101Finalpaper.pdf",
           "copyrighted, cited only", "3rd-generation DLE burner: cone split in four, mixing tube downstream of the "
           "cone, pilot fuel entering at the burner tip; same burner in SGT-700 (18 burners, annular combustor) and "
           "SGT-800 (30 burners); Fig. 2 burner cutaway"),
    Source("S4", "Siemens: 3D printing for turbine repair (burner)", "EOS customer case study", "n.d.",
           "https://www.eos.info/industries/customer-success-stories/energy/siemens-3d-printing-turbine-repair-burner",
           "copyrighted, cited only", "customized EOSINT M 280 with a larger build chamber, camera and optical "
           "measurement; 800 mm burner; 90 % less repair time"),
]
d = {
    "rebuilt_height": Dim(20.0, "S2 p.325 (stated: about 20 mm of tip removed and rebuilt)", "+-3"),
    "burner_height": Dim(800.0, "S2 p.325 and S4 (stated: 800 mm burner)", "+-20", note="the retained body, not drawn"),
    "tip_od": Dim(120.0, "est.: mixing-tube exit that fits the SGT-800's 30 burners on an annular combustor of "
                         "about 1.5 m mean diameter (pitch about 157 mm)", "+-30 %"),
    "tip_wall": Dim(10.0, "est.: wall thick enough to carry the pilot-fuel gallery", "+-3"),
    "gallery_w": Dim(3.0, "plausible: annular pilot-fuel gallery in the tip wall (S3: pilot fuel enters at the tip)",
                      "unknown"),
    "gallery_h": Dim(4.0, "plausible", "unknown"),
    "pilot_holes": Dim(24, "S2 Fig. 6, a circle of small holes on the tip face (count est.)", "+-8", unit="count"),
    "pilot_hole_dia": Dim(1.2, "est.", "+-0.4"),
    "feed_passages": Dim(4, "plausible: passages from the retained body into the gallery", "unknown", unit="count"),
    "feed_dia": Dim(2.5, "plausible", "unknown"),
}
Ro = d["tip_od"].value / 2
Ri = Ro - d["tip_wall"].value
H = d["rebuilt_height"].value
rg = (Ro + Ri) / 2
body = cq.Workplane("XY").circle(Ro).circle(Ri).extrude(H)
body = body.edges(">Z").chamfer(0.8)
gw, gh = d["gallery_w"].value, d["gallery_h"].value
gallery = (cq.Workplane("XZ").polyline([(rg - gw / 2, 6.0), (rg + gw / 2, 6.0), (rg + gw / 2, 6.0 + gh),
                                        (rg - gw / 2, 6.0 + gh)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
body = body.cut(gallery)
tools = []
n = int(d["pilot_holes"].value)
for k in range(n):
    a = 2 * math.pi * (k + 0.5) / n
    tools.append(cq.Solid.makeCylinder(d["pilot_hole_dia"].value / 2, H - 6.0 - gh + 1.0,
                                       cq.Vector(rg * math.cos(a), rg * math.sin(a), 6.0 + gh - 0.5)))
for k in range(int(d["feed_passages"].value)):
    a = 2 * math.pi * k / d["feed_passages"].value
    tools.append(cq.Solid.makeCylinder(d["feed_dia"].value / 2, 7.0, cq.Vector(rg * math.cos(a), rg * math.sin(a), -0.5)))
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(tools)))

part = Part(
    slug="siemens-sgt-700-800-burner-tip-slm-repair",
    name="Siemens SGT-700/SGT-800 DLE burner tip rebuilt by LPBF on the retained burner body (Finspong repair)",
    catalog_id="siemens-sgt-700-800-burner-tip-slm-repair",
    material="Hastelloy X",
    process="LPBF repair (built onto the machined burner body)",
    grade="D",
    grade_reason="only the rebuilt height (about 20 mm) and the 800 mm burner are stated (S2); the tip diameter, wall "
                 "and pilot-fuel features are estimates; S2 Fig. 6 (CC BY 4.0) is a schematic.",
    sources=S,
    dims=d,
    plausible=["120 mm OD and 10 mm wall", "the pilot-fuel gallery, 24 face holes and 4 feed passages (S3 says pilot "
               "fuel enters at the burner tip; S2 Fig. 6 shows a circle of small holes)",
               "material Hastelloy X (S2 does not name the alloy)"],
    pins_down=["about 20 mm of tip rebuilt by LPBF on the retained 800 mm burner body (S2, S4)",
               "the 3rd-generation DLE burner (four-piece cone, mixing tube, pilot fuel at the tip) common to the "
               "SGT-700 (18 burners) and SGT-800 (30 burners) (S3)", "repair about 10x faster, 90 % less repair "
               "time (S2, S4)"],
    still_guessed=["tip diameter and the real pilot-fuel layout", "the retained burner body (not drawn)"],
    min_wall=3.5,
    min_hole=d["pilot_hole_dia"].value,
    section_axis="y",
    section_at=0.9,
    view=(1.0, -1.2, 0.9),
    role="Exit end (tip) of the 3rd-generation DLE burner shared by the SGT-700 and SGT-800 industrial gas turbines, "
         "where the pilot fuel enters (S3). Rather than replacing a worn burner, Siemens Finspong machines off about "
         "20 mm of damaged tip and grows a new one on the retained 800 mm burner in an enlarged LPBF machine with "
         "optical alignment, in commercial fleet use since about 2013 (S2, S4).",
    method="""
1. S2 states the rebuilt length (about 20 mm) and the 800 mm burner; S4 the machine (customized EOSINT M 280).
2. S3 identifies the burner: a four-piece cone, a mixing tube downstream and pilot fuel entering at the tip; so the
   rebuilt tip is taken as the mixing tube's exit ring with the pilot-fuel features.
3. The 120 mm OD is an estimate from the SGT-800's 30 burners round an annular combustor (est. 1.5 m mean
   diameter, 157 mm pitch); the gallery, 24 face holes (S2 Fig. 6 shows a circle of them) and feed passages are
   plausible.
""",
    section_suggestion="a 60 deg arc of the tip ring (gallery, face holes), 20 mm tall cut to 11 mm, on the T3 plate",
    print_note="""
The rebuilt tip is a 120 mm ring 20 mm tall: too wide for FT-1 whole. A 60 deg arc cut to 11 mm tall (from the
face down, keeping the gallery and the 1.2 mm holes) fits the T3 plate. The repair itself, growing onto an
existing part, is outside FT-1's scope: it needs a machine that holds the 800 mm burner.
""",
    images=[("ref-jgpps-2018-fig6-burner-tip-repair.png", "S2", "CC BY 4.0 (Fu et al., JGPPS 2018)",
             "S2 Fig. 6: schematic of the burner tip repair for SGT-700 and SGT-800 by AM (steps a-h)")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
