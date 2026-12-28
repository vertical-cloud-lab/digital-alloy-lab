"""GE Catalyst turboprop additive parts family (12 printed parts replacing 855). D-grade placeholder kit. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "Catalyst engine certification testing about to begin", "GE Aerospace", "2018-05-28",
           "https://www.geaerospace.com/press-release/business-general-aviation/catalysttm-engine-certification-testing-about-begin",
           "copyrighted, cited only", "12 additive parts replace 855 conventionally manufactured parts"),
    Source("S2", "GE Catalyst turboprop with 3D printed parts gets FAA certification", "All3DP", "2023",
           "https://all3dp.com/4/ge-catalyst-turboprop-engine-with-3d-printed-parts-gets-faa-certification/",
           "copyrighted, cited only", "titanium and steel printed parts"),
    Source("S3", "GE Aerospace's 3D printed Catalyst engine receives new FAA certification", "3D Printing Industry",
           "2025-03-05", "https://3dprintingindustry.com/news/ge-aerospaces-3d-printed-catalyst-engine-receives-new-faa-certification-237011/",
           "copyrighted, cited only", "titanium, 12 printed parts"),
]
d = {
    "n_parts": Dim(12, "S1 (stated 12 additive parts)", "exact", unit="count"),
    "pitch": Dim(130.0, "layout only: spacing of the display grid", "-"),
    "ring_od": Dim(110.0, EST, "unknown"), "ring_len": Dim(30.0, EST, "unknown"), "ring_wall": Dim(2.0, EST, "unknown"),
    "bracket": Dim(60.0, EST, "unknown"), "tube_od": Dim(24.0, EST, "unknown"), "tube_len": Dim(80.0, EST, "unknown"),
    "tube_wall": Dim(1.5, EST, "unknown"),
}
pit = d["pitch"].value
items = []
for k in range(int(d["n_parts"].value)):
    kind = k % 3
    if kind == 0:   # ring-type housing stand-in
        s = (cq.Workplane("XY").circle(d["ring_od"].value / 2).circle(d["ring_od"].value / 2 - d["ring_wall"].value).extrude(d["ring_len"].value)
             .union(cq.Workplane("XY").circle(d["ring_od"].value / 4).circle(d["ring_od"].value / 4 - d["ring_wall"].value).extrude(d["ring_len"].value)))
        for i in range(4):
            s = s.union(cq.Workplane("YZ").workplane(offset=d["ring_od"].value / 4 - 1).center(0, d["ring_len"].value / 2)
                        .rect(5, d["ring_len"].value).extrude(d["ring_od"].value / 4 + 1).rotate((0, 0, 0), (0, 0, 1), 90 * i))
    elif kind == 1:  # bracket stand-in
        b = d["bracket"].value
        s = (cq.Workplane("XY").rect(b, b * 0.5).extrude(3).union(cq.Workplane("XY").workplane(offset=3).center(0, -b * 0.25 + 1.5)
             .rect(b * 0.8, 3).extrude(b * 0.4)))
    else:            # tube stand-in
        s = cq.Workplane("XY").circle(d["tube_od"].value / 2).circle(d["tube_od"].value / 2 - d["tube_wall"].value).extrude(d["tube_len"].value)
    items.append(s.translate(((k % 4) * pit, (k // 4) * pit, 0)).val())
shape = cq.Workplane("XY").add(cq.Compound.makeCompound(items))
part = Part(
    slug="ge-catalyst-additive-parts", name="GE Catalyst additive parts family (12 stand-in solids, no part-specific geometry)",
    catalog_id="ge-catalyst-additive-parts", material="titanium and steel", process="LPBF", grade="D",
    grade_reason="the row is a family of 12 parts and nothing about their geometry is public here; four housings, four "
                 "brackets and four tubes stand in. See the fuel heater / exhaust case / C-sump row for named parts.",
    sources=S, dims=d,
    plausible=["every solid: 4 ring housings, 4 brackets, 4 tubes laid out on a 4 x 3 grid"],
    pins_down=["12 additive parts replace 855 conventional parts (S1)"],
    still_guessed=["which 12 parts they are beyond the three named in the sibling row", "all geometry"],
    min_wall=1.5, min_hole=None, section_axis="y", view=(1, -1, 0.8),
    role="Family row for the GE Catalyst turboprop's 12 additive parts, which consolidate 855 conventional parts (S1).",
    method="No geometry is public, so 12 generic stand-ins (ring housing, bracket, tube) are laid on a grid purely to give "
           "the catalog a model; do not read any dimension as Catalyst data.",
    section_suggestion="a bracket stand-in's 60 x 30 x 3 mm base plate at full size on T3 (placeholder only)",
    print_note="This is a placeholder family. A bracket stand-in (60 x 30 mm base, 24 mm upright) fits T3 at full size as a "
               "base plate only (11 mm builds); the whole stand-ins need scaling. For real Catalyst geometry see the exhaust case, C-sump and fuel heater row.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.3)
