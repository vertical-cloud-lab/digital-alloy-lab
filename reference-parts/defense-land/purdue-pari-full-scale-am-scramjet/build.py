"""Full-scale additively manufactured scramjet test article from the Purdue Applied Research Institute's
Hypersonics Advanced Manufacturing Technology Center, hot-fired at Purdue's Zucrow Laboratories in 2024.
Grade D envelope for issue 575: the outside size and a plain round duct only. The cooling channels, fuel injection
and combustor shaping are not published and are deliberately not drawn. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "PARI students successfully test full-scale, additively manufactured scramjet", "Purdue University",
           "2024-12-18",
           "https://www.purdue.edu/research/features/stories/pari-students-successfully-test-full-scale-additively-manufactured-scramjet/",
           "copyrighted (photo not committed)",
           "text: a full-scale 3D printed scramjet 'similar in scale to the X-51A Waverider', designed and printed at "
           "PARI's HAMTC by a graduate team, with embedded cooling channels; ignited at simulated flight above Mach 5 "
           "with heater air above 2,000 F, fired several times and undamaged. Lead photo (800 x 533 px): the engine on "
           "the Zucrow test stand seen end-on, a flanged round duct ringed by fuel and instrument lines, with a "
           "researcher's hands on it for scale"),
    Source("S2", "Scramjet prototype tests Purdue hypersonics additive-manufacturing capabilities", "Purdue University",
           "2024-03-15",
           "https://www.purdue.edu/research/features/stories/scramjet-prototype-tests-purdue-hypersonics-additive-manufacturing-capabilities/",
           "copyrighted, cited only",
           "the printer and process: 'This effort is accomplished with the GE Concept Laser X Line 2000R, a printer "
           "used for large-scale metal manufacturing. The X Line 2000R employs a process called laser-powder bed "
           "fusion'; its large capacity means 'fewer parts are required to build the engine'. One of five projects "
           "funded by the OSD Manufacturing Science and Technology Program, with NSWC Crane and NSTXL S2MARTS. No "
           "alloy or dimension"),
]
# S1 lead photo: the end flange is about 115 px across and its bore about 85 px; the researcher's hand beside it is
# about 45 px across the knuckles (an adult hand is about 85 mm, est.) and his head about 70 px wide (about 155 mm,
# est.), giving roughly 1.9 to 2.2 mm/px at the flange.
d = {
    "flange_od": Dim(230.0, "S1 lead photo, end flange about 115 px at about 2 mm/px (from the hand and head, est.)",
                     "+-25 %"),
    "exit_bore": Dim(170.0, "S1 lead photo, bore about 85 px of the flange's 115 px (ratio 0.74)", "+-25 %"),
    "length": Dim(1200.0, "est.: not visible in the end-on photo; taken as a direct-connect isolator, combustor and "
                          "nozzle of X-51A class (S1 gives the scale class only)", "+-40 %"),
    "inlet_bore": Dim(110.0, "est.: plausible isolator bore, smaller than the exit; the flowpath is not published",
                      "+-40 %"),
    "comb_bore": Dim(130.0, "est.: a plain step at the combustor; the real combustor shape is not published and is "
                            "not drawn", "+-40 %"),
    "wall": Dim(15.0, "est.: a thick cooled wall (the cooling channels in it are not drawn)", "+-50 %"),
    "flange_t": Dim(20.0, "est.: flange thickness", "+-50 %"),
}
v = lambda k: float(d[k].value)
L, ft, w = v("length"), v("flange_t"), v("wall")
rf, ri, rc, re = v("flange_od") / 2, v("inlet_bore") / 2, v("comb_bore") / 2, v("exit_bore") / 2
z1, z2 = 0.33 * L, 0.58 * L  # isolator to combustor step, start of the plain conical nozzle (est.)
# (r, z) profile, revolved about z; the duct follows the bore with a constant wall
outer = [(rf, 0), (rf, ft), (ri + w, ft), (ri + w, z1), (rc + w, z1), (rc + w, z2), (re + w, L - ft),
         (rf, L - ft), (rf, L)]
inner = [(re, L), (rc, z2), (rc, z1), (ri, z1), (ri, 0)]
pts = outer + inner
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
for z0 in (-1.0, L - ft):  # bolt holes through both flanges (kept clear of the duct wall behind each flange)
    holes = (cq.Workplane("XY").workplane(offset=z0).polarArray(rf - 12, 0, 360, 12).circle(5.5).extrude(ft + 1))
    body = body.cut(holes)

body = body.rotate((0, 0, 0), (0, 1, 0), 90)  # lay the long axis along x so the render frames the whole part

part = Part(
    slug="purdue-pari-full-scale-am-scramjet",
    name="Full-scale AM scramjet test article (Purdue PARI HAMTC), envelope only",
    catalog_id="purdue-pari-full-scale-am-scramjet", material="IN718",
    process="Laser powder bed fusion on a GE Concept Laser X Line 2000R at PARI (S2); alloy not published (a nickel superalloy assumed)",
    grade="D",
    grade_reason="only the end flange and bore are seen (end-on, in a copyrighted press photo scaled from a person, "
                 "about +-25 %); the length is an estimate for an X-51A-class direct-connect engine. The flowpath is "
                 "drawn as a plain round duct with constant wall: the real combustor, fuel injection and embedded "
                 "cooling channels are not published and are not drawn. Useful for size, mass and print behavior "
                 "only.",
    sources=S, dims=d,
    plausible=["the whole internal flowpath (isolator bore, combustor step, conical nozzle)", "the wall thickness",
               "the flange bolt circles"],
    pins_down=["a flanged round duct, about 230 mm across the end flange with a bore about 170 mm, ringed by fuel and "
               "instrument lines on the Zucrow test stand (S1 photo)",
               "printed in one center with embedded cooling channels, hot-fired several times above simulated "
               "Mach 5 conditions without damage (S1)"],
    still_guessed=["the length", "the internal flowpath", "the alloy (a nickel superalloy is assumed)",
                   "everything about the cooling channels and fuel injection, which are left out on purpose"],
    min_wall=v("wall"), min_hole=11.0, section_axis="y", view=(1.0, -1.6, 0.8),
    role="Ground test article: a full-scale scramjet (supersonic-combustion ramjet) combustor and nozzle, fed by "
         "Zucrow's combustion air heater to simulate flight above Mach 5 (S1). The hand-off scope includes hypersonic "
         "hardware that is not an aircraft or launch vehicle; this one is university research hardware with no "
         "qualification route (OSD ManTech research, with a Navy warfare center and a prototyping consortium as "
         "partners). It is reconstructed as an envelope only, with none of the propulsion-specific internals.",
    method="""
1. S1's lead photo shows the engine end-on: a flanged round duct (flange about 115 px, bore about 85 px) with a
   researcher's hands on it. Taking an adult hand (about 85 mm) and head (about 155 mm) as scale gives about 2 mm/px,
   so a flange about 230 mm across with a bore about 170 mm (both +-25 %).
2. The length is not visible; 1.2 m is an estimate for an X-51A-class direct-connect isolator, combustor and nozzle.
3. The duct is drawn as a plain revolve with a constant 15 mm wall: a 110 mm isolator bore, a step to 130 mm, then a
   cone to the 170 mm exit. None of this is published. The cooling channels, injectors and combustor shaping are
   deliberately not drawn.
""",
    section_suggestion="a short ring cut from the exit flange (OD about 230 mm), scaled to the D40 plate",
    print_note="""
At about 230 mm across and 1.2 m long this is a scaled print only (about 0.05x lying on the T3 plate), or a short
ring cut from the exit flange. Because the reconstruction leaves out the cooling channels on purpose, it says nothing about
whether FT-1 could print them; for channel printability use the aerospace catalog's cooled chambers instead.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
