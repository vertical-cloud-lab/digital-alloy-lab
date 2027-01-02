"""Nozzle with cap for an inert gas system (Wartsila Moss, LPBF stainless steel, DNV project). Grade D: DNV shows product images
and gives only a 0.375 mm ridge height; drawn as a threaded-stem nozzle with a capped swirl head. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Testing the potential of additive manufacturing", "DNV", "2019-06-04",
           "https://dnv.com/expert-story/maritime-impact/testing-the-potential-of-additive-manufacturing", "copyrighted, cited only",
           "images of the AM nozzle ('fuel nozzle' alt text) and a nozzle-and-cap assembly; LPBF stainless steel; a 0.375 mm ridge halfway up the build"),
]
d = {
    "stem_d": Dim(24.0, "est.: threaded stem (M24 class) of a gas nozzle; no dimension published", "+-40 %"),
    "stem_l": Dim(40.0, "est.: stem length", "+-40 %"),
    "hex_af": Dim(36.0, "est.: hex across flats", "+-40 %"),
    "hex_h": Dim(14.0, "est.: hex height", "+-40 %"),
    "bore": Dim(10.0, "est.: central gas passage", "+-40 %"),
    "head_d": Dim(32.0, "est.: nozzle head diameter under the cap", "+-40 %"),
    "head_h": Dim(24.0, "est.: head height", "+-40 %"),
    "cap_d": Dim(40.0, "est.: cap outer diameter", "+-40 %"),
    "cap_h": Dim(28.0, "est.: cap height", "+-40 %"),
    "cap_wall": Dim(4.0, "est.: cap wall", "+-40 %"),
    "n_orif": Dim(8.0, "est.: radial orifices in the cap", "+-3", unit="count"),
    "orif_d": Dim(2.5, "est.: orifice diameter", "+-40 %"),
    "ridge": Dim(0.375, "S1 text: ridge of 0.375 mm about halfway up the build (a print-quality finding; not drawn)", "stated"),
}
v = lambda k: float(d[k].value)
Ls, hh = v("stem_l"), v("hex_h")
stem = cq.Workplane("XY").circle(v("stem_d") / 2).extrude(Ls)
hexa = cq.Workplane("XY").workplane(offset=Ls).polygon(6, v("hex_af") / math.cos(math.radians(30))).extrude(hh)
head = cq.Workplane("XY").workplane(offset=Ls + hh).circle(v("head_d") / 2).extrude(v("head_h"))
z0 = Ls + hh
cap = (cq.Workplane("XY").workplane(offset=z0 + 4).circle(v("cap_d") / 2).extrude(v("cap_h"))
       .edges(">Z").fillet(6.0))
s = stem.union(hexa).union(head).union(cap)
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(z0 + 8))
# cap cavity around the head, leaving the cap wall and a top plate
cav = cq.Workplane("XY").workplane(offset=z0 + 4).circle(v("cap_d") / 2 - v("cap_wall")).extrude(v("cap_h") - 8)
s = s.cut(cav).union(head).union(cq.Workplane("XY").workplane(offset=z0 - 1).circle(v("head_d") / 2).extrude(v("head_h") + 1))
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(z0 + v("head_h") - 4))
# a cross passage from the bore to the cavity, and radial orifices in the cap wall
s = s.cut(cq.Workplane("XY").workplane(offset=z0 + v("head_h") - 8).circle(v("bore") / 2).extrude(12))
zo = z0 + 4 + (v("cap_h") - 8) / 2
for k in range(int(v("n_orif"))):
    a = 360.0 * k / v("n_orif")
    s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("orif_d") / 2, v("cap_d") / 2 + 2, cq.Vector(0, 0, zo), cq.Vector(1, 0, 0))).rotate((0, 0, 0), (0, 0, 1), a))
SHAPE = s

part = Part(
    slug="wartsila-moss-inert-gas-system-nozzle", sources=S, dims=d,
    name="Nozzle with cap for an inert gas system (Wartsila Moss, LPBF)",
    catalog_id="wartsila-moss-inert-gas-system-nozzle",
    material="316L",
    process="LPBF (selective laser melting)",
    grade="D",
    grade_reason="DNV shows the nozzle and its cap in product images and states one dimension (a 0.375 mm ridge); no overall size is given, "
                 "so the nozzle is drawn at a typical gas-nozzle size.",
    plausible=["threaded stem, hex, head and a capped swirl head with eight radial orifices", "all diameters", "316L as the alloy (S1: stainless steel)"],
    pins_down=["LPBF stainless steel nozzle with a separate cap, for a vital component of an inert gas system, made by Wartsila Moss with DNV (S1)"],
    still_guessed=["every dimension", "orifice pattern", "whether the cap is printed on the nozzle or fitted"],
    min_wall=4.0, min_hole=2.5,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Gas-distributing nozzle in the inert gas system used on tankers to blanket cargo tanks with low-oxygen gas (S1).",
    method="A threaded stem, hex and head with a through bore, closed by a cap with a cavity and eight radial orifices. The shape is generic; "
           "the DNV images were not scaled and the only stated dimension is the 0.375 mm ridge, which is a print artifact, not drawn.",
    section_suggestion="the whole nozzle (40 mm across, about 90 mm tall) is too tall for FT-1; print its upper 15 mm (cap and head) on D40, or the whole at 0.15x",
    print_note="Print the cap-and-head half (about 40 mm across, 15 mm tall) full size on D40: it tests the 2.5 mm orifices and 4 mm walls.",
    notes="DNV's alt text calls it a fuel nozzle; the article calls it a component of an inert gas system.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
