"""Duplex 2205 bolt made by coaxial wire-laser DED (research demonstrator, offshore use case). Grade D: the paper's geometry was not
read; drawn as a narrow, tall hex-head bolt (M16 x 160) with a plain shank (thread not drawn). Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "2205 duplex bolt by coaxial wire-laser DED (J. Mater. Eng. Perform. 35:20770-20790)", "Springer / ASM", "2026-03",
           "https://doi.org/10.1007/s11665-025-11152-2", "copyrighted, cited only",
           "abstract: 2205 bolt by wire-laser DED, solution annealing, -46 C Charpy, 6.6x cost against a bar-stock bolt"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/more-parts-asia-offshore-repair/answer.md", "search summary (this repo)", "table row 5: a narrow, tall bolt"),
    Source("S3", "ISO 4014 / ISO 4017 hexagon head bolts (standard dimensions)", "ISO", "2011", "https://www.iso.org/standard/50386.html",
           "copyrighted, cited only", "M16: 24 mm across flats, 10 mm head height, 2 mm pitch"),
]
d = {
    "dia": Dim(16.0, "est.: M16, a common offshore flange bolt size; S2 gives only 'narrow, tall'", "+-30 %"),
    "L": Dim(160.0, "est.: length about 10 x the diameter ('tall')", "+-40 %"),
    "af": Dim(24.0, "S3: M16 hex across flats", "+-1 mm"),
    "head_h": Dim(10.0, "S3: M16 head height", "+-1 mm"),
    "thread_len": Dim(44.0, "S3: M16 thread length for L 125 to 200 mm is 2d + 12 = 44 mm", "+-5 mm"),
    "root": Dim(13.55, "S3: M16 minor diameter (thread root), drawn as a plain reduced cylinder", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
Dd, L = v("dia"), v("L")
head = cq.Workplane("XY").polygon(6, v("af") / math.cos(math.radians(30))).extrude(v("head_h")).faces(">Z").edges().chamfer(1.0)
shank = cq.Workplane("XY").workplane(offset=-L + 0.0).circle(Dd / 2).extrude(L + 1)
thread = cq.Workplane("XY").workplane(offset=-L).circle(0.5 * (Dd + v("root")) / 2).extrude(v("thread_len"))
# the threaded end is drawn at the pitch diameter, a 1 mm chamfer at the tip
shank = shank.cut(cq.Workplane("XY").workplane(offset=-L).circle(Dd / 2 + 1).extrude(v("thread_len")))
SHAPE = head.union(shank).union(thread).faces("<Z").edges().chamfer(1.0)

part = Part(
    slug="offshore-2205-duplex-bolt-wire-laser-ded", sources=S, dims=d,
    name="Duplex 2205 hex bolt made by coaxial wire-laser DED (offshore demonstrator)",
    catalog_id="offshore-2205-duplex-bolt-wire-laser-ded",
    material="Duplex 2205",
    process="DED (coaxial wire and laser beam)",
    grade="D",
    grade_reason="the paper and the summary give the alloy, process and test results but no dimension; an M16 x 160 hex bolt stands for the 'narrow, tall bolt'.",
    plausible=["M16 x 160 hex-head bolt, thread drawn as a plain reduced cylinder (no helix)", "hex dimensions from ISO 4014 tables"],
    pins_down=["2205 duplex bolt by coaxial wire-laser DED, solution annealed, -46 C Charpy tested, about 6.6x the cost of a turned bar-stock bolt (S1, S2)"],
    still_guessed=["size, thread, head shape", "whether printed vertical, near net shape"],
    min_wall=4.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.5),
    role="Fastener for flanged connections in cold, corrosive offshore service; the demonstrator tests whether DED can replace bar-stock machining (S1).",
    method="Plain CadQuery: hex head (24 mm across flats, 10 mm high, standard M16), a 16 mm shank of 160 mm and a reduced threaded end of 44 mm. The thread "
           "helix is not drawn. The paper's geometry was not read.",
    section_suggestion="the head and the first 5 mm of shank (24 mm hex) full size fit D40; the whole bolt lying down at 0.46x fits T3",
    print_note="The bolt is 170 mm tall, far above D40's 15 mm. Print the head and 5 mm of the shank full size on D40 (24 mm wide), or the whole bolt lying down at 0.46x on T3 (about 78 x 11 x 13 mm).",
    notes="Operator link is from the search summary and was not confirmed in the paper (see the catalog row).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
