"""M1A1 Abrams (and Assault Breacher Vehicle) air-cleaner dust-scavenge impeller, metal 3D printed in stainless
steel for the Marine Corps (MCSC Advanced Manufacturing Operations Cell with JHU APL and DLA; about 100 h on tanks at
Twentynine Palms, Dec 2018 to Jan 2019). Reconstruction for issue 575 from the public-domain DVIDS photo of the
team holding two printed impellers, scaled from the people in the frame. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D-printed impeller enhances readiness of Corps' main battle tank", "Marine Corps Systems Command (DVIDS)",
           "2019-04-04", "https://www.dvidshub.net/news/printable/316878", "US-gov public domain",
           "function ('expels dust from the tank engine to keep the filters clean'), lead time six to 10 months "
           "versus under a week, about 100 hours on Abrams tanks with no unusual wear, a technical data package for "
           "qualification"),
    Source("S2", "3D-printed impeller enhances readiness of Corps' main battle tank (photo 190115-M-ZZ999-010)",
           "US Marine Corps (DVIDS image 5237335)", "2019-01-15",
           "https://www.dvidshub.net/image/5237335/3d-printed-impeller-enhances-readiness-corps-main-battle-tank",
           "US-gov public domain (photo kept out of the repo anyway)",
           "caption 'pose with a stainless-steel 3D-printed impeller'; the 2000 x 1333 px photo shows two printed "
           "impellers held at chest height (one tilted to show the back disc and hub, one cradled in a palm to show "
           "the helical blades); shape, blade count and size are read from it, scaled from the people's heads"),
    Source("S4", "3D-printed impeller enhances readiness of Corps' main battle tank", "US Marine Corps Systems Command "
           "(via DVIDS)", "2019-04-04",
           "https://www.dvidshub.net/news/316878/3d-printed-impeller-enhances-readiness-corps-main-battle-tank",
           "US-gov public domain", "'We plan to continue to collect operational hours on three 3D-printed impellers'"),
    Source("S5", "Shaping the future of 3-D printing", "1st Marine Logistics Group (via DVIDS)", "2017-11-27",
           "https://www.dvidshub.net/news/256573/shaping-future-3-d-printing", "US-gov public domain",
           "the earlier metal-printed impeller fan for the Assault Breacher Vehicle, which 'proved to meet the standard'"),
]
# Scale: in S2 the two holders' heads measure about 175-180 px crown to chin; at about 230 mm for an adult head
# that is about 1.3 mm/px at the impellers, which are held a little in front of the chest (+-20 %).
d = {
    "tip_d": Dim(110.0, "S2, the blade tips span about 81-96 px across the two impellers at about 1.3 mm/px",
                 "+-20 %", note="sets the scale of the rest"),
    "length": Dim(80.0, "S2, the bladed length reads about 0.7-0.75 of the tip diameter (both views)", "+-25 %"),
    "disc_d": Dim(0.9 * 110, "S2, the back disc is a little smaller than the blade tips (the blade ends overhang it in "
                             "the tilted view)", "+-10 %"),
    "disc_t": Dim(5.0, "est.: back disc thickness (seen edge-on only at low resolution)", "+-50 %"),
    "hub_d0": Dim(50.0, "S2, the blade roots sit on a hub about 0.45 of the tip diameter at the disc", "+-25 %"),
    "hub_d1": Dim(40.0, "S2, the hub narrows toward the free end (est. taper)", "+-25 %"),
    "n_blades": Dim(10, "S2, six blades visible on the near half of the tilted impeller", "+-2", unit="count"),
    "blade_t": Dim(3.0, "est.: blade thickness, thin sheet-like blades in S2", "+-1 mm"),
    "wrap": Dim(70.0, "S2, each blade's tip edge wraps roughly 60-80 deg round the axis over the bladed length",
                "+-20 deg", unit="deg"),
    "bore": Dim(19.0, "est.: shaft bore (3/4 in), with a nut on the hub's back face in S2", "+-4 mm"),
    "boss_d": Dim(34.0, "S2, a raised boss round the bore on the back face", "+-25 %"),
}
v = lambda k: float(d[k].value)
R, L, td = v("tip_d") / 2, v("length"), v("disc_t")
n, tb, wrap = int(v("n_blades")), v("blade_t"), v("wrap")

# z along the shaft axis; the back disc lies at z = 0..td, blades run from the disc to z = td + L
disc = cq.Workplane("XY").circle(v("disc_d") / 2).extrude(td)
hub = cq.Workplane("XY").add(cq.Solid.makeCone(v("hub_d0") / 2, v("hub_d1") / 2, td + L))
boss = cq.Workplane("XY").workplane(offset=-6).circle(v("boss_d") / 2).extrude(6)
body = disc.union(hub).union(boss)
r0 = v("hub_d1") / 2 - 2.0  # blade root buried in the hub
for i in range(n):
    blade = (cq.Workplane("XY").workplane(offset=td).center((r0 + R) / 2, 0).rect(R - r0, tb)
             .twistExtrude(L, wrap))
    body = body.union(blade.rotate((0, 0, 0), (0, 0, 1), i * 360.0 / n))
body = body.cut(cq.Workplane("XY").workplane(offset=-7).circle(v("bore") / 2).extrude(td + L + 8))
body = body.cut(cq.Workplane("XY").workplane(offset=-7).center(v("bore") / 2, 0).rect(5.0, 5.0).extrude(td + L + 8))

part = Part(
    slug="usmc-m1a1-abv-air-cleaner-impeller",
    name="M1A1 Abrams air-cleaner dust-scavenge impeller, metal 3D printed in stainless steel (USMC, 2018-2019)",
    catalog_id="usmc-m1a1-abv-air-cleaner-impeller", material="316L",
    process="Metal AM (process not stated; LPBF est.), stainless steel",
    grade="C",
    grade_reason="shape, blade count and size read from the public-domain DVIDS photo of the team holding two "
                 "printed impellers (S2), scaled from the holders' heads (about 230 mm crown to chin, so about 1.3 "
                 "mm/px, +-20 %). The photo is low resolution at the parts (about 90 px across), so the blade "
                 "shape, wrap and hub taper are approximate. S2 states stainless steel; the grade is not given, so "
                 "316L is assumed for the mass estimate.",
    sources=S, dims=d,
    plausible=["blade thickness and the straight radial blade section", "the hub taper", "bore and keyway",
               "the blades' free ends cut square (S2 shows them sawtooth-cut at an angle)"],
    pins_down=["an open impeller: a back disc with a central boss and nut, a hub and about ten long helical blades "
               "(S2)", "about 110 mm across the blade tips (S2, scaled from people)", "stainless steel (S2)",
               "about 100 hours on M1A1 tanks with no unusual wear (S1)"],
    still_guessed=["every size to +-20 % or worse", "blade count (10 from six on the near half)",
                   "blade angle and wrap", "the stainless grade and the printing process"],
    min_wall=v("blade_t"), min_hole=v("bore"), section_axis="y", view=(1.0, -1.0, -0.9),
    role="Impeller of the blower that scavenges the dust separated by the Abrams engine air cleaner's precleaner and "
         "blows it overboard, keeping the filters clean; a worn impeller may not pull enough air (S1). OEM spares took "
         "six to 10 months to reach the Marines; the printed stainless impeller ran about 100 hours on M1A1 tanks at "
         "Twentynine Palms in December 2018 and January 2019 and showed no unusual wear when torn down, and MCSC "
         "wrote a technical data package so units, depots or manufacturers could print it (S1). The Assault Breacher "
         "Vehicle, on the same hull, field tested an earlier metal-printed impeller fan in 2017 (S5).",
    method="""
1. S2 (public domain, 2000 x 1333 px) shows two printed impellers: one tilted to show the back disc, its boss and
   nut and the blade ends overhanging the disc; one cradled in a palm to show the long helical blades.
2. Scale from the holders' heads (175-180 px crown to chin, about 230 mm): about 1.3 mm/px. The blade tips span
   81-96 px (about 110 mm) and the bladed length is about 0.7-0.75 of that (about 80 mm).
3. Ten blades (six visible on the near half), each a straight radial plate twisted about 70 deg over its length, on
   a hub tapering from about 50 to 40 mm; a back disc 0.9 of the tip diameter with a raised boss round the bore.
""",
    section_suggestion="a 0.4x whole impeller (44 mm across, 34 mm long) on the D40 plate is too tall; print a full-size 11 mm slice of the bladed section at 0.4x, or a 47 mm-wide blade-and-hub segment",
    print_note="""
At about 110 mm across and 91 mm long the impeller does not fit FT-1's beds at full size. A 0.33x whole impeller
(36 mm across, 30 mm long) is too tall for the 15 mm D40 build, so the useful prints are slices: an 11 mm-tall
full-diameter slice of the bladed section at about 0.4x on the T3 plate, or the back disc with its boss and blade
roots at about 0.35x on the D40 plate. Full size, a single blade with its root on a hub segment (about 47 x 35 mm in
plan) tests thin twisted walls. 316L is a common LPBF alloy, so this is a like-for-like process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
