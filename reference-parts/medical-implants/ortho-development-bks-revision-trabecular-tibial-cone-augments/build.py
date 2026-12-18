"""Ortho Development Balanced Knee Revision System (BKS Revision) Trabecular Tibial Cone Augment: Large Cone Flared,
52 mm M-L x 33 mm A-P (powder bed fusion Ti-6Al-4V per ASTM F3001; FDA 510(k) K182085).
Reconstruction for issue 579 (grade B). GUDID (S2) states this size's length, width and height (53 x 32.5 x 15 mm;
the non-flared twin is 52 x 31.5 x 15 mm), so the envelope is sourced. It is drawn as an oval cone, wide end up,
whose top 2 mm flares out to the stated size, with an oval opening through it for the tibial stem and keel. The
taper, the flare height and the wall are estimates. The body is porous (S1) but no pore size or porosity is
published, so it is drawn solid.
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
    "S1": "porous trabecular cone augments in Ti-6Al-4V (F136, F3001), cemented or uncemented, supporting the tibial tray and stem",
    "S2": "GUDID 562-7252 Large Cone Flared 52mm M-L 33mm A-P: length 53, width 32.5, height 15 mm; 562-7752 non-flared: 52 x 31.5 x 15 mm; 13 sizes in all",
})
d = {
    "L_top": Dim(53.0, "S2 (stated: GUDID 562-7252 length 53 mm, M-L)", "+-0.5"),
    "W_top": Dim(32.5, "S2 (stated: GUDID 562-7252 width 32.5 mm, A-P)", "+-0.5"),
    "height": Dim(15.0, "S2 (stated: GUDID 562-7252 height 15 mm)", "+-0.5"),
    "L_body": Dim(52.0, "S2 (stated: the non-flared twin 562-7752 is 52 mm long), taken as the top of the body under the flare", "+-0.5"),
    "W_body": Dim(31.5, "S2 (stated: the non-flared twin is 31.5 mm wide)", "+-0.5"),
    "flare_h": Dim(2.0, "est.: height of the flared top band", "+-1"),
    "taper": Dim(1.0, "est.: the body narrows by 1 mm per side from the flare down to the bottom", "+-1"),
    "wall": Dim(4.5, "est.: porous wall, leaving an oval opening for the stem and keel", "+-1.5"),
}
D = {k: float(v.value) for k, v in d.items()}
H, fh, tp, w = D["height"], D["flare_h"], D["taper"], D["wall"]
secs = [(0.0, D["L_body"] / 2 - tp, D["W_body"] / 2 - tp), (H - fh, D["L_body"] / 2, D["W_body"] / 2), (H, D["L_top"] / 2, D["W_top"] / 2)]


def oval_loft(sections, grow=0.0, z_pad=0.0):
    wires = []
    for i, (z, a, b) in enumerate(sections):
        zz = z - z_pad if i == 0 else (z + z_pad if i == len(sections) - 1 else z)
        wires.append(cq.Wire.makeEllipse(a + grow, b + grow, cq.Vector(0, 0, zz), cq.Vector(0, 0, 1), cq.Vector(1, 0, 0)))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))


outer = oval_loft(secs)
inner = oval_loft(secs, grow=-w, z_pad=1.0)
cone = outer.cut(inner)

part = Part(
    slug=SLUG,
    name="Ortho Development BKS Revision Large Cone Flared, 52 mm M-L x 33 mm A-P (53 x 32.5 x 15 mm, printed Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (AM; material to ASTM F3001)", grade="B",
    grade_reason="the length, width and height of this size are stated in GUDID (S2); the taper, flare band and wall are estimates",
    sources=S, dims=d,
    plausible=["1 mm per side taper toward the bottom", "2 mm flared top band", "4.5 mm wall", "the porous body is drawn solid"],
    pins_down=["53 x 32.5 x 15 mm (S2, 562-7252)", "the non-flared twin is 52 x 31.5 x 15 mm, which sets the flare at about 0.5 mm per side (S2)",
               "13 sizes: central, small and large (flared or not) cones (S2)"],
    still_guessed=["the taper and the shape of the flare", "the opening and the wall", "pore size and porosity"],
    min_wall=4.5, min_hole=None, section_axis="y",
    method="Ruled loft through three ellipses (bottom, top of the body, flared top) minus the same loft shrunk by the wall, in plain CadQuery.",
    print_note="{fit} Worth printing at full size: the top 11 mm of the cone (the flared band and most of the body), laid flared end down.",
    section_suggestion="the top 11 mm of the cone (about 53 x 32.5 x 11 mm, with the flare) fits T3 at full size",
    role="A tibial cone augment for revision knee surgery: it fills a metaphyseal bone void in the proximal tibia, bone grows into its porous body, and the BKS Revision tibial tray and stem are cemented into its opening.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cone, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
