"""Copper-nickel angle valve body (PL114) for USS Pennsylvania (SSBN 735), the 100th part printed at the Navy's
Additive Manufacturing Center of Excellence in Danville, Virginia, on an EOS M400 (laser powder bed fusion), requested
by Puget Sound Naval Shipyard (reported August 2024). Grade D: no photo, size or drawing is published, so this is a
typical small copper-nickel angle valve body with NPS 1-1/2 socket ends and a bolted bonnet. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "AUSTAL USA Expands Advanced Technology Operations", "Seapower Magazine (Navy League)", "2024-08-19",
           "https://seapowermagazine.org/austal-usa-expands-advanced-technology-operations/", "copyrighted, cited only",
           "copper-nickel angle valve (PL114), the AM CoE's 100th part, EOS M400 laser powder bed fusion, requested by "
           "Puget Sound Naval Shipyard for USS Pennsylvania (SSBN 735); text only"),
    Source("S2", "ASME B16.11, Forged fittings, socket-welding and threaded (socket dimensions for NPS 1-1/2)", "ASME",
           "2021", "https://www.asme.org/codes-standards/find-codes-standards/b16-11-forged-fittings-socket-welding-threaded",
           "standard, cited only", "socket bore and minimum socket depth for NPS 1-1/2"),
]
d = {
    "nps_od": Dim(48.3, "standard: NPS 1-1/2 pipe OD (assumed size; S1 gives none)", "size assumed"),
    "socket_d": Dim(49.0, "S2: B16.11 socket bore for NPS 1-1/2 (48.3 mm pipe)", "+-0.3 mm"),
    "socket_depth": Dim(13.0, "S2: B16.11 minimum socket depth for NPS 1-1/2", "min"),
    "port_od": Dim(70.0, "est.: socket end OD with a 10 mm wall around the socket", "+-8 mm"),
    "bore": Dim(38.0, "est.: NPS 1-1/2 Sch 80 bore", "+-4 mm"),
    "c_to_e": Dim(95.0, "est.: center to end of a small angle valve, both ports", "+-15 mm"),
    "body_d": Dim(105.0, "est.: round body around the seat and disc chamber", "+-15 mm"),
    "bonnet_flange_d": Dim(120.0, "est.: bonnet flange for six 1/2 in studs", "+-15 mm"),
    "bonnet_flange_t": Dim(16.0, "est.: bonnet flange thickness", "+-4 mm"),
    "bonnet_bore": Dim(62.0, "est.: bonnet bore for the disc and its guide", "+-8 mm"),
    "seat_d": Dim(38.0, "est.: full-port seat for NPS 1-1/2", "+-5 mm"),
    "n_studs": Dim(6, "est.: six studs on the bonnet flange", "+-2", unit="studs"),
    "stud_tap": Dim(10.7, "est.: tap drill for 1/2 in studs", "+-1 mm"),
    "wall": Dim(8.0, "est.: LPBF CuNi body wall after machining", "+-3 mm"),
}
v = lambda k: float(d[k].value)
ce, Db = v("c_to_e"), v("body_d")
zf = 40.0  # top of the round body; the bonnet flange sits on it
# body: sphere-ish round chamber at the origin, inlet port down (-Z), outlet port sideways (+X), bonnet flange on top
body = cq.Workplane("XY").sphere(Db / 2)
body = body.intersect(cq.Workplane("XY").box(Db + 2, Db + 2, Db).translate((0, 0, zf - Db / 2)))
body = body.union(cq.Workplane("XY").workplane(offset=zf - 1).circle(v("bonnet_flange_d") / 2).extrude(v("bonnet_flange_t") + 1))
body = body.union(cq.Workplane("XY").workplane(offset=-ce).circle(v("port_od") / 2).extrude(ce))  # inlet (down)
body = body.union(cq.Workplane("YZ").circle(v("port_od") / 2).extrude(ce))  # outlet (+X)
# inside: inlet bore up to the seat, a seat partition, the disc chamber above it, the outlet bore from the chamber
w = v("wall")
z_seat = -12.0
cuts = [
    cq.Workplane("XY").workplane(offset=-ce - 1).circle(v("bore") / 2).extrude(ce + 1 + z_seat),  # inlet bore to the seat
    cq.Workplane("XY").workplane(offset=z_seat - 0.01).circle(v("seat_d") / 2).extrude(8.02),  # seat orifice
    cq.Workplane("XY").workplane(offset=z_seat + 8).circle(v("bonnet_bore") / 2).extrude(zf + v("bonnet_flange_t") - z_seat),
    cq.Workplane("YZ").workplane(offset=v("bonnet_bore") / 2 - 4).center(0, 8.0).circle(v("bore") / 2)
    .extrude(ce - v("bonnet_bore") / 2 + 5),  # outlet bore from the disc chamber
]
for c in cuts:
    body = body.cut(c)
sd = v("socket_depth")
body = body.cut(cq.Workplane("XY").workplane(offset=-ce - 1).circle(v("socket_d") / 2).extrude(sd + 1))  # inlet socket
body = body.cut(cq.Workplane("YZ").workplane(offset=ce - sd).circle(v("socket_d") / 2).extrude(sd + 1))  # outlet socket
n = int(v("n_studs"))
r_st = (v("bonnet_flange_d") / 2 + v("bonnet_bore") / 2) / 2 + 2.0
pts = [(r_st * math.cos(2 * math.pi * (k + 0.5) / n), r_st * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
body = body.cut(cq.Workplane("XY").workplane(offset=zf + v("bonnet_flange_t") - 18.0).pushPoints(pts)
                .circle(v("stud_tap") / 2).extrude(19.0))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="amcoe-ssbn735-cuni-angle-valve-pl114", sources=S, dims=d,
    name="Copper-nickel angle valve body (PL114), USS Pennsylvania (SSBN 735): LPBF on an EOS M400 at the Navy's AM Center of Excellence",
    catalog_id="amcoe-ssbn735-cuni-angle-valve-pl114",
    material="CuNi 70/30 (C71500)",
    process="Laser powder bed fusion (EOS M400), machined (est.)",
    grade="D",
    grade_reason="no photo, size or drawing is published (S1 is text only); a typical NPS 1-1/2 copper-nickel angle valve "
                 "body with B16.11 socket ends and a bolted bonnet is drawn.",
    plausible=["NPS 1-1/2 size and socket ends (B16.11)", "round body, inlet from below and outlet to the side, seat "
               "partition and disc chamber", "six tapped stud holes for a bolted bonnet", "70/30 CuNi (S1: copper-nickel)"],
    pins_down=["an angle valve in copper-nickel, printed by laser powder bed fusion on an EOS M400 (S1)",
               "for USS Pennsylvania (SSBN 735), requested by Puget Sound Naval Shipyard; the center's 100th part (S1)"],
    still_guessed=["every dimension", "end connections", "bonnet and trim", "the system it serves"],
    min_wall=8.0, min_hole=10.7,
    section_axis="y", section_at=0.0, view=(0.9, -1.0, 0.6),
    role="Angle valve in a copper-nickel piping system of an Ohio-class SSBN (the system is not named in S1); printed in "
         "place of a cast or forged body.",
    method="S1 gives the valve type, alloy family, machine, boat and requester, and nothing about the geometry. The model "
           "is a typical small angle valve: a round body 105 mm across with the inlet port entering from below and the "
           "outlet leaving sideways, both 95 mm from the center and ending in NPS 1-1/2 socket ends (B16.11: 49.0 mm "
           "bore, 13 mm deep); a 38 mm seat in a partition above the inlet, a 62 mm disc chamber above it and a 120 mm "
           "bonnet flange with six tapped stud holes.",
    section_suggestion="an 11 mm slab through both port axes (108 x 47 mm around the seat and the elbow of the flow path) fits T3 at full size",
    print_note="About 120 x 155 x 151 mm in the model: larger than FT-1's beds. Print a full-size 11 mm slab through both "
               "port axes around the seat (the turn of the flow path and the seat partition), or the whole body at about "
               "0.12x on D40. CuNi is the material to test (see ANCHORS.md, anchor 1).",
    notes="Only the type (angle valve), alloy family, machine, boat and requester are published. The system is not named; "
          "the part is kept because nothing in the source ties it to the reactor or propulsion plant (as for the CVN 80 "
          "manifold).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
