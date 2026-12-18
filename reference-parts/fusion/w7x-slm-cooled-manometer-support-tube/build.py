"""Wendelstein 7-X neutral-gas manometer support tube ('plugin', about 2 m long) made by selective laser melting with
cooling pipes built into it. S1 states only the length, the process and that the tubes are installed and water cooled;
diameter, wall and pipe layout are not published.
Grade D: an envelope (a 2 m tube with two integral cooling pipes joined at the gauge end), every size but the length
estimated. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Neutral gas pressure gauges in magnetic confinement fusion: From ASDEX Upgrade/W7-X to ITER/SPARC and "
           "beyond (invited) (Rev. Sci. Instrum. 97, 103550)", "Max Planck Institute for Plasma Physics (IPP)", "2026-10",
           "https://doi.org/10.1063/5.0349923", "CC BY 4.0",
           "sec. IV.B: gauges sit in about 2 m long support tubes ('plugins'); some manometer support tubes were made "
           "with inherent cooling pipes by selective laser melting; fig. 7b marks water-cooled and uncooled tubes; "
           "fig. 8 CAD of a gauge head aligned within +-15 deg of the field"),
]
d = {
    "len": Dim(2000.0, "S1: about 2 m long support tubes", "+-200"),
    "od": Dim(50.0, "est.: support tube outer diameter (not published)", "+-20"),
    "wall": Dim(3.0, "est.", "+-1.5"),
    "pipe_od": Dim(8.0, "est.: integral cooling pipes along the tube (S1 states the pipes, not their size)", "+-3"),
    "pipe_id": Dim(5.0, "est.", "+-2"),
    "pipe_ang": Dim(35.0, "est.: pipes either side of the top line", "+-20", unit="deg"),
    "end_t": Dim(12.0, "est.: closed gauge-end block joining the two pipes", "+-5"),
}
Lg, od, wt, po, pi_, pa, et = (d[k].value for k in ("len", "od", "wall", "pipe_od", "pipe_id", "pipe_ang", "end_t"))
import math  # noqa: E402

tube = cq.Solid.makeCylinder(od / 2, Lg, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0))
bore = cq.Solid.makeCylinder(od / 2 - wt, Lg + 2, cq.Vector(-1, 0, 0), cq.Vector(1, 0, 0))
rp = od / 2 + po / 2 - 1.0  # pipe centers, overlapping the tube wall by 1 mm
pipes, pbores, cy = [], [], []
for s in (-1, 1):
    a = math.radians(90 + s * pa)
    y, z = rp * math.cos(a), rp * math.sin(a)
    cy.append((y, z))
    pipes.append(cq.Solid.makeCylinder(po / 2, Lg, cq.Vector(0, y, z), cq.Vector(1, 0, 0)))
    pbores.append(cq.Solid.makeCylinder(pi_ / 2, Lg - et / 2, cq.Vector(-1, y, z), cq.Vector(1, 0, 0)))
# gauge-end block over the two pipes, with a cross bore joining them (water in one pipe, back in the other)
(y0, z0), (y1, z1) = cy
blk = cq.Solid.makeBox(et, abs(y1 - y0) + po, po, cq.Vector(Lg - et, min(y0, y1) - po / 2, z0 - po / 2))
cross = cq.Solid.makeCylinder(pi_ / 2, abs(y1 - y0), cq.Vector(Lg - et / 2, min(y0, y1), z0), cq.Vector(0, 1, 0))
body = tube.fuse(*pipes, blk).clean().cut(bore, *pbores, cross).clean()
body = cq.Workplane("XY").add(body)

part = Part(
    slug="w7x-slm-cooled-manometer-support-tube",
    name="Wendelstein 7-X manometer support tube ('plugin') made by SLM with integral cooling pipes (envelope)",
    catalog_id="w7x-slm-cooled-manometer-support-tube", material="316L", process="LPBF", grade="D",
    grade_reason="S1 states the length, the process and that the tubes carry built-in cooling pipes; the diameter, "
                 "wall, pipes and material are not published, so the model is an envelope with a plausible pipe layout.",
    sources=S, dims=d,
    plausible=["tube diameter and wall", "two pipes joined at the gauge end", "the material (316L assumed; not stated)"],
    pins_down=["about 2 m long support tubes holding W7-X neutral-gas gauges (S1)", "some made with inherent cooling "
               "pipes by selective laser melting; installed, water cooled (S1 fig. 7b)"],
    still_guessed=["everything but the length", "whether the tube was printed whole or in welded sections"],
    min_wall=wt, min_hole=pi_, section_axis="y",
    method="A 2 m tube with two cooling pipes fused along its top, bored through and joined by a cross bore in a block "
           "at the gauge end; every size but the length is an estimate.",
    print_note="None useful: the geometry is an envelope. Print nothing from this part until a drawing is found.",
    section_suggestion="none (envelope only)",
    role="Holds a neutral-gas pressure gauge about 2 m into a W7-X port; the built-in pipes cool it against plasma "
         "radiation.",
    view=(0.5, -1.4, 0.8),
)
finish(part, body, HERE)
