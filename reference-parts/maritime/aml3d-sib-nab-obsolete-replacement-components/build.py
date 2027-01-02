"""Five non-safety-critical replacement components in nickel-aluminum-bronze (NAB) for active US Navy submarines, ordered from
AML3D (wire arc AM, March 2026) because the original equipment manufacturer no longer supplies them. Grade D: the parts and
system are not named and no picture or size is published, so this is a typical flanged NAB seawater tee. Issue 574. Run with the
CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
from marine_shapes import ASME_B16_5_CL150, PIPE_OD, flanged_tee  # noqa: E402

S = [
    Source("S1", "AML3D lands US Navy contract for obsolete submarine components", "3D Printing Industry", "2026-03-31",
           "https://3dprintingindustry.com/news/aml3d-lands-us-navy-contract-for-obsolete-submarine-components-250387/", "copyrighted, cited only",
           "five non-safety-critical NAB replacement components for active submarines; ARCEMY WAM; hydrostatic testing; no geometry"),
    Source("S2", "AML3D expands US Navy submarine additive manufacturing with nickel-aluminium-bronze prototype order", "Metal AM magazine", "2023-09-19",
           "https://www.metal-am.com/aml3d-expands-us-navy-submarine-additive-manufacturing-with-nickel-aluminium-bronze-prototype-order/", "copyrighted, cited only",
           "an earlier NAB order including an approximately 1-tonne prototype; parts not named"),
    Source("S3", "ASME B16.5 Class 150 flange table and ASME B36.10 pipe OD (standard tables, as coded in _lib/marine_shapes.py)", "ASME", "n/a",
           "https://www.asme.org/codes-standards/find-codes-standards/b16-5-pipe-flanges-flanged-fittings-nps-1-2-through-nps-24-metric-inch-standard",
           "copyrighted, cited only", "NPS 3 flange and pipe dimensions"),
]
d = {
    "nps": Dim(3.0, "est.: typical seawater branch size; S1 and S2 give none", "NPS 2-8", unit="in"),
    "run_len": Dim(300.0, "est.: B16.5-style flanged tee run length for NPS 3", "+-60 mm"),
    "branch_len": Dim(150.0, "est.", "+-40 mm"),
    "wall": Dim(8.0, "est.: NAB casting-equivalent wall", "+-3 mm"),
}
v = lambda k: float(d[k].value)
SHAPE = flanged_tee(3.0, 3.0, v("run_len"), v("branch_len"), wall=v("wall"))
part = Part(
    slug="aml3d-sib-nab-obsolete-replacement-components", sources=S, dims=d,
    name="Nickel-aluminum-bronze replacement component for an obsolete submarine part (one of five, AML3D WAM): typical NPS 3 flanged tee",
    catalog_id="aml3d-sib-nab-obsolete-replacement-components",
    material="NAB (C95800)",
    process="Wire arc additive manufacturing (AML3D ARCEMY), S1",
    grade="D",
    grade_reason="S1 and S2 give the alloy, process, count and 'non-safety-critical' only; the model is a typical flanged tee "
                 "in NAB, a stand-in for an unnamed seawater component.",
    plausible=["a flanged tee as the stand-in shape", "NPS 3 and Class 150 flanges", "C95800 NAB (S1: 'nickel-aluminum-bronze')"],
    pins_down=["five non-safety-critical NAB replacements for obsolete submarine components, WAM on an ARCEMY, Navy-spec NAB, after hydrostatic testing (S1)"],
    still_guessed=["what the five parts are", "their size, shape and system", "NAB grade"],
    min_wall=8.0, min_hole=70.0,
    section_axis="y", section_at=0.4, view=(1, -1, 0.8),
    role="Replacement for an obsolete, non-safety-critical component in a submarine's seawater systems (est. from the alloy; S1 names no system).",
    method="Nothing about the shape is published. A flanged tee in NAB stands in for a seawater fitting: Class 150 NPS 3 flanges, 8 mm wall, run on X and branch on Z.",
    section_suggestion="the whole tee (about 300 x 190 x 245 mm) is too big for FT-1; a full-size 100 x 45 mm slice through a flange, the tee junction and the wall, 11 mm thick, fits T3",
    print_note="About 300 x 190 x 245 mm: print a full-size slice at the run-to-branch junction (the thick-to-thin transitions) in NAB-like "
               "bronze or CuNi, or the whole tee at about 0.1x on D40.",
    notes="A placeholder; the sources describe five different parts, none shown. The earlier 1-tonne NAB prototype (S2) is far bigger.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.4, angtol=0.3)
