"""Enovis EMPOWR Revision Knee Symmetric TT Cone, tibial, small (EBM Ti-6Al-4V with an external Trabecular Titanium
structure, made like LimaCorporate's AMF TT Cones; FDA 510(k) K251241).
Reconstruction for issue 579 (grade D). The summary (S1) says the TT cones come in the same sizes as the
conventionally made EMPOWR symmetric cones (S2), and GUDID names tibial, femoral and diaphyseal TT cones in sizes XS
to LG (S3), but no dimensions are published. The tibial SM cone is drawn as an oval truncated cone, symmetric about
both midplanes, with a smooth bore; the Trabecular Titanium outside is drawn solid (no numbers in this row).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "EBM Ti-6Al-4V with an external Trabecular Titanium structure, same process as AMF TT Cones, same sizes as the K240324 cones",
    "S2": "the non-printed predicate cones with the same size offering (no dimensions)",
}, extra=(refpart.Source("S3", "GUDID record 356-01-002: EMP Rev Knee, Symmetric TT Cone, Tibial, SM", "US FDA (GUDID, via openFDA)", "2026-12",
                         "https://api.fda.gov/device/udi.json?search=device_description:%22cone%22+AND+company_name:%22Encore%22", "US-gov public record",
                         "tibial TT cones in XS, SM, MD and LG (356-01-001 to -004), plus femoral and diaphyseal TT cones; SM is modeled; no dimensions"),))
d = {
    "top_ML": Dim(44.0, "est.: a tibial cone sits inside the proximal tibia under the tray, about 40-60 mm side to side at the top; SM is the second of four sizes (S3)", "+-6"),
    "top_AP": Dim(34.0, "est.: about 30-40 mm front to back at the top", "+-5"),
    "bot_ML": Dim(34.0, "est.: bottom width after the taper", "+-6"),
    "bot_AP": Dim(26.0, "est.: bottom depth after the taper", "+-5"),
    "height": Dim(25.0, "est.: cone height", "+-5"),
    "wall": Dim(4.0, "est.: dense inner wall plus the TT layer, leaving a bore for the keel, stem and cement", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the full widths are halved here
cone = medlib.frustum_shell(D["top_ML"] / 2, D["top_AP"] / 2, D["bot_ML"] / 2, D["bot_AP"] / 2, D["height"], D["wall"])

part = Part(
    slug=SLUG,
    name="Enovis EMPOWR Revision Knee Symmetric TT Cone, tibial SM (about 44 x 34 x 25 mm, EBM Ti-6Al-4V; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (Trabecular Titanium, LimaCorporate process)", grade="D",
    grade_reason="only the process, the size names and the link to the predicate's sizes are published (S1-S3); the envelope is a typical small tibial cone",
    sources=S, dims=d,
    plausible=["oval cone 44 x 34 mm at the top, 34 x 26 mm at the bottom, 25 mm tall", "4 mm wall", "plain bore",
               "the Trabecular Titanium outside is drawn solid"],
    pins_down=["EBM Ti-6Al-4V with an external Trabecular Titanium structure (S1)", "tibial sizes XS-LG (S3)"],
    still_guessed=["every dimension", "the TT layer depth, cell and porosity for this cone", "the femoral and diaphyseal cones (not modeled)"],
    min_wall=4.0, min_hole=None, section_axis="y",
    method="Oval truncated cone shell (medlib.frustum_shell, semi-axes from the full widths), wide end up (proximal).",
    print_note="{fit} Worth printing at full size: a ring cut from the cone's narrow end, laid on its flat face, which shows the wall and the taper.",
    section_suggestion="the bottom 10 mm of the cone (a ring about 38 x 29 mm) fits T3 at full size",
    role="A metaphyseal cone for revision knee surgery: it is impacted into the prepared proximal tibia to fill lost bone, bone grows into its Trabecular Titanium outside, and the EMPOWR revision tibial component is cemented inside it.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cone, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
