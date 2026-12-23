"""NASA Glenn GRX-810 (oxide-dispersion-strengthened NiCoCr) additively manufactured combustor dome with a
multi-nozzle fuel injector layout: a rounded-hexagon dome with a central perforated swirler cup and six outer
injector bores on a round base. Reconstruction for issue 430, scaled from a NASA photo with a NASA Glenn ruler in
frame (grade C). Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX = 152.4 / (1043 - 63) * (1100 / 1100)  # mm per px in the 1100 px preview of S3 slide 16, from the 6 in ruler
EL = math.radians(52)  # camera elevation, from the swirler cup's ellipse (164 / 210 px)
S = [
    Source("S1", "A 3D printable alloy designed for extreme environments", "NASA GRC et al., Nature 617, 513-518",
           "2023", "https://doi.org/10.1038/s41586-023-05893-0", "CC BY 4.0 (cited only)",
           "GRX-810 composition, L-PBF processing, creep and oxidation data; a printed combustor dome"),
    Source("S3", "NASA High Temperature Alloy Development - GRX-810 (ASME Turbo Expo presentation)", "NASA GRC",
           "2023", "https://ntrs.nasa.gov/citations/20230009039",
           "US government work, NTRS GOV_PUBLIC_USE_PERMITTED (slide 16 photo committed)",
           "slide 2: schematic of the AM fuel injector / combustor dome (dome cooling holes, prefilmer, multi-nozzle "
           "injector, air path with swirlers and converging-diverging venturis), >1093 C goal; slide 16: photo of "
           "the ODS combustor dome with a NASA Glenn ruler (cm and inch) for scale"),
]
d = {
    "base_dia": Dim(540 * PX, "S3 slide 16, round base 540 px wide at the ruler's depth", "+-4 %"),
    "base_thk": Dim(15 * PX / math.cos(EL), "S3 slide 16, base rim about 15 px, corrected for the 52 deg view", "+-1.5 mm"),
    "hex_across_corners": Dim(476 * PX, "S3 slide 16, rounded hexagon 494 px across its top rim, less about 4 % for "
                                        "the rim being nearer the camera than the ruler", "+-5 %"),
    "body_h": Dim(100 * PX / math.cos(EL), "S3 slide 16, front face 100 px tall, corrected for the 52 deg view",
                  "+-15 %"),
    "rim_wall": Dim(18 * PX, "S3 slide 16, rim about 18 px thick", "+-0.8 mm"),
    "corner_r": Dim(9.0, "S3 slide 16, rounded corners (est.)", "+-3 mm"),
    "floor_depth": Dim(14.0, "S3 slide 16, floor well below the rim (est. from the visible inner walls)", "+-4 mm"),
    "floor_thk": Dim(3.0, "plausible, not published", "unknown"),
    "cup_od": Dim(210 * PX, "S3 slide 16, swirler cup rim 210 px across", "+-5 %"),
    "cup_base_od": Dim(12.0, "S3 slide 16, cup narrows to about the central tube (est.)", "+-3 mm"),
    "cup_wall": Dim(1.2, "plausible thin perforated cone, not published", "unknown"),
    "cup_holes": Dim(1.0, "S3 slide 16, rows of small angled holes in the cup (est. size)", "+-0.4 mm"),
    "center_tube_od": Dim(60 * PX, "S3 slide 16, central tube about 60 px", "+-15 %"),
    "bore_count": Dim(6, "S3 slide 16, four bores visible round the cup, two more hidden behind it (six-fold layout)",
                      "+-0", unit="count"),
    "bore_od": Dim(75 * PX, "S3 slide 16, bore tubes about 75 px across", "+-10 %"),
    "bore_id": Dim(45 * PX, "S3 slide 16, bore openings about 45 px", "+-15 %"),
    "bore_radius": Dim(142 * PX, "S3 slide 16, side bores 142 px from the center", "+-8 %"),
}
B, BT = d["base_dia"].value, d["base_thk"].value
AC, H, RW = d["hex_across_corners"].value, d["body_h"].value, d["rim_wall"].value
CR, FDP, FT = d["corner_r"].value, d["floor_depth"].value, d["floor_thk"].value
z_top = BT + H
z_floor = z_top - FDP  # top of the floor

base = cq.Workplane("XY").circle(B / 2).extrude(BT)
hexo = cq.Workplane("XY").workplane(offset=BT).polygon(6, AC).extrude(H).edges("|Z").fillet(CR)
hexi = (cq.Workplane("XY").workplane(offset=z_floor).polygon(6, AC - 2 * RW / math.cos(math.radians(30)))
        .extrude(FDP + 1).edges("|Z").fillet(max(CR - RW, 1.0)))
dome = base.union(hexo).cut(hexi)
# plenum under the floor (air side), hollow, as in S3 slide 2
plen = (cq.Workplane("XY").workplane(offset=BT).polygon(6, AC - 2 * RW / math.cos(math.radians(30)))
        .extrude(z_floor - FT - BT).edges("|Z").fillet(max(CR - RW, 1.0)))
dome = dome.cut(plen)

# six outer injector bores: tubes through the floor, standing 3 mm proud, with venturi throats below (plausible)
bo, bi, br = d["bore_od"].value, d["bore_id"].value, d["bore_radius"].value
n = int(d["bore_count"].value)
dome = dome.union(cq.Workplane("XY").workplane(offset=z_floor - FT - 4).polarArray(br, 0, 360, n)
                  .circle(bo / 2).extrude(FT + 7))
dome = dome.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(br, 0, 360, n).circle(bi / 2).extrude(z_top + 2))

# central swirler cup: perforated cone from the floor up to near the rim, with a central fuel tube
co, cb, cw = d["cup_od"].value, d["cup_base_od"].value, d["cup_wall"].value
z_cup1 = z_top - 2.0
cone_o = cq.Solid.makeCone(cb / 2 + cw, co / 2, z_cup1 - z_floor, cq.Vector(0, 0, z_floor))
cone_i = cq.Solid.makeCone(cb / 2, co / 2 - cw, z_cup1 - z_floor + 0.01, cq.Vector(0, 0, z_floor + 0.0))
cup = cq.Workplane("XY").add(cone_o).cut(cq.Workplane("XY").add(cone_i))
ch = d["cup_holes"].value
holes = []
for ring, (zf, nh) in enumerate(((0.35, 18), (0.55, 24), (0.75, 30))):
    z = z_floor + zf * (z_cup1 - z_floor)
    r = cb / 2 + (co / 2 - cb / 2) * zf + cw / 2
    for k in range(nh):
        a = 2 * math.pi * (k + 0.5 * ring) / nh
        c = cq.Solid.makeCylinder(ch / 2, 6.0, cq.Vector(0, 0, -3.0), cq.Vector(0, 0, 1))
        c = c.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 60).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1),
                                                                        math.degrees(a) + 35)
        holes.append(c.translate(cq.Vector(r * math.cos(a), r * math.sin(a), z)))
for h in holes:  # one cut per hole: a compound tool of overlapping cylinders failed
    cup = cup.cut(cq.Workplane("XY").add(h))
dome = dome.cut(cq.Workplane("XY").workplane(offset=z_floor - FT - 0.5).circle(cb / 2).extrude(FT + 1))
dome = dome.union(cup)
cto = d["center_tube_od"].value
dome = dome.union(cq.Workplane("XY").workplane(offset=z_floor - FT - 4).circle(cto / 2).circle(cto / 2 - 1.2)
                  .extrude(FT + 7))
dome = dome.cut(cq.Workplane("XY").workplane(offset=-1).circle(cto / 2 - 1.2).extrude(z_floor + 4))

part = Part(
    slug="nasa-grc-grx-810-combustor-dome",
    name="NASA Glenn GRX-810 ODS combustor dome (L-PBF), multi-nozzle injector layout",
    catalog_id="nasa-grc-grx-810-combustor-dome",
    material="GRX-810",
    process="LPBF",
    grade="C",
    grade_reason="outline, base, swirler cup and bore layout are scaled from a NASA photo with a NASA Glenn ruler in "
                 "frame (S3 slide 16), about +-5 % across and +-15 % in height (oblique view); the floor, plenum, "
                 "venturis and swirl holes are plausible.",
    sources=S,
    dims=d,
    plausible=["the floor depth and thickness and the hollow air plenum under it (S3 slide 2 shows an air path with "
               "swirlers and venturis, not their size)", "three rings of 1 mm angled holes in the swirler cup (the "
               "photo shows many rows; count and angle drawn representative)", "bore tubes standing 3 mm proud; the "
               "two bores hidden behind the cup", "straight bores in place of converging-diverging venturis"],
    pins_down=[f"a rounded-hexagon dome about {AC:.0f} mm across the corners on a {B:.0f} mm round base (S3 slide 16)",
               f"a central perforated swirler cup {d['cup_od'].value:.0f} mm across with a central tube, and six "
               f"outer injector bores on a {2 * br:.0f} mm circle (S3 slide 16)",
               "GRX-810 by L-PBF for a >1093 C (2000 F) multi-nozzle combustor dome (S3 slide 2)"],
    still_guessed=["height and internal floor/plenum geometry (oblique photo)", "the swirl-hole pattern",
                   "the fuel-side passages (S3 slide 2 shows a prefilmer and a multi-nozzle injector attached)"],
    min_wall=d["cup_wall"].value,
    min_hole=d["cup_holes"].value,
    section_axis="y",
    view=(0.8, -1.0, 1.0),
    role="Combustor dome for a lean-front-end, multi-nozzle jet-engine combustor (NASA's supersonic-aircraft goal of "
         "above 1093 C / 2000 F): air enters through swirlers and venturis round six outer fuel nozzles and a central "
         "perforated swirler cup, and the dome is cooled through effusion holes. Printed in NASA Glenn's GRX-810 "
         "oxide-dispersion-strengthened NiCoCr alloy (S1, S3), it was rig-tested against CoCr and IN718 domes "
         "(catalog row).",
    method="""
1. S3 slide 16 shows the printed dome with a NASA Glenn ruler in front: 6 in = 980 px in the 1100 px preview,
   0.156 mm/px at the ruler's depth. The swirler cup's ellipse (164 x 210 px) gives a 52 deg camera elevation.
2. Read off the photo: round base 540 px (84 mm), rounded hexagon 494 px across its top rim (less ~4 % for being
   nearer the camera: 74 mm), front face 100 px tall (25 mm after the view correction), rim 18 px, cup rim
   210 px (33 mm), central tube 60 px, bore tubes 75 px with 45 px openings, side bores 142 px off center.
3. Six bores (four visible, two hidden behind the cup) follow the dome's six-fold shape.
4. Floor, plenum, venturis and the swirl-hole pattern are plausible.
""",
    section_suggestion="the swirler cup with the floor and one bore (about 45 x 35 mm, cut to 11 mm tall) on the T3 plate, or the cup alone at full size on the D40 plate (33 mm, 11-15 mm tall)",
    print_note="""
At about 84 mm across and 29 mm tall the dome is too big for FT-1 whole (best whole-part scale about 0.4 on the
D40 plate's 15 mm height). The swirler cup alone (33 mm across, a 1.2 mm perforated cone with 1 mm holes) fits
the D40 plate at full size if cut to 15 mm tall, and is the feature that makes the dome hard: thin angled walls
full of small holes. GRX-810 is not an FT-1 alloy yet; 316L stands in for geometry.
""",
    images=[("ref-ntrs-20230009039-slide16.jpg", "S3", "US government work, public use permitted (NTRS)",
             "S3 slide 16, the printed GRX-810 combustor dome with a NASA Glenn ruler for scale")],
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(dome.val()), HERE, tol=0.03, angtol=0.2)
