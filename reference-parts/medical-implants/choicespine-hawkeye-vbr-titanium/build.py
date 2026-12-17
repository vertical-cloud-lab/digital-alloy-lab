"""Choice Spine Hawkeye Vertebral Body Replacement, titanium version (additively manufactured Ti-6Al-4V ELI per ASTM
F3001; FDA 510(k) K171686, 2017-09-15, which added the additive titanium and heights up to 51-60 mm; K183588 later).
Reconstruction for issue 579 (grade D): a 55 mm tall spacer from the stated 51-60 mm range (S1), with a trapezoidal
footprint and window cutouts as S1 describes them in words. The 25 mm depth, the 20/15 mm widths, the 2.5 mm wall,
the 6 deg lordosis, the windows and the serrated ends are estimates. No lattice: none is described.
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

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "taller heights 51-60 mm added for the additive titanium version, multiple lordosis angles, trapezoidal "
          "shape with window cutouts, Ti-6Al-4V ELI (ASTM F136 or F3001), T1-L5",
    "S2": "later clearance of the same system (no new dimensions used)",
})
d = {
    "H": Dim(55.0, "S1 (stated: heights up to 51-60 mm added in K171686); 55 mm taken mid-range, as the anterior "
                   "height", "+-5"),
    "depth": Dim(25.0, "est.: anteroposterior depth of a thoracolumbar VBR footprint", "+-5"),
    "w_front": Dim(20.0, "est.: anterior width of the trapezoidal footprint (S1 says trapezoidal)", "+-4"),
    "w_back": Dim(15.0, "est.: posterior width", "+-4"),
    "lordosis": Dim(6.0, "est.: one of S1's 'multiple lordosis angles'", "+-4", unit="deg"),
    "wall": Dim(2.5, "est.: column wall", "+-0.8"),
    "corner_r": Dim(2.0, "est.: rounded vertical edges", "+-1"),
    "win_h": Dim(9.0, "est.: window cutouts (S1 mentions windows; sizes not stated)", "+-3"),
    "win_side_l": Dim(12.0, "est.: lateral window length", "+-3"),
    "win_front_w": Dim(8.0, "est.: anterior and posterior window width", "+-3"),
    "win_pitch": Dim(14.0, "est.: vertical pitch of the three window rows", "+-3"),
    "tooth_pitch": Dim(2.0, "est.: serrations on both end faces", "+-0.5"),
    "tooth_depth": Dim(0.8, "est.", "+-0.3"),
}
D = {k: float(v.value) for k, v in d.items()}
L, H = D["depth"], D["H"]
h_post = H - L * math.tan(math.radians(D["lordosis"]))
# trapezoid footprint: x is anteroposterior (+x anterior, wide), y is mediolateral
pts = [(-L / 2, -D["w_back"] / 2), (L / 2, -D["w_front"] / 2), (L / 2, D["w_front"] / 2), (-L / 2, D["w_back"] / 2)]
body = cq.Workplane("XY").polyline(pts).close().extrude(H / 2 + 2, both=True).edges("|Z").fillet(D["corner_r"])
body = body.intersect(medlib.wedge_profile_solid(L, D["w_front"], h_post, H, axis="x"))
# central graft channel: the outline offset inward by the wall (approximated by scaling about the centroid)
t = D["wall"]
inner = [(-L / 2 + t, -D["w_back"] / 2 + t), (L / 2 - t, -D["w_front"] / 2 + t), (L / 2 - t, D["w_front"] / 2 - t),
         (-L / 2 + t, D["w_back"] / 2 - t)]
body = body.cut(cq.Workplane("XY").polyline(inner).close().extrude(H, both=True).edges("|Z").fillet(1.0))
# three rows of windows: through the lateral walls (normal to y) and through the anterior/posterior walls (normal to x)
for k in (-1, 0, 1):
    z = k * D["win_pitch"]
    side = (cq.Workplane("XZ").rect(D["win_side_l"], D["win_h"]).extrude(D["w_front"], both=True)
            .edges("|Y").fillet(2.0).translate((0, 0, z)))
    body = body.cut(side)
    front = (cq.Workplane("YZ").rect(D["win_front_w"], D["win_h"]).extrude(L, both=True)
             .edges("|X").fillet(2.0).translate((0, 0, z)))
    body = body.cut(front)
body = medlib.add_teeth(body, L, D["w_front"], h_post, H, D["tooth_pitch"], D["tooth_depth"], axis="x")
part = Part(
    slug=SLUG, name="Choice Spine Hawkeye VBR, titanium, 55 mm tall (AM Ti-6Al-4V ELI, K171686)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI",
    process="powder bed fusion (S1: additive manufacturing per ASTM F3001; laser or electron beam not named)",
    grade="D",
    grade_reason="only the height range (51-60 mm) and the shape in words (trapezoidal, window cutouts) are stated "
                 "(S1); the footprint is a typical size",
    sources=S, dims=d,
    plausible=["25 mm deep trapezoidal footprint, 20/15 mm wide", "2.5 mm wall and central graft channel",
               "three rows of windows", "serrated end faces", "6 deg lordosis"],
    pins_down=["heights 51-60 mm for the additive titanium version (S1)", "trapezoidal with window cutouts (S1)"],
    still_guessed=["footprint and wall", "window layout", "end-face teeth", "which lordosis angles are offered"],
    min_wall=2.5, min_hole=8.0, section_axis="y",
    method="Trapezoidal prism with rounded vertical edges, cut by a 6 deg lordotic wedge, hollowed by the inset "
           "outline, with three rows of windows and serrated end faces (plain CadQuery and medlib.add_teeth).",
    print_note="The spacer does not fit FT-1 at full size (55 mm tall). Print a full-size slice: one serrated end "
               "with the first window row, 14.9 mm tall (its 25 x 20 mm footprint fits D40).",
    section_suggestion="a 14.9 mm tall end slice (serrated face and one window row) fits D40 at full size",
    role="Replaces a vertebral body removed for tumor, trauma or collapse in the thoracic or lumbar spine (T1-L5): "
         "it spans the gap between the two neighboring endplates, holds bone graft in its channel, and relies on "
         "supplemental fixation (pedicle screws and rods or a plate).",
    view=(1, -1.2, 0.7),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
