"""First Light Fusion: LPBF tantalum pressure amplifier (inertial-fusion target component), printed by Croom Medical with
its TALOS process. No dimensions or drawings are published: this is a grade D stand-in, a small tantalum body with a
converging internal cavity that focuses the impact shock onto a central fuel site. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "First Light Fusion scales up its Pressure Amplifier production with additive manufacturing", "First Light Fusion",
           "2025", "https://firstlightfusion.com/media/first-light-fusion-pressure-amplifier-production-additive-manufacturing/",
           "copyrighted, cited only", "AM tantalum components matched machined ones under shock compression; Croom Medical, "
           "TALOS LPBF"),
    Source("S2", "Equation of state measurements of additively manufactured tantalum up to 437 GPa (J. Appl. Phys. 137, 215903)",
           "First Light Fusion and partners", "2025-06-03", "https://doi.org/10.1063/5.0264514", "CC BY-NC-ND 4.0 (cited only)",
           "AM Ta shock data"),
]
d = {
    "od": Dim(24.0, "est.: centimeter-scale amplifier body", "+-12"),
    "h": Dim(16.0, "est.", "+-8"),
    "cone_d": Dim(18.0, "est.: mouth of the converging cavity on the impact face", "+-8"),
    "fuel_d": Dim(2.0, "est.: central fuel site", "+-1.5"),
    "fuel_z": Dim(10.0, "est.: depth of the fuel site below the impact face", "+-5"),
    "vent_d": Dim(1.0, "est.: fill / vent hole to the fuel site", "+-0.5"),
}
od, h, cd, fd, fz, vd = (d[k].value for k in ("od", "h", "cone_d", "fuel_d", "fuel_z", "vent_d"))
body = cq.Workplane("XY").circle(od / 2).extrude(h).faces(">Z").edges().chamfer(0.8)
cone = cq.Solid.makeCone(fd / 2, cd / 2, fz, pnt=cq.Vector(0, 0, h - fz), dir=cq.Vector(0, 0, 1))
body = body.cut(cq.Workplane().add(cone))
body = body.cut(cq.Workplane("XY").workplane(offset=h - fz).sphere(fd / 2 + 0.3))
body = body.cut(cq.Workplane("XY").circle(vd / 2).extrude(h - fz))
part = Part(
    slug="first-light-fusion-lpbf-tantalum-pressure-amplifier",
    name="First Light Fusion LPBF tantalum pressure amplifier (grade D stand-in)",
    catalog_id="first-light-fusion-lpbf-tantalum-pressure-amplifier", material="Ta", process="LPBF", grade="D",
    grade_reason="the material, process and role are stated (S1, S2); no geometry is published, so the shape and every "
                 "dimension are plausible stand-ins.",
    sources=S, dims=d,
    plausible=["the cylindrical body", "the converging conical cavity", "the fuel site and vent"],
    pins_down=["LPBF tantalum, made by Croom Medical's TALOS process (S1)",
               "printed Ta matched machined Ta under shock compression; EOS data to 437 GPa (S1, S2)"],
    still_guessed=["the whole geometry"],
    min_wall=None, min_hole=vd, section_axis="y",
    method="A stand-in only: First Light describes the amplifier as a target structure that shapes the shock from a "
           "projectile impact to compress the fuel. The cylinder, cone and fuel site here are placeholders at a plausible "
           "centimeter scale.",
    print_note="Fits FT-1's D40 bed at full size (in a printable alloy, not tantalum); not useful until real geometry is known.",
    section_suggestion="whole part (stand-in)",
    role="Projectile-driven target component that amplifies the impact pressure onto the fusion fuel.",
    view=(1, -1.2, 1.0),
)
finish(part, body, HERE)
