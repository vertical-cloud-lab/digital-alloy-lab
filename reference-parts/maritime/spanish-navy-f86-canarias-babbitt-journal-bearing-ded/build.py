"""Shaft-line journal bearing of the Spanish frigate Canarias (F-86), its tin Babbitt lining redeposited by wire-laser DED
(Meltio) on the AISI 316 shell, sea trial July 2025. Grade D: the source states the coating (about 2 mm thick, beads
2 mm high x 4 mm wide, 40 % overlap, 1.6 mm wire) but not the bearing's size; the shell is drawn as a typical split
shaft-line bearing for a frigate of this class, and the lining is part of the solid. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Wire-laser DED remetalization of Babbitt shaft-line bearings, frigate Canarias (F-86)", "Progress in Additive Manufacturing 11:11707-11722 (Spanish Navy, Meltio and research partners)",
           "2026-10", "https://doi.org/10.1007/s40964-026-01952-w", "copyrighted, cited only",
           "Babbitt (about 89 Sn, 3 Cu wt%) on an AISI 316 shell, coating about 2 mm, beads about 2 x 4 mm with 40 % overlap, 1.6 mm wire; sea trial 88-131 rpm, bearing 46-48 C (limit 121 C)"),
    Source("S2", "Edison literature summary, more parts (Asia, offshore, repair)", "Edison Scientific (this repo; edison/more-parts-asia-offshore-repair/answer.md)",
           "2026-12-17", "https://doi.org/10.1007/s40964-026-01952-w", "search summary (this repo)", "table row and paragraph on Canarias; no bearing dimensions"),
]
d = {
    "bore": Dim(320.0, "est.: finished bore of a frigate shaft-line bearing; shaft about 300 mm for a 4 MW-class twin-shaft frigate at 88-131 rpm (S1 gives the speeds only)", "+-25 %"),
    "length": Dim(320.0, "est.: L/D about 1 for a slow-speed Babbitt journal bearing", "+-25 %"),
    "babbitt_t": Dim(2.0, "S1 text: coating about 2 mm thick (finished lining after machining, our reading)", "+-0.5 mm"),
    "shell_t": Dim(30.0, "est.: AISI 316 shell wall under the lining", "+-10 mm"),
    "flange_od": Dim(520.0, "est.: mounting flange of the shell", "+-20 %"),
    "flange_t": Dim(30.0, "est.: flange thickness", "+-10 mm"),
    "n_bolts": Dim(8, "est.: bolts on the flange", "+-2", unit="count"),
    "bolt_d": Dim(26.0, "est.: M24 clearance", "+-2 mm"),
    "oil_groove_w": Dim(24.0, "est.: axial oil distribution groove in the lining at the top", "+-8 mm"),
    "oil_port_d": Dim(16.0, "est.: lube oil feed hole through the shell", "+-4 mm"),
    "bead_h": Dim(2.0, "S1 text: beads about 2 mm high", "+-0.2 mm"),
    "bead_w": Dim(4.0, "S1 text: beads about 4 mm wide, 40 % overlap", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
Rb, L = v("bore") / 2, v("length")
Rl = Rb + v("babbitt_t")  # lining outer radius = shell inner radius
Ro = Rl + v("shell_t")
shell = cq.Workplane("XY").circle(Ro).circle(Rl).extrude(L)
fl = cq.Workplane("XY").circle(v("flange_od") / 2).circle(Ro - 1).extrude(v("flange_t"))
bc = (v("flange_od") / 2 + Ro) / 2
nb = int(d["n_bolts"].value)
pts = [(bc * math.cos(2 * math.pi * (i + 0.5) / nb), bc * math.sin(2 * math.pi * (i + 0.5) / nb)) for i in range(nb)]
fl = fl.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("bolt_d") / 2).extrude(v("flange_t") + 2))
lining = cq.Workplane("XY").circle(Rl + 0.01).circle(Rb).extrude(L)
body = shell.union(fl).union(lining)
# axial oil groove at the top of the lining (not through the ends), feed hole through the shell
gw = v("oil_groove_w")
groove = cq.Workplane("XY").workplane(offset=20).center(0, Rb + 1).rect(gw, 6).extrude(L - 40)
body = body.cut(groove)
body = body.cut(cq.Solid.makeCylinder(v("oil_port_d") / 2, Ro + 5, cq.Vector(0, 0, L / 2), cq.Vector(0, 1, 0)))
SHAPE = cq.Workplane("XY").add(body.val())
V_lin = math.pi * (Rl ** 2 - Rb ** 2) * L / 1e3  # cm3 (before groove)

part = Part(
    slug="spanish-navy-f86-canarias-babbitt-journal-bearing-ded", sources=S, dims=d,
    name="Shaft-line journal bearing of the frigate Canarias (F-86), Babbitt lining redeposited by wire-laser DED on an AISI 316 shell",
    catalog_id="spanish-navy-f86-canarias-babbitt-journal-bearing-ded",
    material="316L",
    process="Wire-laser DED (Meltio), Babbitt on an AISI 316 shell, machined to the bore",
    grade="D",
    grade_reason="S1 states the lining (about 2 mm, beads 2 x 4 mm, 40 % overlap) and the shell alloy but not the bearing's size; the "
                 "320 mm bore and length are a typical size for a frigate shaft line, drawn as a one-piece bush with flange.",
    plausible=["bore 320 mm, length 320 mm, shell wall, flange and bolts (S1 gives none)", "axial oil groove and the feed hole",
               "shell material 316L stands for AISI 316; the lining (89 Sn, 3 Cu Babbitt, about 7.4 g/cm3) is modeled in the same solid"],
    pins_down=["a plain journal bearing of the shaft line: a steel shell with a thin tin Babbitt sliding layer (S1)",
               "the lining is about 2 mm thick, laid in beads about 2 mm high and 4 mm wide with 40 % overlap from 1.6 mm wire (S1)",
               "sea trial July 2025 at 88-131 rpm, 46-48 C against a 121 C limit (S1)"],
    still_guessed=["bearing bore, length and shell geometry", "whether the real bearing is split", "oil groove layout"],
    min_wall=2.0, min_hole=16.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Journal (and thrust) bearing that carries the propeller shaft; the Babbitt layer is the sliding surface and wears first, "
         "so the DED lining restores a bearing whose cast lining had failed or aged (S1).",
    method=f"A repair part: the Babbitt layer is part of the solid. The shell (AISI 316) is a bush of 320 mm bore with a 30 mm wall and a bolted "
           f"flange; inside it the finished Babbitt lining is a 2 mm sleeve (S1), with an axial oil groove at the top and a radial feed hole. "
           f"Volume deposited by the DED head: the 2 mm lining sleeve, about {V_lin:.0f} cm3 (about {V_lin*7.4/1000:.1f} kg at 7.4 g/cm3), plus machining "
           f"stock (S1 does not give it). The bearing is not drawn split because S1 does not say.",
    section_suggestion="a full-size 11 mm axial slice of the lining and shell wall (about 110 mm of the 320 mm arc) fits T3 and tests a 2 mm Babbitt-thin wall on a steel backing",
    print_note="The bearing is 520 x 520 x 320 mm, far above FT-1. A full-size 11 mm-thick slice of the wall, an arc of the lining (2 mm) and "
               "shell (30 mm), fits T3; printing it in a single alloy only tests the 2 mm wall and thin sliding layer, not the Sn-Cu Babbitt "
               "(which LPBF cannot print on steel anyway).",
    notes="The part is a repair: the Babbitt volume in the solid (the 2 mm sleeve) is what the Meltio head deposited, redone from the "
          "centrifugally cast lining (S1). Material key 316L stands for the AISI 316 shell; the Babbitt (about 7.4 g/cm3) is lighter, so "
          "the mass is slightly high.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
