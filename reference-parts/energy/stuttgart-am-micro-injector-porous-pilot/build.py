"""University of Stuttgart AM micro-tube fuel injector (I_mt,d) for its piloted-jet burner, IN718 LPBF (TruPrint 1000).
Reconstruction for issue 578 (grade B): the paper (S1, CC BY 4.0) states the 19 micro-tubes (0.8 / 0.4 mm), the 342
crossflow holes of 250 um over the last 2.0 mm of the tubes, the tip diameter (6.0 mm or just below), the 2 mm feed bore,
three centering winglets and an 85 mm overall length for the sibling crown injector; the bundle length, stem, winglets
and hex are scaled from S1's photos against that 85 mm label. The burner's separate porous pilot plate (no dimensions
in S1) and the porous-cap variant are not modeled. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "AM enabled injection systems for enhanced fuel flexibility", "E3S Web of Conferences 663:01012 (IGTC 2025, "
           "University of Stuttgart)", "2025", "https://doi.org/10.1051/e3sconf/202566301012", "CC BY 4.0",
           "sec. 3.4 and Table 4: injector I_mt,d of 19 micro-tubes, OD 800 um / ID 400 um, tip OD 6.0 mm or just below, "
           "342 jet-in-crossflow holes of 250 um over 2.0 mm of each tube, fed by a 2 mm bore; I_mt,s the same with porous "
           "caps (porosity 0.32); crown injector I_cr of 6 curved 1.2 / 0.8 mm tubes, 85 mm overall (Fig. 3d label); three "
           "centering winglets, compression-fitting mount (sec. 3.1); 6 mm combustor nozzle with a separate AM IN718 porous "
           "pilot plate (no dimensions); LPBF on a TruPrint 1000, 75 W, 1,000 mm/s, 20 um layers, 30 um spot (Tables 2-3)"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "tubes": Dim(19, "S1 sec. 3.4 (stated)", "0", unit="count"),
    "tube_od": Dim(0.8, "S1 sec. 3.4 (stated)", "+-0.05"),
    "tube_id": Dim(0.4, "S1 sec. 3.4 (stated)", "+-0.05"),
    "holes": Dim(342, "S1 Table 4 (stated; 18 per tube, derived)", "0", unit="count"),
    "hole_d": Dim(0.25, "S1 sec. 3.4 (stated)", "+-0.03"),
    "inj_len": Dim(2.0, "S1 sec. 3.4 (stated: the injection extends over 2.0 mm of each tube)", "+-0.2"),
    "feed_bore": Dim(2.0, "S1 sec. 3.4 (stated: a 2 mm inner diameter feed tube)", "+-0.1"),
    "bundle_od": Dim(5.6, "S1 sec. 3.4 ('of, or just below, 6.0 mm at the tip'); Fig. 3c measures 5.65 mm against the 85 mm "
                          "label; a 1 + 6 + 12 hexagonal bundle at 1.2 mm pitch gives 5.6 mm", "+-0.3"),
    "tube_pitch": Dim(1.2, "plausible: hexagonal 1 + 6 + 12 layout (not stated)", "+-0.1"),
    "bundle_len": Dim(11.6, "S1 Fig. 3c (measured, scaled from Fig. 3d's 85 mm label at 7.44 px/mm, +-5 %)", "+-0.6"),
    "taper_len": Dim(4.0, "S1 Fig. 3c (measured: where the tubes merge into the stem)", "+-0.5"),
    "stem_od": Dim(3.2, "S1 Fig. 3c-d (measured, +-0.3; the reference pipe is 2.0 / 3.0 mm)", "+-0.3"),
    "length": Dim(87.0, "S1 Fig. 3c (measured tip to hex bottom; the crown injector's labeled length is 85 mm)", "+-4"),
    "wing_len": Dim(12.0, "S1 Fig. 3c (measured; three winglets, stated, sec. 3.1)", "+-1"),
    "wing_from_tip": Dim(36.5, "S1 Fig. 3c (measured: winglets start 36.5 mm below the tip)", "+-2"),
    "wing_r": Dim(3.0, "S1 Fig. 3c (silhouette 5.4 mm for three winglets: a tip circle of about 6 mm, the nozzle bore)", "+-0.3"),
    "wing_t": Dim(0.5, "est.: winglet thickness", "+-0.2"),
    "hex_af": Dim(9.5, "S1 Fig. 3c-d (measured 10.8 mm as seen, across corners or flats not known)", "+-1"),
    "hex_h": Dim(11.0, "S1 Fig. 3c-d (measured 10-11.6 mm)", "+-1"),
    "collar_od": Dim(7.8, "S1 Fig. 3d (measured cone between the stem and the hex)", "+-0.5"),
}
L, rs, rb = d["length"].value, d["stem_od"].value / 2, d["feed_bore"].value / 2
zt0 = L - d["bundle_len"].value  # tube bases
zc0 = zt0 - d["taper_len"].value  # start of the taper
hh = d["hex_h"].value
p = d["tube_pitch"].value
pos = [(0.0, 0.0)] + [(p * math.cos(math.radians(60 * k)), p * math.sin(math.radians(60 * k))) for k in range(6)] + \
      [(2 * p * math.cos(math.radians(60 * k)), 2 * p * math.sin(math.radians(60 * k))) for k in range(6)] + \
      [(math.sqrt(3) * p * math.cos(math.radians(60 * k + 30)), math.sqrt(3) * p * math.sin(math.radians(60 * k + 30))) for k in range(6)]
Rb = d["bundle_od"].value / 2
body = cq.Workplane("XY").polygon(6, d["hex_af"].value / math.cos(math.radians(30))).extrude(hh)
body = body.union(cq.Workplane("XY").workplane(offset=hh).circle(d["collar_od"].value / 2).workplane(offset=3.0).circle(rs).loft())
body = body.union(cq.Workplane("XY").workplane(offset=hh + 2.9).circle(rs).extrude(zc0 - hh - 2.8))
body = body.union(cq.Workplane("XY").workplane(offset=zc0).circle(rs).workplane(offset=d["taper_len"].value).circle(Rb - 0.4).loft())
zw0 = L - d["wing_from_tip"].value - d["wing_len"].value
for k in range(3):
    w = cq.Workplane("XY").box(d["wing_r"].value - rs + 0.3, d["wing_t"].value, d["wing_len"].value, centered=(False, True, False)) \
        .translate((rs - 0.3, 0, zw0)).rotate((0, 0, 0), (0, 0, 1), 120 * k)
    body = body.union(w)
tubes = [cq.Solid.makeCylinder(d["tube_od"].value / 2, d["bundle_len"].value + 0.3, cq.Vector(x, y, zt0 - 0.3)) for x, y in pos]
body = cq.Workplane().add(body.val().fuse(*tubes).clean())
# feed bore and plenum, then a 0.4 mm passage into each tube and the tube bores, capped 0.2 mm at the tip
body = body.cut(cq.Workplane("XY").workplane(offset=-1.0).circle(rb).extrude(zc0 + 1.6))
body = body.cut(cq.Workplane("XY").workplane(offset=zc0 + 0.6).circle(Rb - 1.1).extrude(1.2))
bores = [cq.Solid.makeCylinder(d["tube_id"].value / 2, L - 0.2 - (zc0 + 1.5), cq.Vector(x, y, zc0 + 1.5)) for x, y in pos]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(bores)))
# 18 holes of 250 um per tube: three rings of six over the last 2 mm, each ring turned 20 degrees
hl = []
for x, y in pos:
    one = []
    for j, z in enumerate((L - 0.5, L - 1.1, L - 1.7)):
        for k in range(6):
            a = math.radians(60 * k + 20 * j)
            c, s = math.cos(a), math.sin(a)
            one.append(cq.Solid.makeCylinder(d["hole_d"].value / 2, 0.35, cq.Vector(x + 0.12 * c, y + 0.12 * s, z), cq.Vector(c, s, 0)))
    # a tube's holes overlap near its bore, so they are fused into one tool per tube (overlapping solids in one compound
    # are not a valid boolean argument); the 19 tools are apart
    hl.append(one[0].fuse(*one[1:]).clean())
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(hl)))

part = Part(
    slug="stuttgart-am-micro-injector-porous-pilot",
    name="University of Stuttgart AM micro-tube fuel injector (19 tubes of 0.8 / 0.4 mm, 342 holes of 250 um), IN718 LPBF",
    catalog_id="stuttgart-am-micro-injector-porous-pilot",
    material="IN718",
    process="LPBF (TruPrint 1000, 75 W, 20 um layers, 30 um spot)",
    grade="B",
    grade_reason="S1 (CC BY) states the 19 micro-tubes and their 0.8 / 0.4 mm size, the 342 holes of 250 um over the last "
                 "2.0 mm, the tip diameter, the 2 mm feed bore and three winglets. The bundle and taper lengths, stem, "
                 "winglet size and position, hex and overall length are scaled from S1's photos against its labeled 85 mm "
                 "(+-5 %), and the tube layout and hole pattern are plausible.",
    sources=S,
    dims=d,
    plausible=["a hexagonal 1 + 6 + 12 tube bundle at 1.2 mm pitch", "each tube's 18 holes as three rings of six, "
               "capped tips", "a plenum and 0.4 mm passages where the 2 mm bore splits into the tubes",
               "0.5 mm winglets; the hex printed with the injector (S1 mounts it with a compression fitting)"],
    pins_down=["19 micro-tubes, 0.8 mm OD and 0.4 mm ID; 342 jet-in-crossflow holes of 250 um over 2.0 mm (S1)",
               "tip 6.0 mm or just below, fed by a 2 mm bore; three centering winglets (S1)",
               "IN718 on a TruPrint 1000: 75 W, 1,000 mm/s, 20 um layers, 30 um spot (S1)",
               "the 400 um channels and 200 um pores in the record are the tube bores and the porous caps of the sibling "
               "I_mt,s (porosity 0.32); the porous pilot is a separate plate around the 6 mm nozzle with no stated size (S1)"],
    still_guessed=["tube layout and hole pattern", "the internal split from the bore into the tubes", "winglet thickness",
                   "whether the hex is part of the print"],
    min_wall=round((d["tube_od"].value - d["tube_id"].value) / 2, 2),
    min_hole=d["hole_d"].value,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, 0.7),
    role="Fuel injector for a fuel-flexible (hydrogen and ammonia) gas-turbine burner rig: 19 printed micro-tubes spread the "
         "fuel through 342 tiny crossflow jets at the nozzle exit, a geometry only LPBF can make at this size (S1).",
    method="""
1. S1 (sec. 3.4, Table 4) states the injector: 19 micro-tubes of 0.8 / 0.4 mm, a tip of 6.0 mm or just below, a 2 mm feed
   bore, and 342 holes of 250 um over the last 2.0 mm of the tubes (18 per tube); three winglets center it (sec. 3.1).
2. S1's photos (Fig. 3c-d) are scaled by the crown injector's labeled 85 mm: the tube bundle is 5.65 mm across and 11.6 mm
   long, merging over 4 mm into a 3.2 mm stem; the winglets are 12 mm long, 36.5 mm below the tip, on a 6 mm circle; a
   hex about 11 mm across and tall sits at the base, 87 mm from the tip.
3. The tubes are laid out 1 + 6 + 12 on a 1.2 mm hexagonal pitch (5.6 mm bundle). The bore ends in a plenum under the
   taper, with a 0.4 mm passage up into each tube; each tube's 18 holes are three rings of six, and its tip is capped.
   The burner's porous pilot plate is a separate part with no stated size and is not modeled.
""",
    section_suggestion="the top 15 mm of the injector (the 19-tube bundle with its 342 holes and the taper) standing upright "
                       "at full size on D40",
    print_note="""
Standing up, the 87 mm injector is too tall for FT-1's 15 mm, so print its top 15 mm upright on D40: the 19 tubes with
0.2 mm walls, 0.4 mm bores and 342 holes of 250 um are below FT-1's expected limits, so this is a resolution and
powder-removal benchmark against a published LPBF part. The whole injector also fits T3 lying down (9.5 mm tall), but
its tubes and bores would then print sideways, unlike the original.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.01, angtol=0.2)
