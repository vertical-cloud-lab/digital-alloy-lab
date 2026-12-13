"""JPL ADAMSS (Additive Design and Manufacturing of SmallSat Structures) single-piece 11.1 L ammonia propellant tank,
LPBF AlSi10Mg, FY21 (tested at 380 psi operating, 570 psi proof, burst above 1500 psi). Reconstruction for issue
430: a toroidal tank with a teardrop section round a conical central bore (the tank doubles as primary
structure), drawn from the section in JPL's poster (Fig. 1) and sized so the cavity holds the stated 11.1 L.
Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive Design and Manufacturing of SmallSat Structures (ADAMSS), FY21 R&TD poster R19039",
           "NASA JPL", "2021", "https://www.jpl.nasa.gov/site/research/media/posters/2021/R19039p.pdf",
           "Caltech/JPL, 'Copyright 2021. All rights reserved.' (cited only)",
           "text: 11.1 L ammonia tank at 380 psi, single piece in AlSi10Mg by LPBF, 9.3 kg (FY20 two-piece) to 6.5 kg "
           "with fittings, proof 570 psi, cyclic 380 psi, 30 g x/y vibration pressurized, burst above 1500 psi; "
           "Fig. 1: section of the 1-piece design with stated walls (6.5 mm sidewall, 3 mm minimum top knuckle, "
           "13 mm maximum bottom knuckle) and 2x 11 mm port holes for 1/4-18 NPT; Figs. 2-3, 5: topology-optimized "
           "ribs; Fig. 6: test photo"),
]
# S1 Fig. 1 (687 px poster image): outer contour of the left lobe, pixels (x, y); axis at x = 440, tip at y = 185
AX, TIP = 440, 185
CONTOUR_PX = [(370, 185), (364, 183), (354, 175), (343, 165), (332, 155), (323, 145), (314, 135), (305, 125),
              (295, 115), (285, 105), (279, 95), (277, 85), (278, 75), (281, 65), (288, 55), (297, 47), (310, 43),
              (325, 45), (335, 50), (347, 65), (353, 95), (359, 125), (366, 155), (373, 178)]
P = [(AX - x, TIP - y) for x, y in CONTOUR_PX]  # (r, z) in px

d = {
    "cavity_volume": Dim(11.1, "S1 text (stated 11.1 liter)", "+-0.05 L", unit="L",
                         note="sets the drawing scale: the Fig. 1 contour is scaled until its 6.5 mm-offset cavity "
                              "holds 11.1 L"),
    "sidewall": Dim(6.5, "S1 Fig. 1 callout (stated 6.5 mm sidewall thickness)", "+-0.1 mm"),
    "top_knuckle": Dim(3.0, "S1 Fig. 1 callout (stated 3 mm minimum top knuckle wall)", "+-0.1 mm"),
    "bottom_knuckle_max": Dim(13.0, "S1 Fig. 1 callout (stated 13 mm maximum bottom knuckle wall); here it follows "
                                    "from offsetting the sharp tip", "+-3 mm"),
    "port_hole": Dim(11.0, "S1 Fig. 1 callout (stated 2x 11 mm port holes, tapped 1/4-18 NPT afterwards)", "+-0.1 mm"),
    "port_count": Dim(2, "S1 Fig. 1 (stated 2x)", "exact", unit="count"),
    "port_boss": Dim(22.0, "S1 Fig. 1, small bosses round the ports (est. size)", "+-5 mm"),
}


def area_centroid(poly):
    a = cx = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
    a /= 2
    return abs(a), cx / (6 * a)


def offset(poly, t):
    """Inward vertex offset of a convex closed polygon; t is a list of distances per vertex."""
    n = len(poly)
    sgn = 1 if sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) > 0 else -1
    out = []
    for i in range(n):
        (xp, yp), (x, y), (xn, yn) = poly[i - 1], poly[i], poly[(i + 1) % n]
        def nrm(ax, ay, bx, by):
            dx, dy = bx - ax, by - ay
            ln = math.hypot(dx, dy)
            return -dy / ln * sgn, dx / ln * sgn
        n1, n2 = nrm(xp, yp, x, y), nrm(x, y, xn, yn)
        nx, ny = n1[0] + n2[0], n1[1] + n2[1]
        ln = math.hypot(nx, ny)
        nx, ny = nx / ln, ny / ln
        c = max(0.3, nx * n1[0] + ny * n1[1])
        out.append((x + nx * t[i] / c, y + ny * t[i] / c))
    return out


def walls(poly_mm):
    zmax = max(z for _, z in poly_mm)
    return [d["top_knuckle"].value if z > 0.94 * zmax else d["sidewall"].value for _, z in poly_mm]


def cavity_l(s):
    pm = [(r * s, z * s) for r, z in P]
    a, rc = area_centroid(offset(pm, walls(pm)))
    return 2 * math.pi * rc * a / 1e6


lo, hi = 0.3, 3.0
for _ in range(60):  # bisection on the drawing scale (mm per poster pixel)
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if cavity_l(mid) < d["cavity_volume"].value else (lo, mid)
SCALE = (lo + hi) / 2
d["drawing_scale"] = Dim(round(SCALE, 4), "derived: scale at which the S1 Fig. 1 contour, offset by the stated walls, "
                                          "holds 11.1 L", "+-5 %", unit="mm/px",
                         note="cross-check: the 11 mm port reads about 7 px in Fig. 1, i.e. 1.4-1.6 mm/px")
OUT = [(r * SCALE, z * SCALE) for r, z in P]
INN = offset(OUT, walls(OUT))


def catmull_rom(pts, k=4):
    """Densify a closed point loop with a centripetal-free (uniform) Catmull-Rom spline, k points per span."""
    out, n = [], len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(k):
            t = j / k
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    return out


def poly_wire(pts):
    v = [cq.Vector(r, 0, z) for r, z in pts]
    return cq.Wire.makePolygon(v + [v[0]])


# one face with the cavity as an inner wire, revolved once (piecewise-linear contour: robust booleans)
_face = cq.Face.makeFromWires(poly_wire(catmull_rom(OUT)), [poly_wire(catmull_rom(INN))])
_shell = cq.Solid.revolve(_face, 360, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
tank = cq.Workplane("XY").add(_shell)
# ports: 2x 11 mm holes through small bosses on the top knuckle (vertical axis), 180 deg apart
zt = max(z for _, z in OUT)
r_port = 0.88 * max(r for r, _ in OUT)
for a in (90.0, 270.0):  # clear of the revolve seam in the XZ plane
    x, y = r_port * math.cos(math.radians(a)), r_port * math.sin(math.radians(a))
    tank = tank.union(cq.Workplane("XY").workplane(offset=zt - 12).center(x, y)
                      .circle(d["port_boss"].value / 2).extrude(14))
    tank = tank.cut(cq.Workplane("XY").workplane(offset=zt - 20).center(x, y)
                    .circle(d["port_hole"].value / 2).extrude(30))

OD = 2 * max(r for r, _ in OUT)
H = zt
part = Part(
    slug="jpl-adamss-single-piece-ammonia-tank",
    name="JPL ADAMSS single-piece 11.1 L ammonia tank (LPBF AlSi10Mg, FY21)",
    catalog_id="jpl-adamss-single-piece-ammonia-tank",
    material="AlSi10Mg",
    process="LPBF",
    grade="C",
    grade_reason="the shape is the section in JPL's poster (S1 Fig. 1), whose wall thicknesses and port size are stated "
                 "(B); the absolute size is derived from the stated 11.1 L cavity and checked against the 11 mm port, "
                 "so about +-5 %. The FY21 topology-optimized ribs (S1 Figs. 3, 5) are not drawn.",
    sources=S,
    dims=d,
    plausible=["the port bosses' size and the ports' positions round the top (Fig. 1 shows two, on opposite sides)",
               "a Catmull-Rom curve through 24 points read off Fig. 1 for the lobe contour (cavity about 11.1-11.3 L)"],
    pins_down=["topology: a toroidal tank with a teardrop section, big end up, whose inner wall forms a conical "
               "central bore through which loads are driven (S1 text and Fig. 1)",
               f"walls: 6.5 mm sidewall, 3 mm top knuckle, about 13 mm at the bottom knuckle; 2 x 11 mm ports (S1 Fig. 1)",
               f"size: about {OD:.0f} mm across and {H:.0f} mm tall, so the cavity holds the stated 11.1 L"],
    still_guessed=["the internal and external ribs of the final FY21 design (S1 Figs. 3, 5): not drawn",
                   "the exact contour (read from a 687 px poster figure, +-1 px = +-1.4 mm)"],
    min_wall=d["top_knuckle"].value,
    min_hole=d["port_hole"].value,
    section_axis="y",
    view=(1.0, -1.0, 0.7),
    role="Propellant tank and primary structure in one for JPL's Cupid's Arrow SmallSat reference mission: 11.1 L of "
         "ammonia at 380 psi in a toroidal tank whose conical central bore carries the spacecraft loads, printed as "
         "one AlSi10Mg piece (FY21), cutting the FY20 two-piece design's 9.3 kg to 6.5 kg with fittings and passing "
         "proof (570 psi), cyclic, 30 g pressurized vibration, sine-burst and burst (above 1500 psi) tests (S1).",
    method="""
1. The lobe contour is read off S1 Fig. 1 (the single-piece design's section, 687 px poster image) as 24 points,
   with the axis midway between the two lobes.
2. Walls from the Fig. 1 callouts: 6.5 mm sidewall, 3 mm at the top knuckle; the bottom knuckle's thickening
   (stated 13 mm maximum) falls out of offsetting the sharp tip.
3. The drawing scale is solved so the offset cavity holds the stated 11.1 L (Pappus' theorem on the inner
   contour): 1.40 mm per poster pixel. The 11 mm ports, about 7 px in Fig. 1, agree within the reading error.
4. Two 11 mm port holes with small bosses are put on the top knuckle, 180 deg apart.
""",
    section_suggestion="a full-size 11 mm-tall, 100 mm-long chord slice of the 6.5 mm sidewall with the 3 mm top knuckle and an 11 mm port boss, on the T3 plate",
    print_note=f"""
At about {OD:.0f} x {OD:.0f} x {H:.0f} mm the tank is far beyond FT-1 (best whole-part scale 0.075). Print a
full-size coupon instead: an 11 mm-tall slice of the top knuckle with one 11 mm port boss and the 6.5 mm wall, on
the T3 plate, in AlSi10Mg, which is the tank's own alloy. That checks the thin 3 mm knuckle over the cavity (a
downward-facing curved overhang) and the port boss.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(tank.val()), HERE, tol=0.1, angtol=0.25)
