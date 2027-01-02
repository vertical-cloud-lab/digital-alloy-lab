"""Shell / Bonney Forge 1.5 in Class 150 gate valve: printed 316L body and bonnet (ASTM F3184 S31603), made at Shell's
Energy Transition Campus Amsterdam, CE-marked via DNV (Oct 2023), in service at Rotterdam. Reconstruction for issue 578
(grade C): the flanges and face-to-face come from ASME B16.5 and B16.10, and the body, hubs, bonnet flange and bonnet are
measured from a published photo of two of the valves (S5), scaled from the 127 mm flange. The gate chamber, seats and
packing bore are plausible, and the yoke, gland, stem and handwheel are not drawn. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "DNV supports B.F.E. Bonney Forge on the CE marking for a pressure vessel printed with AM technology by Shell",
           "DNV", "2023-10-05",
           "https://www.dnv.com/news/2023/dnv-supports-b-f-e-bonney-forge-on-the-ce-marking-for-a-pressure-vessel-printed-with-am-technology-by-shell-247845/",
           "copyrighted, cited only", "1.5 in, Class 150 gate valve, ASTM F3184 S31603 (316L), CE marking under PED 2014/68/EU via a DNV Particular Material Appraisal"),
    Source("S2", "Certification for Shell's gate valve expected to boost use of AM for pressure components in the energy sector",
           "Metal AM magazine", "2023",
           "https://www.metal-am.com/certification-for-shells-gate-valve-expected-to-boost-use-of-additive-manufacturing-for-pressure-components-in-energy-sector/",
           "copyrighted, cited only", "printed at Shell's Energy Transition Campus Amsterdam for the Rotterdam park"),
    Source("S3", "ASME B16.10, Face-to-Face and End-to-End Dimensions of Valves (as tabulated by Wermac, NSW Valve and Xintai)",
           "ASME", "2022", "https://www.wermac.org/valves/dim_valves_ff.html", "copyrighted, cited only",
           "flanged Class 150 gate valve NPS 1-1/2 face-to-face 165 mm (NPS 2: 178 mm)"),
    Source("S4", "ASME B16.5, Pipe Flanges and Flanged Fittings (NPS 1/2 through NPS 24)", "ASME", "2020",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only", "Class 150 NPS 1-1/2 flange: OD 127 mm, bolt circle 98.6 mm, 4 holes of 15.9 mm (for 5/8 in studs), raised face 1.6 mm (0.06 in) high, 73.2 mm diameter"),
    Source("S5", "AM Demand Signals: What A Ball Valve from Shell & Bonney Forge Says About 3DP in the Oil & Gas Industry",
           "3DPrint.com", "2025-12-02",
           "https://3dprint.com/322157/am-demand-signals-what-a-ball-valve-from-shell-bonney-forge-says-about-3dp-in-the-oil-gas-industry/",
           "copyrighted, cited only (the photo is credited to DNV via LinkedIn; measured, not copied)",
           "photo of two printed gate valves (body marked F3184 S31603 OT22-22-0355 and BONNEY FORGE 1 1/2-150, bonnet flange "
           "marked OT22-22-0355): measured by us with the 127 mm flange as the scale; the gate valve had been in service for "
           "about a year"),
]
d = {
    "ff": Dim(165.0, "S3 (ASME B16.10, NPS 1-1/2 Class 150 flanged gate valve)", "+-1.5"),
    "fl_od": Dim(127.0, "S4 (ASME B16.5 Class 150 NPS 1-1/2); also the scale for S5's photo", "+-0.5"),
    "fl_t": Dim(17.0, "S5 photo, measured from the flange rim (B16.5 minimum 15.9 mm)", "+-2"),
    "bolt_pcd": Dim(98.6, "S4 (stated: 3.88 in)", "+-0.3"),
    "bolt_n": Dim(4, "S4; four holes show in S5", "0", unit="count"),
    "bolt_dia": Dim(15.9, "S4 (5/8 in studs)", "+-0.3"),
    "rf_dia": Dim(73.2, "S4 (raised face, 2.88 in)", "+-0.3"),
    "rf_h": Dim(1.6, "S4 (Class 150 raised face 0.06 in)", "+-0.1"),
    "bore": Dim(38.1, "S1 size 1.5 in; full-port bore (est.)", "+-2"),
    "hub_d": Dim(51.0, "S5 photo, measured: run hubs about 101 px at 0.50 mm/px", "+-4"),
    "body_d": Dim(60.0, "S5 photo, measured: vertical body 119 px", "+-4"),
    "body_bottom": Dim(38.0, "S5 photo, measured: rounded body bottom below the bore axis", "+-4"),
    "bflange_w": Dim(64.0, "S5 photo, measured: the square body and bonnet flanges show 87 mm across seen at about 40 "
                    "deg", "+-6"),
    "bflange_z": Dim(55.0, "S5 photo, measured: underside of the body flange above the bore axis", "+-5"),
    "joint_z": Dim(72.0, "S5 photo, measured: body-bonnet joint, the middle of the 35 mm flange pair", "+-5"),
    "bonnet_top": Dim(112.0, "S5 photo, measured: top of the bonnet below the gland", "+-6"),
    "bonnet_neck_d": Dim(46.0, "S5 photo, rough: bonnet barrel between the flange and the gland", "+-6"),
    "stud_n": Dim(4, "S5 photo: four corner studs with nuts", "0", unit="count"),
    "stud_sq": Dim(46.0, "est.: stud square for 4 x M12 corner studs", "+-6"),
    "handwheel": Dim(146.0, "S5 photo, measured (not modeled)", "+-8"),
    "stem_top": Dim(217.0, "S5 photo, measured: top of the stem nut above the bore axis (not modeled)", "+-10"),
    "cavity_w": Dim(26.0, "plausible: gate chamber width along the run", "+-6"),
    "cavity_l": Dim(44.0, "plausible: gate chamber length across the run", "+-6"),
    "stem_bore": Dim(16.0, "plausible", "+-3"),
    "packing_d": Dim(26.0, "plausible: packing chamber at the bonnet top", "+-4"),
}
L, FO, FT = d["ff"].value / 2, d["fl_od"].value / 2, d["fl_t"].value
RF, RFH, RB = d["rf_dia"].value / 2, d["rf_h"].value, d["bore"].value / 2
HD, BD, BB = d["hub_d"].value / 2, d["body_d"].value / 2, d["body_bottom"].value
W, Z1, ZJ, ZT = d["bflange_w"].value, d["bflange_z"].value, d["joint_z"].value, d["bonnet_top"].value
ND, SQ = d["bonnet_neck_d"].value / 2, d["stud_sq"].value / 2
CW, CL, SB, PK = d["cavity_w"].value, d["cavity_l"].value, d["stem_bore"].value / 2, d["packing_d"].value / 2
V = cq.Vector
xf = L - RFH                     # flange face without the raised face
prof = [(-L, RB), (-L, RF), (-xf, RF), (-xf, FO), (-xf + FT, FO), (-xf + FT, HD), (xf - FT, HD), (xf - FT, FO),
        (xf, FO), (xf, RF), (L, RF), (L, RB)]
run = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0))
barrel = cq.Workplane("XY").workplane(offset=-BB).circle(BD).extrude(Z1 + 1.0 + BB).edges("<Z").fillet(12.0)
bfl = cq.Workplane("XY").workplane(offset=Z1).rect(W, W).extrude(ZJ - Z1).edges("|Z").fillet(6.0)
body = run.union(barrel).union(bfl)
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(6.5, ZJ - Z1 + 2, V(sx * SQ, sy * SQ, Z1 - 1))))
for k in range(4):  # end-flange bolt holes, straddling the vertical plane as B16.5 places them
    a = math.radians(45 + 90 * k)
    y, z = d["bolt_pcd"].value / 2 * math.cos(a), d["bolt_pcd"].value / 2 * math.sin(a)
    for sx in (-1, 1):
        body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(d["bolt_dia"].value / 2, FT + RFH + 2,
                                                                  V(sx * (L + 1), y, z), V(-sx, 0, 0))))
chamber = cq.Workplane("XY").workplane(offset=-BB + 9.0).rect(CW, CL).extrude(ZJ + BB - 9.0 + 1.0).edges("|Z").fillet(CW / 2 - 0.5)
bore = cq.Workplane().add(cq.Solid.makeCylinder(RB, 2 * L + 2, V(-L - 1, 0, 0), V(1, 0, 0)))
body = body.cut(chamber).cut(bore)
bonnet = cq.Workplane("XY").workplane(offset=ZJ).rect(W, W).extrude(ZJ - Z1).edges("|Z").fillet(6.0)
bonnet = bonnet.union(cq.Workplane("XY").workplane(offset=2 * ZJ - Z1 - 0.5).circle(ND).extrude(ZT - (2 * ZJ - Z1) + 0.5))
for sx in (-1, 1):
    for sy in (-1, 1):
        bonnet = bonnet.cut(cq.Workplane().add(cq.Solid.makeCylinder(6.5, ZJ - Z1 + 2, V(sx * SQ, sy * SQ, ZJ - 1))))
bonnet = bonnet.cut(cq.Workplane("XY").workplane(offset=ZJ - 1).rect(CW, CL).extrude(13.0).edges("|Z").fillet(CW / 2 - 0.5))
bonnet = bonnet.cut(cq.Workplane().add(cq.Solid.makeCylinder(SB, ZT - ZJ + 2, V(0, 0, ZJ))))
bonnet = bonnet.cut(cq.Workplane().add(cq.Solid.makeCylinder(PK, 22.0, V(0, 0, ZT - 21.0))))
valve = cq.Compound.makeCompound([body.val(), bonnet.val()])

part = Part(
    slug="shell-bonney-forge-gate-valve-1p5-in-class150",
    name="Shell / Bonney Forge 1.5 in Class 150 gate valve, printed body and bonnet (316L, ASTM F3184 S31603)",
    catalog_id="shell-bonney-forge-gate-valve-1p5-in-class150",
    material="316L",
    process="Metal AM (type not stated)",
    grade="C",
    grade_reason="The end flanges and face-to-face are pinned by ASME B16.5 and B16.10 (S3, S4); the body, hubs, square "
                 "body and bonnet flanges and the bonnet are measured from a published photo of two of the valves (S5), "
                 "scaled from the 127 mm flange (about +-10 %, since the view is oblique). The gate chamber, seats and "
                 "packing bore are plausible; the yoke, gland, stem and handwheel are not drawn.",
    sources=S,
    dims=d,
    plausible=["gate chamber 26 x 44 mm, without seat pockets or wedge guides", "16 mm stem bore and a 26 mm packing "
               "chamber at the bonnet top", "corner studs on a 46 mm square", "full 38.1 mm bore", "body and bonnet as two "
               "solids meeting at the gasket face (no gasket groove)"],
    pins_down=["1.5 in, Class 150, 316L (ASTM F3184 S31603) gate valve printed at Shell's Energy Transition Campus "
               "Amsterdam, CE-marked with DNV in October 2023 (S1, S2); in service for about a year by late 2025 (S5)",
               "face-to-face 165 mm; flange OD 127 mm, 98.6 mm bolt circle, four 15.9 mm holes, 73.2 x 1.6 mm raised face "
               "(S3, S4)", "body and bonnet flange both carry the serial OT22-22-0355; 51 mm hubs, 60 mm vertical body, "
               "64 mm square flanges, bonnet top about 112 mm above the bore axis (S5, measured)"],
    still_guessed=["internal shape: gate chamber, seats, wedge guides", "wall thicknesses", "the exact square-flange size "
                   "and stud pattern"],
    min_wall=round(BD - CW / 2, 1),
    min_hole=round(2 * SB, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, 0.6),
    role="Isolation valve for Shell's Rotterdam Energy and Chemicals Park: a CE-marked printed 316L gate valve, certified "
         "by DNV through a Particular Material Appraisal, a first route to printed pressure-retaining valve bodies "
         "(S1, S2). It had about a year of service by late 2025 (S5).",
    method="""
1. S1 and S2 give size (1.5 in), Class 150 and 316L; ASME B16.10 gives 165 mm face-to-face and ASME B16.5 the 127 mm
   flange, 98.6 mm bolt circle, four 15.9 mm holes and the 73.2 x 1.6 mm raised face.
2. S5 shows two of the valves; with the flange's 127 mm as the scale (0.50 mm/px), the run hubs are about 51 mm across,
   the vertical body 60 mm with a rounded bottom 38 mm below the bore axis, the square body and bonnet flanges about
   64 mm with four corner studs, the joint 72 mm and the bonnet top 112 mm above the axis. The view is oblique, so these
   carry about +-10 %.
3. Body and bonnet are modeled as two solids; inside, a 26 x 44 mm gate chamber, the 38.1 mm bore, a 16 mm stem bore
   and a 26 mm packing chamber are plausible. The yoke, gland, stem and handwheel (146 mm, measured) are not printed
   parts in the sources and are not drawn.
""",
    section_suggestion="a 108 x 47 x 11 mm slab through the bore along the run, full size on the T3 plate: one flange "
                       "with its raised face, the hub, the bore and the chamber wall",
    print_note="""
The valve (165 x 127 x 150 mm) is larger than FT-1's beds. An 11 mm slab through the bore along the run fits T3 at full
size for one flange, its hub and the chamber wall: 16 mm bolt holes and 6-11 mm walls, well above FT-1's limits, so it
is a shape and 316L benchmark rather than a resolution test.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(valve), HERE, tol=0.05, angtol=0.2)
