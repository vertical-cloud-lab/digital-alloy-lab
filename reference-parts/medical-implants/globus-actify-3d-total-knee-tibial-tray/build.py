"""Globus Medical ACTIFY 3D Total Knee System tibial tray (Ti-6Al-4V ELI powder bed fusion per ASTM F3001,
FDA 510(k) K240669, K262251).
Reconstruction for issue 579 (grade D). Globus publishes no tray dimensions or lattice numbers (S1, S2), so the
envelope is a typical mid-size cementless tray: a symmetric outline with a PCL notch, an insert locking rim, and a
central keel with two wings under a porous underside. Only the tray is modeled; the printed patella base of the same
system is a separate part.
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
    "S1": "AM tray and patella base in Ti-6Al-4V ELI per ASTM F3001; cementless use; tests; no dimensions",
    "S2": "product renders: a lattice-backed tray with a keel (shape only, no dimensions)",
    "S3": "the system and its inserts (context only)",
})
d = {
    "ML": Dim(70.0, "est.: mediolateral width of a mid-size cementless tray (adult trays run about 60-82 mm); no size table is published", "+-6"),
    "AP": Dim(46.0, "est.: anteroposterior depth, about 0.66 of ML for an average tibia", "+-5"),
    "t_plate": Dim(4.0, "est.: plate thickness including the porous underside, typical of printed cementless trays", "+-1"),
    "porous_layer": Dim(1.0, "est.: lattice depth on the underside (recorded only; drawn solid)", "+-0.5"),
    "rim_h": Dim(3.0, "est.: peripheral rim that locks the UHMWPE insert", "+-1"),
    "rim_w": Dim(1.5, "est.: rim wall", "+-0.5"),
    "notch_w": Dim(14.0, "est.: posterior notch for the PCL", "+-4"),
    "notch_d": Dim(8.0, "est.: notch depth", "+-3"),
    "keel_d": Dim(14.0, "est.: keel (stem boss) diameter at the plate", "+-3"),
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
    name="Globus ACTIFY 3D tibial tray, mid size (about 70 x 46 mm, printed Ti-6Al-4V ELI; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion per ASTM F3001 (AM; process not named)", grade="D",
    grade_reason="no dimensions or lattice numbers are published (S1, S2); the envelope is a typical mid-size tray and the keel a plausible one",
    sources=S, dims=d,
    plausible=["symmetric outline about 70 x 46 mm with a PCL notch", "4 mm plate and 3 mm locking rim", "central keel with two wings",
               "the porous underside is drawn solid (no lattice numbers are published)"],
    pins_down=["printed Ti-6Al-4V ELI per ASTM F3001 (S1)", "cementless tray with a lattice underside (S1, S2)"],
    still_guessed=["every dimension (no size table is public)", "keel or peg layout", "the lattice and its depth", "the patella base (not modeled)"],
    min_wall=1.5, min_hole=None, section_axis="x",
    method="medlib.tibial_baseplate: a kidney outline with a posterior notch extruded as the plate, an even-width locking rim, a tapered central keel and two wings.",
    print_note="{fit} Worth printing at full size: the plate with its rim and the root of the keel, cut flat a few mm below the plate and laid rim up. Add a lattice coupon once Globus publishes pore size or porosity.",
    section_suggestion="the tray cut 4 mm below the plate (plate, rim and keel root, about 70 x 46 x 11 mm) fits T3 at full size",
    role="The cementless tibial component of a total knee: it sits on the cut proximal tibia, bone grows into its porous underside and keel, and it locks the UHMWPE insert that the CoCr femoral component rides on.",
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, tray, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
