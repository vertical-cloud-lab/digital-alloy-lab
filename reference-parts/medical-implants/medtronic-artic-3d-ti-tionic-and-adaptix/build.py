"""Medtronic ARTiC-L 3D Ti spinal system with TiONIC technology (AM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K171689).
Reconstruction for issue 579 (grade B): one listed size, GUDID record 56301105 (S6: SPACER 56301105 12W 30MM X 11MM 5 DG
TI): 12 mm wide (marked W), 30 mm long, 11 mm tall, 5 deg. Nose, window and teeth are plausible estimates.
No pore size or porosity is published in the sources read, so no lattice section is built; the porous body is
drawn solid in the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "ARTiC-L 3D Ti with TiONIC: AM Ti-6Al-4V ELI per ASTM F3001",
                                                "S4": "the ARTiC size list (brand search)"}, extra=(
    refpart.Source("S6", "GUDID record 56301105: ARTiC-L 3D Ti Spinal System with TiONIC Technology, SPACER 56301105 12W 30MM X 11MM 5 DG TI",
                   "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%2256301105%22",
                   "US-gov public record", "width, length, height and lordosis of the modeled size"),))
d = {
    "L": Dim(30.0, "S6 GUDID 56301105 (stated 30 mm length)", "exact"),
    "W": Dim(12.0, "S6 GUDID 56301105 (stated 12W)", "exact"),
    "H": Dim(11.0, "S6 GUDID 56301105 (stated 11 mm height); taken as the tall end, est.", "exact"),
    "lordosis": Dim(5.0, "S6 GUDID 56301105 (stated 5 deg)", "exact", unit="deg"),
    "window_l": Dim(round(30.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(12.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["L"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "bullet", D["L"], D["W"], h_low, D["H"], lord_axis="x", nose=7.0, tip_w=5.0,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=4.0, inserter_side="-x")
part = Part(
    slug=SLUG, name="Medtronic ARTiC-L 3D Ti cage 56301105, 12 x 30 mm, 11 mm, 5 deg (AM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; process not named)", grade="B",
    grade_reason="width, length, height and lordosis are one GUDID record's stated size (S6); nose, windows and teeth are plausible",
    sources=S, dims=d,
    plausible=["bullet nose", "central graft window", "endplate teeth", "inserter hole"],
    pins_down=["12 mm wide, 30 mm long, 11 mm, 5 deg (S6, GUDID 56301105)"],
    still_guessed=["whether 11 mm is the tall end", "nose shape", "window sizes", "porous endplate structure"],
    min_wall=0.5, min_hole=1.0, section_axis="y",
    method="Bullet outline extruded and cut by the lordotic wedge; central window and teeth cut from it.",
    print_note="{fit} Print the whole cage lying on one endplate.",
    role="Placed in the disc space from behind (posterior or transforaminal lumbar interbody fusion), it restores disc height and lordosis and holds bone graft while the vertebrae fuse; pedicle screws and rods carry most of the load.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
