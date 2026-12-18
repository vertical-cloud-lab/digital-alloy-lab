"""ChoiceSpine TiGer Shark TL interbody (EBM Ti-6Al-4V ELI per ASTM F3001; FDA 510(k) K172816).
Reconstruction for issue 579 (grade B): one listed TL size, GUDID record S-PT46-32106 (S3: Tiger Shark,TL, 15x32x10,6DEG):
32 mm long, 15 mm wide, 10 mm tall, 6 deg. TL is read as the transforaminal (TLIF) cage and drawn as a curved
"banana" (est.): the straight TiGer Shark sizes in the same list are 9 or 11 mm wide, so the TL's 15 mm is taken as the
overall depth of a curved band about 11 mm wide (est.). The cage sits across the front of the disc, so its lordosis
runs across the width, with the convex (anterior) side taller, and the teeth step along the length.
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
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "EBM Ti-6Al-4V ELI per ASTM F3001"}, extra=(
    refpart.Source("S3", "GUDID record S-PT46-32106: Tiger Shark,TL, 15x32x10,6DEG", "US FDA (GUDID, via openFDA)",
                   "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22S-PT46-32106%22",
                   "US-gov public record", "length, width, height and lordosis of the modeled size"),))
d = {
    "L": Dim(32.0, "S3 GUDID S-PT46-32106 (stated 32 mm length; end to end of the curve)", "exact"),
    "depth": Dim(15.0, "S3 GUDID S-PT46-32106 (stated 15 mm width); taken as the overall depth of the curved footprint, est.", "exact"),
    "H": Dim(10.0, "S3 GUDID S-PT46-32106 (stated 10 mm height); taken as the convex (anterior, tall) side, est.", "exact"),
    "lordosis": Dim(6.0, "S3 GUDID S-PT46-32106 (stated 6 deg)", "exact", unit="deg"),
    "band": Dim(11.0, "est.: width of the curved band, like the 11 mm straight TiGer Shark sizes in the same GUDID list", "+-2"),
    "window_l": Dim(8.0, "est.: two graft windows along the band", "+-2"),
    "window_w": Dim(4.6, "est.: about 40 % of the band width", "+-1"),
    "window_x": Dim(6.5, "est.: window centers either side of the middle", "+-2"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
# arc radius of the band's centerline that makes the curved footprint `depth` deep at this length and band width
s_ = D["L"] / 2 - D["band"] / 2
e_ = D["depth"] - D["band"]
R = (s_ ** 2 + e_ ** 2) / (2 * e_)
# lordosis across the width (y): concave (posterior) side at -y lower, convex (anterior) side at +y = H
h_post = D["H"] - D["depth"] * math.tan(math.radians(D["lordosis"]))


def y_mid(x):
    """y of the band's centerline at x, after interbody_cage centers the footprint."""
    return math.sqrt(R ** 2 - x ** 2) - R + e_ / 2


cage = medlib.interbody_cage(
    "banana", D["L"], D["band"], h_post, D["H"], lord_axis="y", teeth_axis="x", radius=R,
    windows=[(sx * D["window_x"], y_mid(D["window_x"]), D["window_l"], D["window_w"], 1.5) for sx in (-1, 1)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
part = Part(
    slug=SLUG, name="ChoiceSpine TiGer Shark TL curved cage S-PT46-32106, 15 x 32 mm, 10 mm, 6 deg (EBM Ti-6Al-4V ELI)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="EBM (S1)", grade="B",
    grade_reason="length, width, height and lordosis are one GUDID record's stated size (S3); the curved shape, the band "
                 "width, the windows and the teeth are estimates",
    sources=S, dims=d,
    plausible=["curved (banana) TLIF footprint 15 mm deep with an 11 mm band", "lordosis across the width, convex side taller",
               "two graft windows", "teeth across the band"],
    pins_down=["32 mm long, 15 mm wide, 10 mm, 6 deg (S3, GUDID S-PT46-32106)", "EBM Ti-6Al-4V ELI (S1)"],
    still_guessed=["whether TL is curved", "band width and curvature", "whether 10 mm is the tall side", "windows", "teeth"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Banana outline (medlib.interbody_cage) whose arc radius is solved so the footprint is 32 x 15 mm, cut by a "
           "6 deg wedge across the width (convex side taller), with two graft windows and teeth stepping along the length.",
    print_note="{fit} Print the whole cage lying on one endplate.",
    role="Placed through one side into the disc space (TLIF) and turned to lie across the front of the disc, it restores height and lordosis and holds graft while the vertebrae fuse.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
