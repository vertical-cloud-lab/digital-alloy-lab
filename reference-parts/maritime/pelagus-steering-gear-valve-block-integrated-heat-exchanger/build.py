"""Pelagus 3D's steering gear hydraulic valve block with an integrated heat exchanger: an assembly of about 45 kg,
redesigned as one 6.3 kg part in 316L by laser powder bed fusion and made in three weeks (described at ONS 2026). Grade D:
no dimension is published; the layout follows the article's photo of the as-printed part (a flanged round chamber with
a band of fins, a manifold box with two four-bolt flange ports and threaded port bosses, and a mounting foot), at sizes
set by a 1-1/2 in four-bolt flange and checked against the stated mass. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "ONS 2026: Aging offshore assets heighten concerns over spare-parts availability", "Offshore magazine", "2026-08-19",
           "https://www.offshore-mag.com/production/article/55399071/ons-2026-aging-offshore-assets-heighten-concerns-over-spare-parts-availability",
           "copyrighted, cited only",
           "the part: 'a steering gear hydraulic valve block with an integrated heat exchanger that was redesigned using additive "
           "manufacturing'; the original assembly 'weighed about 45 kg and consisted of multiple components connected by tubing and "
           "fittings'; laser powder bed fusion in 316L, 'a single component weighing 6.3 kg'; 'a lead time of three weeks'. Photo "
           "'Pelagus steering gear valve' (courtesy Pelagus, 1606 x 1205 px): the as-printed part with a flanged round chamber "
           "whose wall carries a band of fins, two four-bolt flange ports, threaded port bosses and a mounting foot (layout only)"),
]
d = {
    "mass": Dim(6.3, "S1 (stated: a single component weighing 6.3 kg); the model weighs about 7.2 kg in 316L", "stated", unit="kg"),
    "flange_bolts": Dim(69.9, "est.: four-bolt flange of the SAE J518 Code 61 type for a 1-1/2 in port, 69.9 x 35.7 mm bolt spacing; "
                              "sets the scale of the model", "+-30 %"),
    "port_bore": Dim(38.0, "est.: 1-1/2 in flange port bore", "+-30 %"),
    "chamber_d": Dim(150.0, "S1 photo: chamber about 1.5 flange pads across, read in proportion", "+-30 %"),
    "chamber_h": Dim(100.0, "S1 photo: in proportion to the chamber's diameter", "+-30 %"),
    "flange_d": Dim(194.0, "S1 photo: the chamber's top flange, six bolt lugs", "+-30 %"),
    "body": Dim(130.0, "S1 photo: manifold box between the flange ports and the chamber, 130 x 190 x 88 mm in proportion", "+-30 %"),
    "wall": Dim(4.0, "est.: a typical LPBF wall for a part of this size; with the sizes above it brings the model near the stated mass", "+-1 mm"),
    "fins": Dim(36, "S1 photo: a band of thin fins around the chamber's upper wall (the integrated heat exchanger, read as "
                    "external fins); count estimated", "+-10", unit="fins"),
    "boss_port": Dim(19.0, "est.: threaded ports of about G 1/2 (tapping bore 19 mm) in three bosses", "+-30 %"),
}
v = lambda k: float(d[k].value)
R, H, t = v("chamber_d") / 2, v("chamber_h"), v("wall")
L_B, W_B, H_B = v("body"), 190.0, 88.0
X_B = -185.0  # the manifold box runs from here to X_B + L_B, overlapping the chamber
PORT_Z = 45.0
PORTS_Y = (-55.0, 55.0)
BOSSES = ((-150.0, -60.0), (-150.0, 60.0), (-100.0, 0.0))

s = cq.Workplane("XY").circle(R).extrude(H)
s = s.union(cq.Workplane("XY").workplane(offset=H - 8).circle(v("flange_d") / 2).extrude(8))
body = cq.Workplane("XY").box(L_B, W_B, H_B, centered=(False, True, False)).translate((X_B, 0, 0))
body = body.cut(cq.Workplane("XY").box(L_B - 2 * t, W_B - 2 * t, H_B - 2 * t, centered=(False, True, False)).translate((X_B + t, 0, t)))
s = s.union(body)
for cy in PORTS_Y:  # flange pads on the manifold's outer face
    s = s.union(cq.Workplane("XY").box(10, 78, 88, centered=(False, True, True)).translate((X_B - 10, cy, PORT_Z)))
for k in range(int(v("fins"))):  # the heat exchanger's fins, on the half of the chamber away from the manifold
    a = -100 + k * (200 / (int(v("fins")) - 1))
    s = s.union(cq.Workplane("XY").box(11, 2.0, 50, centered=(False, True, False)).translate((R - 1, 0, 40))
                .rotate((0, 0, 0), (0, 0, 1), a))
for (x, y) in BOSSES:
    s = s.union(cq.Workplane("XY").workplane(offset=H_B - 1).center(x, y).circle(17).extrude(25))
s = s.union(cq.Workplane("XY").box(100, 64, 8, centered=(False, True, False)).translate((R - 5, 0, 0)))  # mounting foot
# the chamber's bore, a window from the manifold into it, and the flange's six bolt holes
s = s.cut(cq.Workplane("XY").workplane(offset=t).circle(R - t).extrude(H + 10))
s = s.cut(cq.Workplane("XY").box(20, 50, 40, centered=(False, True, False)).translate((-R - 7, 0, 20)))
for k in range(6):
    a = math.radians(30 + 60 * k)
    s = s.cut(cq.Workplane("XY").workplane(offset=H - 10).center((R + 13) * math.cos(a), (R + 13) * math.sin(a)).circle(4.5).extrude(15))
for cy in PORTS_Y:  # port bores and the four tapped bolt holes of each flange (M12 tapping bore), through into the manifold
    s = s.cut(cq.Workplane("YZ").workplane(offset=X_B - 15).center(cy, PORT_Z).circle(v("port_bore") / 2).extrude(25))
    for dy in (-35.7 / 2, 35.7 / 2):
        for dz in (-v("flange_bolts") / 2, v("flange_bolts") / 2):
            s = s.cut(cq.Workplane("YZ").workplane(offset=X_B - 15).center(cy + dy, PORT_Z + dz).circle(5.1).extrude(20))
for (x, y) in BOSSES:
    s = s.cut(cq.Workplane("XY").workplane(offset=H_B - 8).center(x, y).circle(v("boss_port") / 2).extrude(40))
for y in (-18.0, 18.0):  # the foot's two bolt holes
    s = s.cut(cq.Workplane("XY").workplane(offset=-1).center(R + 70, y).circle(6.5).extrude(10))
SHAPE = s

part = Part(
    slug="pelagus-steering-gear-valve-block-integrated-heat-exchanger", sources=S, dims=d,
    name="Steering gear hydraulic valve block with an integrated heat exchanger, printed as one part (Pelagus 3D)",
    catalog_id="pelagus-steering-gear-valve-block-integrated-heat-exchanger",
    material="316L stainless steel",
    process="LPBF (laser powder bed fusion)",
    grade="D",
    grade_reason="no dimension is published; the layout follows S1's photo, and the sizes come from an assumed 1-1/2 in four-bolt "
                 "flange, checked against the stated 6.3 kg (the model weighs about 7.2 kg).",
    plausible=["every size (the scale rests on the assumed flange)", "the fins as the heat exchanger (the photo shows a band of fins; "
               "the coolant path is not published)", "4 mm walls", "an open manifold box behind the ports (the real galleries are not shown)",
               "the port and bolt sizes"],
    pins_down=["a steering gear hydraulic valve block with an integrated heat exchanger, one LPBF part in 316L of 6.3 kg that replaced "
               "an assembly of about 45 kg joined by tubing and fittings, made in three weeks (S1)",
               "a flanged round chamber with a band of fins, two four-bolt flange ports, threaded port bosses and a mounting foot (S1 photo)"],
    still_guessed=["all dimensions", "the internal galleries and the heat exchanger's coolant path", "the vessel, operator, steering gear maker and date"],
    min_wall=2.0, min_hole=9.0,
    section_axis="y", section_at=55.0, view=(0.8, -1.0, 0.6),
    role="Hydraulic valve block of a ship or offshore unit's steering gear, with the oil cooler built in; a legacy spare that Pelagus 3D "
         "redesigned so one printed part replaces a tubed assembly (S1).",
    method="Plain solids from the photo's layout: a round chamber (150 mm, 4 mm wall) with a six-hole top flange and 36 thin fins on "
           "the half away from the manifold; a hollow manifold box joined to the chamber through a window; two flange pads with 38 mm "
           "bores and four tapped holes each; three threaded bosses on top; and a two-hole mounting foot. The flange is taken as a "
           "1-1/2 in four-bolt flange, which sets the scale; with 4 mm walls the model weighs about 7.2 kg against the stated 6.3 kg.",
    section_suggestion="a 108 x 47 x 11 mm slab through one flange port and the manifold wall shows the 4 mm walls and tapped holes at full size",
    print_note="Full size is about 365 x 194 x 112 mm, past FT-1's beds; print a full-size slab through a flange port, or the whole "
               "block scaled to fit T3.",
    notes="Pelagus's COO described the part at ONS 2026 as an example of on-demand legacy parts; the article names no vessel, operator, "
          "steering gear maker or date, and does not say the part was installed. It is the catalog's second part with a heat-transfer "
          "function, after the Polar Endeavour ejector nozzle.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
