"""Propulsion shaft-line bearing shell (lower half) of the Spanish frigate Canarias (F-86), its tin Babbitt lining
redeposited by wire-laser DED (Meltio), installed and sea-trialed in July 2025. Grade B: the paper's Figure 1 is a
dimensioned drawing (bore, body and rib diameters, overall and lined lengths, flange thickness); the rib count, flange
width, bolt holes and notch are read off the same figure's unscaled 3D view. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Repair and remetalization of naval journal bearings using DED-Lw (Diaz de Baldasano et al.)",
           "Progress in Additive Manufacturing 11:11707-11722", "2026-10", "https://doi.org/10.1007/s40964-026-01952-w",
           "copyrighted, cited only",
           "the journal version of S3: Babbitt (about 89 Sn, 3 Cu wt%) by DED-Lw, coating about 2 mm, sea trial 88-131 rpm, 46-48 C"),
    Source("S2", "Edison literature summary, more parts (Asia, offshore, repair)",
           "Edison Scientific (this repo; edison/more-parts-asia-offshore-repair/answer.md)", "2026-12-17",
           "edison/more-parts-asia-offshore-repair/answer.md", "search summary (this repo)",
           "table row and paragraph on Canarias; no bearing dimensions"),
    Source("S3", "Repair and remetalization of naval journal bearings using DED-Lw (preprint, version 1)",
           "Research Square", "2026-03-20", "https://doi.org/10.21203/rs.3.rs-8801170/v1", "CC BY 4.0",
           "Figure 1, a dimensioned drawing: (b) diameters 280.32, 332.16 and 412.36 mm and a 47.44 mm offset; (c) section A-A, "
           "lengths 585.00 and 452.00 mm, 28.00 mm, and 170.00, 40.00 and 20.00 mm along the flange; (a) a 3D view of a half "
           "shell with outer ribs and bolted split-line flanges. Section 2.1.3: a semi-cylindrical bearing shell from a Santa "
           "Maria-class (F-80) frigate; section 3.3: installed aboard F-86 Canarias, ultrasonic (ISO 16811), radial loads, "
           "Prussian blue (API 686), sea trial 8 July 2025 at 88-131 rpm, 46-48 C against a 121 C limit"),
    Source("S4", "Edison literature search: published dimensions for grade D maritime parts (wave 6)",
           "Edison Scientific (this repo)", "2026-12-18", "edison/d-grade-part-dimensions/answer.md",
           "search summary (this repo)", "part 8: points to Figure 1 of S1/S3 and lists its numbers"),
]
d = {
    "bore": Dim(280.32, "S3 Fig. 1b: diameter 280.32 mm, the bore (our reading: the finished Babbitt bore after machining)", "+-0.5 mm"),
    "body_od": Dim(332.16, "S3 Fig. 1b: diameter 332.16 mm (our reading: the shell body's outside, the hatched wall in the end view)", "+-2 mm"),
    "rib_od": Dim(412.36, "S3 Fig. 1b: diameter 412.36 mm (our reading: the outer ribs seen beyond the section)", "+-2 mm"),
    "length": Dim(585.0, "S3 Fig. 1c: overall length 585.00 mm", "+-1 mm"),
    "lined_length": Dim(452.0, "S3 Fig. 1c: 452.00 mm (our reading: the Babbitt-lined bore length, centered)", "+-5 mm"),
    "flange_t": Dim(28.0, "S3 Fig. 1c: 28.00 mm (our reading: thickness of the split-line flanges)", "+-2 mm"),
    "babbitt_t": Dim(2.0, "S3 section 2.1.3: coating about 2 mm thick before final machining", "+-0.5 mm"),
    "flange_r": Dim(236.0, "est.: outer edge of the split-line flanges, from their proportion to the ribs in S3 Fig. 1b (the drawing is not to scale)", "+-15 mm"),
    "n_ribs": Dim(4, "est.: ribs counted in S3 Fig. 1a's 3D view", "+-1", unit="count"),
    "rib_w": Dim(30.0, "est.: rib width (not dimensioned in S3)", "+-10 mm"),
    "notch_x": Dim(170.0, "S3 Fig. 1c: 170.00 mm from the end to the flange feature (our reading: a notch in each flange)", "+-5 mm"),
    "notch_w": Dim(40.0, "S3 Fig. 1c: 40.00 mm (our reading: the notch width)", "+-5 mm"),
    "notch_d": Dim(15.0, "est.: notch depth into the flange (not dimensioned)", "+-8 mm"),
    "n_bolts": Dim(3, "est.: holes per flange in S3 Fig. 1a (two near one end, one at the other)", "+-1", unit="count"),
    "bolt_d": Dim(22.0, "est.: bolt hole diameter (not dimensioned)", "+-4 mm"),
}
v = lambda k: float(d[k].value)
L = v("length")
Rb = v("bore") / 2
Rs = Rb + v("babbitt_t")  # steel bore under the lining
Ro, Rr, Rf = v("body_od") / 2, v("rib_od") / 2, v("flange_r")
ft = v("flange_t")


def lower_half(solid):
    """Keep the half below the split plane y = 0."""
    keep = cq.Workplane("XY").box(4 * Rf, 2 * Rf, L + 40, centered=(True, False, True)).translate((0, -2 * Rf, 0))
    return solid.intersect(keep)


# axis along Z, centered at z = 0, split plane y = 0, the shell hangs below it
shell = cq.Workplane("XY").circle(Ro).circle(Rs).extrude(L).translate((0, 0, -L / 2))
nr = int(d["n_ribs"].value)
rw = v("rib_w")
pitch = (L - rw) / (nr - 1)
for i in range(nr):
    z0 = -L / 2 + i * pitch
    shell = shell.union(cq.Workplane("XY").circle(Rr).circle(Ro - 0.5).extrude(rw).translate((0, 0, z0)))
lining = cq.Workplane("XY").circle(Rs + 0.01).circle(Rb).extrude(v("lined_length")).translate((0, 0, -v("lined_length") / 2))
body = lower_half(shell.union(lining))
# split-line flanges, one on each side, flush with the split plane and hanging below it
for sx in (-1, 1):
    x0 = sx * (Rs + Rf) / 2
    fl = cq.Workplane("XY").box(Rf - Rs, ft, L).translate((x0, -ft / 2, 0))
    # notch at notch_x from the -z end, cut from the flange's outer edge
    nz = -L / 2 + v("notch_x") + v("notch_w") / 2
    fl = fl.cut(cq.Workplane("XY").box(v("notch_d") * 2, ft + 2, v("notch_w")).translate((sx * Rf, -ft / 2, nz)))
    zs = [-L / 2 + 35.0, -L / 2 + 100.0, L / 2 - 35.0][: int(d["n_bolts"].value)]
    xh = sx * (Rr + Rf) / 2 if Rf - Rr > 30 else sx * (Rf - 18.0)
    for z in zs:
        fl = fl.cut(cq.Solid.makeCylinder(v("bolt_d") / 2, ft + 4, cq.Vector(xh, 2, z), cq.Vector(0, -1, 0)))
    body = body.union(fl)
# lay the shell down: axis along X, split plane z = 0 facing up, the shell below it (as in S3 Fig. 1a)
body = body.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 90)
SHAPE = cq.Workplane("XY").add(body.val())
V_lin = math.pi * (Rs ** 2 - Rb ** 2) / 2 * v("lined_length") / 1e3  # cm3, the half-shell lining

part = Part(
    slug="spanish-navy-f86-canarias-babbitt-journal-bearing-ded", sources=S, dims=d,
    name="Propulsion shaft-line bearing shell (lower half) of the frigate Canarias (F-86), Babbitt lining redeposited by wire-laser DED",
    catalog_id="spanish-navy-f86-canarias-babbitt-journal-bearing-ded",
    material="316L",
    process="Wire-laser DED (Meltio) of tin Babbitt on the steel shell, then machined to the bore",
    grade="B",
    grade_reason="S3's Figure 1 is a dimensioned drawing: the bore (280.32 mm), body (332.16 mm) and rib (412.36 mm) diameters, the "
                 "585 mm length, the 452 mm lined length and the 28 mm flanges come from it. The drawing is schematic (not to scale), "
                 "and the rib count and width, flange width, bolt holes and notch depth are read off its unscaled 3D view.",
    plausible=["which feature each diameter and length labels (our reading of Fig. 1, stated per dimension)",
               "4 ribs 30 mm wide, the flanges' outer edge at 236 mm from the axis, 3 bolt holes of 22 mm per flange, a 15 mm deep notch",
               "material key 316L for the shell (S3 uses AISI 316 as its substrate; the real shell's alloy is not stated separately); "
               "the Babbitt (about 7.4 g/cm3) is modeled in the same solid"],
    pins_down=["a semi-cylindrical (half) bearing shell of a propulsion shaft line, with a tin Babbitt sliding layer (S3 2.1.3)",
               "bore 280.32 mm, body 332.16 mm and ribs 412.36 mm in diameter, 585 mm long, lined for 452 mm, 28 mm split-line flanges (S3 Fig. 1)",
               "lining about 2 mm, deposited from 1.6 mm wire in beads about 2 x 4 mm with 40 % overlap (S3 2.1)",
               "installed aboard Canarias; sea trial 8 July 2025 at 88-131 rpm, 46-48 C against a 121 C limit (S3 3.3)"],
    still_guessed=["rib count and width", "flange width, bolt holes and notch depth", "the 47.44 mm offset in Fig. 1b (perhaps a pin or oil hole), not modeled",
                   "the upper half, which S3 does not describe"],
    min_wall=2.0, min_hole=22.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.9),
    role="Lower half of a plain bearing in the propeller shaft line (the paper also calls it a thrust bearing); the shaft runs on the "
         "Babbitt layer, which wears first, so the DED lining restores a shell whose cast lining had worn away (S3).",
    method=f"A repair part: the Babbitt layer is part of the solid. The steel half shell runs the full 585 mm with a {Ro - Rs:.1f} mm wall "
           f"(332.16 mm outside, {2 * Rs:.2f} mm bore under the lining), four outer ribs to 412.36 mm and 28 mm split-line flanges with "
           f"bolt holes and a notch 170 mm from one end. The 2 mm Babbitt lining covers the central 452 mm and is machined to the 280.32 mm "
           f"bore (S3 Fig. 1). Volume the DED head deposited: the lining, about {V_lin:.0f} cm3 (about {V_lin * 7.4 / 1000:.1f} kg at 7.4 g/cm3), "
           f"plus machining stock (not given).",
    section_suggestion="a full-size 11 mm-thick slice across the wall at the bottom of the shell (2 mm lining, 24 mm shell, 40 mm rib: "
                       "about 66 x 100 mm) fits T3 and tests the thin lining on a thick backing",
    print_note="The shell is about 472 x 206 x 585 mm and about 95 kg in steel, far above FT-1. A full-size 11 mm slice of the wall through a rib fits T3; "
               "printing it in one alloy tests only the geometry, not the Sn-Cu Babbitt (which LPBF can't print onto steel anyway).",
    notes="The part is a repair: the Babbitt volume in the solid (the 2 mm lining) is what the Meltio head deposited, replacing the "
          "centrifugally cast lining (S3). Canarias (F-86) is a Santa Maria-class (F-80) frigate, which is how S3 identifies the bearing. "
          "Material key 316L stands for the steel shell; the Babbitt is lighter, so the mass is slightly high.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
