"""Equinor Norne FPSO thruster installation (mounting) flange, about 3 m across and 3 t, printed in Larvik in steel and
Inconel (2023). Grade D: diameter and mass are stated; the section is a plausible ring flange with a short neck, its
thickness solved so the solid weighs 3 t. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printing and metal additive manufacturing (AM)", "Equinor", "n.d. (read 2026-12)",
           "https://www.equinor.com/energy/3d-printing", "copyrighted, cited only",
           "flange used when installing a thruster on the Norne ship; about 3 m diameter and 3 t; printed in Larvik; steel and "
           "Inconel; lead time 40 -> 10 weeks; Equinor, Welmax, DNV and Kongsberg Maritime"),
    Source("S2", "3D-printing (Norwegian version)", "Equinor", "n.d. (read 2026-12)", "https://www.equinor.com/no/energi/3d-printing",
           "copyrighted, cited only", "same figures in Norwegian: a flange used when installing a side thruster ('sidepropell')"),
    Source("S3", "Printet tre tonn stor reservedel ferdig på ti uker", "Teknisk Ukeblad (tu.no)", "2023-02-22",
           "https://www.tu.no/artikler/printet-tre-tonn-stor-reservedel-ferdig-pa-ti-uker/526709", "copyrighted, cited only",
           "teaser: a converted concrete printer saved Equinor 30 weeks on a new mounting flange ('monteringsflens') for a thruster on "
           "Norne; photo (credit Kongsberg Maritime) not retrievable from the runner"),
]
RHO = 7.85e-6  # kg/mm3, steel
d = {
    "od": Dim(3000.0, "S1 (stated: approximately three meters in diameter)", "+-150 mm"),
    "mass": Dim(3000.0, "S1 (stated: weighing three tonnes)", "+-10 %", unit="kg",
                note="the flange thickness is solved so the steel solid weighs this"),
    "id": Dim(2500.0, "est.: thruster tunnel/can opening inside the bolt ring", "+-200 mm"),
    "bc": Dim(2780.0, "est.: bolt circle midway in the flange land", "+-100 mm"),
    "n_bolts": Dim(48, "est.: about 180 mm bolt pitch for a heavy foundation flange", "+-16", unit="bolts"),
    "hole_d": Dim(42.0, "est.: M39 clearance holes", "+-8 mm"),
    "neck_od": Dim(2600.0, "est.: spigot/neck that locates in the hull or thruster seat", "+-150 mm"),
    "neck_wall": Dim(50.0, "est.", "+-20 mm"),
    "neck_len": Dim(300.0, "est.", "+-150 mm"),
    "t": Dim(0.0, "S1 mass: flange thickness solved so the solid weighs 3 t with the estimated neck", "+-30 %",
             note="filled in at build time"),
}
v = lambda k: float(d[k].value)
neck_vol = math.pi / 4 * (v("neck_od") ** 2 - (v("neck_od") - 2 * v("neck_wall")) ** 2) * v("neck_len")
disc_area = math.pi / 4 * (v("od") ** 2 - v("id") ** 2) - v("n_bolts") * math.pi / 4 * v("hole_d") ** 2
t = round((v("mass") / RHO - neck_vol) / disc_area, 1)
d["t"].value = t

fl = cq.Workplane("XY").circle(v("od") / 2).circle(v("id") / 2).extrude(t)
neck = (cq.Workplane("XY").workplane(offset=t - 0.5).circle(v("neck_od") / 2).circle(v("neck_od") / 2 - v("neck_wall"))
        .extrude(v("neck_len") + 0.5))
s = fl.union(neck)
s = s.cut(cq.Workplane("XY").workplane(offset=-1).polarArray(v("bc") / 2, 360.0 / v("n_bolts") / 2, 360, int(v("n_bolts")))
          .circle(v("hole_d") / 2).extrude(t + 2))
SHAPE = s

part = Part(
    slug="equinor-norne-fpso-thruster-installation-flange", sources=S, dims=d,
    name="Equinor Norne FPSO thruster installation flange, about 3 m and 3 t (printed in Larvik, steel and Inconel)",
    catalog_id="equinor-norne-fpso-thruster-installation-flange",
    material="HSLA steel",
    process="large-scale arc DED (process not stated; S3 mentions a converted concrete printer), machined",
    grade="D",
    grade_reason="the diameter (about 3 m) and mass (about 3 t) are stated (S1); the section, bolt pattern and neck are "
                 "plausible, with the flange thickness solved from the mass.",
    plausible=["flat ring flange with a short cylindrical neck (spigot)", "48 M39 bolt holes on a 2,780 mm circle",
               "Inconel drawn nowhere: it is probably a corrosion-resistant overlay on the sealing faces (not stated)"],
    pins_down=["about 3 m in diameter and 3 t, steel and Inconel, printed in Larvik in 10 weeks instead of a 40-week "
               "conventional lead time (S1, S2)", "mounting flange for a side thruster on the Norne FPSO, changed together with the thruster (S1, S3)"],
    still_guessed=["cross-section, inner diameter and neck", "bolt count and size", "where the Inconel is"],
    min_wall=50.0, min_hole=42.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Mounting flange that seats a replacement side (tunnel) thruster on the Norne FPSO; replaced together with the "
         "thruster. Equinor calls it the largest steel object printed in its industry.",
    method="Grade D. S1 gives about 3 m diameter and about 3 t. A ring flange with a 2,500 mm opening and a 2,600 mm OD, "
           "50 mm wall, 300 mm neck is drawn; with 48 M39 holes on a 2,780 mm circle, the flange thickness that makes the "
           "steel solid weigh 3 t is solved in `build.py` (see `t` in part.yaml).",
    section_suggestion="a full-size 11 mm slice across the flange land with two bolt holes (about 108 x 47 mm) fits T3; the whole ring only at 0.015x",
    notes="S3's teaser says a converted concrete printer was used (body text paywalled); Welmax as the printing partner is "
          "inferred from S1's list of collaborators.",
    print_note="On FT-1 the useful print is a full-size coupon from the flange land (11 mm slab with one or two 42 mm bolt "
               "holes, trimmed to T3), or a steel-on-Inconel bimetal coupon if the Inconel turns out to be an overlay; the "
               "whole ring is only a 0.015x model.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.2)
