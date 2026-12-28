"""Boeing additively manufactured satellite (US 11,827,389 B2): the printed base panel (FIGS. 9-12), a hollow
double-skin aluminum panel with a central interface ring for the propellant tank and separation system and four
thruster-bracket interface rings. Reconstruction for issue 430 (grade C: wall thicknesses and the width range are
stated; plan proportions read off the patent figures). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "US 11,827,389 B2: Additively manufactured satellite", "The Boeing Company (USPTO; Google Patents)",
           "2023-11-28", "https://patents.google.com/patent/US11827389B2/en",
           "US patent (public domain drawings)",
           "body width 10-30 in, preferably 16-20 in; base panel skins, side walls and ribs about 0.08 in "
           "(0.05-0.125 in); ring portions 1.5-2x the skins; cavities taper to a maximum depth of 0.5-2 in; four "
           "cavities and four ribs; central interface ring and four thruster-bracket rings in raised corners "
           "(FIGS. 9-12); radiator and equipment panel numbers for context"),
]
W_ = 450.0
d = {
    "width": Dim(W_, "S1: main body 'between approximately 16-20 inches (400-500 millimeters) in width' (stated range, "
                     "midpoint)", "+-50"),
    "skin": Dim(0.08 * IN, "S1: inner skin, outer skin, side walls and ribs 'approximately 0.08 inches thick' (stated)",
                "+-0.3"),
    "ring_wall": Dim(1.75 * 0.08 * IN, "S1: annular portions and ring wall 1.5-2x the skin (stated range, 1.75x used)",
                     "+-0.6"),
    "cavity_depth_max": Dim(1.25 * IN, "S1: cavities taper to a maximum depth of 0.5-2 in (stated range, 1.25 in used)",
                            "+-0.75 in"),
    "edge_depth": Dim(12.0, "S1 FIG. 10: the convex outer skin meets the inner skin near the perimeter; edge depth "
                            "about a third of the maximum (scaled)", "+-6"),
    "side_wall_h": Dim(18.0, "S1 FIGS. 9-10: side walls rise toward the interior about 0.04x the width (scaled)", "+-6"),
    "center_ring_id": Dim(0.40 * W_, "S1 FIGS. 9-10: central opening about 0.40x the width (scaled from the "
                                     "oblique views)", "+-15 %"),
    "center_flange_od": Dim(0.56 * W_, "S1 FIG. 9: annular portion about 0.56x the width (scaled)", "+-15 %"),
    "center_bolts": Dim(24, "S1 FIG. 9: about 24 fastener columns round the ring (counted, about)", "+-4", unit="count"),
    "corner_ring_id": Dim(0.14 * W_, "S1 FIGS. 9-10: thruster-bracket ring opening about 0.14x the width (scaled)",
                          "+-20 %"),
    "corner_ring_od": Dim(0.20 * W_, "S1 FIG. 9 (scaled)", "+-20 %"),
    "corner_offset": Dim(0.36 * W_, "S1 FIGS. 9-10: corner ring centers about 0.36x the width from the center along "
                                    "each axis (scaled)", "+-10 %"),
    "corner_raise": Dim(10.0, "S1 FIG. 9: raised corner portions 522 (scaled)", "+-5"),
    "bolt_hole": Dim(4.5, "est.: fastener holes (M4 clearance)", "+-1"),
    "side_holes_pitch": Dim(45.0, "S1 FIG. 10: side-wall fastener holes about 10 per side (counted, about)", "+-10"),
}
W = d["width"].value
t = d["skin"].value
tr = d["ring_wall"].value
Dmax = d["cavity_depth_max"].value
De = d["edge_depth"].value
Hs = d["side_wall_h"].value
Rci, Rco = d["center_ring_id"].value / 2, d["center_flange_od"].value / 2
Rti, Rto = d["corner_ring_id"].value / 2, d["corner_ring_od"].value / 2
co = d["corner_offset"].value


def frustum(w_top, w_bot, z_top, z_bot):
    """Square frustum between z_top (side w_top) and z_bot (side w_bot)."""
    return (cq.Workplane("XY").workplane(offset=z_bot).rect(w_bot, w_bot)
            .workplane(offset=z_top - z_bot).rect(w_top, w_top).loft())


# outer envelope: inner skin plane at z = 0, convex outer skin dropping from De at the edge to Dmax over the middle
outer = frustum(W, W * 0.62, 0.0, -Dmax).union(cq.Workplane("XY").rect(W, W).extrude(-De))
inner = frustum(W - 2 * t, W * 0.62 - 2 * t * 1.6, -t, -Dmax + t).union(
    cq.Workplane("XY").workplane(offset=-t).rect(W - 2 * t, W - 2 * t).extrude(-(De - 2 * t)))
panel = outer.cut(inner)
# four planar ribs along the cross arms (x and y axes), from the ring wall to the perimeter
for ang in (0, 90):
    rib = (cq.Workplane("XY").box(W - 2 * t, t, Dmax - t / 2).translate((0, 0, -(Dmax + t / 2) / 2))
           .rotate((0, 0, 0), (0, 0, 1), ang))
    panel = panel.union(rib.intersect(outer))
# raised corner portions with the thruster-bracket rings
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * co, sy * co
        sc = W / 2 - co + Rto + 5  # raised corner square, flush with the panel's corner
        pad = (cq.Workplane("XY").center(sx * (W / 2 - sc / 2), sy * (W / 2 - sc / 2)).rect(sc, sc)
               .extrude(d["corner_raise"].value))
        panel = panel.union(pad)
        ringw = (cq.Workplane("XY").workplane(offset=-De).center(cx, cy).circle(Rto).circle(Rti)
                 .extrude(De + d["corner_raise"].value))
        panel = panel.union(ringw)
        panel = panel.cut(cq.Workplane("XY").workplane(offset=-Dmax - 1).center(cx, cy).circle(Rti)
                          .extrude(Dmax + d["corner_raise"].value + 2))
# central interface ring: ring wall through the panel, reinforced annular flange, fastener columns
ring = cq.Workplane("XY").workplane(offset=-Dmax).circle(Rci + tr).circle(Rci).extrude(Dmax)
flange = cq.Workplane("XY").workplane(offset=-tr).circle(Rco).circle(Rci).extrude(tr)
panel = panel.union(ring).union(flange)
rb = (Rci + Rco) / 2
cols = (cq.Workplane("XY").workplane(offset=-Dmax).polarArray(rb, 0, 360, int(d["center_bolts"].value))
        .circle(d["bolt_hole"].value / 2 + tr).extrude(Dmax))
panel = panel.union(cols.intersect(outer))
panel = panel.cut(cq.Workplane("XY").workplane(offset=-Dmax - 1).circle(Rci).extrude(Dmax + 2))
panel = panel.cut(cq.Workplane("XY").workplane(offset=-Dmax - 1).polarArray(rb, 0, 360, int(d["center_bolts"].value))
                  .circle(d["bolt_hole"].value / 2).extrude(Dmax + 2))
# side walls rising toward the interior, with fastener holes
sw = cq.Workplane("XY").rect(W, W).rect(W - 2 * t, W - 2 * t).extrude(Hs)
panel = panel.union(sw)
n_h = int(W // d["side_holes_pitch"].value)
for ang in (0, 90, 180, 270):
    holes = (cq.Workplane("XZ").workplane(offset=W / 2 + 1)
             .pushPoints([(-W / 2 + (i + 0.5) * W / n_h, Hs * 0.55) for i in range(n_h)])
             .circle(d["bolt_hole"].value / 2).extrude(t + 2)).rotate((0, 0, 0), (0, 0, 1), ang)
    panel = panel.cut(holes)

part = Part(
    slug="boeing-additively-manufactured-satellite-panels",
    name="Boeing additively manufactured satellite (US 11,827,389): printed base panel with tank interface ring and "
         "four thruster-bracket rings",
    catalog_id="boeing-additively-manufactured-satellite-panels",
    material="AlSi10Mg",
    process="LPBF",
    grade="C",
    grade_reason="skin, wall, rib and ring thicknesses, the cavity depth range and the body width range are stated in "
                 "S1 (B-level numbers); the plan layout (ring sizes and positions, raised corners, edge depth) is read "
                 "off the patent's oblique figures 9-10 (C).",
    sources=S,
    dims=d,
    plausible=["the convex outer skin drawn as a square frustum", "raised corners drawn as solid 10 mm pads (the patent's are raised skin)", "fastener hole size and spacing", "the exact width "
               "(450 mm, the midpoint of the preferred 400-500 mm)"],
    pins_down=["base panel: hollow double skin about 0.08 in (2 mm) thick, four interior cavities split by four planar "
               "ribs along the arms of a cross-shaped convex outer skin, a central interface ring for the propellant "
               "tank and separation system, four thruster-bracket interface rings in raised corners, side walls with "
               "fastener holes overlapping the radiator panels (S1, FIGS. 9-12)",
               "ring wall and annular portions 1.5-2x the skin; cavities taper to 0.5-2 in deep (S1)",
               "laser-sintered aluminum alloy panels; titanium alloy tank and thruster brackets (S1)"],
    still_guessed=["the satellite width within 400-500 mm", "ring diameters and positions (scaled from oblique figures)",
                   "cavity shape, fastener columns and holes"],
    min_wall=t,
    min_hole=d["bolt_hole"].value,
    section_axis="y",
    section_at=60.0,
    view=(1.0, -1.2, 0.9),
    images=[("ref-us11827389-figs9-10.png", "S1", "US patent drawing (public domain)",
             "US 11,827,389 B2 sheet 7: FIGS. 9-10, the base panel from inside and outside")],
    role="Bottom wall of the primary structure of Boeing's additively manufactured small satellite: the base panel "
         "carries the propellant tank and the launch separation system through its central interface ring and the "
         "four thruster brackets through its corner rings, and bolts through its side walls to the four printed "
         "radiator panels; the top equipment panel closes the box (S1).",
    method="""
1. Thicknesses from S1 (stated): skins, side walls and ribs about 0.08 in; ring wall and annular portions 1.5-2x
   (1.75x used); cavities taper to a maximum depth of 0.5-2 in (1.25 in used).
2. Width 450 mm, the midpoint of S1's preferred 16-20 in (400-500 mm) body width.
3. Plan layout read off FIGS. 9-10 (oblique views, scaled by the panel's own width): central opening about 0.40 W,
   annular portion about 0.56 W, corner rings about 0.14 W bore at about 0.36 W from the center, side walls about
   0.04 W tall, about 24 fastener columns round the central ring.
4. The convex cross-shaped outer skin is simplified to a square frustum over the four cavities.
""",
    section_suggestion="a 100 x 45 mm strip across the panel edge (2 mm skins, a rib and the side wall with two "
                       "fastener holes), cut 11 mm tall, on the T3 plate",
    print_note="""
The panel is 450 mm square and about 50 mm deep, so whole-part prints are about 0.08x. The patent's own design rules
suit FT-1 well (faces within 45 deg of the build axis, triangular grids so no supports are needed). Print a full-size
edge strip with the 2 mm double skin, one rib and the side wall on the T3 plate, or one thruster-bracket ring (90 mm,
too big for D40; take a 45 mm arc of it) to test the 1.75x reinforced ring wall. AlSi10Mg is an FT-1 alloy.
""",
)

if __name__ == "__main__":
    finish(part, panel, HERE, tol=0.08, angtol=0.2)
