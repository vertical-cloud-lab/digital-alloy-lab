"""Choice Spine Hawkeye Vertebral Body Replacement, titanium version (additively manufactured Ti-6Al-4V ELI per ASTM
F3001; FDA 510(k) K171686, 2017-09-15, which added the additive titanium and heights up to 51-60 mm; K183588 later).
Reconstruction for issue 579 (grade B): one listed titanium size, GUDID record WT10-14160856 (S3: HAWKEYE, Ti,
SPACER, 14X16X56, 8DEG, with width 14, length 16 and height 56 mm in its structured size fields). 56 mm lies in the
51-60 mm range that K171686 added for the additively manufactured titanium version (S1), so this size is a printed
one. The trapezoid's 11 mm posterior width, the 2 mm wall, the four rows of windows and the serrated ends are estimates.
No lattice: none is described.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "taller heights 51-60 mm added for the additive titanium version, multiple lordosis angles, trapezoidal "
          "shape with window cutouts, Ti-6Al-4V ELI (ASTM F136 or F3001), T1-L5",
    "S2": "later clearance of the same system (no new dimensions used)",
}, extra=(
    refpart.Source("S3", "GUDID record WT10-14160856: HAWKEYE,Ti,SPACER,14X16X56, 8DEG (structured sizes: width 14 mm, "
                   "length 16 mm, height 56 mm)", "US FDA (GUDID, via openFDA)", "2026-12",
                   "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22WT10-14160856%22",
                   "US-gov public record", "footprint, height and lordosis of the modeled size"),))
d = {
    "H": Dim(56.0, "S3 GUDID WT10-14160856 (stated height); taken as the anterior (tall) height, est.", "exact"),
    "depth": Dim(16.0, "S3 GUDID WT10-14160856 (stated length); taken as the anteroposterior depth, est.", "exact"),
    "w_front": Dim(14.0, "S3 GUDID WT10-14160856 (stated width); the wide (anterior) side of the trapezoid", "exact"),
    "w_back": Dim(11.0, "est.: posterior width of the trapezoidal footprint (S1 says trapezoidal; not stated)", "+-2"),
    "lordosis": Dim(8.0, "S3 GUDID WT10-14160856 (stated 8 deg)", "exact", unit="deg"),
    "wall": Dim(2.0, "est.: column wall", "+-0.6"),
    "corner_r": Dim(1.5, "est.: rounded vertical edges", "+-0.8"),
    "win_h": Dim(7.0, "est.: window cutouts (S1 mentions windows; sizes not stated)", "+-2"),
    "win_side_l": Dim(8.0, "est.: lateral window length", "+-2"),
    "win_front_w": Dim(5.0, "est.: anterior and posterior window width", "+-1.5"),
    "win_pitch": Dim(11.0, "est.: vertical pitch of the four window rows", "+-3"),
    "tooth_pitch": Dim(1.5, "est.: serrations on both end faces", "+-0.5"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
L, H = D["depth"], D["H"]
h_post = H - L * math.tan(math.radians(D["lordosis"]))
# trapezoid footprint: x is anteroposterior (+x anterior, wide), y is mediolateral


def prism(k):
    """The rounded trapezoid prism, with its widths scaled by k."""
    pts = [(-L / 2, -k * D["w_back"] / 2), (L / 2, -k * D["w_front"] / 2), (L / 2, k * D["w_front"] / 2),
           (-L / 2, k * D["w_back"] / 2)]
    return cq.Workplane("XY").polyline(pts).close().extrude(H / 2 + 2, both=True).edges("|Z").fillet(D["corner_r"])


# rounding the front corners trims the width a little, so widen the outline until the rounded body is w_front wide
body = prism(1.0)
body = prism(D["w_front"] / body.val().BoundingBox().ylen)
body = body.intersect(medlib.wedge_profile_solid(L, D["w_front"], h_post, H, axis="x"))
# central graft channel: the outline offset inward by the wall (approximated by scaling about the centroid)
t = D["wall"]
inner = [(-L / 2 + t, -D["w_back"] / 2 + t), (L / 2 - t, -D["w_front"] / 2 + t), (L / 2 - t, D["w_front"] / 2 - t),
         (-L / 2 + t, D["w_back"] / 2 - t)]
body = body.cut(cq.Workplane("XY").polyline(inner).close().extrude(H, both=True).edges("|Z").fillet(1.0))
# four rows of windows: through the lateral walls (normal to y) and through the anterior/posterior walls (normal to x)
for k in (-1.5, -0.5, 0.5, 1.5):
    z = k * D["win_pitch"]
    side = (cq.Workplane("XZ").rect(D["win_side_l"], D["win_h"]).extrude(D["w_front"], both=True)
            .edges("|Y").fillet(2.0).translate((0, 0, z)))
    body = body.cut(side)
    front = (cq.Workplane("YZ").rect(D["win_front_w"], D["win_h"]).extrude(L, both=True)
             .edges("|X").fillet(2.0).translate((0, 0, z)))
    body = body.cut(front)
body = medlib.add_teeth(body, L, D["w_front"], h_post, H, D["tooth_pitch"], D["tooth_depth"], axis="x")
part = Part(
    slug=SLUG, name="Choice Spine Hawkeye VBR, titanium, WT10-14160856, 14 x 16 mm, 56 mm, 8 deg (AM Ti-6Al-4V ELI, K171686)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI",
    process="powder bed fusion (S1: additive manufacturing per ASTM F3001; laser or electron beam not named)",
    grade="B",
    grade_reason="width, length, height and lordosis are one GUDID record's stated size (S3); the trapezoid's posterior "
                 "width, the wall, the windows and the serrations are estimates",
    sources=S, dims=d,
    plausible=["trapezoidal footprint, 14 mm wide in front and 11 mm behind", "2 mm wall and central graft channel",
               "four rows of windows", "serrated end faces"],
    pins_down=["14 x 16 mm, 56 mm, 8 deg (S3, GUDID WT10-14160856)", "heights 51-60 mm for the additive titanium version (S1)",
               "trapezoidal with window cutouts (S1)"],
    still_guessed=["which of 14 and 16 mm is the AP depth", "posterior width and wall", "window layout", "end-face teeth"],
    min_wall=2.0, min_hole=5.0, section_axis="y",
    method="Trapezoidal prism with rounded vertical edges, cut by an 8 deg lordotic wedge, hollowed by the inset "
           "outline, with four rows of windows and serrated end faces (plain CadQuery and medlib.add_teeth).",
    print_note="{fit} Print the end-slice piece (print/end-slice-15mm.stl, recut for this size): one serrated end "
               "with the first window row, standing on its cut face.",
    section_suggestion="an end slice under 15 mm tall (serrated face and one window row) fits D40 at full size",
    role="Replaces a vertebral body removed for tumor, trauma or collapse in the thoracic or lumbar spine (T1-L5): "
         "it spans the gap between the two neighboring endplates, holds bone graft in its channel, and relies on "
         "supplemental fixation (pedicle screws and rods or a plate).",
    view=(1, -1.2, 0.7),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
