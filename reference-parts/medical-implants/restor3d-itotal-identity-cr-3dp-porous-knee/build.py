"""restor3d (Conformis) iTotal Identity Cruciate Retaining 3DP Porous Knee: the patient-specific tibial tray
(additively manufactured Ti-6Al-4V with TIDAL Technology; the femoral component is CoCrMo and the patellar backing
porous Ti-6Al-4V; FDA 510(k) K243768, 2025-05-19).
Reconstruction for issue 579 (grade D): the tray is patient specific and S1 gives no dimensions, so this is a typical
mid-size tray, 70 mm mediolateral and 46 mm anteroposterior, with a PCL notch (cruciate retaining), a short keel with
wings and a rim for the insert lock. The CoCrMo femoral component and the patellar backing are not modeled. The porous
underside is drawn solid: no pore size or porosity is published, so no lattice is solved.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "patient-specific cementless CR knee: CoCrMo femur, Ti-6Al-4V tibial tray and porous Ti-6Al-4V patellar "
          "backing, made with TIDAL Technology (additive); no dimensions",
})
d = {
    "ML": Dim(70.0, "est.: mediolateral width of a mid-size tray (patient specific; no sizes in S1)", "+-8"),
    "AP": Dim(46.0, "est.: anteroposterior depth, about 0.66 of ML for an average tibia", "+-6"),
    "t_plate": Dim(4.0, "est.: tray plate thickness including the porous underside", "+-1"),
    "rim_h": Dim(3.0, "est.: peripheral rim that locks the polyethylene insert", "+-1"),
    "rim_w": Dim(1.5, "est.", "+-0.5"),
    "keel_d": Dim(14.0, "est.: keel diameter at the plate", "+-3"),
    "keel_len": Dim(28.0, "est.: keel length below the plate", "+-8"),
    "wing_span": Dim(36.0, "est.: span of the keel wings at the plate", "+-8"),
    "wing_t": Dim(2.5, "est.: wing thickness", "+-1"),
    "notch_w": Dim(14.0, "est.: posterior notch for the retained PCL", "+-4"),
    "notch_d": Dim(9.0, "est.", "+-3"),
}
D = {k: float(v.value) for k, v in d.items()}
tray = medlib.tibial_baseplate(D["ML"], D["AP"], D["t_plate"], keel_d=D["keel_d"], keel_len=D["keel_len"],
                               wing_span=D["wing_span"], wing_t=D["wing_t"], rim_h=D["rim_h"], rim_w=D["rim_w"],
                               notch_w=D["notch_w"], notch_d=D["notch_d"])
part = Part(
    slug=SLUG, name="restor3d iTotal Identity CR 3DP porous knee, tibial tray, typical 70 x 46 mm (AM Ti-6Al-4V, "
                    "K243768)",
    catalog_id=SLUG, material="Ti-6Al-4V",
    process="powder bed fusion (S1: additive manufacturing with TIDAL Technology; laser or electron beam not named)",
    grade="D",
    grade_reason="the tray is patient specific and S1 states no dimensions; this is a typical mid-size tray of its "
                 "class",
    sources=S, dims=d,
    plausible=["70 x 46 mm symmetric kidney outline with a PCL notch (a real tray is shaped to the patient's tibia)",
               "keel with wings", "insert-locking rim", "the porous underside is drawn solid"],
    pins_down=["cementless CR knee with an additively manufactured Ti-6Al-4V tibial tray (S1)"],
    still_guessed=["outline and size (patient specific)", "fixation features (keel, pegs)", "locking rim",
                   "porous layer (thickness, pore size, porosity)"],
    min_wall=1.5, min_hole=None, section_axis="x",
    method="Kidney outline with a posterior notch extruded 4 mm, a 3 mm locking rim on top and a tapered keel with "
           "wings below (medlib.tibial_baseplate).",
    print_note="The tray does not fit FT-1 at full size (the keel makes it 35 mm tall). Print the plate with the "
               "root of its keel, cut flat below the plate, as an 11 mm tall full-size piece on T3 (70 x 46 mm "
               "footprint).",
    section_suggestion="the whole plate with the first 4 mm of the keel, 11 mm tall, fits T3 at full size",
    role="The tibial half of a total knee: fixed cementlessly to the resected top of the tibia by bone ingrowth into "
         "its porous underside and its keel, it holds the polyethylene insert that the CoCrMo femoral component "
         "rolls and slides on.",
    view=(1, -1.2, 0.8),
)
medlib.finish_implant(part, tray, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
