"""WAAM waterbushing for the high-pressure, high-temperature (HPHT) EIG well in the Elgin-Franklin field (Vallourec with RAMLAB,
for TotalEnergies; deployed February 2021). Grade D: the review gives only the height (about 1.2 m) and the mass (220 kg); the
shape is drawn as a stepped, flanged steel tube whose bore is fitted to the 220 kg. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Wire arc additive manufacturing review (Materials 18:3353)", "MDPI Materials", "2025-07",
           "https://doi.org/10.3390/ma18143353", "CC BY 4.0",
           "WAAM waterbushing, about 1.2 m high, 220 kg, EIG well, February 2021, more than 150 tests: height and mass"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/more-parts-asia-offshore-repair/answer.md", "search summary (this repo)", "table row 4 and paragraph"),
]
d = {
    "H": Dim(1200.0, "S1 text: 'about 1.2 m high'", "+-5 %"),
    "mass": Dim(220.0, "S1 text: 220 kg", "stated", unit="kg"),
    "body_od": Dim(244.5, "est.: 9-5/8 in casing OD, a usual size for HPHT well tubulars; no dimension of the part is published", "+-25 %"),
    "collar_od": Dim(330.0, "est.: upper load collar about 1.35 x the body OD", "+-25 %"),
    "collar_h": Dim(70.0, "est.: collar about 0.3 body OD thick", "+-30 %"),
    "foot_od": Dim(219.1, "est.: lower spigot, one pipe size down (8-5/8 in)", "+-25 %"),
    "foot_h": Dim(160.0, "est.: lower spigot length", "+-40 %"),
    "bore": Dim(176.0, "est.: fitted so the solid's mass matches S1's 220 kg (wall about 30 mm on the body)", "+-20 %"),
    "bore_up": Dim(200.0, "est.: upper counterbore (landing and seal profile area), 25 mm deeper than the bore", "+-20 %"),
    "bore_up_h": Dim(220.0, "est.: depth of the upper counterbore", "+-40 %"),
    "port_d": Dim(25.0, "est.: four radial test and relief ports in the collar", "+-30 %"),
}
v = lambda k: float(d[k].value)
H = v("H")
body = cq.Workplane("XY").workplane(offset=v("foot_h")).circle(v("body_od") / 2).extrude(H - v("foot_h") - v("collar_h"))
foot = cq.Workplane("XY").circle(v("foot_od") / 2).extrude(v("foot_h") + 5)
collar = cq.Workplane("XY").workplane(offset=H - v("collar_h")).circle(v("collar_od") / 2).extrude(v("collar_h")).edges("%CIRCLE").chamfer(6)
s = body.union(foot).union(collar)
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(H + 2))
s = s.cut(cq.Workplane("XY").workplane(offset=H - v("bore_up_h")).circle(v("bore_up") / 2).extrude(v("bore_up_h") + 1))
for ang in (0, 90, 180, 270):
    s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("port_d") / 2, v("collar_od") / 2 + 2, cq.Vector(0, 0, H - v("collar_h") / 2),
                                                           cq.Vector(1, 0, 0))).rotate((0, 0, 0), (0, 0, 1), ang))
SHAPE = s

part = Part(
    slug="totalenergies-vallourec-ramlab-elgin-waam-waterbushing", sources=S, dims=d,
    name="WAAM waterbushing for the HPHT EIG well, Elgin-Franklin field (Vallourec, RAMLAB, TotalEnergies)",
    catalog_id="totalenergies-vallourec-ramlab-elgin-waam-waterbushing",
    material="HSLA steel",
    process="WAAM (wire-arc DED), heat treated, machined",
    grade="D",
    grade_reason="S1 gives only the height (about 1.2 m) and the mass (220 kg); the stepped, flanged tube is a typical well tubular "
                 "shape with diameters and bore fitted to that mass.",
    plausible=["stepped tube with an upper load collar, a lower spigot and a bore with an upper counterbore",
               "four radial ports in the collar", "steel grade (S1: not published; low-alloy steel drawn)",
               "all diameters (a 9-5/8 in casing size is assumed)"],
    pins_down=["WAAM, about 1.2 m high, 220 kg, pressure-containing, deployed on the EIG HPHT well in February 2021 (S1)",
               "more than 150 tests, heat treatment verified (S1)"],
    still_guessed=["every diameter and the bore", "the internal profile", "steel grade"],
    min_wall=28.0, min_hole=25.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Pressure-containing drilling component used to counter hydrocarbon kicks in a live HPHT well; the first pressure-containing WAAM part on a live offshore well (S1).",
    method="A stepped revolved tube in plain CadQuery: lower spigot, body, upper collar with chamfers, through bore with a wider upper "
           "counterbore, four radial ports. Only the 1.2 m height and the 220 kg mass are published (S1); the body is drawn at a 9-5/8 in "
           "casing size and the bore was fitted so the modeled mass matches 220 kg. The real part's internal profile is not shown anywhere.",
    section_suggestion="a full-size 11 mm ring slice of the collar (330 mm OD) is wider than T3's 51 mm; print a 1:8 model of the whole part (about 150 mm tall: too tall), or a 1:12 model (100 mm) on D40",
    print_note="At full size 1.2 m and 220 kg, far beyond FT-1. A 1:25 model (48 mm tall, 13 mm across) on D40 shows the stepped form; "
               "a coupon of the WAAM steel would test the deposition, not the part.",
    notes="Material is a guess (S1: steel, grade not published); the density used is that of a low-alloy steel. Possibly overlaps the energy thread (issue 578).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
