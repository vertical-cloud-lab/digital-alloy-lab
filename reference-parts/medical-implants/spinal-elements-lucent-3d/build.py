"""Spinal Elements Lucent 3D lumbar interbody cage (additively manufactured Ti-6Al-4V ELI per ASTM F3001, FDA 510(k)
K203254, 2021-03-26).
Reconstruction for issue 579 (grade D): S1 says only that the cage is "generally box-shaped with various holes". The
10 x 32 mm footprint, 10 mm height and 5 deg lordosis are one Lucent-family size from the GUDID (S2), which lists
Lucent cages from 10 x 22 to 22 x 50 mm but does not single out the 3D (titanium) version, so they are a typical
size, not a stated one. Windows, teeth and the inserter hole are plausible. No lattice: no pore or porosity values
are published. Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "box-shaped cage with holes for graft, L2-S1, Ti-6Al-4V ELI per ASTM F3001 (additive)",
    "S2": "Lucent-family footprints 10 x 22 to 22 x 50 mm; the 10 x 32 mm, 10 mm, 5 deg size (family, not "
          "confirmed for the 3D version)",
})
d = {
    "L": Dim(32.0, "S2 GUDID, a Lucent-family length (not confirmed for Lucent 3D); typical size", "+-4"),
    "W": Dim(10.0, "S2 GUDID, a Lucent-family width (not confirmed for Lucent 3D)", "+-2"),
    "H": Dim(10.0, "S2 GUDID, a Lucent-family height, taken as the taller (anterior) end (est.)", "+-2"),
    "lordosis": Dim(5.0, "S2 GUDID, a Lucent-family lordosis (not confirmed for Lucent 3D)", "+-1", unit="deg"),
    "corner_r": Dim(2.0, "est.: rounded box corners", "+-1"),
    "window_l": Dim(15.0, "est.: central graft window", "+-4"),
    "window_w": Dim(4.8, "est.", "+-1"),
    "side_window_l": Dim(5.0, "est.: two lateral windows per side ('various holes', S1)", "+-2"),
    "side_window_h": Dim(3.6, "est.", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
    "inserter_d": Dim(4.0, "est.: threaded inserter hole at the trailing end", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
h_back = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], h_back, D["H"], lord_axis="x", r=D["corner_r"],
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.2)],
    side_windows=[("y", -4.8, D["side_window_h"], D["side_window_l"], 1.0),
                  ("y", 4.8, D["side_window_h"], D["side_window_l"], 1.0)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=D["inserter_d"], inserter_side="-x")
part = Part(
    slug=SLUG, name="Spinal Elements Lucent 3D lumbar cage, 10 x 32 mm, 10 mm, 5 deg typical size (AM Ti-6Al-4V ELI, "
                    "K203254)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI",
    process="powder bed fusion (S1: additive, ASTM F3001 material; laser or electron beam not named)",
    grade="D",
    grade_reason="S1 gives only the shape ('generally box-shaped with various holes'); the size is a Lucent-family "
                 "GUDID size (S2) not confirmed for the 3D version, so this is a typical part of its class",
    sources=S, dims=d,
    plausible=["central graft window", "two lateral windows per side", "endplate teeth", "inserter hole",
               "the cage is drawn solid; any internal lattice is not published"],
    pins_down=["box-shaped lumbar cage with graft holes (S1)", "Lucent-family size range (S2)"],
    still_guessed=["which sizes the 3D version is made in", "window layout", "teeth", "any porous regions"],
    min_wall=1.0, min_hole=3.6, section_axis="y",
    method="Rounded box extruded and cut by the lordotic wedge (medlib.interbody_cage), then the graft window, side "
           "windows, teeth and inserter hole are cut.",
    print_note="Fits FT-1 at full size (T3 plate, lying flat). Print the whole cage.",
    role="Placed in a lumbar disc space (L2-S1) from behind or the side, it restores disc height and lordosis and "
         "holds bone graft while the two vertebrae fuse; supplemental fixation (pedicle screws and rods) carries "
         "most of the load.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
