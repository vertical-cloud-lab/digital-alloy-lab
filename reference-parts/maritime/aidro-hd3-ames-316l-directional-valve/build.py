"""Aidro HD3-AMES printed 316L directional-control valve body (CETOP 03 / NG6 / ISO 4401-03 subplate interface), without its solenoid coils.
Grade C: Aidro's brochure photos show this printed body (and the conventional 0.8 kg block it replaces); the body is scaled from the
standard NG6 fixing-hole spacing (40.5 mm, tabulated by Atos and Bucher) because the four bolt tubes at the corners are visible. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402,F401
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "Aidro 316L HD3-AMES valves: stackable valve 5 to 1.3 kg, valve block 0.8 to 0.3 kg"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/marine-alloys-qualification/answer.md", "search summary (this repo)", "table rows on Aidro"),
    Source("S3", "ISO 4401 / CETOP RP121H size 03 (NG6) mounting interface (standard)", "ISO", "2005",
           "https://www.iso.org/standard/36118.html", "copyrighted, cited only", "NG6 interface (the standard itself was not read; its dimensions are taken from S5 and S6)"),
    Source("S4", "Stainless steel AMES valves, metal 3D printed (brochure)", "Aidro", "2021",
           "https://aidro.it/wp-content/uploads/2021/06/AIDRO_Brochure_AMES.pdf", "copyrighted, cited only",
           "page 1: HD3-AMES, 316L LPBF body with solenoid actuators, subplate interface per ISO 4401 / DIN 24340 (CETOP 03); photo of the printed valve with coils; "
           "photos of the conventional block (0.8 kg) and the printed body (0.3 kg) side by side; the printed body shows four bolt tubes, a red nameplate on a frame, "
           "an S-shaped tank duct, and open threaded end bosses"),
    Source("S5", "Mounting surfaces for subplate valves, table P005-2/E (ISO 4401: 2005)", "Atos", "undated",
           "https://www.atos.com/tables/english/P005.PDF", "copyrighted, cited only",
           "size 03 (4401-03-02-0-05): ports A, B, P, T diameter 7.5 mm max, 4 OR 108 seals"),
    Source("S6", "Interface ISO size 03 to ISO 4401-03-02, form A6 to DIN 24 340 (drawing 400-P-030501)", "Bucher Hydraulics", "2015",
           "https://www.bucherhydraulics.com/ff/400-P-030501-en.pdf", "copyrighted, cited only",
           "dimensioned drawing: M5 fixing holes; x = 0, 12.7, 21.5, 30.2, 40.5 mm; y = 0.75, 5.1, 15.5, 25.9, 31, 31.75 mm; ports 7.0 mm max"),
]
d = {
    "bolt_x": Dim(40.5, "S6 (dimensioned drawing): fixing holes 40.5 mm apart along the valve axis; S5 tabulates the same interface", "+-0.1 mm"),
    "bolt_y": Dim(31.0, "S6: fixing holes 31 mm apart across (31.75 and 0.75 mm from the datum, so 31.0 mm); replaces the 30.2 mm in the earlier D-grade build, which is the B-port x", "+-0.1 mm"),
    "port_d": Dim(7.5, "S5: ports A, B, P, T 7.5 mm max (S6: 7.0 mm max)", "+-0.5 mm"),
    "A_x": Dim(12.7, "S6: A port x from the F1 datum", "+-0.2 mm"),
    "B_x": Dim(30.2, "S6: B port x", "+-0.2 mm"),
    "PT_x": Dim(21.5, "S6: P and T port x", "+-0.2 mm"),
    "T_y": Dim(5.1, "S6: T port y", "+-0.2 mm"),
    "AB_y": Dim(15.5, "S6: A and B port y", "+-0.2 mm"),
    "P_y": Dim(25.9, "S6: P port y", "+-0.2 mm"),
    "L": Dim(74.0, "S4 photo (printed body, 344 x 382 px): body width 600 px at 2x enlargement; bolt tubes 330 px apart = 40.5 mm so 8.15 px/mm gives 73.6 mm (the tubes are nearer the camera than the end bosses, so the true length may be up to 10 % larger)", "+-8 mm"),
    "H": Dim(45.0, "S4 photo: 470 px vertical extent at 8.15 px/mm = 57.7 mm, less about 15 mm for the 25 deg view of the 31 mm depth, gives about 47 mm; cross-check: the conventional 0.8 kg steel block beside it measures about 43 mm on the same photo (hole spacing 400 px = 40.5 mm)", "+-5 mm"),
    "spool_od": Dim(26.0, "S4 photo: end boss height 215 px / 8.15", "+-3 mm"),
    "spool_id": Dim(18.0, "S4 photo: end bore about 150 px / 8.15", "+-3 mm"),
    "spool_z": Dim(25.0, "S4 photo: boss axis about 0.6 of the height above the interface plane", "+-4 mm"),
    "tube_od": Dim(13.0, "S4 photo: bolt tube 105 px / 8.15", "+-2 mm"),
    "bolt_d": Dim(5.5, "est.: M5 clearance hole through each bolt tube (S6 specifies M5 fixing holes)", "+-0.5 mm"),
    "port_tube_od": Dim(11.0, "S4 photo: S-shaped tank duct about 90 px / 8.15", "+-2 mm"),
    "label_w": Dim(46.0, "S4 photo: nameplate 380 px wide / 8.15", "+-4 mm"),
    "label_d": Dim(24.0, "S4 photo: nameplate depth, foreshortened (est.)", "+-5 mm"),
    "wall": Dim(2.5, "est.: LPBF 316L wall", "+-1 mm"),
}
v = lambda k: float(d[k].value)
L, H, W = v("L"), v("H"), 36.0
ox, oy = v("bolt_x") / 2, 15.5 + 0.75 + 0.0  # pattern center (x = 20.25 from the datum); y center = (0.75 + 31.75) / 2 = 16.25
oy = 16.25
bx, by = v("bolt_x") / 2, v("bolt_y") / 2
ports = {"A": (v("A_x") - ox, v("AB_y") - oy), "B": (v("B_x") - ox, v("AB_y") - oy), "P": (v("PT_x") - ox, v("P_y") - oy), "T": (v("PT_x") - ox, v("T_y") - oy)}
zs = v("spool_z")
# spool housing along x, with open end bosses
s = cq.Workplane("YZ").workplane(offset=-L / 2).center(0, zs).circle(v("spool_od") / 2).extrude(L)
# base pads and bolt tubes at the four fixing-hole positions (tubes run from the interface plane to just below the nameplate)
for sx in (-1, 1):
    for sy in (-1, 1):
        tube = cq.Workplane("XY").center(sx * bx, sy * by).circle(v("tube_od") / 2).extrude(H - 9)
        s = s.union(tube)
        s = s.union(cq.Workplane("XY").center(sx * bx, sy * by).circle(v("tube_od") / 2 + 2).extrude(3.0).edges(">Z").fillet(1.0))
# port tubes from the interface plane up into the spool housing; the tank duct (T) rises to the nameplate frame
for k, (px, py) in ports.items():
    top = H - 3 if k == "T" else zs
    s = s.union(cq.Workplane("XY").center(px, py).circle(v("port_tube_od") / 2).extrude(top))
# web between the bolt tubes and the housing
s = s.union(cq.Workplane("XY").box(2 * bx, 2 * by, 4.0, centered=(True, True, False)).translate((0, 0, 0)).edges("|Z").fillet(3.0))
# nameplate frame on posts above the housing
post_top = H - 2.5
s = s.union(cq.Workplane("XY").workplane(offset=zs).box(24.0, 14.0, post_top - zs, centered=(True, True, False)))
s = s.union(cq.Workplane("XY").workplane(offset=post_top).box(v("label_w") + 4, v("label_d") + 4, 2.5, centered=(True, True, False)).edges("|Z").fillet(2.0))
# bores: spool bore from both ends, interface ports, bolt holes, tank duct
s = s.cut(cq.Workplane("YZ").workplane(offset=-L / 2 - 1).center(0, zs).circle(v("spool_id") / 2).extrude(L + 2))
for k, (px, py) in ports.items():
    s = s.cut(cq.Workplane("XY").workplane(offset=-1).center(px, py).circle(v("port_d") / 2).extrude((H - 3 if k == "T" else zs) + 1))
for sx in (-1, 1):
    for sy in (-1, 1):
        s = s.cut(cq.Workplane("XY").workplane(offset=-1).center(sx * bx, sy * by).circle(v("bolt_d") / 2).extrude(H))
SHAPE = s.translate((0, 0, -H / 2))

part = Part(
    slug="aidro-hd3-ames-316l-directional-valve", sources=S, dims=d,
    name="Aidro HD3-AMES printed 316L directional-control valve body (CETOP 03 / NG6 subplate, marine hydraulics)",
    catalog_id="aidro-hd3-ames-316l-directional-valve",
    material="316L",
    process="LPBF (Aidro, now Danfoss)",
    grade="C",
    grade_reason="Aidro's brochure (S4) has photos of this printed body; its form (spool housing with open end bosses, four bolt tubes, S-shaped tank duct, nameplate frame) is scaled "
                 "from the NG6 fixing-hole spacing (40.5 mm, tabulated in S5 and S6) using the four bolt tubes visible in the photo (330 px = 40.5 mm); the interface is the standard "
                 "ISO 4401-03 pattern (S5, S6). Wall thickness and the interior are estimated.",
    plausible=["the interior (spool bore size, passages)", "wall thicknesses", "the base web between the bolt tubes", "tube heights"],
    pins_down=["316L LPBF body, CETOP 03 / ISO 4401-03 subplate interface, solenoid-operated, body 0.3 kg against 0.8 kg conventional (S4)",
               "bolt pattern 40.5 x 31 mm (M5), ports P, T, A, B 7.5 mm at the S6 coordinates (S5, S6)"],
    still_guessed=["the geometry between the interface and the end bosses (lattice and ribs are not modeled)", "internal routing and spool bore"],
    min_wall=2.0, min_hole=5.5,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Solenoid-operated directional control valve body for hydraulic actuators (cranes, winches) on corrosion-exposed decks; printed in 316L with a lighter, stiffer body than the machined block (S4).",
    method="Scaled from Aidro's brochure photo of the printed body (S4, 344 x 382 px): the standard NG6 bolt spacing (40.5 mm) between the visible front bolt tubes sets the scale "
           "(8.15 px/mm at 2x). Port and bolt coordinates are the ISO 4401-03 values (S5, S6). The coils are not modeled. The model's mass is in part.yaml, to compare with S4's 0.3 kg.",
    section_suggestion="a full-size 11 mm slice through the ports (74 x 36 mm) fits T3 (112 x 51 mm)",
    print_note="The 45 mm tall body is too tall for FT-1; print an 11 mm full-size slice on T3 through the interface ports and bolt tubes, or the body at 0.33x on D40.",
    notes="S4 states 0.3 kg for the printed HD3-AMES body (0.8 kg conventional); the review's 5 kg to 1.3 kg is a different, stackable valve and was the earlier basis of this model.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.1)
