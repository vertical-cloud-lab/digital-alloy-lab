"""restor3d TiDAL Lumbar Interbody Fusion System (additively manufactured Ti-6Al-4V per ASTM F2924, FDA 510(k)
K220523, 2022-06-17, and K234087, 2024-01-22).
Reconstruction for issue 579 (grade B): the summaries (S1, S2) describe large central graft windows, endplate
surface lattices and teeth, in PLIF, TLIF, ALIF, OLIF and LLIF footprints, but give no sizes. GUDID lists the
system's implants only as ALIF cages ("restor3d Lumbar Implant", cleared under K220523), so this models one listed
implant at its stated size: record 1113-M1212, "Lumbar ALIF Implant, Medium Footprint, 28x35, 12 mm Height, 12 deg"
(S3). The 12 mm is taken as the height at mid-depth (est.; see the "H" entry). The D outline, the two graft windows,
the teeth and the inserter hole are plausible. The endplate lattice is drawn solid: no pore size or porosity is
published, so no lattice is solved.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "lumbar interbody cage L2-S1, Ti-6Al-4V per ASTM F2924, additive; large central windows, endplate lattices "
          "and teeth (text only)",
    "S2": "the system's footprints by approach (PLIF, ALIF, TLIF, OLIF, LLIF), no sizes; endplate surface lattices "
          "and teeth",
}, extra=(refpart.Source(
    "S3", "GUDID record 1113-M1212: Lumbar ALIF Implant, Medium Footprint, 28x35, 12 mm Height, 12° "
          "(restor3d Lumbar Implant, sterile; K220523)",
    "US FDA (GUDID, via openFDA)", "2026-12",
    "https://api.fda.gov/device/udi.json?search=version_or_model_number:%221113-M1212%22",
    "US-gov public record",
    "the 28 x 35 mm footprint, 12 mm height and 12 deg lordosis of the modeled size; the series' other records "
    "(26x32 and 30x38 footprints, 10-16 mm, 12-18 deg) for the height convention"),))
d = {
    "L": Dim(35.0, "S3 GUDID 1113-M1212 (stated footprint 28x35; 35 taken as the medial-lateral width, est.: the "
                   "larger number, as ALIF cages are wider than deep)", "exact"),
    "W": Dim(28.0, "S3 GUDID 1113-M1212 (stated footprint 28x35; 28 taken as the anterior-posterior depth)", "exact"),
    "H": Dim(12.0, "S3 GUDID 1113-M1212 (stated: 12 mm Height); taken as the height at mid-depth, est.: as an "
                   "anterior height, the series' 10 mm, 15 deg size would be 2.5 mm tall at the back; as a posterior "
                   "height, this size would be 18 mm at the front", "exact"),
    "lordosis": Dim(12.0, "S3 GUDID 1113-M1212 (stated: 12 deg)", "exact", unit="deg"),
    "window_l": Dim(9.5, "est.: two large central graft windows (S1) side by side, each 9.5 mm across", "+-2"),
    "window_w": Dim(13.0, "est.: window depth, leaving about 7.5 mm front and back walls", "+-2"),
    "window_x": Dim(5.75, "est.: window centers either side of a 2 mm central strut", "+-1"),
    "window_r": Dim(2.5, "est.: window corner radius", "+-1"),
    "tooth_pitch": Dim(1.6, "est.: transverse endplate teeth (S1, S2 mention teeth)", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
    "inserter_d": Dim(5.0, "est.: threaded inserter hole in the anterior face", "+-1"),
    "inserter_depth": Dim(7.0, "est.: blind hole in the 7.5 mm anterior wall, stopping short of the windows", "+-2"),
}
D = {k: float(v.value) for k, v in d.items()}
half_rise = D["W"] / 2 * math.tan(math.radians(D["lordosis"]))
h_post = D["H"] - half_rise   # posterior (flat edge, -y): 9.0 mm
h_ant = D["H"] + half_rise    # anterior (arc apex, +y): 15.0 mm
xw = D["window_x"]
cage = medlib.interbody_cage(
    "d-shape", D["L"], D["W"], h_post, h_ant, lord_axis="y",
    windows=[(-xw, 0.0, D["window_l"], D["window_w"], D["window_r"]),
             (xw, 0.0, D["window_l"], D["window_w"], D["window_r"])],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=0.0)
# the inserter hole is cut here: medlib's "+y" inserter tool sits outside the part (y 14-22 mm on a 28 mm deep cage)
cage = cage.cut(cq.Workplane("XZ").circle(D["inserter_d"] / 2).extrude(D["inserter_depth"] + 0.5)
                .translate((0, D["W"] / 2 + 0.5, 0)))
part = Part(
    slug=SLUG, name="restor3d TiDAL lumbar ALIF cage, medium footprint 28 x 35 mm, 12 mm, 12 deg (AM Ti-6Al-4V, "
                    "GUDID 1113-M1212)",
    catalog_id=SLUG, material="Ti-6Al-4V",
    process="powder bed fusion (S1, S2: additive, ASTM F2924 material; laser or electron beam not named)",
    grade="B",
    grade_reason="footprint, height and lordosis are one listed implant's stated size (GUDID 1113-M1212, S3); which "
                 "way round the footprint is and where the height is measured are inferred, and the outline, windows "
                 "and teeth are plausible",
    sources=S, dims=d,
    plausible=["D-shaped ALIF outline", "two graft windows", "transverse teeth", "anterior inserter hole",
               "endplate lattices drawn solid"],
    pins_down=["28 x 35 mm footprint, 12 mm height, 12 deg (S3, GUDID 1113-M1212)",
               "large central windows, endplate lattices and teeth (S1, S2)",
               "Ti-6Al-4V per ASTM F2924, additive (S1, S2)"],
    still_guessed=["12 mm as the mid-depth height", "which footprint number is the depth", "outline shape",
                   "window layout", "teeth", "endplate lattice (cell, pore size, depth)", "inserter interface"],
    min_wall=2.0, min_hole=5.0, section_axis="x",
    method="D-shaped outline (medlib.interbody_cage) cut by a lordotic wedge from 9.0 mm at the back to 15.0 mm at "
           "the front, two graft windows, transverse teeth and an anterior inserter hole.",
    print_note="{fit} Lying flat it is taller at the front than T3's 11 mm build height and wider across than D40 takes inside its margin. A full-size slice of the lower part (posterior wall, windows and teeth) fits T3.",
    section_suggestion="A full-size slice of the lower 10.8 mm (posterior wall, windows and teeth) fits T3.",
    role="Placed through the abdomen into the front of a lumbar disc space (anterior lumbar interbody fusion), it "
         "restores disc height and lordosis and holds bone graft while the vertebrae fuse, usually with "
         "supplemental fixation.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
