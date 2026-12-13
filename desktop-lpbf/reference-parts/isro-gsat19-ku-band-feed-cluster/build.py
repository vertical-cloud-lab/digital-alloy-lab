"""ISRO GSAT-19 'North West Feed Cluster' (2x2 feed cluster, one-piece printed aluminum, Wipro 3D with EOS, flown 2017).
Envelope reconstruction for issue 430 (grade D): the height (320 mm) and wall (2 mm) are stated; the rest is estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "All you need to know about the country's first 3D printed functional component", "Business Today (India)",
           "2017-09-07",
           "https://businesstoday.in/technology/news/all-you-need-to-know-about-the-country-first-3d-printed-functional-component-wipro-isro-gsat-19/story/259887.html",
           "copyrighted, cited only", "'Feed Cluster', aluminum, 320 mm tall, 2 mm wall, EOS printer, flying on GSAT-19"),
    Source("S2", "3D printed components rocket with Indian satellite launch", "3D Printing Industry", "2017-09-04",
           "https://3dprintingindustry.com/news/isro-uses-3d-printed-antenna-feed-on-gsat-19-satellite-120833/",
           "copyrighted, cited only", "'North West Feed Cluster', aluminum, Wipro with EOS, GSAT-19 launched 5 June 2017; SAC photos"),
]
d = {
    "height": Dim(320.0, "S1 (stated)", "+-1 mm"),
    "wall": Dim(2.0, "S1 (stated)", "+-0.2 mm"),
    "aperture_id": Dim(60.0, "est.: about 2.4 wavelengths at 12 GHz, typical of a multi-beam Ku-band feed horn", "+-15 mm"),
    "throat_id": Dim(18.0, "est.: circular waveguide just above cutoff for Ku-band (WC75-class)", "+-3 mm"),
    "horn_len": Dim(150.0, "est.: flare length", "+-40 mm"),
    "pitch": Dim(63.0, "est.: horns packed so their outer walls merge (aperture OD 64 mm)", "+-10 mm"),
    "flange_side": Dim(136.0, "est.: square rear mounting flange spanning the 2x2 stems", "+-20 mm"),
    "flange_t": Dim(8.0, "est.: rear flange thickness", "+-3 mm"),
}
H, t = d["height"].value, d["wall"].value
ra, rt = d["aperture_id"].value / 2, d["throat_id"].value / 2
hl, p = d["horn_len"].value, d["pitch"].value
fs, ftk = d["flange_side"].value, d["flange_t"].value
z_horn = H - hl
centers = [(sx * p / 2, sy * p / 2) for sx in (-1, 1) for sy in (-1, 1)]
outer = cq.Workplane("XY").rect(fs, fs).extrude(ftk).edges("|Z").fillet(6.0)
for (x, y) in centers:
    stem = cq.Solid.makeCylinder(rt + t, z_horn - ftk + 0.01, cq.Vector(x, y, ftk - 0.01))
    cone = cq.Solid.makeCone(rt + t, ra + t, hl, cq.Vector(x, y, z_horn))
    outer = outer.union(cq.Workplane("XY").add(stem)).union(cq.Workplane("XY").add(cone))
for (x, y) in centers:
    bore = cq.Solid.makeCylinder(rt, z_horn + 1.0, cq.Vector(x, y, -1.0))
    flare = cq.Solid.makeCone(rt, ra, hl + 0.02, cq.Vector(x, y, z_horn - 0.01))
    outer = outer.cut(cq.Workplane("XY").add(bore)).cut(cq.Workplane("XY").add(flare))
# four flange bolt holes (est.)
outer = outer.cut(cq.Workplane("XY").rect(fs - 16, fs - 16, forConstruction=True).vertices().circle(2.2).extrude(ftk + 1))

part = Part(
    slug="isro-gsat19-ku-band-feed-cluster",
    name="ISRO GSAT-19 'North West Feed Cluster' (2x2 antenna feed cluster, one-piece LPBF aluminum, Wipro 3D / EOS, 2017)",
    catalog_id="isro-gsat19-ku-band-feed-cluster",
    material="AlSi10Mg",
    process="LPBF",
    grade="D",
    grade_reason="only the height (320 mm), the 2 mm wall and the 2x2 cluster arrangement are public (S1, S2); horn size, "
                 "spacing, the waveguide stems and the flange are estimates.",
    sources=S,
    dims=d,
    plausible=["four smooth conical horns (real feeds may be corrugated or multimode)", "circular waveguide stems to a common rear flange",
               "Ku-band sizing: the sources do not name the band", "AlSi10Mg: the sources say aluminum"],
    pins_down=["overall height 320 mm and the 2 mm wall (S1)", "one aluminum piece holding four feeds (S1, S2)"],
    still_guessed=["horn aperture and flare profile", "how the feeds are combined or bent behind the cluster",
                   "mounting interface"],
    min_wall=t, min_hole=2 * rt,
    section_axis="y", section_at=p / 2, view=(1.0, -0.8, 0.6),
    role="A cluster of four antenna feed horns, printed as one aluminum part, that illuminates the reflector of the "
         "GSAT-19 communication satellite's antenna (S1). Designed by ISRO and printed by Wipro 3D on an EOS machine, it "
         "replaced a multi-part assembly and launched on GSAT-19 on 5 June 2017 (S2).",
    method="""
1. Height 320 mm and wall 2 mm are stated (S1); the name gives a 2x2 cluster (S2).
2. Horns are drawn as smooth cones, 60 mm aperture over a 150 mm flare from an 18 mm circular waveguide, sized for
   Ku-band at about 12 GHz (est.), packed at a 63 mm pitch so the outer walls merge.
3. Straight 22 mm OD stems join the horns to a 136 mm square, 8 mm thick rear flange with four bolt holes (est.),
   which brings the total to the stated 320 mm.
""",
    section_suggestion="one full-size horn mouth ring (64 mm OD) is too big; print a 0.3x model of the cluster (41 x 41 x 96 mm) "
                       "lying down, or a full-size 11 mm slice through two horn walls on the T3 plate",
    print_note="""
The 2 mm walls are well within FT-1's range at full size. A full-size 11 mm tall slice of the aperture plane
(about 128 x 64 mm) is a little wider than the T3 plate's 108 mm usable length, so take a 2-horn slice (about
64 x 128 mm turned) or print the cluster at 0.3x. Thin conical walls over 45 deg from vertical need supports.
""",
)

if __name__ == "__main__":
    finish(part, outer, HERE, tol=0.05, angtol=0.2)
