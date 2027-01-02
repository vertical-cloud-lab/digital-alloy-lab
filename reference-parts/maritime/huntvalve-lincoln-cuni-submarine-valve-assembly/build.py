"""Copper-nickel globe valve body for US Navy submarines (any class), wire-arc DED by Lincoln Electric, assembled by Hunt
Valve under an MSTIC contract (2024). Grade C: the body's outline is read from Fairbanks Morse Defense's photo of the
finished valve; the scale is set so the body is about 20 kg of the stated 32 kg assembly, and agrees with the bonnet
nuts. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Hunt Valve to produce first additively manufactured valve assembly for US Navy submarines", "Metal AM", "2024-04-09",
           "https://www.metal-am.com/hunt-valve-to-produce-first-additively-manufactured-valve-assembly-for-us-navy-submarines/",
           "copyrighted, cited only",
           "32 kg assembly, CuNi body by Lincoln Electric (wire arc), approved for any submarine class; photo hunt-valve.png "
           "(580 x 288 px, courtesy Fairbanks Morse Defense): left, the body being deposited; right, the finished valve "
           "side-on, used for the outline"),
    Source("S2", "Navy Expands 3D Printing to Frontline Fleet Operations in 2025", "NSWC Carderock / NAVSEA via DVIDS",
           "2026-01-21", "https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025",
           "US-gov public domain", "Hunt Valve among the partners expanding the fleet's AM catalog"),
]
# Scale (S1 right-hand photo, enlarged 2x): face to face 455 px, ports 140 px across, body 295 px across, body 230 px
# from the bonnet joint to the bottom. No dimension is printed, so the scale (0.6 mm/px) is set so the CuNi body is
# about 20 kg, leaving 12 kg of the stated 32 kg for the bonnet, handwheel, stem, disc and studs; the bonnet nuts
# (42 px, 25 mm) then sit between 1/2 in and 5/8 in heavy hex nuts, which fits a valve this size. +-20 %.
MMPX = 0.6
d = {
    "ftf": Dim(round(455 * MMPX), "S1 photo: 455 px port end to port end, at 0.6 mm/px", "+-20 %"),
    "port_od": Dim(round(140 * MMPX), "S1 photo: socket-weld ends 140 px across (fits NPS 2 sockets)", "+-20 %"),
    "body_d": Dim(round(295 * MMPX), "S1 photo: round upper body 295 px across", "+-20 %"),
    "upper_h": Dim(round(110 * MMPX), "S1 photo: round part 110 px tall below the bonnet joint", "+-20 %"),
    "lower_h": Dim(round(120 * MMPX), "S1 photo: flat-faced lower chamber 120 px tall", "+-20 %"),
    "lower_w": Dim(round(230 * MMPX), "S1 photo: lower chamber about 230 px wide", "+-20 %"),
    "lower_d": Dim(round(0.7 * 295 * MMPX), "est.: lower chamber depth, its flat face is seen head-on", "+-25 %"),
    "port_z": Dim(round(105 * MMPX), "S1 photo: port axes 105 px above the bottom", "+-20 %"),
    "mass_assembly": Dim(32.0, "S1 (stated)", "stated", unit="kg"),
    "socket_d": Dim(61.1, "standard: ASME B16.11 socket bore for NPS 2 (pipe OD 60.3 mm)", "+-0.3 mm"),
    "socket_depth": Dim(16.0, "standard: B16.11 minimum socket depth for NPS 2 is 16 mm", "min"),
    "bore": Dim(49.0, "est.: NPS 2 Sch 80 bore", "+-5 mm"),
    "bonnet_bore": Dim(90.0, "est.: bonnet bore for the disc and guide", "+-15 mm"),
    "lower_chamber": Dim(64.0, "est.: inlet chamber under the seat partition", "+-10 mm"),
    "seat_d": Dim(50.0, "est.: full-port seat for NPS 2", "+-8 mm"),
    "n_studs": Dim(10, "S1 photo: about 10 bonnet nuts", "+-2", unit="studs"),
    "stud_tap": Dim(13.5, "est.: tap drill for 5/8 in studs", "+-2 mm"),
    "wall": Dim(12.0, "est.: wire-arc DED wall after machining", "+-4 mm"),
}
v = lambda k: float(d[k].value)
L, Db = v("ftf"), v("body_d")
hl, hu = v("lower_h"), v("upper_h")
H = hl + hu
zp = v("port_z")
lower = (cq.Workplane("XY").rect(v("lower_w"), v("lower_d")).extrude(hl + 5)
         .edges("|Z").fillet(18.0).faces("<Z").edges().fillet(14.0))
upper = cq.Workplane("XY").workplane(offset=hl).circle(Db / 2).extrude(hu)
ports = cq.Workplane("YZ").workplane(offset=-L / 2).center(0, zp).circle(v("port_od") / 2).extrude(L)
body = lower.union(upper).union(ports)
# inside: bonnet bore down to the partition, seat orifice, lower (inlet) chamber, outlet into the upper chamber
w = v("wall")
z_part, t_part = zp + 1.0, 10.0
cuts = [
    cq.Workplane("XY").workplane(offset=z_part + t_part).circle(v("bonnet_bore") / 2).extrude(H),
    cq.Workplane("XY").workplane(offset=z_part - 1).circle(v("seat_d") / 2).extrude(t_part + 2),
    cq.Workplane("XY").workplane(offset=w).circle(v("lower_chamber") / 2).extrude(z_part - w),
]
for c in cuts:
    body = body.cut(c)
rb = v("bore") / 2
sd = v("socket_depth")


def bore(a, b):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(rb, (b - a).Length, a, (b - a).normalized()))


# port A (+X, inlet): inclined down into the lower chamber; port B (-X, outlet): level to the body wall, then
# inclined up into the bonnet chamber above the partition (so the flow must pass the seat)
body = body.cut(bore(cq.Vector(L / 2 - sd + 1, 0, zp), cq.Vector(10.0, 0, 30.0)))
kb = cq.Vector(-(Db / 2 - 5.0), 0, zp)
body = body.cut(bore(cq.Vector(-L / 2 + sd - 1, 0, zp), kb))
body = body.cut(bore(kb, cq.Vector(-10.0, 0, z_part + t_part + rb + 2)))
body = body.cut(cq.Workplane("XY").sphere(rb).translate((kb.x, kb.y, kb.z)))
for x_start in (L / 2 - sd, -L / 2 - 1):  # socket-weld sockets at both ends
    body = body.cut(cq.Workplane("YZ").workplane(offset=x_start).center(0, zp).circle(v("socket_d") / 2).extrude(sd + 1))
n = int(v("n_studs"))
r_st = Db / 2 - 12.0
pts = [(r_st * math.cos(2 * math.pi * (k + 0.5) / n), r_st * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
body = body.cut(cq.Workplane("XY").workplane(offset=H - 24.0).pushPoints(pts).circle(v("stud_tap") / 2).extrude(25.0))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="huntvalve-lincoln-cuni-submarine-valve-assembly", sources=S, dims=d,
    name="Copper-nickel globe valve body for US Navy submarines: wire-arc DED by Lincoln Electric, assembled by Hunt Valve",
    catalog_id="huntvalve-lincoln-cuni-submarine-valve-assembly",
    material="CuNi 70/30 (C71500)",
    process="Wire-arc DED (Lincoln Electric), machined; assembled by Hunt Valve",
    grade="C",
    grade_reason="outline read from the finished valve's photo (S1), scaled so the body is about 20 kg of the stated 32 kg "
                 "assembly (the bonnet nuts agree); the socket ends follow ASME B16.11 for NPS 2; the inside is a plain "
                 "globe pattern.",
    plausible=["NPS 2 socket-weld ends (B16.11 sockets)", "globe-pattern inside: inlet chamber under a partition with a 50 mm seat, outlet from the bonnet chamber",
               "ten tapped stud holes for the bolted bonnet", "70/30 CuNi (S1 says copper-nickel only)", "12 mm walls"],
    pins_down=["bolted-bonnet globe valve with a round upper body, a flat-faced lower chamber and two plain round ends marked "
               "A and B; bronze handwheel (S1 photo)", "32 kg assembly; CuNi body by wire-arc DED; approved for any US "
               "submarine class (S1)"],
    still_guessed=["absolute size (+-20 %; no printed dimension)", "end connection type and size", "every internal passage"],
    min_wall=10.0, min_hole=13.5,
    section_axis="y", section_at=0.0, view=(0.8, -1.0, 0.5),
    role="Seawater-service globe valve body (service not stated) offered for every US submarine class under MSTIC; "
         "reportedly the first AM valve assembly installed on a US submarine (S1).",
    method="Scaled from the finished valve in S1's photo pair (right half, enlarged 2x): 455 px between the port ends, ports "
           "140 px across with their axes 105 px above the bottom, a round upper body 295 px across and 110 px tall, and a "
           "flat-faced lower chamber about 230 px wide and 120 px tall. With no printed dimension, the scale (0.6 mm/px) "
           "makes the CuNi body about 20 kg, leaving about 12 kg of the stated 32 kg for the other parts; the bonnet nuts "
           "(42 px, 25 mm) agree with 1/2-5/8 in studs. The left photo (the body mid-deposition) shows the same round top, "
           "side bosses and boxy lower body.",
    section_suggestion="an 11 mm slab through the port axes, trimmed to 108 x 47 mm around the seat and partition, fits T3 at full size",
    print_note="About 273 x 177 x 138 mm: too big for FT-1 at full size. Print the whole body at about 0.13x on D40, or a "
               "full-size 108 x 47 x 11 mm slab through the seat partition and one socket end, which tests CuNi walls and "
               "the B16.11 socket at LPBF resolution.",
    notes="The service is not stated. Only the body is modeled; the bonnet, handwheel, stem, disc and studs are "
          "conventional parts made by Hunt Valve (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
