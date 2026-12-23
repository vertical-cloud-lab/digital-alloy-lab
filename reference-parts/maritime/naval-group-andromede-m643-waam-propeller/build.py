"""Five-blade propeller with WAAM-printed blades for the French Navy minehunter Andromede (M643), Naval Group and
Ecole Centrale de Nantes, in service since January 2021. Grade C: span, blade count and blade mass are stated; hub,
palm and blade outline are scaled from Naval Group photos; sections, pitch and thickness follow a B-series blade.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import cpp_blade  # noqa: E402

S = [
    Source("S1", "Naval Group equips a French Navy ship with a 3D printed propeller", "Naval Group", "2021-01",
           "https://naval-group.com/en/presse/naval-group-equips-french-navy-ship-3d-printed-propeller", "copyrighted, cited only",
           "five blades of 200 kg, 2.5 m, WAAM, sea trials December 2020, in service January 2021"),
    Source("S2", "Naval Group Equips a French Navy Ship With a 3D Printed Propeller", "Naval News", "2021-01",
           "https://www.navalnews.com/naval-news/2021/01/naval-group-equips-a-french-navy-ship-with-a-3d-printed-propeller/",
           "copyrighted, cited only",
           "photo 1: the assembled propeller lifted at Andromede's stern (span and hub scaled); photo 3: one machined blade "
           "with its circular palm on a fixture (palm and outline scaled); photo 4: the propeller on its shaft"),
    Source("S3", "Naval Group prints first propeller for powering French warship", "Defense News", "2021-01-13",
           "https://www.defensenews.com/global/europe/2021/01/13/naval-group-prints-first-propeller-for-powering-french-warship/",
           "copyrighted, cited only", "propeller about 1 t; Yaskawa robots"),
    Source("S4", "Largest metal 3D printed propeller certified by Bureau Veritas", "The Maritime Executive", "2021",
           "https://www.maritime-executive.com/article/largest-metal-3d-printed-propeller-certified-by-bureau-veritas",
           "copyrighted, cited only", "Bureau Veritas qualification plan, witnessed manufacture and tests"),
    Source("S5", "The Wageningen Propeller Series (G. Kuiper)", "MARIN", "1992", "https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper",
           "copyrighted, cited only", "chord distribution and section conventions (shape of its class)"),
]
d = {
    "D": Dim(2500.0, "S1, S2 (stated: 2.5 m span)", "+-25 mm"),
    "Z": Dim(5, "S1 (stated: five blades)", "exact", unit="blades"),
    "blade_mass": Dim(200.0, "S1 (stated; 220 kg in another report)", "+-10 %", unit="kg"),
    "hub_d": Dim(600.0, "S2 photo 1, scaled from the 2.5 m span (tip circle about 120 px, hub about 29 px)", "+-120 mm"),
    "hub_len": Dim(750.0, "est.: about 1.25 hub diameters, a bolted-blade (controllable-pitch) hub as in S2 photo 4", "+-200 mm"),
    "hub_wall": Dim(50.0, "est.: hollow hub (not printed)", "+-20 mm"),
    "palm_d": Dim(320.0, "S2 photo 3, scaled from the blade's radial length (950 mm over about 300 px; palm about 100 px)", "+-60 mm"),
    "palm_t": Dim(50.0, "est.: blade foot flange thickness", "+-15 mm"),
    "n_bolts": Dim(6, "est.: bolts through the palm (not visible in S2)", "+-2", unit="bolts"),
    "bolt_d": Dim(30.0, "est.", "+-8 mm"),
    "bar": Dim(0.74, "S2 photo 3: maximum chord about 255 px = 810 mm, so BAR = 810 x 5 / (2.187 x 2500)", "+-0.1", unit=""),
    "pitch_ratio": Dim(1.0, "est.: design pitch of a slow minehunter propeller (not published)", "+-0.3", unit=""),
    "skew": Dim(25.0, "S2 photo 3: the blade outline leans toward one side (moderate skew, as on low-noise minehunter blades)", "+-10", unit="deg"),
    "t_root": Dim(85.0, "est.: about 0.034 D at the root; with the palm this makes each blade about 200 kg in NAB (S1)", "+-20 mm"),
    "t_tip": Dim(10.0, "est.", "+-4 mm"),
}
v = lambda k: float(d[k].value)
D, Z, hub_d = v("D"), int(v("Z")), v("hub_d")
blade = cpp_blade(D, Z, hub_d - 40, v("palm_d"), v("palm_t") + 20, int(v("n_bolts")), v("bolt_d"), v("palm_d") * 0.75,
                  pitch_ratio=v("pitch_ratio"), bar=v("bar"), skew_deg=v("skew"), t_root=v("t_root"), t_tip=v("t_tip")).val()
hub = (cq.Workplane("YZ").workplane(offset=-v("hub_len") / 2).circle(hub_d / 2).workplane(offset=v("hub_len"))
       .circle(hub_d / 2 * 0.75).loft())
# the hub is hollow (it holds the blade-bolting or pitch mechanism; it is not one of the printed parts)
hub = hub.cut(cq.Workplane("YZ").workplane(offset=-v("hub_len") / 2 - 1).circle(hub_d / 2 - v("hub_wall"))
              .workplane(offset=v("hub_len") + 2).circle(hub_d / 2 * 0.75 - v("hub_wall")).loft()).val()
solids = [hub] + [blade.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 360.0 * i / Z) for i in range(Z)]
SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))

part = Part(
    slug="naval-group-andromede-m643-waam-propeller", sources=S, dims=d,
    name="Five-blade propeller with WAAM-printed blades, French Navy minehunter Andromede (M643), Naval Group and Centrale Nantes",
    catalog_id="naval-group-andromede-m643-waam-propeller",
    material="NAB (C95800)",
    process="WAAM (wire-arc DED) blades on Yaskawa robot cells, machined; bolted to the hub",
    grade="C",
    grade_reason="span, blade count and blade mass stated (S1); hub, palm, maximum chord and skew scaled from Naval Group photos "
                 "(S2); sections, pitch and thickness are a B-series blade of the stated mass.",
    plausible=["B-series chord distribution and circular-arc sections", "constant pitch P/D 1.0", "six palm bolts",
               "hub length and taper (the real hub is the ship's existing controllable-pitch or built-up hub, not printed)",
               "NAB as the alloy (the sources say only metal wire; Naval Group's 2018 demonstrator was aluminum bronze)"],
    pins_down=["2.5 m, five printed blades of about 200 kg, about 1 t assembled, WAAM, Bureau Veritas certified, in service "
               "since January 2021 (S1, S3, S4)", "each blade is printed separately with a circular palm and bolted on (S2 photo 3)"],
    still_guessed=["pitch, rake and section thickness", "palm bolt pattern", "hub geometry"],
    min_wall=10.0, min_hole=30.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.5, 0.45),
    role="Main propeller of a Tripartite-class minehunter, the first printed propeller used on a military ship in normal "
         "service; the five blades are the printed parts, bolted to the hub (S1, S2).",
    method="Blades are built with `cpp_blade()` in `_lib/marine_shapes.py`: a circular palm and a lofted blade (sections wrapped "
           "on cylinders, B-series chords, skew growing with the square of the radius). In S2 photo 1 the tip circle spans "
           "about 120 px for 2.5 m (20.8 mm/px) and the hub about 29 px (600 mm). In photo 3 the blade's radial length (about "
           "950 mm from palm to tip) spans about 300 px, so the palm (about 100 px) is about 320 mm and the widest chord (255 px) "
           "about 810 mm, which with five blades gives a blade area ratio near 0.74. Root thickness was chosen so one blade "
           "with its palm weighs about 200 kg in NAB (the model's blades come to about 190 kg each). The hollow hub and five "
           "blades are kept as one compound of solids.",
    section_suggestion="a 108 x 47 x 11 mm slab across the outer blade (trailing edge to leading edge at about 0.8 R) fits T3 at full size",
    print_note="The propeller is 2.5 m across; FT-1 can print it whole only at about 0.014x. The useful full-size piece is a T3 slab "
               "(108 x 47 x 11 mm) cut across the outer blade, where the section is 10-25 mm thick: it tests a bronze section's "
               "thin trailing edge, which is where cavitation erosion and casting porosity usually show up.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.4, angtol=0.2)
