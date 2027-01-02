"""Vallourec WAAM on-stream leak-sealing clamp for refineries and petrochemical plants: 700 x 400 mm, 40 kg, carbon steel
(grade B) (Vallourec's WAAM part examples). Reconstruction for issue 578 (grade D): the photo (S1) shows a clamp boxed
around a pipe elbow, split into upper and lower halves, bolted along both edges, with sealant-injection valves on top;
the 700 x 400 mm envelope is stated. Every size inside it (pipe, bend radius, block section, sealant gap, bolts, ports) is
plausible. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacturing solutions (WAAM part examples: repair clamp)", "Vallourec", "c. 2024",
           "https://solutions.vallourec.com/oil-gas/octg/products/additive-manufacturing-solutions", "copyrighted, cited only",
           "'On-stream leak sealing clamp for refineries and petrochemical plants', dimensions 700 x 400 mm, weight 40 kg, carbon steel "
           "(grade B), made by WAAM; one shop photo (2560 x 1920 px): the clamp boxed around a pipe elbow, painted, split into an upper "
           "and a lower half, two heavy studs and nuts along the inner edge and several along the outer edge, about eight "
           "sealant-injection valves and some small holes on top, and a seal weld where the pipe enters"),
]
d = {
    "env_x": Dim(700.0, "S1 (stated: 700 x 400 mm), taken as the plan envelope across the bend", "+-20"),
    "env_y": Dim(400.0, "S1 (stated), taken as the plan envelope from the inner edge to the outer arc", "+-20"),
    "pipe_od": Dim(168.3, "plausible: NPS 6 (the pipe looks about half the block's height in the photo)", "+-40"),
    "block_h": Dim(250.0, "plausible: the photo shows the block about 1.5 pipe diameters tall", "+-50"),
    "gap": Dim(6.0, "plausible: sealant cavity around the pipe", "+-3"),
    "end_seal_w": Dim(25.0, "plausible: close-fitting lands at each end", "+-10"),
    "stud_d": Dim(30.0, "plausible: M30 studs (heavy nuts in the photo)", "+-6"),
    "inner_studs": Dim(2, "S1 photo: two studs along the inner edge", "+-0", unit="count"),
    "outer_studs": Dim(5, "S1 photo: several along the outer edge (count partly hidden)", "+-2", unit="count"),
    "valves": Dim(8, "S1 photo: about eight injection valves on top", "+-2", unit="count"),
    "valve_bore": Dim(10.0, "plausible: injection port", "+-4"),
    "mass_kg": Dim(40.0, "S1 (stated); this model weighs about 240 kg, and any solid block filling the stated envelope weighs several times 40 kg, so the stated mass is not used", "unknown", unit="kg"),
}
v = {k: float(x.value) for k, x in d.items()}
# plan: a 90 deg elbow; the block is a quarter annulus about the bend center, sized so its plan envelope is env_x x env_y
RO = v["env_x"] / math.sqrt(2)                  # outer arc radius: the chord of the 90 deg outer arc is env_x
RI = (RO - v["env_y"]) / math.cos(math.radians(45))  # inner arc radius: plan depth from the inner corners to the outer arc is env_y
W = RO - RI
RB = (RO + RI) / 2                               # bend radius of the pipe
HB = v["block_h"]
rp = v["pipe_od"] / 2
gap, es = v["gap"], v["end_seal_w"]


def sector(r_in, r_out, z0, z1, a0=-45.0, a1=45.0):
    """Quarter-annulus block about the bend center (origin), between angles a0..a1 (deg), heights z0..z1."""
    pts = []
    n = 24
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((r_out * math.cos(a), r_out * math.sin(a)))
    for i in range(n, -1, -1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((r_in * math.cos(a), r_in * math.sin(a)))
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def torus_bore(r, a0=-46.0, a1=46.0):
    """The elbow bore: a circle of radius r swept 92 deg about the z axis at the bend radius."""
    prof = cq.Workplane("XZ").moveTo(RB, 0).circle(r)
    return prof.revolve(a1 - a0, (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (0, 0, 1), a0)


blk = sector(RI, RO, -HB / 2, HB / 2)
# sealant cavity around the elbow (between the end lands), then the close-fitting bore through the end lands
cav_ang = math.degrees(es / RB)
cav = cq.Workplane("XZ").moveTo(RB, 0).circle(rp + gap).revolve(90 - 2 * cav_ang, (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (0, 0, 1), -45 + cav_ang)
blk = blk.cut(cav).cut(torus_bore(rp + 0.5))
# split line: a 1 mm kerf at mid-height turns the block into an upper and a lower half
upper = blk.intersect(cq.Workplane("XY").workplane(offset=0.5).box(3000, 3000, HB, centered=(True, True, False)))
lower = blk.intersect(cq.Workplane("XY").workplane(offset=-0.5 - HB).box(3000, 3000, HB, centered=(True, True, False)))
# stud holes through both halves: along the inner edge and the outer edge
holes = []
for k in range(int(v["inner_studs"])):
    a = math.radians(-22.5 + 45.0 * k)
    r = (RI + (RB - rp - gap)) / 2
    holes.append(cq.Solid.makeCylinder(v["stud_d"] / 2 + 1.5, HB + 4, cq.Vector(r * math.cos(a), r * math.sin(a), -HB / 2 - 2)))
no = int(v["outer_studs"])
for k in range(no):
    a = math.radians(-36.0 + 72.0 * k / (no - 1))
    r = (RO + (RB + rp + gap)) / 2
    holes.append(cq.Solid.makeCylinder(v["stud_d"] / 2 + 1.5, HB + 4, cq.Vector(r * math.cos(a), r * math.sin(a), -HB / 2 - 2)))
# injection ports on top, from the top face down into the sealant cavity
nv = int(v["valves"])
for k in range(nv):
    a = math.radians(-35.0 + 70.0 * k / (nv - 1))
    r = RB + (rp * 0.55 if k % 2 else -rp * 0.55)
    holes.append(cq.Solid.makeCylinder(v["valve_bore"] / 2, HB / 2, cq.Vector(r * math.cos(a), r * math.sin(a), 2.0)))
tools = cq.Workplane().add(cq.Compound.makeCompound(holes))
upper, lower = upper.cut(tools), lower.cut(tools)
shape = cq.Compound.makeCompound([upper.val(), lower.val()])

part = Part(
    slug="vallourec-waam-refinery-leak-sealing-clamp",
    name="Vallourec WAAM on-stream leak-sealing clamp for a pipe elbow (refineries, petrochemical plants), 700 x 400 mm",
    catalog_id="vallourec-waam-refinery-leak-sealing-clamp",
    material="Steel (grade not stated)",
    process="WAAM (wire-arc DED), machined",
    grade="D",
    grade_reason="S1 states the use, the 700 x 400 mm size, the 40 kg mass and the carbon steel, and its photo shows the layout: a block "
                 "around a pipe elbow, split into two halves, studs along both edges and sealant-injection valves on top. Its view is too "
                 "oblique to scale, so the stated size is taken as the plan envelope and everything inside it is plausible. A solid block "
                 "of that envelope weighs far more than the stated 40 kg, which is not used.",
    sources=S,
    dims=d,
    plausible=["NPS 6 pipe on a 90 deg bend at the block's mean radius", "a 250 mm tall block of quarter-annulus plan (radii 134 and 495 mm), sized to the 700 x 400 mm envelope",
               "a 6 mm sealant cavity between 25 mm end lands", "M30 stud holes (2 inner, 5 outer) and eight 10 mm injection ports",
               "no studs, nuts, valves or seal welds modeled"],
    pins_down=["an on-stream leak-sealing clamp for refineries and petrochemical plants, 700 x 400 mm, 40 kg, carbon steel (grade B), made by WAAM (S1)",
               "the layout: a block around a pipe elbow, upper and lower halves, studs along both edges, injection valves on top (S1 photo)"],
    still_guessed=["the pipe size and bend radius", "every section size", "the cavity and the end seals", "the stud and valve counts and positions", "how the stated 40 kg fits this envelope"],
    min_wall=round(min((RB - rp - gap) - RI, RO - (RB + rp + gap), HB / 2 - rp - gap), 1),
    min_hole=v["valve_bore"],
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 1.1),
    role="On-stream leak-sealing clamp: boxed around a leaking pipe elbow while the line stays in service, then filled with sealant "
         "through its injection valves (S1 names the use; the method is the usual one for such clamps). Made by wire-arc AM in carbon "
         "steel so a custom clamp can be supplied quickly (S1).",
    method="""
1. S1 states 700 x 400 mm, 40 kg and carbon steel grade B. Its photo shows the clamp around a pipe elbow: an upper and a
   lower half, two studs on the inner edge, several on the outer edge and about eight injection valves on top.
2. The block is a quarter annulus about the bend center, sized so its plan is 700 x 400 mm, 250 mm tall, around an NPS 6
   elbow on the block's mean radius.
3. A 6 mm sealant cavity runs between 25 mm end lands; M30 stud holes and 10 mm injection ports are drilled; a 1 mm kerf
   at mid-height splits the halves.
""",
    section_suggestion="an 11 mm slab across the block at the bend (two halves, the sealant cavity and a stud hole), at 0.25x on T3",
    print_note="""
The clamp is 700 x 400 x 250 mm, a WAAM part with no fine features; FT-1 can print only a scale model or a scaled slab
through the cavity. Not a useful FT-1 print.
""",
)

if __name__ == "__main__":
    print(f"RO {RO:.1f} RI {RI:.1f} W {W:.1f} RB {RB:.1f}")
    finish(part, cq.Workplane("XY").add(shape), HERE, tol=0.3, angtol=0.2)
