"""Huisman four-prong offshore crane hook, first WAAM prototype (80 t load test; RAMLAB). Grade D: the sources give no
dimension; S1 mentions a printed weight close to 1,000 kg. Drawn as a forged-style hub with four curved round-section prongs. Issue 574.
Run with the CadQuery env: python build.py"""
import math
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
    Source("S4", "Possible applications of additive manufacturing technologies in shipbuilding: a review (Ziolkowski and Dyl), Machines 8(4):84",
           "MDPI", "2020-11-27", "https://doi.org/10.3390/machines8040084", "CC BY 4.0",
           "section 4.1: the RAMLAB hook for Huisman 'had four arms with a span of 1 m and its weight was 1 t', with empty spaces modeled in its "
           "interior (a hollow shell), made with DNV GL, Bureau Veritas and ABS; Fig. 10 shows a hook in its first layers (no scale)"),
]
d = {
    "mass": Dim(1000.0, "S1 text: printed weight close to 1,000 kg; S4: 'its weight was 1 t' (S2 calls it a 10-ton prototype)", "+-20 %", unit="kg"),
    "swl": Dim(80.0, "S3: 80 t (load test of the prototype)", "stated", unit="t"),
    "hub_d": Dim(300.0, "est.: central hub about 2x the prong diameter", "+-30 %"),
    "hub_h": Dim(260.0, "est.: hub height", "+-30 %"),
    "eye_d": Dim(110.0, "est.: pin hole for the shackle, across the hub", "+-30 %"),
    "prong_d": Dim(170.0, "est.: solid prongs about as heavy as the 1 t hook allows at a 1 m span (S4 says the real interior is hollow, so its prongs are likely fatter)", "+-30 %"),
    "span": Dim(1000.0, "S4: 'four arms with a span of 1 m'", "stated (rounded)"),
    "reach": Dim(420.0, "set so the four prongs span about 1.0 m (S4)", "+-5 %"),
    "drop": Dim(727.0, "est.: scaled with the reach from the earlier 0.9 m drop, keeping the prong shape", "+-30 %"),
}
v = lambda k: float(d[k].value)
R, Z = v("reach"), v("drop")
# The bottom turn follows the circle through its three points (radius about 115 mm), with a point between each pair and
# the tip leaving along that circle. The earlier spline turned on a 56 mm radius there, tighter than the 75 mm prong, so
# the sweep folded over itself and the STL was not closed. Each prong starts 25 mm off the axis, inside the hub, so the
# four sweeps' end caps no longer lie on the same planes.
A_, B_, C_ = (R, -0.78 * Z), (0.80 * R, -Z), (0.52 * R, -0.93 * Z)
_d = 2 * (A_[0] * (B_[1] - C_[1]) + B_[0] * (C_[1] - A_[1]) + C_[0] * (A_[1] - B_[1]))
_ox = sum((P[0] ** 2 + P[1] ** 2) * (Q[1] - S_[1]) for P, Q, S_ in ((A_, B_, C_), (B_, C_, A_), (C_, A_, B_))) / _d
_oz = sum((P[0] ** 2 + P[1] ** 2) * (S_[0] - Q[0]) for P, Q, S_ in ((A_, B_, C_), (B_, C_, A_), (C_, A_, B_))) / _d
_r = math.hypot(A_[0] - _ox, A_[1] - _oz)
_ang = [math.atan2(P[1] - _oz, P[0] - _ox) for P in (A_, B_, C_)]
_on = lambda t: (_ox + _r * math.cos(t), _oz + _r * math.sin(t))
pts = [(25.0, 0.0), (0.35 * R, -0.12 * Z), (0.85 * R, -0.45 * Z), A_, _on((_ang[0] + _ang[1]) / 2), B_,
       _on((_ang[1] + _ang[2]) / 2), C_]
_tip = cq.Vector(math.sin(_ang[2]), 0, -math.cos(_ang[2])).normalized()  # along the circle, away from B_
sweep_path = cq.Edge.makeSpline([cq.Vector(x, 0, z) for x, z in pts], tangents=[cq.Vector(1, 0, 0), _tip])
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
    grade_reason="S1 to S4 give 'four-prong', the 80 t load test, a weight of 1 t and a span of 1 m (S4), but no other dimension and no photo that was scaled.",
    plausible=["four round-section prongs curved out, down and in, on a cylindrical hub", "a single cross pin hole through the hub",
               "all diameters and the drop (0.73 m)", "solid prongs (S4: the real hook has empty spaces in its interior)", "steel grade (S1: high-grade tensile steel)"],
    pins_down=["four-prong hook, WAAM in steel, load tested to 80 t (S1, S2, S3)", "printed weight close to 1,000 kg (S1), 1 t (S4)",
               "four arms with a span of 1 m (S4)"],
    still_guessed=["the form of the prongs (a four-prong grapple is assumed)", "all sizes but the span", "internal structure (hollow per S4, not modeled)"],
    min_wall=75.0, min_hole=110.0,
    section_axis="z", section_at=-150.0, view=(1.0, -1.0, 0.8),
    role="Load-bearing hook for the offshore cranes of Huisman; the first WAAM crane hook prototype made with RAMLAB, before the 36 t hook installed on OOS Serooskerke (S1, S2).",
    method="A hub with a pin hole and four prongs, each a round bar swept along a spline that goes out, down and back in (its bottom turn follows a circle of "
           "about 115 mm radius, wider than the 85 mm bar radius, so the sweep does not fold over itself), rotated 90 deg between prongs. The reach is set so the "
           "prongs span about 1 m, the one dimension published (S4); the drop is scaled with it, and the prong diameter keeps the solid model near "
           "0.8 t (S4 gives 1 t for the real, partly hollow hook).",
    section_suggestion="a 170 mm prong cross-section is too big for FT-1 at full size; print the whole hook scaled to fit T3 or D40",
    print_note="Full size is about 1.02 x 1.02 x 0.93 m. On FT-1 print the whole hook at about 0.016x on D40 as a shape demonstrator.",
    notes="Mass and SWL are inconsistent across sources (see the catalog row); the model follows S1's 1,000 kg. The later 36 t hook is a separate row.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
