"""Zimmer Biomet OSS OsseoTi sleeves and augments (Ti-6Al-4V, DMLS on a Renishaw RENAM 500Q, 60 um layers, FDA 510(k) K253515).
Reconstruction for issue 579 (grade D): only the OsseoTi layer thickness (1.5 mm) and the pore size and porosity are published; the
sleeve is drawn as a generic tapered elliptical sleeve (est. size) with a 1.5 mm porous outer layer on a solid core. The lattice
section is a stochastic (Voronoi) cell solved to the sourced 475 um pore and 70 % porosity.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "510(k) summary: OsseoTi layer 1.5 mm (was 2-4 mm), Ti-6Al-4V, Renishaw RENAM 500Q DMLS", "S2": "OsseoTi: average pore 475 um, porosity 70 %"})
d = {
    "a_top": Dim(19.0, "est.: semi-axis ML at the large end of a proximal-tibia style sleeve", "+-4"),
    "b_top": Dim(16.0, "est.: semi-axis AP at the large end", "+-4"),
    "a_bot": Dim(12.0, "est.: semi-axis ML at the small end", "+-3"),
    "b_bot": Dim(10.0, "est.: semi-axis AP at the small end", "+-3"),
    "height": Dim(45.0, "est.: sleeve height", "+-10"),
    "wall": Dim(6.0, "est.: total wall (solid core plus porous layer; bore for the stem)", "+-2"),
    "porous": Dim(1.5, "S1 (stated): OsseoTi layer thickness in this change", "exact"),
}
D = {k: float(v.value) for k, v in d.items()}

shape = medlib.frustum_shell(D["a_top"], D["b_top"], D["a_bot"], D["b_bot"], D["height"], D["wall"])
part = Part(
    slug=SLUG, name="Zimmer Biomet OSS OsseoTi sleeve (generic tapered sleeve, 1.5 mm porous layer, AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="DMLS (Renishaw RENAM 500Q, 60 um layers)", grade="D",
    grade_reason="the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one",
    sources=S, dims=d,
    plausible=["tapered elliptical sleeve shape", "sleeve size and wall", "porous layer drawn solid on the envelope"],
    pins_down=["OsseoTi layer 1.5 mm (S1)", "average pore 475 um and porosity 70 % (S2)", "Ti-6Al-4V, DMLS on RENAM 500Q (S1)"],
    still_guessed=["sleeve dimensions, taper and the solid-to-porous split"],
    min_wall=0.4, min_hole=0.4, section_axis="y",
    method="Elliptical frustum shell (medlib.frustum_shell) as the sleeve envelope; the porous layer is shown in the lattice section.",
    print_note="45 mm tall: too tall for FT-1 at full size; print the lattice coupon at full size, and the sleeve at 0.3 scale or a 10 mm ring slice.",
    section_suggestion="A 10 mm ring slice of the sleeve, flat.",
    role="Sits between the tumor-resection megaprosthesis stem and the remaining bone (proximal tibia, distal femur or total femur), filling the defect; the porous outer layer lets bone grow into it.",
    view=(1, -1.3, 0.9),
)
lat = medlib.Lattice(
    "voronoi",
    {"pore_um": (475, "S2: average pore size 475 um"), "porosity_pct": (70, "S2: porosity 70 %"),
     "porous_layer_mm": (1.5, "S1: OsseoTi layer 1.5 mm")},
    "OsseoTi is a stochastic structure (S2); a periodic Voronoi foam stands in for it",
)
lat.coupon = {"shape": "cylinder", "dia": 8.0, "height": 2.7, "base": 1.2}
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
