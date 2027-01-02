"""Baker Hughes NovaLT12 first-stage high-pressure turbine nozzle (S1N) sector, DMLM in NP110, HIP and heat treated;
five AM sectors in a 22-sector ring, more than 20,000 h by 2023. Reconstruction for issue 578 (grade D): Tripoli et
al. (IGTC 2023) state the sector count, process, alloy family and validation; no size is public, so the ring is sized
from the ~12 MW class. Each sector is drawn as a doublet (two airfoils between two platforms). Run through the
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
    Source("S1", "Additive Manufacturing Gas Turbine High Pressure Nozzles: Design and Validation (Tripoli, Wluka, "
           "Colantoni, Del Turco)", "Baker Hughes / Nuovo Pignone, 11th International Gas Turbine Conference (IGTC "
           "2023)", "2023", "", "copyrighted, cited only",
           "NovaLT12 S1N cooled nozzle ring of 22 sectors; DMLM in NP110 (gamma-prime Ni superalloy of the Rene 108 / "
           "CM247LC family, patent EP3426811B1), HIP, heat treatment and machining; prototype ring with cast and AM "
           "'rainbow' sectors completed 56 cycles and 81 firing hours; five AM sectors in a commercial NovaLT12 ran "
           "more than 20,000 h, borescope every 8,000 h; trailing-edge hub fillet the most demanding location; "
           "geometry in Figs. 2-5 (as cited in the Edison answers; no dimensions)"),
    Source("S2", "Nickel-based superalloy for additive manufacturing (patent EP3426811B1)", "Baker Hughes",
           "n.d.", "https://patents.google.com/patent/EP3426811B1", "copyrighted, cited only",
           "NP110 alloy (as cited in the Edison answer; not read here)"),
]
d = {
    "sectors": Dim(22, "S1: 22 sectors in the S1N ring", "stated", unit="count"),
    "airfoils_per_sector": Dim(2, "est.: doublet sectors, 44 vanes (S1 states sectors, not vanes per sector)", "+-1",
                               unit="count"),
    "r_in": Dim(150.0, "est.: ~12 MW class, first-stage nozzle", "+-20 %"),
    "span": Dim(38.0, "est.", "+-30 %"),
    "chord": Dim(42.0, "est.", "+-30 %"),
    "turning": Dim(70.0, "est.: typical first-stage nozzle", "+-10 deg", unit="deg"),
    "tmax": Dim(0.30, "est.", "+-0.05", unit="-"),
    "te_thk": Dim(1.4, "est.", "+-0.5"),
    "platform_t": Dim(4.0, "est.", "+-1.5"),
    "cavity_wall": Dim(1.6, "plausible", "+-0.6"),
    "film_hole": Dim(0.6, "plausible", "unknown"),
    "film_rows": Dim(4, "plausible: film rows on the airfoil", "+-2", unit="count"),
    "te_slots": Dim(8, "plausible", "+-4", unit="count"),
}
V = cq.Vector
NS = int(d["sectors"].value)
NA = int(d["airfoils_per_sector"].value)
r_in = d["r_in"].value
H = d["span"].value
r_out = r_in + H
c, tr, tm, te = d["chord"].value, d["turning"].value, d["tmax"].value, d["te_thk"].value
pt = d["platform_t"].value
sec = 360.0 / NS


def camber(c, turn, m=60):
    a1 = -math.radians(turn)
    xs, ys = [0.0], [0.0]
    for i in range(m):
        ph = a1 * (i + 0.5) / m
        xs.append(xs[-1] + math.cos(ph) / m)
        ys.append(ys[-1] + math.sin(ph) / m)
    L = c / math.hypot(xs[-1], ys[-1])
    xs = [x * L for x in xs]
    ys = [y * L for y in ys]
    cx, cy = xs[m // 2], ys[m // 2]
    return [(x - cx, y - cy) for x, y in zip(xs, ys)], a1


def half_t(s):
    return 5 * tm * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4) + 0.5 * te * s


def offs(inset, s0, s1, n, m=60):
    cam, a1 = camber(c, tr)
    up, lo = [], []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * ((i / n) ** 1.5 if s0 == 0 else i / n)
        k = min(int(round(s * m)), m)
        ph = a1 * k / m
        yt = max(half_t(s) - inset, 0.3)
        nx, ny = -math.sin(ph), math.cos(ph)
        up.append((cam[k][0] + nx * yt, cam[k][1] + ny * yt, nx, ny))
        lo.append((cam[k][0] - nx * yt, cam[k][1] - ny * yt, -nx, -ny))
    return up, lo, cam, a1


def profile(up, lo, z0):
    u = [p[:2] for p in up]
    l = [p[:2] for p in lo]
    wp = cq.Workplane(cq.Plane(origin=(0, 0, z0), xDir=(1, 0, 0), normal=(0, 0, 1)))
    return wp.moveTo(*u[0]).spline(u[1:], includeCurrent=True).lineTo(*l[-1]).spline(l[::-1][1:], includeCurrent=True).close()


def place(shape, ang):
    """Local frame (airfoil extruded along z = radial) to ring frame: z -> radial x, chord x -> -axial z."""
    return shape.rotate(V(0, 0, 0), V(0, 1, 0), 90).rotate(V(0, 0, 0), V(0, 0, 1), ang)


def sector(r1, r2, a0, a1, z0, z1):
    ring = cq.Workplane("XY").workplane(offset=z0).circle(r2).circle(r1).extrude(z1 - z0)
    big = 3 * r2
    pts = [(0, 0)] + [(big * math.cos(math.radians(a)), big * math.sin(math.radians(a))) for a in (a0, (a0 + a1) / 2, a1)]
    return ring.intersect(cq.Workplane("XY").workplane(offset=z0 - 1).polyline(pts).close().extrude(z1 - z0 + 2))


up, lo, cam, a_te = offs(0.0, 0.0, 1.0, 14)
cu, cl, _, _ = offs(d["cavity_wall"].value, 0.12, 0.70, 10)
ax0, ax1 = -c / 2 - 6.0, c / 2 + 6.0
body = sector(r_in - pt, r_in, -sec / 2, sec / 2, ax0, ax1)
body = body.union(sector(r_out, r_out + pt, -sec / 2, sec / 2, ax0, ax1))
for z in (ax0 + 1.0, ax1 - 4.0):                     # hooks on the outer platform
    body = body.union(sector(r_out + pt - 0.5, r_out + pt + 6.0, -sec / 2 + 1.0, sec / 2 - 1.0, z, z + 3.0))
angs = [(-sec / 2 + sec * (i + 0.5) / NA) for i in range(NA)]
for a in angs:
    af = profile(up, lo, r_in - 1.0).extrude(H + 2.0).val()
    body = body.union(cq.Workplane().add(place(af, a)))
tools = []
for a in angs:
    cav = profile(cu, cl, r_in + 2.5).extrude(H + pt + 3.0).val()          # open through the outer platform (feed)
    tools.append(place(cav, a))
    tex, tey = cam[-1][0], cam[-1][1]
    for i in range(int(d["te_slots"].value)):
        z = r_in + 4.0 + (H - 8.0) * i / (d["te_slots"].value - 1)
        L_ = 0.26 * c + 2.0
        slot = cq.Solid.makeBox(L_, 0.8, 2.0, V(-L_ / 2, -0.4, -1.0)).rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(a_te))
        tools.append(place(slot.translate(V(tex - math.cos(a_te) * (L_ / 2 - 1.0), tey - math.sin(a_te) * (L_ / 2 - 1.0), z)), a))
    nrows = int(d["film_rows"].value)
    for row, (side, s) in enumerate([(up, 0.06), (lo, 0.06), (up, 0.35), (lo, 0.35)][:nrows]):
        k = min(int(s * 14), 13)
        p = side[k + 1]
        for zz in (r_in + 8.0, r_in + 14.0, r_in + 20.0, r_in + 26.0, r_in + 32.0):
            ni, nj = p[2], p[3]
            h = cq.Solid.makeCylinder(d["film_hole"].value / 2, d["cavity_wall"].value + 3.0,
                                      V(p[0] - ni * 2.0, p[1] - nj * 2.0, zz), V(ni, nj, 0.0))
            tools.append(place(h, a))
for tl in tools:
    body = body.cut(cq.Workplane().add(tl))
body = body.translate((-(r_in + r_out) / 2, 0, 0))

part = Part(
    slug="baker-hughes-novalt12-am-s1n-nozzle-sector",
    name="Baker Hughes NovaLT12 S1N first-stage nozzle sector (DMLM, NP110), doublet sector of a 22-sector ring",
    catalog_id="baker-hughes-novalt12-am-s1n-nozzle-sector",
    material="CM247LC",
    process="DMLM",
    grade="D",
    grade_reason="Tripoli et al. (S1) give the 22-sector ring, process, alloy family and test record, but no "
                 "dimension is published; the ring size comes from the ~12 MW class and the airfoil, platforms and "
                 "cooling are plausible.",
    sources=S,
    dims=d,
    plausible=["150 mm inner radius, 38 mm span, 42 mm chord, two airfoils per sector", "a hollow airfoil with "
               "0.6 mm film holes and 8 trailing-edge slots, feed open through the outer platform", "plain "
               "platforms with two hooks (the real ones have seals and splitlines)", "density: NP110 is a "
               "proprietary gamma-prime Ni superalloy of the Rene 108 / CM247LC family, so CM247LC's density is used"],
    pins_down=["22 sectors in the NovaLT12 S1N ring; five AM sectors in a commercial unit (S1)",
               "DMLM in NP110 (Rene 108 / CM247LC family), then HIP, heat treatment and machining (S1, S2)",
               "prototype ring with cast and AM sectors: 56 cycles, 81 firing hours; commercial: more than 20,000 h, "
               "borescope every 8,000 h (S1)", "the trailing-edge hub fillet is the most demanding location (S1)"],
    still_guessed=["all dimensions", "airfoils per sector", "the internal cooling scheme", "platform detail"],
    min_wall=d["cavity_wall"].value,
    min_hole=d["film_hole"].value,
    section_axis="z",
    section_at=1.3,
    view=(1.0, -1.2, 0.8),
    role="First-stage high-pressure turbine nozzle of the Baker Hughes NovaLT12 (about 12 MW) gas turbine: a ring of "
         "22 sectors that turns the combustor gas onto the first rotor. Baker Hughes prints sectors by DMLM in NP110; "
         "five AM sectors ran more than 20,000 h in a commercial unit by 2023 (S1).",
    method="""
1. S1 gives the ring (22 sectors), process, alloy family and validation, with figures but no dimensions.
2. The ring is sized from the ~12 MW class: 150 mm inner radius, 38 mm span, 42 mm chord, 360/22 = 16.4 deg per
   sector, taken as a doublet.
3. Airfoil: cambered NACA-like section turning 70 deg; hollow with a 1.6 mm wall, four film rows of 0.6 mm holes and
   8 trailing-edge slots; platforms 4 mm; all plausible.
""",
    section_suggestion="one airfoil with its platform strips cut to 11 mm of span (42 mm chord, hollow wall and film holes) "
                       "full size on the T3 plate",
    print_note="""
The sector (about 80 x 55 x 38 mm) is too tall for FT-1's 11 mm build. A full-size 11 mm span slice of one airfoil
fits the T3 plate; the 0.6 mm film holes are under FT-1's clearing limit and the 1.6 mm wall is fine.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
