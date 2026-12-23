"""J-2X gas generator (GG) hot-gas discharge duct, DMLS Inconel 625 (NASA MSFC / Pratt & Whitney Rocketdyne,
Morris Technologies, hot-fired June 2011). Reconstruction for issue 430: a 180 deg return bend of about 4 in tube
with a 1-D bend radius and two welded flanges. Every number is a Dim with its source; run with the CadQuery env:
python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
PX = 101.6 / 215  # mm per pixel in S1 Fig. 4 (784 px CT slice): the tube is 215 px across, taken as the 4 in OD
S = [
    Source("S1", "Using Innovative Technologies for Manufacturing Rocket Engine Hardware (JANNAF, Dec. 2011)",
           "NASA Marshall Space Flight Center (Betts, Eddleman, Reynolds) and ERC Inc. (Hardin)", "2011-12",
           "https://ntrs.nasa.gov/citations/20120002904",
           "US government work, NTRS PUBLIC_USE_PERMITTED; Distribution Statement A",
           "p. 4: 'approximately 4-inch diameter', thicker wall, 1-D bend radius, heritage duct welded from three "
           "60 deg sections; Fig. 1 photo (flanges, bolt pattern, weld necks); Fig. 4 CT slice through the bend "
           "plane (wall, bend radius, leg length); Fig. 5 white-light scan vs CAD; p. 6 wall tolerance; p. 7 proof"),
]
d = {
    "tube_od": Dim(4.0 * IN, "S1 p. 4, 'approximately 4-inch diameter' (read as the OD)", "+-0.25 in",
                   note="sets the scale of S1 Fig. 4: 215 px = 101.6 mm, 0.473 mm/px"),
    "wall": Dim(6.5 * PX, "S1 Fig. 4 CT slice, wall 6-7 px against the 215 px tube", "+-1.0 mm",
                note="S1 p. 6: drawing tolerance +-0.005 in, as built +0.012/-0.010 in; nominal not stated"),
    "bend_radius": Dim(4.0 * IN, "S1 p. 4, '1-D bend radius' (stated); S1 Fig. 4 gives R/OD = 219/215 px = 1.02",
                       "+-3 mm"),
    "bend_angle": Dim(180.0, "S1 p. 4, heritage duct welded from three 60 deg sections; Figs. 1, 4 and 5 show a U",
                      "+-2 deg", unit="deg"),
    "leg_len": Dim(208 * PX, "S1 Fig. 4, flange face to the start of the bend, 208 px", "+-8 mm"),
    "flange_od": Dim(197.0, "S1 Fig. 1, flange OD 1.96 x the tube OD; the two flanges nearly touch (gap ~0.3 in)",
                     "+-8 mm"),
    "flange_thk": Dim(30.0, "S1 Fig. 4, flange rim 60 px (28 mm); S1 Fig. 1 suggests ~35 mm", "+-5 mm"),
    "hub_len": Dim(65 * PX, "S1 Fig. 4, thick-walled weld neck between the flange and the weld, 65 px", "+-8 mm"),
    "hub_base_dia": Dim(127.0, "S1 Fig. 1, hub about 0.65 x the flange OD where it meets the flange", "+-10 mm"),
    "bolt_count": Dim(20, "S1 Figs. 1 and 5, 10-11 holes on the visible half of each flange", "+-2", unit="count"),
    "bolt_circle": Dim(172.0, "S1 Fig. 1, hole circle about 0.87 x the flange OD", "+-8 mm"),
    "bolt_hole": Dim(0.469 * IN, "est.: clearance for 7/16 in bolts", "+-2 mm"),
    "spotface_dia": Dim(20.0, "S1 Fig. 1, spot faces about 0.1 x the flange OD", "+-3 mm"),
    "spotface_depth": Dim(2.0, "est.: shallow spot face", "+-1 mm"),
}
OD, T, R = d["tube_od"].value, d["wall"].value, d["bend_radius"].value
ro, ri = OD / 2, OD / 2 - T
LL = d["leg_len"].value
FO, FT = d["flange_od"].value, d["flange_thk"].value
HL, HB = d["hub_len"].value, d["hub_base_dia"].value
NB, BC, BH = int(d["bolt_count"].value), d["bolt_circle"].value, d["bolt_hole"].value
SFD, SFH = d["spotface_dia"].value, d["spotface_depth"].value
ANG = d["bend_angle"].value


def bend(r):
    """Solid torus segment of tube radius r: the leg at x = +R (top at z = LL) swept over the top to x = -R."""
    face = cq.Face.makeFromWires(cq.Wire.makeCircle(r, cq.Vector(R, 0, LL), cq.Vector(0, 0, 1)))
    return cq.Solid.revolve(face, ANG, cq.Vector(0, 0, LL), cq.Vector(0, -1, LL))


def flange():
    """Weld-neck flange: mating face at z = 0, spot-faced bolt holes on the back face, conical hub up to the weld."""
    f = cq.Workplane("XY").circle(FO / 2).extrude(FT)
    f = f.union(cq.Workplane("XY").add(cq.Solid.makeCone(HB / 2, ro, HL, cq.Vector(0, 0, FT), cq.Vector(0, 0, 1))))
    f = f.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(BC / 2, 9.0, 360, NB).circle(BH / 2).extrude(FT + 2))
    f = f.cut(cq.Workplane("XY").workplane(offset=FT - SFH).polarArray(BC / 2, 9.0, 360, NB)
              .circle(SFD / 2).extrude(SFH + 1))
    return f


outer = cq.Workplane("XY").add(bend(ro))
for x in (R, -R):
    outer = outer.union(cq.Workplane("XY").center(x, 0).circle(ro).extrude(LL))
    outer = outer.union(flange().translate((x, 0, 0)))
duct = outer
for x in (R, -R):
    duct = duct.cut(cq.Workplane("XY").workplane(offset=-1).center(x, 0).circle(ri).extrude(LL + 1))
duct = duct.cut(cq.Workplane("XY").add(bend(ri)))

part = Part(
    slug="nasa-j2x-gg-discharge-duct-dmls",
    name="J-2X gas generator discharge duct, DMLS Inconel 625 (NASA MSFC / PWR, hot-fired 2011)",
    catalog_id="nasa-j2x-gg-discharge-duct-dmls",
    material="IN625",
    process="LPBF (DMLS, EOS) for the bent duct; flanges welded on by PWR",
    grade="C",
    grade_reason="the tube diameter (about 4 in), the 1-D bend radius and the 180 deg turn are stated in S1; the wall, "
                 "leg length and flange geometry are scaled from S1's CT slice (Fig. 4) and photo (Fig. 1) using the "
                 "4 in diameter, so +-5-10 %.",
    sources=S,
    dims=d,
    plausible=["the conical weld-neck hub shape and the spot faces on the flange back face (Fig. 1 shows a flared hub "
               "and recessed bolt seats; sizes are scaled, the profile is simplified)",
               "7/16 in bolts (hole size not visible); the flange mating face drawn flat with no seal groove or "
               "raised face (the face is not shown)"],
    pins_down=["topology: one DMLS 180 deg return bend with two short straight legs, each welded to a bolted flange "
               "(S1 Figs. 1, 4, 5)",
               f"tube OD about {OD / IN:.1f} in with a 1-D centerline bend radius, so the legs sit {2 * R:.0f} mm apart "
               "and the two flanges nearly touch (S1 p. 4 and Fig. 1)",
               f"wall about {T:.1f} mm, uniform round the bend (S1 Fig. 4; S1 notes DMLS gave the uniform wall that "
               "tube bending could not)"],
    still_guessed=["whether 'approximately 4-inch diameter' is the OD or the ID (taken as the OD)",
                   "flange OD, thickness, bolt count and bolt circle (+-5-10 %, from the photo)",
                   "the exact weld location between the DMLS section and the flange neck"],
    min_wall=round(T, 2),
    min_hole=round(BH, 2),
    section_axis="y",
    view=(0.55, -1.0, 0.45),
    role="Hot-gas duct of the J-2X upper-stage engine's gas generator (LOX/LH2), carrying gas-generator exhaust "
         "toward the turbines; the WHGG (workhorse gas generator) test article is a 180 deg return bend with a 1-D "
         "bend radius, shortened after a 2009 combustion-stability finding. The heritage duct was welded from three "
         "bent 60 deg sections; Morris Technologies printed this one in Inconel 625 on EOS DMLS machines, PWR welded "
         "the flanges on, and MSFC hot-fired it seven times for 537 s at Test Stand 116 in June 2011 (S1).",
    method="""
1. S1 p. 4 states the duct is about 4 in in diameter with a 1-D bend radius, and that the heritage duct is three
   welded 60 deg sections: a 180 deg return bend, as S1 Figs. 1, 4 and 5 show.
2. S1 Fig. 4 is a CT slice through the bend plane (784 px). Taking the tube's 215 px width as the 4 in OD gives
   0.473 mm/px. Read off it: the wall (6-7 px, 3.1 mm), the leg centerlines 438 px apart (R/OD = 1.02, confirming
   the 1-D radius), the flange face to the start of the bend (208 px, 98 mm), the flange rim (60 px, 28 mm) and the
   thick-walled weld neck (65 px, 31 mm).
3. S1 Fig. 1 (photo, near side-on) gives the flange OD as 1.96 x the tube OD (the two flanges nearly touch), the
   hub base about 0.65 x the flange OD, about 20 spot-faced bolt holes per flange on a circle about 0.87 x the
   flange OD.
4. The bolt size (7/16 in) and the spot-face depth are estimates; the weld bead is not drawn.
""",
    section_suggestion="a full-size 11 mm-tall quarter ring of the 101.6 mm OD x 3.1 mm wall tube (72 mm chord) on the T3 plate",
    print_note="""
The duct is about 400 x 197 x 251 mm over the flanges, far too big for any FT-1 bed (best whole-part scale 0.076,
on the D40 plate). Useful prints:
- **Wall coupon, full size:** an 11 mm-tall quarter ring of the 101.6 mm OD x 3.1 mm wall tube on the T3 plate,
  standing on its edge so the wall builds vertically; check wall thickness against S1's +-0.005 in drawing
  tolerance (S1 measured +0.012/-0.010 in on the real duct).
- **The whole duct at 0.076x** (30 mm across) on the D40 plate is only a shape check; the wall would be 0.23 mm,
  near or below FT-1's resolution.
Inconel 625 is not an FT-1 alloy yet; 316L or AlSi10Mg stand in for geometry checks.
""",
    images=[("ref-ntrs-20120002904-fig1.jpg", "S1", "US government work, public use permitted (NTRS); Distribution A",
             "S1 Fig. 1, the DMLS duct as received at MSFC with both flanges welded on (downsized to 1200 px)")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(duct.val()), HERE, tol=0.08, angtol=0.25)
