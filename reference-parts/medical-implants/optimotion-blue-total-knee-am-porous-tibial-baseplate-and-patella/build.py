"""Optimotion Blue Total Knee System porous tibial baseplate (additively manufactured Ti-6Al-4V; FDA 510(k) K191084;
the AM porous metal-backed patella is K220049).
Reconstruction for issue 579 (grade D). The summaries give size counts (eight tray sizes) and say the porous tray is
printed and takes stem extensions and a tibial plug (S1), but give no dimensions, so a mid-size (size 4 of 8)
symmetric tray is drawn: PCL notch, insert locking rim, a central stem boss with a bore for the stem extension (or
plug), and two wings. The porous underside is drawn solid: no lattice numbers are published. The printed patella
back (CP Ti, three pegs; S2) is a separate part and is not modeled here.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "printed porous Ti-6Al-4V tibial tray, eight tray sizes, locking mechanism for the insert, stem extensions and tibial plug",
    "S2": "the separate AM porous metal-backed patella (three pegs, CP Ti); not modeled",
})
d = {
    "ML": Dim(71.0, "est.: mediolateral width of size 4 of 8 (adult trays run about 60-82 mm); no size table is published", "+-6"),
    "AP": Dim(47.0, "est.: anteroposterior depth, about 0.66 of ML", "+-5"),
    "t_plate": Dim(4.0, "est.: plate thickness including the porous underside", "+-1"),
    "porous_layer": Dim(1.0, "est.: lattice depth on the underside (recorded only; drawn solid)", "+-0.5"),
    "rim_h": Dim(3.0, "est.: peripheral rim of the insert locking mechanism (S1 names the mechanism, not its form)", "+-1"),
    "rim_w": Dim(1.5, "est.: rim wall", "+-0.5"),
    "notch_w": Dim(14.0, "est.: posterior notch for the PCL", "+-4"),
    "notch_d": Dim(8.0, "est.: notch depth", "+-3"),
    "boss_d": Dim(16.0, "est.: stem boss diameter (takes the stem extension or plug, S1)", "+-3"),
    "boss_len": Dim(26.0, "est.: stem boss length below the plate", "+-6"),
    "bore_d": Dim(10.0, "est.: bore in the boss for the stem extension taper or plug", "+-2"),
    "bore_depth": Dim(16.0, "est.: bore depth from the boss tip", "+-5"),
    "wing_span": Dim(36.0, "est.: span of the two wings at the plate", "+-8"),
    "wing_t": Dim(2.5, "est.: wing thickness", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
tray = medlib.tibial_baseplate(D["ML"], D["AP"], D["t_plate"], rim_h=D["rim_h"], rim_w=D["rim_w"], notch_w=D["notch_w"],
                               notch_d=D["notch_d"])
z0 = -D["t_plate"]
boss = cq.Workplane("XY").circle(D["boss_d"] / 2).extrude(-D["boss_len"]).translate((0, 0, z0 + 0.01))
boss = boss.faces("<Z").chamfer(1.5)
tray = tray.union(boss)
wing = (cq.Workplane("XZ").polyline([(-D["wing_span"] / 2, 0), (D["wing_span"] / 2, 0), (D["boss_d"] * 0.5, -D["boss_len"] * 0.6),
                                     (-D["boss_d"] * 0.5, -D["boss_len"] * 0.6)]).close().extrude(D["wing_t"] / 2, both=True)
        .translate((0, 0, z0 + 0.01)))
tray = tray.union(wing)
bore = cq.Workplane("XY").circle(D["bore_d"] / 2).extrude(D["bore_depth"] + 1).translate((0, 0, z0 - D["boss_len"] - 1))
tray = tray.cut(bore)

part = Part(
    slug=SLUG,
    name="Optimotion Blue porous tibial baseplate, size 4 (about 71 x 47 mm, printed Ti-6Al-4V; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the summaries (S1, S2) give size counts and features but no dimensions; the envelope is a typical mid-size tray",
    sources=S, dims=d,
    plausible=["symmetric outline about 71 x 47 mm with a PCL notch", "4 mm plate, 3 mm locking rim",
               "16 mm stem boss with a 10 mm bore for the stem extension or plug", "two wings", "the porous underside is drawn solid"],
    pins_down=["printed porous Ti-6Al-4V tray (S1)", "eight tray sizes (S1)", "the tray takes stem extensions and a tibial plug (S1)"],
    still_guessed=["every dimension", "the boss, bore and wing geometry", "the lattice and its depth", "the printed patella back (S2; not modeled)"],
    min_wall=1.5, min_hole=None, section_axis="x",
    method="medlib.tibial_baseplate for the plate and locking rim, plus a chamfered cylindrical stem boss with a blind bore from its tip and two tapered wings, in plain CadQuery.",
    print_note="{fit} Worth printing at full size: the plate with its rim and the root of the stem boss, cut flat a few mm below the plate and laid rim up.",
    section_suggestion="the tray cut 4 mm below the plate (plate, rim and boss root, about 71 x 46 x 11 mm) fits T3 at full size",
    role="The tibial component of the Optimotion Blue total knee, cemented or cementless: it sits on the cut proximal tibia, bone grows into its printed porous underside, a stem extension or plug fits its central boss, and it locks the vitamin E polyethylene insert.",
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, tray, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
