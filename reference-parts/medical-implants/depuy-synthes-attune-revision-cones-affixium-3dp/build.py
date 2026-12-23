"""DePuy Synthes ATTUNE Revision Cones with AFFIXIUM 3DP Technology: the concentric cone, small (printed Ti-6Al-4V,
LPBF on EOS M290; FDA 510(k) K212746, K230295).
Reconstruction for issue 579 (grade D). The summaries give four cone shapes (femoral, concentric, tibial bi-lobe and
tri-lobe) with 4-5 sizes each (S1, S2), and GUDID names the concentric sizes small to x-large (S3), but no dimensions
are published. The small concentric cone is drawn as a round truncated cone with a smooth bore (the cement side);
its porous outside is drawn solid because no pore size or porosity is published.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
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
    "S1": "four cone shapes with 4-5 sizes each, AFFIXIUM 3DP printed porous Ti-6Al-4V (F3001)",
    "S2": "Grade 5 powder added; LPBF on EOS M290",
    "S3": "the concentric cone sizes small, medium, large, x-large (1514-04-130 is the small one); no dimensions",
})
d = {
    "od_top": Dim(34.0, "est.: top outer diameter of the smallest concentric cone (a round cone that fits inside the tibial or femoral metaphysis)", "+-5"),
    "height": Dim(25.0, "est.: cone height", "+-5"),
    "taper": Dim(8.0, "est.: outer taper half-angle", "+-3", unit="deg"),
    "wall": Dim(3.5, "est.: wall including the porous outside, leaving a bore for the stem and cement", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
r_top = D["od_top"] / 2
r_bot = r_top - D["height"] * math.tan(math.radians(D["taper"]))
# medlib.frustum_shell takes semi-axes; the concentric cone is round, so both semi-axes are the radius
cone = medlib.frustum_shell(r_top, r_top, r_bot, r_bot, D["height"], D["wall"])

part = Part(
    slug=SLUG,
    name="DePuy Synthes ATTUNE Revision concentric cone, small (about 34 mm OD x 25 mm, AFFIXIUM 3DP printed Ti-6Al-4V; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="LPBF (AFFIXIUM 3DP; EOS M290)", grade="D",
    grade_reason="the shapes and size names are published (S1, S3) but no dimensions; the small concentric cone is a typical round cone of its class",
    sources=S, dims=d,
    plausible=["34 mm top diameter, 25 mm tall, 8 deg taper", "3.5 mm wall", "plain round bore", "the porous outside is drawn solid"],
    pins_down=["four shapes, concentric sizes small to x-large (S1, S3)", "printed porous Ti-6Al-4V on EOS M290 (S1, S2)"],
    still_guessed=["every dimension", "the porous layer depth, pore size and porosity", "the bi-lobe, tri-lobe and femoral shapes (not modeled)"],
    min_wall=3.5, min_hole=None, section_axis="y",
    method="Round truncated cone shell (medlib.frustum_shell with equal semi-axes), wide end up; the bottom radius follows from the top diameter, height and taper.",
    print_note="{fit} Worth printing at full size: a ring cut from the cone's narrow end, laid on its flat face, which shows the wall and the taper.",
    section_suggestion="the bottom 15 mm of the cone (a ring about 31 mm across) fits D40 at full size",
    role="A metaphyseal cone for revision knee surgery: it is impacted into the prepared tibia or femur to fill lost metaphyseal bone, bone grows into its porous outside, and the stemmed component is cemented inside it.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cone, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
