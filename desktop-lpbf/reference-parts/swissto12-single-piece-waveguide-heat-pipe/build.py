"""SWISSto12 single-piece waveguide assembly with an integral heat pipe (US 12,294,161 B2): waveguides, links,
fixation interfaces and a grooved heat pipe printed as one piece for a satellite payload bay. Redrawn after the
patent's own embodiment, Figs. 4a-4c (public-domain US patent drawings): a large inclined interface plate with a foot,
lightening windows and bolt holes, three S-bent waveguides and the heat pipe running to a compact bolted flange, tied
together by links. The patent states no dimensions and names no band; the size is set by assuming WR-42 guides
(scaled from Fig. 4a), so it stays an estimate. Issue 430.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PX = 0.135  # mm per pixel of Fig. 4a (sheet 5 of the patent at 2073 px), est.: guide's narrow side (47 px) = WR-42's 6.32 mm
S = [
    Source("S1", "US 12,294,161 B2: Arrangement of a waveguide assembly and its manufacturing process", "SWISSto12 SA "
           "(USPTO Official Gazette)", "2025-05-06",
           "https://patentsgazette.uspto.gov/week18/OG/html/1534-1/US12294161-20250506.html",
           "US patent (public domain drawings)",
           "claims: waveguides, fixation interfaces, links (each joins the heat pipe to a waveguide or two waveguides) "
           "and a heat pipe that heats or cools the waveguides, one piece by 3D printing"),
    Source("S2", "US 12,294,161 B2 full text and drawings (Google Patents)", "SWISSto12 SA (USPTO)", "2025-05-06",
           "https://patents.google.com/patent/US12294161B2/en", "US patent (public domain drawings)",
           "Figs. 4a-4c (sheet 5): embodiment 310 with waveguides 312, links 314, heat pipe 316 (a hermetic enclosure "
           "with grooves or fins on its inner surface) and fixation interfaces 320; topology and proportions read "
           "from them; no dimensions or band stated anywhere in the text"),
    Source("S3", "WR-42 rectangular waveguide (18-26.5 GHz): inner 10.668 x 4.318 mm", "industry standard (EIA WR-42)",
           "n/a", "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)", "standard dimensions (cited only)",
           "assumed guide size; it sets the drawing's scale (the patent names no band)"),
]
d = {
    "wr_a": Dim(10.668, "S3 WR-42 inner width (assumed; the patent names no band)", "assumed"),
    "wr_b": Dim(4.318, "S3 WR-42 inner height (assumed)", "assumed"),
    "wall": Dim(1.0, "est.: printed guide wall", "+-0.4"),
    "plate_angle": Dim(59.7, "S2 Fig. 4a: the large interface plate leans 59.7 deg from horizontal (side view, read)",
                       "+-3", unit="deg"),
    "plate_len": Dim(round(485 * PX, 1), "S2 Fig. 4a, plate 485 px long in the side view", "+-25 % (scale)"),
    "plate_w": Dim(48.0, "S2 Fig. 4b: the two top ports take about 60 % of the plate's width (est.)", "+-10"),
    "plate_t": Dim(2.5, "est.: plate thickness (about 15 px in Fig. 4a)", "+-1"),
    "foot_len": Dim(round(131 * PX, 1), "S2 Fig. 4a, foot 131 px long, at right angles to the plate", "+-25 % (scale)"),
    "flange_x": Dim(round(735 * PX, 1), "S2 Fig. 4a, 735 px from the plate's top edge to the compact flange",
                    "+-25 % (scale)"),
    "flange_t": Dim(round(30 * PX, 1), "S2 Fig. 4a, compact flange 30 px thick", "+-30 %"),
    "flange_h": Dim(30.0, "S2 Fig. 4a/4c: the flange is about 164 px (22 mm) tall plus bolt lugs; drawn 30 mm with "
                    "its holes clear of the 2 x 2 port cluster (est.)", "+-6"),
    "flange_w": Dim(48.0, "S2 Fig. 4c: flange about 2.2 times as long as it is tall (est.)", "+-10"),
    "hp_od": Dim(8.0, "est.: heat pipe outer diameter (about the guides' narrow side plus walls in Figs. 4b-4c)", "+-3"),
    "hp_groove_r": Dim(3.0, "est.: grooved bore, 12 axial grooves between 2.5 and 3.0 mm radius (S1: grooves or fins "
                       "on the inner surface; the star-shaped bore shows at both interfaces in Figs. 4b-4c)", "+-0.5"),
    "bolt": Dim(3.4, "est.: M3 clearance holes in both interfaces (sizes not stated)", "+-0.5"),
    "link": Dim(3.0, "est.: square link rods (S2 Figs. 4a-4c show links 314 between guides and the pipe)", "+-1"),
}
v = {k: float(x.value) for k, x in d.items()}
a, b, w = v["wr_a"], v["wr_b"], v["wall"]
th = math.radians(v["plate_angle"])
U = cq.Vector(math.cos(th), 0, -math.sin(th))  # down the plate
N = cq.Vector(math.sin(th), 0, math.cos(th))  # plate normal, toward the guides
LA, WA, TA = v["plate_len"], v["plate_w"], v["plate_t"]
P_TOP = cq.Vector(0, 0, LA * math.sin(th))  # plate's top edge (back face); its bottom edge sits at z = 0
XB0, TB = v["flange_x"], v["flange_t"]
XB1 = XB0 + TB
ZB = round(312 * PX, 1)  # flange center height: S2 Fig. 4a, 312 px above the plate's bottom edge (42.1 mm)


def to_global(shape):
    """local frame: X down the plate (U), Y across it, Z along its normal (N); origin at the plate's top back edge"""
    return shape.rotate((0, 0, 0), (0, 1, 0), v["plate_angle"]).translate(P_TOP.toTuple())


# large interface plate with two lightening windows and ten bolt holes, plus the foot at right angles at its bottom
plate = cq.Workplane("XY").box(LA, WA, TA, centered=(False, True, False))
for uc in (0.33 * LA, 0.84 * LA):
    plate = plate.cut(cq.Workplane("XY").box(11.0, 26.0, TA + 2, centered=(True, True, False)).edges("|Z").fillet(2.5)
                      .translate((uc, -4.0, -1)))
pts = [(u, s * (WA / 2 - 3.0)) for u in (4.0, 0.25 * LA, 0.5 * LA, 0.68 * LA) for s in (-1, 1)]
plate = plate.cut(cq.Workplane("XY").pushPoints(pts).circle(v["bolt"] / 2).extrude(TA + 2).translate((0, 0, -1)))
foot = cq.Workplane("XY").box(TA, WA, v["foot_len"], centered=(False, True, False)).translate((LA - TA, 0, 0))
foot = foot.cut(cq.Workplane("YZ").pushPoints([(s * 14.0, 0.6 * v["foot_len"]) for s in (-1, 1)]).circle(v["bolt"] / 2)
                .extrude(TA + 2).translate((LA - TA - 1, 0, 0)))
plate_g = to_global(plate.union(foot))

# compact bolted flange (2 x 2 port cluster: two guides on top, a guide and the heat pipe below)
FH, FW = v["flange_h"], v["flange_w"]
flange = (cq.Workplane("YZ").rect(FW, FH).extrude(TB).edges("|X").fillet(4.0).translate((XB0, 0, ZB)))
fh = [(s * (FW / 2 - 3.5), ZB + t * (FH / 2 - 3.5)) for s in (-1, 1) for t in (-1, 1)] + [(0, ZB - FH / 2 + 3.0),
                                                                                          (0, ZB + FH / 2 - 3.0)]
flange = flange.cut(cq.Workplane("YZ").pushPoints(fh).circle(v["bolt"] / 2).extrude(TB + 2).translate((XB0 - 1, 0, 0)))


def port(u):
    return P_TOP + U * u + N * TA  # point on the plate's front face, down-plate distance u


def path(u, y, z_end, mids, back=TA + 1.0, out=1.0):
    """line out of the plate along its normal, a spline to the flange's inner face, a line through the flange"""
    s0 = port(u) - N * back + cq.Vector(0, y, 0)
    s1 = port(u) + cq.Vector(0, y, 0)
    e0 = cq.Vector(XB0, y, z_end)
    e1 = cq.Vector(XB1 + out, y, z_end)
    sp = cq.Edge.makeSpline([s1] + [cq.Vector(mx, y, mz) for mx, mz in mids] + [e0], tangents=[N, cq.Vector(1, 0, 0)])
    return cq.Wire.assembleEdges([cq.Edge.makeLine(s0, s1), sp, cq.Edge.makeLine(e0, e1)]), s0


def sweep_rect(u, y, z_end, mids, wd, ht, **kw):
    wire, s0 = path(u, y, z_end, mids, **kw)
    pl = cq.Plane(origin=s0.toTuple(), xDir=(0, 1, 0), normal=N.toTuple())
    return cq.Workplane(pl).rect(wd, ht).sweep(cq.Workplane().add(wire), transition="right")


def sweep_prof(u, y, z_end, mids, prof_pts, **kw):
    wire, s0 = path(u, y, z_end, mids, **kw)
    pl = cq.Plane(origin=s0.toTuple(), xDir=(0, 1, 0), normal=N.toTuple())
    return cq.Workplane(pl).polyline(prof_pts).close().sweep(cq.Workplane().add(wire), transition="right")


# guide and heat-pipe routes (side view S2 Fig. 4a, px -> mm): the upper pair leaves the plate's top ports, rises to
# an apex and falls to the flange's top row; the third guide and the pipe leave the plate's middle, rise and level off
G1_MID = [(27.7, 57.6), (60.0, 51.0)]
G2_MID = [(43.9, 34.0), (70.9, 38.0)]
HP_MID = [(46.0, 30.5), (74.0, 37.5)]
routes = {  # name: (u on the plate, y, z at the flange, mids)
    "G1a": (8.0, -7.5, ZB + 4.5, G1_MID),
    "G1b": (8.0, 7.5, ZB + 4.5, G1_MID),
    "G2": (40.0, -10.0, ZB - 3.5, G2_MID),
}
oa, ob = a + 2 * w, b + 2 * w
solid = plate_g.union(flange)
for name, (u, y, ze, mids) in routes.items():
    solid = solid.union(sweep_rect(u, y, ze, mids, oa, ob))
hp_u, hp_y, hp_z = 44.0, 10.0, ZB - 3.5
hp_outer = (cq.Workplane(cq.Plane(origin=(path(hp_u, hp_y, hp_z, HP_MID)[1]).toTuple(), xDir=(0, 1, 0), normal=N.toTuple()))
            .circle(v["hp_od"] / 2).sweep(cq.Workplane().add(path(hp_u, hp_y, hp_z, HP_MID)[0]), transition="right"))
solid = solid.union(hp_outer)


def z_on(mids_route, x_target):
    u, y, ze, mids = mids_route
    wire, _ = path(u, y, ze, mids)
    best = None
    for i in range(401):
        p = wire.positionAt(i / 400)
        if best is None or abs(p.x - x_target) < abs(best.x - x_target):
            best = p
    return best.z


# links (S1 claim 1: each joins a guide to a guide or a guide to the heat pipe): vertical rods between the upper
# guides and the lower guide / the pipe, and a bridge across the upper pair
lk = v["link"]
for xl, upper, lower, yl in ((62.0, routes["G1a"], routes["G2"], -9.0), (62.0, routes["G1b"], None, 9.5)):
    z_hi = z_on(upper, xl) - ob / 2 + 0.3
    z_lo = (z_on(lower, xl) + ob / 2 - 0.3) if lower else (z_on((hp_u, hp_y, hp_z, HP_MID), xl) + v["hp_od"] / 2 - 0.6)
    if z_hi > z_lo + 0.5:
        solid = solid.union(cq.Workplane("XY").box(lk, lk, z_hi - z_lo, centered=(True, True, False)).translate((xl, yl, z_lo)))
zb = z_on(routes["G1a"], 32.0)
solid = solid.union(cq.Workplane("XY").box(lk, 15.0, lk).translate((32.0, 0, zb)))

# trim the stubs behind the plate and beyond the flange, then cut the waveguide channels (open at both ends) and the
# heat pipe's grooved bore (closed 1 mm short of each outer face: a hermetic enclosure)
big = 400.0
behind = to_global(cq.Workplane("XY").box(big, big, big).translate((0, 0, -big / 2)))
solid = solid.cut(behind)
solid = solid.cut(cq.Workplane("XY").box(big, big, big).translate((XB1 + big / 2, 0, 0)))
for name, (u, y, ze, mids) in routes.items():
    solid = solid.cut(sweep_rect(u, y, ze, mids, a, b, back=TA + 2.0, out=2.0))
r_in, r_out, ng = v["hp_groove_r"] - 0.5, v["hp_groove_r"], 12
star = []
for k in range(ng):
    for j, (rr, da) in enumerate(((r_in, 0.0), (r_out, 0.18), (r_out, 0.82))):
        ang = 2 * math.pi * (k + da) / ng
        star.append((rr * math.cos(ang), rr * math.sin(ang)))
solid = solid.cut(sweep_prof(hp_u, hp_y, hp_z, HP_MID, star, back=TA - 1.0, out=-1.0))

part = Part(
    slug="swissto12-single-piece-waveguide-heat-pipe",
    name="SWISSto12 monolithic waveguide assembly with integral heat pipe (US 12,294,161 B2 Figs. 4a-4c; WR-42 assumed)",
    catalog_id="swissto12-single-piece-waveguide-heat-pipe",
    material="AlSi10Mg", process="LPBF", grade="D",
    grade_reason="topology and proportions now follow the patent's own embodiment, Figs. 4a-4c (S2; public-domain "
                 "drawings): an inclined interface plate with a foot, windows and bolt holes; three S-bent waveguides "
                 "and the grooved heat pipe; a compact bolted flange; links between them. The patent states no "
                 "dimension and names no band, so the size rests on assuming WR-42 guides (S3), which scale Fig. 4a at "
                 "0.135 mm/px; every length is an estimate (+-25 %).",
    sources=S, dims=d,
    plausible=["the band and therefore the scale (WR-42 assumed)", "the guides' rectangular sections (the figures show "
               "obround ports) and their exact routes between the two interfaces",
               "the material: AlSi10Mg is drawn; the patent also allows polymer or ceramic cores with a metal layer",
               "the heat pipe's 12-groove bore, its closed ends and the missing fill port",
               "bolt-hole sizes and positions, window sizes, link positions"],
    pins_down=["the elements and how they connect (S1 claim 1; S2 Figs. 4a-4c): waveguides between two fixation "
               "interfaces, a heat pipe with a grooved bore alongside them, links joining guide to guide and guide to "
               "pipe, all one printed piece",
               "the layout read from S2 Fig. 4a: the large plate leans about 60 deg, a foot at right angles at its "
               "bottom; the upper guides rise out of the plate and fall to the compact flange, the lower guide and "
               "the pipe rise and level off; at the flange the ports form a tight cluster (Fig. 4c)"],
    still_guessed=["every absolute size (no band or dimension in the patent)", "the number of guides (three drawn; "
                   "Fig. 4b may show a fourth leaving the foot)", "the heat pipe's working fluid and wick details"],
    min_wall=w, min_hole=0.5, section_axis="y", section_at=-7.5, view=(0.9, -1.4, 0.8),
    images=[("ref-us12294161-figs4a-4c.png", "S2", "US patent drawing (public domain)",
             "sheet 5 of US 12,294,161 B2: Figs. 4a (side view), 4b and 4c (two perspective views) of embodiment 310")],
    role="Satellite payload structure that routes RF waveguides between two pieces of equipment and keeps them at "
         "temperature: a heat pipe printed into the same piece carries heat from or to the guides, and links replace "
         "the brackets that normally hold a waveguide run.",
    method="""
1. Topology from the patent's embodiment 310 (S2 Figs. 4a-4c; claims in S1): a large interface plate (with a foot,
   two windows and bolt holes) and a compact bolted flange, joined by S-bent waveguides and a heat pipe whose grooved
   (star-shaped) bore shows at both interfaces; links tie guides to guides and guides to the pipe.
2. Scale (est.): the patent gives no size or band. The guides are taken as WR-42 (S3; 12.67 x 6.32 mm outside with
   1 mm walls); their narrow side spans about 47 px in the side view Fig. 4a, so 0.135 mm/px.
3. Read from Fig. 4a at that scale: plate 65.5 mm long at 59.7 deg, foot 17.7 mm at right angles, compact flange
   99 mm from the plate's top edge and 4 mm thick. Guide routes: the upper pair rises from the plate's top ports to
   an apex at 57.6 mm and falls to the flange's top row; the third guide and the pipe leave the plate's middle and
   level off into the flange's bottom row (2 x 2 cluster, as in Fig. 4c).
4. Widths across the plate and flange (48 mm), bolt holes (M3 clearance), windows, the 8 mm pipe with a 12-groove
   bore closed 1 mm short of each face, and the link rods are estimates.
""",
    section_suggestion="the compact flange with 15 mm of the four tubes behind it (about 48 x 30 x 15 mm), full size "
                       "on the T3 plate standing on the flange face",
    print_note="""
The assembly is about 105 x 48 x 66 mm at the assumed WR-42 scale: too tall and deep for FT-1's beds whole (best
about 0.17 scale on the T3 plate, which would shrink the 1 mm walls below the resolution). Full-size option: the
compact flange with 15 mm of the three guides and the heat pipe behind it, standing on the flange face: it tests the
1 mm guide walls, the 4.3 mm guide roofs bridging, and the heat pipe's 0.5 mm grooves (at FT-1's limit). The
original is printed metal (or a printed core with a metal layer); AlSi10Mg is FT-1's stand-in.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
