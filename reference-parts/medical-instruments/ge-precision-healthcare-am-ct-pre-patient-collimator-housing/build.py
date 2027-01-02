"""GE Precision Healthcare additively manufactured CT pre-patient collimator housing (US 11998372 B2). Reconstruction
for digital-alloy-lab issue 580. The patent states a wall of about 3.5 mm and a housing mass of about 3.3 kg; the
figures were only seen as thumbnails, so the outline, ribs and openings are estimates (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "US 11998372 B2, Pre-patient collimator having a self-shielding design and additively manufactured "
           "components", "GE Precision Healthcare LLC", "2024-06-04", "https://patents.google.com/patent/US11998372",
           "US patent (cited only; no figure reproduced)",
           "text: housing of four walls (first wall faces the x-ray source and has a beam opening, second and third "
           "flank it, fourth between them), a structural rib along each wall edge (mounting surface for covers), "
           "ribs around the beam opening and fastener structures on the first wall's inside, receptacles, solid and "
           "lattice wall portions; wall about 3.5 mm; housing about 3.3 kg, 23.5 % of a typical housing; lead-free "
           "metal made by direct metal laser sintering"),
    Source("S2", "21 CFR 892.1750 Computed tomography x-ray system", "eCFR / US FDA", "2025",
           "https://www.ecfr.gov/current/title-21/section-892.1750", "US-gov public domain", "classification (Class II)"),
]
d = {
    "wall": Dim(3.5, "S1 text (stated): wall approximately 3.5 mm", "+-10 %"),
    "L": Dim(180.0, "est.: a CT pre-patient collimator spans the fan width along the detector arc plus margin", "+-30 %"),
    "W": Dim(100.0, "est.: along the patient axis, with the tube-side flange", "+-30 %"),
    "H": Dim(70.0, "est.: depth from the tube-side first wall to the open cover face", "+-30 %"),
    "opening_l": Dim(60.0, "est.: beam opening in the first wall, a slot around the focal spot's fan", "+-40 %"),
    "opening_w": Dim(16.0, "est.: beam opening width", "+-40 %"),
    "rib_w": Dim(7.0, "est.: structural rib width along the wall edges (S1 states the ribs, not a size)", "+-40 %"),
    "rib_h": Dim(3.5, "est.: rib projection beyond the wall", "+-40 %"),
    "boss_d": Dim(12.0, "est.: fastener structures on the first wall's inside, for coupling to the x-ray source",
                  "+-40 %"),
    "mass_stated": Dim(3.3, "S1 text (stated): approximately 3.3 kg", "approx.", unit="kg"),
}
v = lambda k: float(d[k].value)
t, L, W, H = v("wall"), v("L"), v("W"), v("H")
rw, rh = v("rib_w"), v("rib_h")
outer = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
inner = cq.Workplane("XY").workplane(offset=t).rect(L - 2 * t, W - 2 * t).extrude(H)
shell = outer.cut(inner)
# edge ribs: a flange ring around the open (cover) face, plus a rib along the first wall's long edges
ring = (cq.Workplane("XY").workplane(offset=H - rw).rect(L + 2 * rh, W + 2 * rh).rect(L - 2 * t, W - 2 * t)
        .extrude(rw))
shell = shell.union(ring)
# beam opening in the first wall (z = 0) with a raised rib frame inside
ol, ow = v("opening_l"), v("opening_w")
frame = (cq.Workplane("XY").workplane(offset=t).rect(ol + 2 * rw, ow + 2 * rw).rect(ol, ow).extrude(rh * 2))
shell = shell.union(frame)
shell = shell.cut(cq.Workplane("XY").rect(ol, ow).extrude(t))
# fastener bosses at the four corners of the opening frame (with a through hole)
bd = v("boss_d")
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * (ol / 2 + rw + bd / 2), sy * (ow / 2 + rw)
        boss = cq.Workplane("XY").workplane(offset=t).center(x, y).circle(bd / 2).extrude(rh * 3)
        shell = shell.union(boss)
        shell = shell.cut(cq.Workplane("XY").center(x, y).circle(2.0).extrude(rh * 3 + t))
# ribs across the inside of the second and third walls (stiffeners), self-supporting 45 deg gussets omitted
for sx in (-1, 1):
    shell = shell.union(cq.Workplane("XY").box(rh, W - 2 * t, rw, centered=(True, True, False))
                        .translate((sx * (L / 2 - t - rh / 2), 0, H / 2)))
part = Part(
    slug="ge-precision-healthcare-am-ct-pre-patient-collimator-housing",
    name="AM CT pre-patient collimator housing (GE Precision Healthcare, US 11998372; 3.5 mm walls, ribs, beam opening)",
    catalog_id="ge-precision-healthcare-am-ct-pre-patient-collimator-housing", material="W", process="DMLS (LPBF)",
    grade="D",
    grade_reason="the patent states the wall (about 3.5 mm) and the housing mass (about 3.3 kg) and describes the "
                 "features in words, but its drawing figures were only seen as thumbnails. Outline, rib sizes, opening "
                 "and boss positions are estimated. The material is not named (S1: lead-free, DMLS); tungsten is assumed.",
    sources=S, dims=d,
    plausible=["a plain rectangular box outline", "the opening, rib and boss sizes and positions",
               "solid walls throughout (S1 makes some portions lattice to save weight; not drawn)",
               "tungsten as the alloy (the stated 3.3 kg mass cannot be checked against it)"],
    pins_down=["a four-walled, single-piece housing with 3.5 mm walls, edge ribs, a rib frame around the beam opening "
               "and fastener structures on the source-side wall (S1)", "a housing mass of about 3.3 kg (S1)"],
    still_guessed=["the overall size", "which wall portions are lattice and the lattice cell",
                   "the alloy and the receptacle shapes", "the housing's real outline"],
    min_wall=t, min_hole=4.0, section_axis="y", view=(1, -1.1, 0.9),
    role="The housing of a CT scanner's pre-patient collimator: it surrounds the x-ray tube's fan and, with the aperture "
         "plate inside, defines the beam. GE's design makes the walls shielding themselves (no lead sheets) and prints "
         "the housing as one piece, lighter and smaller than a cast one.",
    method="""
1. S1 states a wall of about 3.5 mm and a four-wall housing with edge ribs, a rib frame around the beam opening and
   fastener structures on the source-side (first) wall.
2. The size (180 x 100 x 70 mm) is estimated for a CT collimator.
3. The box is shelled to 3.5 mm, open on the cover side with a flange rib ring, a beam slot with a rib frame and four
   bosses, and stiffening ribs on the long walls. Lattice zones are not drawn.
""",
    section_suggestion="a 100 x 45 mm corner of the housing (walls, ribs and boss) on the T3 plate, at 11 mm height",
    print_note="""
The housing is 180 x 100 x 70 mm, larger than FT-1's beds. Print a corner of it: a 100 x 45 mm piece of the first wall,
its 3.5 mm side wall, the flange rib and one boss, lying on its side so no more than 11 mm is built tall. The 3.5 mm
wall is far above FT-1's 0.4 mm line. Tungsten is the likely alloy; 316L stands in.
""",
)
if __name__ == "__main__":
    finish(part, shell, HERE, tol=0.05, angtol=0.3)
