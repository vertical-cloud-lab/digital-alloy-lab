"""Downhole Emerging Technologies Diamond ETIP all-metal geothermal packer: printed sleeve (Inconel 718, GE Additive X Line
2000R, 482.6 mm tall, OD over 119.4 mm). Reconstruction for issue 578 (grade D): S1 states height, OD over 119.4 mm,
alloys, machines and that the expansion rings have internal features under their outer walls; the bore, ring seats,
setting gallery and ports are plausible. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Metal 3D printing provides design freedom, durability in geothermal energy application", "Protolabs",
           "c. 2023", "https://www.protolabs.com/resources/success-stories/downhole-emerging-technologies/",
           "copyrighted, cited only",
           "packer sleeve: Inconel 718, GE Additive X Line 2000R, 19 in (482.6 mm) tall, OD more than 4.7 in (119.4 mm), an early DMLS iteration, stress relieved and machined to thread each end; expansion rings: 316L or 17-4 (H900) on an M2, single or stacked, solution annealed and EDM cut from the plate, accordion-like with internal features under the outer walls; 5 iterations, 20 prototypes; slots, ports, wall and ring count not stated"),
]
d = {
    "height": Dim(482.6, "S1 (stated: 19 in)", "+-0.5"),
    "od": Dim(119.4, "S1 (stated: more than 4.7 in = 119.4 mm; taken as the lands' OD)", "+0, - unknown"),
    "bore": Dim(80.0, "est.: leaves a ~20 mm wall for the setting gallery; no bore is stated", "+-15"),
    "end_od": Dim(112.0, "est.: reduced OD at the machined thread ends", "+-6"),
    "end_len": Dim(60.0, "est.: thread length at each end", "+-15"),
    "seat_len": Dim(300.0, "est.: ring-seat zone between the thread ends (482.6 - 2 x 60 less shoulders)", "+-40"),
    "seat_count": Dim(6, "plausible: stacked accordion rings (S1: single or stacked)", "+-3", unit="count"),
    "seat_depth": Dim(6.0, "plausible", "+-3"),
    "seat_w": Dim(40.0, "plausible", "+-10"),
    "gallery_r": Dim(4.0, "plausible: radial height of each internal setting gallery", "+-2"),
    "gallery_h": Dim(24.0, "plausible", "+-6"),
    "port_dia": Dim(3.0, "plausible: bore-to-gallery ports", "+-1"),
    "port_count": Dim(8, "plausible per gallery", "+-4", unit="count"),
}
H, OD, BORE = d["height"].value, d["od"].value, d["bore"].value
RO, RI = OD / 2, BORE / 2
EO, EL = d["end_od"].value / 2, d["end_len"].value
N, SD, SW = int(d["seat_count"].value), d["seat_depth"].value, d["seat_w"].value
GR, GH = d["gallery_r"].value, d["gallery_h"].value
PD, NP = d["port_dia"].value, int(d["port_count"].value)

prof = [(RI + 3, 0), (EO - 3, 0), (EO, 3), (EO, EL), (RO - 4, EL + 6), (RO, EL + 10), (RO, H - EL - 10),
        (RO - 4, H - EL - 6), (EO, H - EL), (EO, H - 3), (EO - 3, H), (RI + 3, H), (RI, H - 3), (RI, 3)]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
# internal thread reliefs and a stop shoulder at each end
for z0, z1 in ((10, EL - 10), (H - EL + 10, H - 10)):
    body = body.cut(cq.Workplane("XZ").polyline([(RI - 0.5, z0), (RI + 2.5, z0), (RI + 2.5, z1), (RI - 0.5, z1)]).close()
                    .revolve(360, (0, 0, 0), (0, 1, 0)))
zc = H / 2
pitch = (d["seat_len"].value - SW) / (N - 1)
rseat = RO - SD
rg0 = rseat - 5.0 - GR
for k in range(N):
    z = zc - d["seat_len"].value / 2 + SW / 2 + k * pitch
    body = body.cut(cq.Workplane("XY").workplane(offset=z - SW / 2).circle(RO + 1).circle(rseat).extrude(SW))
    body = body.cut(cq.Workplane("XY").workplane(offset=z - GH / 2).circle(rg0 + GR).circle(rg0).extrude(GH))
    ports = [cq.Solid.makeCylinder(PD / 2, rg0 + 2 - (RI - 1), cq.Vector((RI - 1) * math.cos(a), (RI - 1) * math.sin(a), z),
                                   cq.Vector(math.cos(a), math.sin(a), 0))
             for a in (2 * math.pi * j / NP for j in range(NP))]
    body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(ports)))

part = Part(
    slug="det-diamond-etip-all-metal-geothermal-packer",
    name="DET Diamond ETIP all-metal geothermal packer: printed Inconel 718 sleeve (482.6 mm tall, OD 119.4 mm)",
    catalog_id="det-diamond-etip-all-metal-geothermal-packer",
    material="IN718",
    process="DMLS (GE Additive X Line 2000R)",
    grade="D",
    grade_reason="S1 states the sleeve height (482.6 mm), its OD (over 119.4 mm), the alloy and machine, and that the expansion rings are accordion-like with internal features; it gives no bore, wall, thread, slot or port size and no drawing. The bore, thread-end reduction, ring seats, internal galleries and ports are plausible shapes, so only the envelope is pinned. The expansion rings are not modeled.",
    sources=S,
    dims=d,
    plausible=["80 mm bore (20 mm wall)", "six 40 mm ring seats, 6 mm deep, between the thread ends", "an internal gallery behind each seat joined to the bore by 8 ports of 3 mm", "112 mm thread ends 60 mm long with internal thread reliefs", "no printed supports, no machining stock"],
    pins_down=["sleeve 482.6 mm (19 in) tall, OD more than 119.4 mm (4.7 in), Inconel 718 on an X Line 2000R, the tallest DMLS part Protolabs had made (S1)", "stress relief then machined threads at each end (S1)", "expansion rings printed separately in 316L or 17-4 on an M2, accordion-like with internal features (S1)", "five design iterations and 20 prototypes; rock about 700 F (S1)"],
    still_guessed=["bore and wall", "thread type and length", "ring seat count and shape", "whether any setting gallery or port exists in the sleeve", "the expansion rings' geometry (not modeled)"],
    min_wall=round(rg0 - RI, 1) if rg0 - RI < (RO - SD) - (rg0 + GR) else round((RO - SD) - (rg0 + GR), 1),
    min_hole=PD,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.35),
    role="Sleeve of an all-metal, extreme-temperature retrievable isolation packer for geothermal wells (rock about 700 F): it carries the stacked metal expansion rings that seal against the casing, replacing elastomers that fail in the heat (S1).",
    method="""
1. S1 gives the sleeve height (482.6 mm), its OD (over 119.4 mm) and the alloys; the rings are accordion-like with internal features.
2. A revolved profile gives a 119.4 mm body, 112 mm thread ends 60 mm long and an 80 mm bore.
3. Six 40 mm external seats are cut for the rings; each has an internal gallery 5 mm below its floor, joined to the bore by 8 ports of 3 mm.
""",
    section_suggestion="an axial-plane slab 11 mm thick, 108 mm long and 47 mm across the wall (seat, gallery and ports) on the T3 plate, full size",
    print_note="""
The sleeve is 482.6 mm tall, so FT-1 prints a full-size axial slab through the wall instead: 108 mm along the axis, 47 mm
radially, 11 mm thick, with two seats, a gallery and ports. Print it standing with the axis vertical-equivalent: the
3 mm ports run horizontal and need the usual overhang care; they are above FT-1's hole threshold.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
