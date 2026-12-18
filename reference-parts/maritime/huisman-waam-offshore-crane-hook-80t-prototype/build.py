"""Huisman four-prong offshore crane hook, first WAAM prototype (80 t load test; RAMLAB). Grade D: the sources give no
dimension; S1 mentions a printed weight close to 1,000 kg. Drawn as a forged-style hub with four curved round-section prongs. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Huisman applies 3D printing technique to crane hook", "Offshore magazine", "2018-01-16",
           "https://offshore-mag.com/articles/2018/01/huisman-applies-3d-printing-technique-to-crane-hook.html", "copyrighted, cited only",
           "'large four-prong hook', WAAM, printed weight close to 1,000 kg; photo 'Huisman 3D printed offshore crane hook'"),
    Source("S2", "Huisman installs first 3D printed crane hook on offshore vessel", "3D Printing Industry", "2019-05-09",
           "https://3dprintingindustry.com/news/huisman-installs-first-3d-printed-crane-hook-on-offshore-vessel-155154/", "copyrighted, cited only",
           "10-ton prototype hook taking 80 t in the load test; RAMLAB cross-section of a prong"),
    Source("S3", "Huisman and RAMLAB initiate consortium to produce world's heaviest 3D printed steel crane hook", "JPT / SPE", "2018-06-10",
           "https://jpt.spe.org/huisman-and-ramlab-initiate-consortium-produce-worlds-heaviest-3d-printed-steel-crane-hook", "copyrighted, cited only",
           "80 t SWL hook; the rendering there is of a later hollow hook"),
]
d = {
    "mass": Dim(1000.0, "S1 text: printed weight close to 1,000 kg (the row notes S2 calls it a 10-ton prototype and LR implies a much smaller first hook)", "+-50 %", unit="kg"),
    "swl": Dim(80.0, "S3: 80 t (load test of the prototype)", "stated", unit="t"),
    "hub_d": Dim(300.0, "est.: central hub about 2x the prong diameter", "+-30 %"),
    "hub_h": Dim(260.0, "est.: hub height", "+-30 %"),
    "eye_d": Dim(110.0, "est.: pin hole for the shackle, across the hub", "+-30 %"),
    "prong_d": Dim(150.0, "est.: prong diameter chosen so the model's mass is near S1's 1,000 kg", "+-30 %"),
    "reach": Dim(520.0, "est.: radial spread of the prongs, hook width about 1.2 m", "+-30 %"),
    "drop": Dim(900.0, "est.: vertical extent of the prongs below the hub", "+-30 %"),
}
v = lambda k: float(d[k].value)
R, Z = v("reach"), v("drop")
pts = [(0.0, 0.0), (0.35 * R, -0.12 * Z), (0.85 * R, -0.45 * Z), (R, -0.78 * Z), (0.80 * R, -Z), (0.52 * R, -0.93 * Z)]
sweep_path = cq.Edge.makeSpline([cq.Vector(x, 0, z) for x, z in pts], tangents=[cq.Vector(1, 0, 0), cq.Vector(-0.85, 0, 0.5).normalized()])
prong_proto = cq.Workplane(cq.Plane(origin=(0, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))).circle(v("prong_d") / 2).sweep(cq.Workplane("XY").add(cq.Wire.assembleEdges([sweep_path])), transition="round")
hub = cq.Workplane("XY").workplane(offset=-v("hub_h") * 0.55).circle(v("hub_d") / 2).extrude(v("hub_h"))
s = hub
for k in range(4):
    s = s.union(prong_proto.rotate((0, 0, 0), (0, 0, 1), 90 * k))
# shackle pin hole across the top, through a flat-sided top
s = s.cut(cq.Workplane("XZ").workplane(offset=-v("hub_d")).center(0, v("hub_h") * 0.2).circle(v("eye_d") / 2).extrude(2 * v("hub_d")))
SHAPE = s

part = Part(
    slug="huisman-waam-offshore-crane-hook-80t-prototype", sources=S, dims=d,
    name="Huisman four-prong offshore crane hook, first WAAM prototype (80 t load test)",
    catalog_id="huisman-waam-offshore-crane-hook-80t-prototype",
    material="HSLA steel",
    process="WAAM (wire-arc DED)",
    grade="D",
    grade_reason="S1 to S3 give 'four-prong', the 80 t load test and a weight near 1,000 kg, but no dimension and no photo that was scaled.",
    plausible=["four round-section prongs curved out, down and in, on a cylindrical hub", "a single cross pin hole through the hub",
               "all diameters and the width (about 1.1 m) and drop (0.9 m)", "steel grade (S1: high-grade tensile steel)"],
    pins_down=["four-prong hook, WAAM in steel, load tested to 80 t (S1, S2, S3)", "printed weight close to 1,000 kg (S1)"],
    still_guessed=["the form of the prongs (a four-prong grapple is assumed)", "all sizes", "internal structure"],
    min_wall=75.0, min_hole=110.0,
    section_axis="z", section_at=-150.0, view=(1.0, -1.0, 0.8),
    role="Load-bearing hook for the offshore cranes of Huisman; the first WAAM crane hook prototype made with RAMLAB, before the 36 t hook installed on OOS Serooskerke (S1, S2).",
    method="A hub with a pin hole and four prongs, each a round bar swept along a spline that goes out, down and back in, rotated 90 deg between "
           "prongs. No dimension is published; the prong diameter was set so the mass lands near the 1,000 kg of S1.",
    section_suggestion="a 75 mm prong cross-section is too big for FT-1 at full size; print the whole hook at 0.03x on T3 (about 33 mm wide)",
    print_note="Full size is about 1.1 x 1.1 x 1.2 m. On FT-1 print the whole hook at about 0.03x on T3 as a shape demonstrator.",
    notes="Mass and SWL are inconsistent across sources (see the catalog row); the model follows S1's 1,000 kg. The later 36 t hook is a separate row.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
