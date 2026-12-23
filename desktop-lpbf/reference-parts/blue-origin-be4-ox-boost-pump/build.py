"""Blue Origin BE-4 oxidizer boost pump (OBP) housing: a single printed aluminum part with integral flow passages; the
hydraulic-turbine stages, nozzle and rotors are printed Monel (not drawn). Reconstruction for issue 430 (grade C): the
outside is read from Blue Origin's photo of the printed housing on a bench (S3), scaled from the technician in the
frame; the internal passages are plausible.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Blue Origin's Liquid-Fueled BE-4 Rocket Engine Utilizes Additive Manufacturing to Make Boost Pump Components",
           "3DPrint.com (quoting Blue Origin)", "2017-02-02", "https://3dprint.com/163811/additive-manufacturing-blue-origin/",
           "copyrighted, cited only", "printed aluminum housing with integral flow passages, printed Monel turbine stages"),
    Source("S2", "Edison answer, rocket propulsion, part 12 (BE-4)", "Edison Scientific (lab query)", "2026", "",
           "lab-generated summary", "BE-4 role and thrust class; first Vulcan flight January 2024"),
    Source("S3", "Jeff Bezos gives a geeky boost to Blue Origin's BE-4 rocket engine boost pump", "GeekWire", "2017-01-19",
           "https://www.geekwire.com/2017/jeff-bezos-blue-origin-be4-ox-boost-pump/",
           "copyrighted, cited only (photo credited to Blue Origin; private copy in the lab's vendor cache)",
           "photo of the printed OBP housing on a bench with a technician measuring its top face (630 x 812 px); "
           "text quoting Blue Origin: one printed aluminum housing with complex internal flow passages, Monel turbine "
           "stages, nozzles and rotors, tested 2016-2017"),
]

PX = 1.25  # mm per photo pixel at the housing's axis (S3, 630 px wide copy); see the "scale" Dim
d = {
    "scale": Dim(PX, "S3 photo: the technician's eyeglass frame (91 px, taken as 138 +-8 mm) and head breadth (116 px, "
                     "about 155 mm) give 1.34-1.52 mm/px at his face, which is roughly 0.15 m behind the housing's axis; "
                     "corrected to the axis (est. x0.85). Consistent with the 9/16 in hexes of the -4 AN fittings "
                     "(about 12 px) and a #10 bolt pitch on the flange (about 40 holes)", "+-20 %", unit="mm/px"),
    "flange_od": Dim(289 * PX, "S3, flange silhouette 289 px", "+-20 %"),
    "flange_t": Dim(28 * PX, "S3, flange edge about 28 px at the silhouette", "+-30 %"),
    "bolt_circle": Dim(2 * 139.5 * PX, "S3, row of about 40 small holes on the flange's top face, 275-283 px across "
                                       "at the silhouette (placed between the step ring and the rim)", "+-20 %"),
    "n_bolts": Dim(40, "S3, about 22 px spacing along the front of the hole row (40 +-4)", "+-4", unit="count"),
    "bolt_hole": Dim(5.2, "est.: #10 clearance; holes about 4 px across in S3", "+-1.5 mm"),
    "step_od": Dim(2 * 134.5 * PX, "S3, narrow step ring between barrel and flange (about 12 px tall)", "+-20 %"),
    "barrel_od": Dim(267 * PX, "S3, lower barrel 267 px across", "+-20 %"),
    "bulge_od": Dim(292 * PX, "S3, widest point of the upper bulge 292 px across, about 205 px above the flange "
                              "bottom", "+-20 %"),
    "collar_od": Dim(217 * PX, "S3, top collar 217 px across", "+-20 %"),
    "height": Dim(284 * PX, "S3, flange bottom to collar top at the silhouette, 284 px", "+-20 %"),
    "wall": Dim(7.0, "est.: pressure wall of an aluminum low-pressure LOX housing", "+-3 mm"),
    "inlet_bore": Dim(240.0, "est.: top opening, collar OD less a 15 mm sealing face (not visible in S3)", "+-25 mm"),
    "outlet_bore": Dim(300.0, "est.: outlet through the flange, inside the bolt circle (not visible in S3)", "+-30 mm"),
    "cover_dia": Dim(84 * PX, "S3, round bolted cover on the bulge, 84 px across, 8 bolts", "+-20 %"),
    "cover_bc": Dim(71.5 * PX, "S3, cover bolt circle 71.5 px", "+-20 %"),
    "cover_angle": Dim(19.0, "S3, cover center 47 px right of the axis on the bulge (asin 47/150)", "+-5", unit="deg"),
    "fitting_hex": Dim(14.3, "S3: the small fittings read as -4 AN (9/16 in hex, about 12 px) (est.)", "+-3 mm"),
    "manifold_holes": Dim(6.0, "plausible: 24 turbine-nozzle feed holes from the manifold into the bore (not visible)",
                          "unknown"),
}
v = lambda k: float(d[k].value)
H, t = v("height"), v("wall")
z = lambda y_px: (645 - y_px) * PX  # photo row (y px, 630 px copy) -> height above the flange bottom
r = lambda px: px * PX

# outside profile (r, z) read from S3's silhouette, bottom to top
prof = [(0, 0), (v("flange_od") / 2, 0), (v("flange_od") / 2, v("flange_t")), (v("step_od") / 2, v("flange_t")),
        (v("step_od") / 2, z(603)), (v("barrel_od") / 2, z(603)), (v("barrel_od") / 2, z(495))]
bulge = [(r(135.5), z(480)), (r(143.5), z(460)), (v("bulge_od") / 2, z(440)), (r(142.0), z(420)), (r(130.0), z(400)),
         (r(110.0), z(381))]
top = [(v("collar_od") / 2, z(381)), (v("collar_od") / 2, H), (0, H)]
wp = cq.Workplane("XZ").polyline(prof).spline(bulge, includeCurrent=True).polyline([bulge[-1]] + top).close()
body = wp.revolve(360, (0, 0, 0), (0, 1, 0))

# side pad, bolted cover with 8 bolts and a central hex plug (S3), at the bulge, 19 deg right of the photo's view;
# built facing -Y (toward the camera), then turned
def cyl(rad, y0, length, x=0.0, zz=0.0):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(rad, length, cq.Vector(x, y0, zz), cq.Vector(0, -1, 0)))


def hexprism(af, y0, length, x=0.0, zz=0.0):
    pl = cq.Plane(origin=(x, y0, zz), xDir=(1, 0, 0), normal=(0, -1, 0))
    return cq.Workplane(pl).polygon(6, af / math.cos(math.pi / 6)).extrude(length)


ang = v("cover_angle")
zc = z(452.5)
pad_r = v("bulge_od") / 2 - 4.0
rc = v("cover_dia") / 2
side = cyl(rc + 4.0, -pad_r + 14.0, 18.0, zz=zc)                  # pad, rooted 14 mm inside the bulge
side = side.union(cyl(rc, -pad_r - 4.0, 10.0, zz=zc))             # cover plate
side = side.union(hexprism(31.0, -pad_r - 14.0, 20.0, zz=zc))     # central hex plug
for a in range(0, 360, 45):
    bx, bz = v("cover_bc") / 2 * math.cos(math.radians(a)), v("cover_bc") / 2 * math.sin(math.radians(a))
    side = side.union(hexprism(9.5, -pad_r - 14.0, 4.0, x=bx, zz=zc + bz))
body = body.union(side.rotate((0, 0, 0), (0, 0, 1), ang))

# three -4 AN fittings (S3): two below the cover pointing down and out, one on the left side of the bulge
def fitting(theta_deg, zf, tilt_deg):
    hexf = v("fitting_hex")
    f = (cq.Workplane("XY").polygon(6, hexf / math.cos(math.pi / 6)).extrude(10.0)
         .union(cq.Workplane("XY").circle(4.5).extrude(26.0)))
    f = f.rotate((0, 0, 0), (1, 0, 0), 180 - tilt_deg)            # point outward and down
    rr = v("barrel_od") / 2 + 2.0
    return f.translate((0, -rr, zf)).rotate((0, 0, 0), (0, 0, 1), theta_deg)


for th, zf, tilt in ((1.5, z(492), 60.0), (29.0, z(492), 60.0), (-90.0, z(482), 90.0)):
    body = body.union(fitting(th, zf, tilt))
# low boss on the left and a shallow vertical rib on the right of the barrel (S3)
body = body.union(cq.Workplane("XY").box(12.0, 34.0, z(520) - z(552)).translate((-(v("barrel_od") / 2 + 4.0), 0,
                                                                                    (z(520) + z(552)) / 2)))
body = body.union(cq.Workplane("XY").box(8.0, 16.0, z(515) - z(590)).translate((v("barrel_od") / 2 + 2.0, 0,
                                                                                   (z(515) + z(590)) / 2)))

# ---- inside (plausible): inlet bore, a turbine-drive manifold filling the bulge with feed holes into the bore,
# and below it the pump's discharge cavity (a 7 mm shell inside the barrel, conical roof) with a hub on struts
rb = v("inlet_bore") / 2
zl, zh = z(495) + t, z(395)                     # manifold floor top and roof
r_in = v("barrel_od") / 2 - t                   # inside of the lower barrel
r_out = v("outlet_bore") / 2
body = body.cut(cq.Workplane("XY").circle(rb).extrude(H - zl + t + 1.0).translate((0, 0, zl - t)))
lower = [(0, -1.0), (r_out, -1.0), (r_out, v("flange_t") + 5.0), (r_in, v("flange_t") + 5.0), (r_in, zl - t - 30.0),
         (rb, zl - t), (0, zl - t)]
body = body.cut(cq.Workplane("XZ").polyline(lower).close().revolve(360, (0, 0, 0), (0, 1, 0)))
inner = [(rb + t, zl), (v("barrel_od") / 2 - t, zl)] + [(rr - t, zz) for rr, zz in bulge if zl < zz < zh] + [(rb + t, zh)]
body = body.cut(cq.Workplane("XZ").polyline(inner).close().revolve(360, (0, 0, 0), (0, 1, 0)))
zn = (zl + zh) / 2
for k in range(24):
    hole = (cq.Workplane("YZ").circle(v("manifold_holes") / 2).extrude(t + 4.0).translate((rb - 2.0, 0, zn))
            .rotate((0, 0, 0), (0, 0, 1), 15.0 * k + 7.5))
    body = body.cut(hole)
# hub on five struts in the discharge cavity (bearing support for the inducer and turbine shaft)
hub = cq.Workplane("XY").circle(42.0).circle(22.0).extrude(90.0).translate((0, 0, 50.0))
for k in range(5):
    hub = hub.union(cq.Workplane("XY").box(r_in - 40.0 + 3.0, 10.0, 60.0).translate(((r_in + 40.0) / 2 + 1.0, 0, 80.0))
                    .rotate((0, 0, 0), (0, 0, 1), 72.0 * k))
body = body.union(hub)
# flange bolt holes and blind holes in the top sealing face for the inlet duct
bc = v("bolt_circle") / 2
n = int(v("n_bolts"))
bpts = [(bc * math.cos(2 * math.pi * k / n), bc * math.sin(2 * math.pi * k / n)) for k in range(n)]
body = body.cut(cq.Workplane("XY").pushPoints(bpts).circle(v("bolt_hole") / 2).extrude(v("flange_t") + 2.0)
                .translate((0, 0, -1.0)))
tr = (rb + v("collar_od") / 2) / 2
tpts = [(tr * math.cos(math.radians(15 * k)), tr * math.sin(math.radians(15 * k))) for k in range(24)]
body = body.cut(cq.Workplane("XY").pushPoints(tpts).circle(2.5).extrude(15.0).translate((0, 0, H - 15.0)))

part = Part(
    slug="blue-origin-be4-ox-boost-pump",
    name="Blue Origin BE-4 oxidizer boost pump housing (one-piece printed aluminum with integral flow passages; outside "
         "from Blue Origin's photo)",
    catalog_id="blue-origin-be4-ox-boost-pump",
    material="AlSi10Mg",
    process="LPBF (est.; the sources say only that it is 3D printed)",
    grade="C",
    grade_reason="the outside (stepped flange with a ring of about 40 bolt holes, barrel, upper bulge, top collar, the "
                 "bolted side cover and its fittings) is read from Blue Origin's photo of the printed housing (S3) and "
                 "scaled from the technician in the frame (+-20 %); the inside (bore, turbine-drive manifold, feed "
                 "holes, hub and struts) is plausible, since no source shows it.",
    sources=S,
    dims=d,
    plausible=["every internal feature: the 240 mm inlet bore, the annular turbine-drive manifold inside the bulge with "
               "24 feed holes into the bore, the discharge cavity below it (a 7 mm shell inside the barrel with a "
               "conical roof and a 300 mm outlet), the hub on five struts, and the blind holes in the top sealing face",
               "a 7 mm wall", "AlSi10Mg (the sources say aluminum)", "the side rib and boss sizes"],
    pins_down=["a single printed aluminum housing with integral internal flow passages (S1, S3)",
               "the outside: a flange with about 40 small bolt holes and a narrow step, a plain lower barrel, an upper "
               "bulge about 9 % wider than the barrel, a short top collar, a round 8-bolt cover with a hex plug on the "
               "bulge, and -4-size fittings below it and on the left (S3)",
               "overall about 360 mm across the flange and 355 mm tall (S3, +-20 %)"],
    still_guessed=["absolute scale (+-20 %, from a person in the frame)", "everything inside the housing",
                   "the back of the housing, which S3 does not show"],
    min_wall=t, min_hole=v("bolt_hole"),
    section_axis="x", view=(0.35, -1.0, 0.45),
    role="The BE-4's oxidizer boost pump raises the pressure of the liquid oxygen arriving from the tank so the main "
         "oxidizer turbopump does not cavitate; it is driven by a multi-stage hydraulic turbine. Blue Origin printed the "
         "housing as one aluminum part with integral flow passages and printed the turbine stages, nozzles and rotors "
         "in Monel; the printed OBP was first tested with a main pump in 2016 (S1, S3). The BE-4 powers Vulcan Centaur "
         "(first flight January 2024) and New Glenn (S2); whether flight engines keep this printed housing is not "
         "stated.",
    method="""
1. S3's photo (630 x 812 px copy) shows the printed housing on a bench, seen from slightly above, with a technician
   measuring its top face. Silhouette widths and heights were read on a pixel grid: flange 289 px, step ring 269 px,
   lower barrel 267 px, bulge 292 px at its widest, top collar 217 px; flange bottom to collar top 284 px.
2. Scale: the technician's eyeglass frame (91 px, taken as 138 +-8 mm) and head breadth (116 px, about 155 mm)
   give 1.34-1.52 mm/px at his face; his face is roughly 0.15 m behind the housing's axis, so the axis scale is taken
   as 1.25 mm/px (+-20 %). The -4 AN fittings' 9/16 in hexes (about 12 px) and a #10 bolt pitch for the 40 flange
   holes are consistent with it.
3. The profile is revolved (the bulge as a spline through six silhouette points); the side cover (84 px, 8 bolts,
   hex plug) sits 19 degrees right of the camera axis, with two fittings below it and one on the left.
4. Inside, which S3 does not show, a plausible layout: a 240 mm inlet bore, an annular turbine-drive manifold
   filling the bulge with 24 feed holes into the bore, and below it the discharge cavity, a 7 mm shell inside the
   barrel with a conical roof (self-supporting when printed upright), a 300 mm outlet through the flange and a hub
   on five struts.
""",
    section_suggestion="a full-size 11 mm slice through the bulge at the feed-hole height (manifold, 7 mm walls, one "
                       "6 mm feed hole), about 100 x 47 mm on the T3 plate; or a 0.1x model on the D40 plate",
    print_note="""
At about 362 x 362 x 355 mm the housing is far beyond FT-1's beds (best is about 0.1x on the D40 plate, which brings
the 7 mm walls to 0.7 mm and the 5 mm bolt holes to 0.5 mm). The useful full-size test is an 11 mm slice through
the bulge at the feed-hole height, cut to a 100 x 47 mm arc on the T3 plate: it holds the outer wall, the
manifold's closed annular passage, the bore wall and a feed hole, which is the integral-passage feature Blue
Origin printed the housing for.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.1, angtol=0.25)
