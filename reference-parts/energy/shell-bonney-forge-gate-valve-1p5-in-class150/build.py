"""Shell / Bonney Forge 1.5 in Class 150 gate valve body, 316L (ASTM F3184 S31603), printed at Shell's Energy Transition
Campus Amsterdam, CE-marked via DNV (Oct 2023). Reconstruction for issue 578 (grade D, with standard-pinned flanges):
the sources give the size, class and alloy; face-to-face (ASME B16.10) and flange (ASME B16.5) sizes come from the
standards, the body, bonnet neck and cavity are a typical forged-pattern flanged gate valve body. Run through the
build wrapper only.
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
           "copyrighted, cited only", "Class 150 NPS 1-1/2 flange: OD 127 mm, bolt circle 98.6 mm, 4 holes of 15.9 mm (for 5/8 in studs), raised face 2 mm high, 73.2 mm diameter"),
]
d = {
    "ff": Dim(165.0, "S3 (ASME B16.10, NPS 1-1/2 Class 150 flanged gate valve)", "+-1.5"),
    "fl_od": Dim(127.0, "S4 (ASME B16.5 Class 150 NPS 1-1/2)", "+-0.5"),
    "fl_t": Dim(17.5, "S4 (B16.5 minimum thickness 15.9 mm plus casting allowance; est.)", "+-1.5"),
    "bolt_pcd": Dim(98.6, "S4 (stated: 3.88 in)", "+-0.3"),
    "bolt_n": Dim(4, "S4", "0", unit="count"),
    "bolt_dia": Dim(15.9, "S4 (5/8 in studs)", "+-0.3"),
    "rf_dia": Dim(73.2, "S4 (raised face, 2.88 in)", "+-0.3"),
    "rf_h": Dim(2.0, "S4 (Class 150 raised face 2 mm)", "+-0.1"),
    "bore": Dim(38.1, "S1 size 1.5 in; full-port bore (est.)", "+-2"),
    "body_r": Dim(33.0, "est.: typical gate valve body, wall about 9 mm on the cavity", "+-5"),
    "hub_r": Dim(39.0, "est.", "+-5"),
    "cavity_r": Dim(24.0, "est.: gate chamber", "+-4"),
    "neck_h": Dim(62.0, "est.: centerline to bonnet flange face", "+-10"),
    "bonnet_od": Dim(100.0, "est.", "+-10"),
    "bonnet_t": Dim(14.0, "est.", "+-3"),
    "stud_pcd": Dim(78.0, "est.: 4 x M10 bonnet studs", "+-6"),
    "seat_r": Dim(23.0, "est.: seat-ring pocket", "+-3"),
}
L, FO, FT = d["ff"].value, d["fl_od"].value / 2, d["fl_t"].value
RF, RFH, RB = d["rf_dia"].value / 2, d["rf_h"].value, d["bore"].value / 2
BR, HR, CR = d["body_r"].value, d["hub_r"].value, d["cavity_r"].value
NH, BO, BT = d["neck_h"].value, d["bonnet_od"].value / 2, d["bonnet_t"].value
xf = L / 2 - RFH  # flange back face reference: the flange face (without raised face)
prof = [(-xf - RFH, RB), (-xf - RFH, RF), (-xf, RF), (-xf, FO), (-xf + FT, FO), (-xf + FT, HR), (-xf + FT + 12, HR),
        (-20, BR), (20, BR), (xf - FT - 12, HR), (xf - FT, HR), (xf - FT, FO), (xf, FO), (xf, RF), (xf + RFH, RF),
        (xf + RFH, RB)]
body = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0))
neck = cq.Workplane("XY").circle(BR).extrude(NH)
bon = cq.Workplane("XY").workplane(offset=NH - BT).circle(BO).extrude(BT)
body = body.union(neck).union(bon)
# gate chamber and through bore
body = body.cut(cq.Workplane("XY").workplane(offset=-8).circle(CR).extrude(NH + 10))
body = body.cut(cq.Workplane("YZ").circle(RB).extrude(L + 10).translate((-L / 2 - 5, 0, 0)))
# seat-ring pockets either side of the gate
for sx in (-1, 1):
    body = body.cut(cq.Workplane("YZ").circle(d["seat_r"].value).extrude(4.0).translate((sx * (CR - 2) - (4.0 if sx < 0 else 0), 0, 0)))
# flange bolt holes (on 45 deg diagonals)
nb, pr, rb_ = int(d["bolt_n"].value), d["bolt_pcd"].value / 2, d["bolt_dia"].value / 2
hl = []
for sx in (-1, 1):
    for k in range(nb):
        a = math.radians(45 + 90 * k)
        hl.append(cq.Solid.makeCylinder(rb_, FT + 4, cq.Vector((xf - FT - 2) if sx > 0 else (-xf - 2), pr * math.cos(a), pr * math.sin(a)), cq.Vector(1, 0, 0)))
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(hl)))
# bonnet studs holes and stem bore
sp = d["stud_pcd"].value / 2
sh = [cq.Solid.makeCylinder(5.0, BT + 2, cq.Vector(sp * math.cos(math.radians(45 + 90 * k)), sp * math.sin(math.radians(45 + 90 * k)), NH - BT - 1)) for k in range(4)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(sh)))
body = body.cut(cq.Workplane("XY").workplane(offset=NH - BT - 1).circle(8.0).extrude(BT + 3))

part = Part(
    slug="shell-bonney-forge-gate-valve-1p5-in-class150",
    name="Shell / Bonney Forge 1.5 in Class 150 flanged gate valve body (316L, ASTM F3184 S31603, printed at Shell Amsterdam)",
    catalog_id="shell-bonney-forge-gate-valve-1p5-in-class150",
    material="316L",
    process="Metal AM (type not stated)",
    grade="D",
    grade_reason="S1 and S2 give only the valve's size (1.5 in), class (150), alloy (ASTM F3184 S31603 = 316L) and certification; no AM drawing exists in public. The end flanges and face-to-face length are pinned by ASME B16.5 and B16.10 (S3, S4), but the body, hubs, gate chamber, seat pockets and bonnet neck are a typical gate valve shape. The gate, stem and bonnet are not modeled.",
    sources=S,
    dims=d,
    plausible=["round body of 33 mm radius with 39 mm hubs", "gate chamber 48 mm across with a sump 8 mm below the bore, and 4 mm seat pockets", "round bonnet flange 100 mm with 4 stud holes and a 16 mm stem bore", "full 38.1 mm bore"],
    pins_down=["1.5 in, Class 150, 316L (ASTM F3184 S31603) gate valve printed at Shell's Energy Transition Campus Amsterdam, CE-marked with DNV in October 2023 (S1, S2)", "face-to-face 165 mm and the flange OD, bolt circle, bolt holes and raised face from ASME B16.10 and B16.5 (S3, S4)"],
    still_guessed=["body wall, hub shape and bonnet design", "seat ring and gate details", "whether the AM design departs from the forged shape"],
    min_wall=round(BR - CR, 1),
    min_hole=round(2 * 5.0, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, 0.6),
    role="Isolation valve for Shell's Rotterdam Energy and Chemicals Park: a CE-marked printed 316L gate valve, certified by DNV through a Particular Material Appraisal, a first route to printed pressure-retaining valve bodies (S1, S2).",
    method="""
1. S1 and S2 give size (1.5 in), Class 150 and 316L; ASME B16.10 gives 165 mm face-to-face and ASME B16.5 gives the 127 mm flange, 98.6 mm bolt circle, four 15.9 mm holes and the 73.2 mm raised face.
2. The body is a revolved profile (flange, hub, 33 mm barrel) with a vertical neck and bonnet flange, a gate chamber of 24 mm radius and a 38.1 mm bore.
3. Everything outside the standards is a typical proportion; the model is the body only.
""",
    section_suggestion="a 108 x 47 mm slab through the bore and one flange (11 mm thick) on T3 at full size; or the D40 circle around one flange bolt hole and the raised face",
    print_note="""
The valve body is 165 x 127 x 130 mm, larger than FT-1's beds. A full-size 11 mm slab through the bore (flange, hub, chamber wall)
fits T3: it carries 16 mm bolt holes and 9 mm walls, all well above FT-1's limits, so this is a shape-fidelity and 316L
benchmark rather than a resolution test.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
