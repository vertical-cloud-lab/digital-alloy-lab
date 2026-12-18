"""Abonisi Medical Technology (Suzhou) Knee Prosthesis System, additively manufactured tibial tray with a trabecular
porous bone interface (NMPA Class III registration, 2025).
Reconstruction for issue 579 (grade D). The NMPA notice (S1) says the femoral condyles and tibial trays are printed
with a trabecular porous structure for biological fixation, and gives no dimensions or material. The tibial tray is
modeled as a typical mid-size cementless tray (the femoral condyle is a separate printed part, not modeled). The
alloy is not published; Ti-6Al-4V is assumed for the mass estimate (est.).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "printed femoral condyles and tibial trays with a trabecular porous bone interface; primary TKA indication (no dimensions or alloy)",
})
d = {
    "ML": Dim(70.0, "est.: mediolateral width of a mid-size tray (adult trays run about 60-82 mm); no sizes are published", "+-6"),
    "AP": Dim(46.0, "est.: anteroposterior depth, about 0.66 of ML", "+-5"),
    "t_plate": Dim(4.0, "est.: plate thickness including the trabecular underside", "+-1"),
    "porous_layer": Dim(1.0, "est.: depth of the trabecular layer (recorded only; drawn solid)", "+-0.5"),
    "rim_h": Dim(3.0, "est.: peripheral rim that locks the polyethylene insert", "+-1"),
    "rim_w": Dim(1.5, "est.: rim wall", "+-0.5"),
    "notch_w": Dim(14.0, "est.: posterior notch for the PCL", "+-4"),
    "notch_d": Dim(8.0, "est.: notch depth", "+-3"),
    "keel_d": Dim(14.0, "est.: keel diameter at the plate", "+-3"),
    "keel_len": Dim(30.0, "est.: keel length below the plate", "+-8"),
    "wing_span": Dim(34.0, "est.: span of the two keel wings at the plate", "+-8"),
    "wing_t": Dim(2.5, "est.: wing thickness", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
tray = medlib.tibial_baseplate(D["ML"], D["AP"], D["t_plate"], keel_d=D["keel_d"], keel_len=D["keel_len"],
                               wing_span=D["wing_span"], wing_t=D["wing_t"], rim_h=D["rim_h"], rim_w=D["rim_w"],
                               notch_w=D["notch_w"], notch_d=D["notch_d"])
part = Part(
    slug=SLUG,
    name="Abonisi printed tibial tray with trabecular porous underside, mid size (about 70 x 46 mm; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="the NMPA notice (S1) states only that the trays are printed with a trabecular porous interface; no dimensions or alloy are published, so the envelope is a typical mid-size tray",
    sources=S, dims=d,
    plausible=["symmetric outline about 70 x 46 mm with a PCL notch", "4 mm plate, 3 mm locking rim", "central keel with two wings",
               "the trabecular underside is drawn solid", "Ti-6Al-4V (est.; the alloy is not published)"],
    pins_down=["the tibial tray is printed with a trabecular porous bone interface (S1)", "primary total knee, cementless biological fixation (S1)"],
    still_guessed=["every dimension", "the alloy", "keel or peg layout", "the trabecular structure", "the printed femoral condyle (not modeled)"],
    min_wall=1.5, min_hole=None, section_axis="x",
    method="medlib.tibial_baseplate: a kidney outline with a posterior notch extruded as the plate, an even-width locking rim, a tapered central keel and two wings.",
    print_note="{fit} Worth printing at full size: the plate with its rim and the root of the keel, cut flat a few mm below the plate and laid rim up.",
    section_suggestion="the tray cut 4 mm below the plate (plate, rim and keel root, about 70 x 46 x 11 mm) fits T3 at full size",
    role="The tibial component of a primary total knee: it sits on the cut proximal tibia, bone grows into its trabecular porous underside, and it locks the polyethylene insert that the printed femoral condyle rides on.",
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, tray, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
