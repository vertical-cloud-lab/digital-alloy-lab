"""Halliburton printed hydraulic manifold that opens and closes downhole test valves, rated to 25,000 psi, with no O-rings
where a machined design could have had up to 20 leak paths (2016 report). Reconstruction for issue 578 (grade D): S1
gives the function, the rating, the leak-path count, and the shape in words ("a cylinder on one end and a rectangular end
on the other"); no dimensions or alloy. The model follows that description: a round end and a rectangular block joined
in one body, with four curved internal hydraulic passages running from ports on the round end face to ports on the
block's faces. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D Printing in the Oil Field Kicks Into Production Mode", "Journal of Petroleum Technology (SPE)", "2016-07-31",
           "https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode", "copyrighted, cited only",
           "Halliburton manifold that opens and closes downhole test valves through an internal network of flow paths; rated to "
           "25,000 psi; a conventional design could have had up to 20 leak paths, the printed one has zero O-rings; 'a cylinder on "
           "one end and a rectangular end on the other'; machining would have cost more with a higher scrap rate"),
]
d = {
    "cyl_d": Dim(50.0, "est.: round end, inside a downhole tester string (S1 gives the shape, not the size)", "+-15"),
    "cyl_len": Dim(38.0, "est.", "+-15"),
    "blk_w": Dim(44.0, "est.: rectangular end", "+-12"),
    "blk_h": Dim(32.0, "est.", "+-10"),
    "blk_len": Dim(46.0, "est.", "+-15"),
    "n_paths": Dim(4, "est.: S1 says an internal network of flow paths (up to 20 leak paths avoided)", "+-2", unit="count"),
    "path_d": Dim(2.5, "est.: hydraulic passage", "+-1"),
    "port_d": Dim(6.0, "est.: port counterbores (fittings)", "+-2"),
    "port_depth": Dim(6.0, "est.", "+-2"),
    "bolt_d": Dim(5.5, "est.: M5 mounting holes through the block", "+-1"),
}
v = {k: float(x.value) for k, x in d.items()}
R, LC = v["cyl_d"] / 2, v["cyl_len"]
W, Hb, LB = v["blk_w"], v["blk_h"], v["blk_len"]
# x along the part: round end from x=0 to LC, block from LC to LC+LB (overlapping 2 mm so they fuse)
body = cq.Workplane("YZ").circle(R).extrude(LC)
body = body.union(cq.Workplane("XY").box(LB + 2, W, Hb).translate((LC - 2 + (LB + 2) / 2, 0, 0)))
# a short conical transition so the round and rectangular ends blend
body = body.union(cq.Workplane("YZ").workplane(offset=LC - 6).circle(R).workplane(offset=10).rect(W, Hb).loft())

# four curved passages: from ports on the round end face (x=0) to ports on the block (end face, sides and top)
rp = R * 0.55
starts = [(0.0, rp * math.cos(a), rp * math.sin(a)) for a in (math.radians(45 + 90 * k) for k in range(4))]
X1 = LC + LB
ends = [((X1, 10.0, -6.0), (1, 0, 0)), ((X1, -10.0, 6.0), (1, 0, 0)), ((LC + LB * 0.6, W / 2, 0.0), (0, 1, 0)),
        ((LC + LB * 0.35, 0.0, Hb / 2), (0, 0, 1))]
pd = v["path_d"]
cut_tools = []
for (x0, y0, z0), ((x1, y1, z1), n) in zip(starts, ends):
    p0 = cq.Vector(x0 - 0.5, y0, z0)
    p1 = cq.Vector(x0 + 8, y0, z0)
    pe = cq.Vector(x1, y1, z1) + cq.Vector(*n) * 0.5
    pm = cq.Vector(x1, y1, z1) - cq.Vector(*n) * 8
    mid = (p1 + pm) * 0.5 + cq.Vector(0, 0.15 * (y1 - y0), 0.15 * (z1 - z0))
    path = cq.Edge.makeSpline([p0, p1, mid, pm, pe], tangents=[cq.Vector(1, 0, 0), cq.Vector(*n)])
    tube = cq.Workplane(cq.Plane(origin=p0, xDir=(0, 1, 0), normal=(1, 0, 0))).circle(pd / 2).sweep(cq.Workplane().add(cq.Wire.assembleEdges([path])))
    cut_tools.append(tube.val())
    # port counterbores at both ends
    cut_tools.append(cq.Solid.makeCylinder(v["port_d"] / 2, v["port_depth"] + 0.5, cq.Vector(x0 - 0.5, y0, z0), cq.Vector(1, 0, 0)))
    nn = cq.Vector(*n)
    cut_tools.append(cq.Solid.makeCylinder(v["port_d"] / 2, v["port_depth"] + 0.5, cq.Vector(x1, y1, z1) - nn * v["port_depth"], nn))
for t in cut_tools:  # one at a time (overlapping tools in one compound break OCC booleans)
    body = body.cut(cq.Workplane().add(t))
# two mounting holes through the block (top to bottom), clear of the passages
for yy in (-W / 2 + 6, W / 2 - 6):
    body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(v["bolt_d"] / 2, Hb + 2, cq.Vector(LC + LB - 8, yy, -Hb / 2 - 1), cq.Vector(0, 0, 1))))

part = Part(
    slug="halliburton-hydraulic-manifold-test-valve",
    name="Halliburton printed hydraulic manifold for downhole test valves (25,000 psi, no O-rings)",
    catalog_id="halliburton-hydraulic-manifold-test-valve",
    material="Steel (grade not stated)",
    process="Metal AM (type not stated; LPBF, est.)",
    grade="D",
    grade_reason="S1 gives the function, the 25,000 psi rating, the leak paths avoided and the shape in words (a round end and a "
                 "rectangular end), with no dimensions, alloy or picture. Every size and the four passages are plausible.",
    sources=S,
    dims=d,
    plausible=["50 mm round end, 38 mm long, blending into a 44 x 32 x 46 mm block", "four 2.5 mm curved passages from the round end face "
               "to the block's end face, side and top, with 6 mm port counterbores", "two M5 mounting holes"],
    pins_down=["a manifold that routes hydraulic fluid to open and close downhole test valves (S1)", "rated to 25,000 psi; zero O-rings "
               "where a machined design could have had up to 20 leak paths (S1)", "a cylinder on one end and a rectangular end on the other "
               "(S1)"],
    still_guessed=["every dimension", "the number and routing of the passages", "the alloy", "the connections"],
    min_wall=2.0,
    min_hole=v["path_d"],
    section_axis="z",
    section_at=7.0,  # through the passage that runs from the round end to the block end face
    view=(1.0, -1.1, 0.8),
    role="Hydraulic routing block in a drill-stem test string: it carries control pressure to open and close the downhole test valves. "
         "Printing its internal passages removed every cross-drilled plug and O-ring that could leak at 25,000 psi (S1).",
    method="""
1. S1 gives the function, rating, leak-path count and the shape in words; no dimension, picture or alloy is public.
2. A 50 mm round end blends through a short loft into a 44 x 32 mm rectangular block, 84 mm overall.
3. Four 2.5 mm passages are swept along smooth splines from ports on the round end face to ports on the block (two on its end face, one on a side, one on top), so no passage needs a cross-drilling or a plug.
""",
    section_suggestion="the whole manifold lying down is 84 x 50 x 50 mm, too tall for FT-1; a full-size 11 mm slab through the passages' "
                       "mid-plane fits T3",
    print_note="""
The manifold is about 84 x 50 x 50 mm. A full-size 11 mm slab through its mid-plane (on T3) opens the curved 2.5 mm passages
along their length, which shows whether the passages print round and clean of powder. A pressure test needs the whole
part, on a larger machine.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
