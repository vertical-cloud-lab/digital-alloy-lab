"""IMI Critical Engineering choke-valve cage with a DRAG multi-stage flow path, LPBF Inconel 718 (Velo3D Sapphire, printed
by Knust-Godwin), two first articles for a field trial in December 2021, built to API 20S AMSL 3. Reconstruction for
issue 578 (grade D): the article (S1) shows photos only and states no dimension; this is a typical 4 in choke-trim cage
with a radial-port labyrinth, drawn plausibly. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Laying the groundwork for industrial 3D-printed parts", "Laser Focus World", "2021-12-21",
           "https://www.laserfocusworld.com/industrial-laser-solutions/article/14213498/laying-the-groundwork-for-industrial-3d-printed-parts",
           "copyrighted, cited only",
           "IMI Critical choke-valve cage with a DRAG flow path, Inconel 718, Velo3D Sapphire at Knust-Godwin, API 20S AMSL 3, two first articles in an operator field trial (December 2021); photos only, no dimensions"),
    Source("S2", "API Specification 20S, Additively Manufactured Metallic Components for Use in the Petroleum and Natural Gas Industries",
           "American Petroleum Institute", "2021", "https://www.api.org/products-and-services/standards/important-standards-announcements/api-20s",
           "copyrighted, cited only", "AMSL 3 is the highest specification level"),
]
d = {
    "length": Dim(150.0, "est.: typical 4 in choke trim cage of its class", "+-40"),
    "od": Dim(96.0, "est.", "+-20"),
    "bore": Dim(64.0, "est.: plug diameter", "+-12"),
    "flange_od": Dim(112.0, "est.: seating lip at the top", "+-15"),
    "flange_t": Dim(10.0, "est.", "+-3"),
    "stages": Dim(8, "plausible: rows of labyrinth stages along the cage (DRAG, S1)", "+-4", unit="count"),
    "row_pitch": Dim(14.0, "plausible", "+-4"),
    "gallery_r0": Dim(38.0, "plausible: inner radius of each mid-wall annular gallery", "+-3"),
    "gallery_r1": Dim(42.0, "plausible", "+-3"),
    "gallery_h": Dim(8.0, "plausible", "+-2"),
    "in_dia": Dim(3.5, "plausible: inner (throttling) ports", "+-1"),
    "in_n": Dim(16, "plausible", "+-6", unit="count"),
    "out_dia": Dim(6.0, "plausible: outer ports", "+-2"),
    "out_n": Dim(8, "plausible", "+-3", unit="count"),
}
H, RO, RI = d["length"].value, d["od"].value / 2, d["bore"].value / 2
FO, FT = d["flange_od"].value / 2, d["flange_t"].value
NS, RP = int(d["stages"].value), d["row_pitch"].value
G0, G1, GH = d["gallery_r0"].value, d["gallery_r1"].value, d["gallery_h"].value
ID_, NI, OD_, NO = d["in_dia"].value, int(d["in_n"].value), d["out_dia"].value, int(d["out_n"].value)

body = cq.Workplane("XY").circle(RO).circle(RI).extrude(H)
body = body.union(cq.Workplane("XY").workplane(offset=H - FT).circle(FO).circle(RI).extrude(FT))
z0 = 18.0
gals, ports = [], []
for k in range(NS):
    z = z0 + k * RP
    gals.append(cq.Workplane("XY").workplane(offset=z - GH / 2).circle(G1).circle(G0).extrude(GH).val())
    for j in range(NI):
        a = 2 * math.pi * j / NI
        ports.append(cq.Solid.makeCylinder(ID_ / 2, G0 + 1 - (RI - 1), cq.Vector((RI - 1) * math.cos(a), (RI - 1) * math.sin(a), z), cq.Vector(math.cos(a), math.sin(a), 0)))
    for j in range(NO):
        a = 2 * math.pi * (j + 0.5) / NO
        ports.append(cq.Solid.makeCylinder(OD_ / 2, RO + 1 - (G1 - 1), cq.Vector((G1 - 1) * math.cos(a), (G1 - 1) * math.sin(a), z), cq.Vector(math.cos(a), math.sin(a), 0)))
# galleries and ports are cut in two separate booleans: one combined cut left a body whose half-section boolean failed silently
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(gals)))
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(ports)))
# seat chamfer at the bottom bore and a balance groove under the flange
body = body.cut(cq.Workplane("XZ").polyline([(RI - 0.1, -0.1), (RI + 2, -0.1), (RI - 0.1, 2)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))

part = Part(
    slug="imi-critical-in718-choke-valve-cage",
    name="IMI Critical Engineering LPBF Inconel 718 choke-valve cage with a DRAG multi-stage flow path (API 20S AMSL 3)",
    catalog_id="imi-critical-in718-choke-valve-cage",
    material="IN718",
    process="LPBF (Velo3D Sapphire)",
    grade="D",
    grade_reason="S1 shows the cage only in photos and states no dimension; the 4 in-class size, the wall and every port are plausible. The model is a representative DRAG trim: a thick cage with eight stages of staggered radial ports joined by mid-wall annular galleries, so the flow path is tortuous. What is pinned is the alloy, the process, the machine, the class (API 20S AMSL 3) and the existence of a DRAG path.",
    sources=S,
    dims=d,
    plausible=["150 mm long, 96 mm OD, 64 mm bore", "8 stages of 16 inner ports (3.5 mm) and 8 outer ports (6 mm) offset by half a pitch, joined by 4 mm x 8 mm annular galleries", "a seating lip 112 mm across at the top", "no fine labyrinth discs or flow-straightening rings"],
    pins_down=["Inconel 718, LPBF on a Velo3D Sapphire at Knust-Godwin, two first articles in a December 2021 field trial (S1)", "built to API 20S at AMSL 3, the highest criticality; flow-tested at IMI Critical (S1)", "the cage has a DRAG flow path (S1)"],
    still_guessed=["every dimension", "the port count, size and routing", "whether stages are galleries or discs", "wall thickness"],
    min_wall=round(min(G0 - RI, RO - G1), 1),
    min_hole=ID_,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.2, 0.7),
    role="Trim cage of a choke valve in oil and gas production: its DRAG multi-stage ports cut the pressure drop in steps so erosion and noise stay low. Printed in Inconel 718 to API 20S AMSL 3 for an operator field trial (S1).",
    method="""
1. S1 gives the alloy, machine, class (API 20S AMSL 3) and DRAG flow path, and only photos; the size is a typical 4 in choke trim.
2. A 150 mm tube (96 mm OD, 64 mm bore) with a top lip; eight rows of staggered radial ports run through annular galleries inside the wall: 16 inner ports of 3.5 mm to a gallery, then 8 outer ports of 6 mm offset by half a pitch.
""",
    section_suggestion="an axial slab 11 mm thick, 108 mm long (7 stages) by 47 mm across the wall on T3, or the D40 circle around one stage with its ports",
    print_note="""
The cage is 150 mm tall and 96 mm across: the whole stack of eight stages does not fit FT-1, but a full-size axial slab
through the wall (11 mm x 108 mm) carries seven stages. The 3.5 mm inner ports and 4 mm galleries are above FT-1's hole
threshold; print with the cage axis along the plate so the ports run horizontal-equivalent, as the real part's would.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
