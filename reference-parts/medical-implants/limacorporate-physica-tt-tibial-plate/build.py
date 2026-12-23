"""LimaCorporate (Enovis) Physica TT Tibial Plate (Ti-6Al-4V, EBM, Trabecular Titanium bone interface; FDA 510(k)
K201084).
Reconstruction for issue 579 (grade D). The maker states the layout (two pegs and one spike, no central keel; S2)
and GUDID gives ten sizes (S3), but no dimensions are published, so size #5 is drawn as a typical mid-size tray with
an insert locking rim, two pegs (one under each plateau) and a short spike at the front of the midline. The
Trabecular Titanium underside is drawn solid: this row has no lattice numbers.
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
    "S1": "uncemented TT plate, indications, predicates (no dimensions)",
    "S2": "layout: two pegs and one spike, no keel; Trabecular Titanium bone interface",
    "S3": "ten sizes #1-#10 and the material entry Ti6Al4V EBM",
    "S4": "first surgery (context only)",
})
d = {
    "ML": Dim(70.0, "est.: mediolateral width of size #5 of 10 (adult trays run about 60-82 mm); no size table is published", "+-6"),
    "AP": Dim(46.0, "est.: anteroposterior depth, about 0.66 of ML", "+-5"),
    "t_plate": Dim(4.0, "est.: plate thickness including the Trabecular Titanium underside", "+-1"),
    "rim_h": Dim(3.0, "est.: peripheral rim that locks the liner", "+-1"),
    "rim_w": Dim(1.5, "est.: rim wall", "+-0.5"),
    "notch_w": Dim(14.0, "est.: posterior notch for the PCL", "+-4"),
    "notch_d": Dim(8.0, "est.: notch depth", "+-3"),
    "n_pegs": Dim(2, "S2 (stated: two pegs)", "exact", unit="count"),
    "peg_d": Dim(8.0, "est.: peg root diameter", "+-2"),
    "peg_len": Dim(12.0, "est.: peg length below the plate", "+-3"),
    "peg_x": Dim(19.0, "est.: pegs under the centers of the medial and lateral plateaus", "+-4"),
    "n_spikes": Dim(1, "S2 (stated: one spike)", "exact", unit="count"),
    "spike_d": Dim(5.0, "est.: spike root diameter", "+-1.5"),
    "spike_len": Dim(9.0, "est.: spike length below the plate", "+-3"),
    "spike_y": Dim(10.0, "est.: spike on the midline, in front of the plate center", "+-4"),
}
D = {k: float(v.value) for k, v in d.items()}
tray = medlib.tibial_baseplate(D["ML"], D["AP"], D["t_plate"], rim_h=D["rim_h"], rim_w=D["rim_w"], notch_w=D["notch_w"],
                               notch_d=D["notch_d"], peg_d=D["peg_d"], peg_len=D["peg_len"],
                               peg_xy=[(-D["peg_x"], -2.0), (D["peg_x"], -2.0)])
spike = cq.Solid.makeCone(D["spike_d"] / 2, 0.5, D["spike_len"], cq.Vector(0, D["spike_y"], -D["t_plate"] + 0.01), cq.Vector(0, 0, -1))
tray = tray.union(medlib.wp(spike))

part = Part(
    slug=SLUG,
    name="LimaCorporate Physica TT Tibial Plate, size #5 (about 70 x 46 mm, EBM Ti-6Al-4V, two pegs and a spike; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (Trabecular Titanium)", grade="D",
    grade_reason="the peg and spike count and the absence of a keel are stated (S2), but no dimensions are published; the envelope is a typical mid-size tray",
    sources=S, dims=d,
    plausible=["outline about 70 x 46 mm with a PCL notch", "4 mm plate, 3 mm locking rim", "8 mm pegs under each plateau",
               "spike on the midline toward the front", "the Trabecular Titanium underside is drawn solid"],
    pins_down=["two pegs, one spike and no keel (S2)", "ten sizes (S3)", "EBM Ti-6Al-4V (S3)"],
    still_guessed=["every dimension", "peg and spike positions and shapes", "the lattice depth and cell (TT numbers are published for other Lima products, not this plate)"],
    min_wall=1.5, min_hole=None, section_axis="x", section_at=19.0,
    method="medlib.tibial_baseplate without a keel: kidney outline with a posterior notch, even-width locking rim, two tapered pegs; a tapered spike added at the front of the midline.",
    print_note="{fit} Worth printing at full size: the plate with its rim and the roots of the pegs and spike, cut flat a few mm below the plate and laid rim up.",
    section_suggestion="the plate cut 4 mm below its underside (plate, rim, peg and spike roots, about 70 x 46 x 11 mm) fits T3 at full size",
    role="The cementless tibial component of the Physica knee: it sits on the cut proximal tibia with no central keel, held by two pegs, a spike and bone ingrowth into its Trabecular Titanium underside, and it locks the polyethylene liner.",
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, tray, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
