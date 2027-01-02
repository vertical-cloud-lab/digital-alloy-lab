"""Custom 3D-printed patient-specific C1/C2 posterior arthrodesis implant (porous titanium, printed at CSIRO, 2016 case report).
Reconstruction for issue 579 (grade D): S1 gives the implant's purpose and a 44 mm transarticular screw but no plate
dimensions; a plausible plate over the C2 lamina reaching C1 with four angled screw holes is drawn.
No pore size or porosity is published, so no lattice section is built; the porous plate is drawn solid in the envelope.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG)
d = {
    "length": Dim(42.0, "est.: spans C1 arch to the C2 lamina; none stated (S1)", "+-8"),
    "wide_c1": Dim(24.0, "est.: width over C1", "+-5"),
    "wide_c2": Dim(18.0, "est.: width over C2", "+-4"),
    "thickness": Dim(3.0, "est.: porous plate, thick enough to print", "+-1"),
    "hole_d": Dim(3.6, "est.: screw holes for about 3.5 mm screws", "+-0.5"),
    "screw_len": Dim(44.0, "S1 (stated transarticular screw length; not part of the plate)", "exact"),
    "curv_R": Dim(60.0, "est.: gentle curvature over the posterior arch", "+-20"),
}
D = {k: float(v.value) for k, v in d.items()}
L, w1, w2 = D["length"], D["wide_c1"], D["wide_c2"]
pts = [(-w1 / 2, L / 2), (w1 / 2, L / 2), (w1 / 2, L * 0.15), (w2 / 2, -L * 0.05), (w2 / 2, -L / 2),
       (-w2 / 2, -L / 2), (-w2 / 2, -L * 0.05), (-w1 / 2, L * 0.15)]
holes = [(-w1 / 2 + 5.0, L / 2 - 6.0), (w1 / 2 - 5.0, L / 2 - 6.0), (-w2 / 2 + 5.0, -L / 2 + 7.0), (w2 / 2 - 5.0, -L / 2 + 7.0)]
plate = medlib.curved_plate(pts, D["thickness"], R=D["curv_R"], holes=holes, hole_d=D["hole_d"])
plate = plate.edges("|Z").fillet(0.5) if False else plate
part = Part(
    slug=SLUG, name="Custom C1/C2 posterior porous titanium plate, typical size (3D-printed, CSIRO 2016)",
    catalog_id=SLUG, material="CP Ti", process="powder bed fusion (EBM or LPBF; not named in S1)", grade="D",
    grade_reason="no plate dimension is published (S1); only the purpose and a 44 mm screw are stated",
    sources=S, dims=d,
    plausible=["plate outline", "four screw holes", "thickness", "curvature"],
    pins_down=["patient-specific porous titanium C1/C2 posterior arthrodesis implant (S1)", "44 mm transarticular screw (S1)"],
    still_guessed=["all plate dimensions", "hole positions and angles", "alloy grade (S1: porous titanium)"],
    min_wall=1.0, min_hole=3.0, section_axis="x",
    method="Polyline outline wrapped on a sphere of radius 60 mm to the plate thickness, with four vertical screw holes.",
    print_note="Fits FT-1 at full size.",
    role="Sits on the back of the upper cervical spine over the C2 lamina and C1, held by screws, to fuse C1 to C2 when the standard hardware cannot fit the patient's anatomy.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, plate, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
