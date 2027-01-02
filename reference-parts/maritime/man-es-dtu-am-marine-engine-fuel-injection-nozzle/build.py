"""Printed fuel injection nozzle for a large marine engine (DTU with MAN Energy Solutions), tested on MAN's full-scale
test engine at its Research Centre Copenhagen. Grade D: no photo with a scale and no dimension is published; drawn as
a typical fuel valve nozzle with curved spray holes, the feature the printed design changed. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Cargo ships can be more sustainable with 3D printed parts (DTU press release)", "DTU, reprinted by Innovation Origins / ioplus.nl",
           "2022-01-12", "https://ioplus.nl/archive/en/selected/cargo-ships-can-be-more-sustainable-with-3d-printed-parts/",
           "copyrighted, cited only",
           "text only: the printed nozzle's role, its more curved geometry, LPBF and binder jetting compared, tests at DTU and on MAN's "
           "full-scale test engine at Research Centre Copenhagen"),
    Source("S2", "Can Additive Manufacturing Help Cargo Ships Become More Eco-Friendly?", "3Dnatives", "2022-01-19",
           "https://www.3dnatives.com/en/additive-manufacturing-cargo-ships-more-eco-friendly-190120214/", "copyrighted, cited only",
           "text only: the same project, binder jetting judged best for the nozzle's flow features and high-temperature alloys"),
    Source("S3", "Additive Manufacturing for Fuel Injectors: Design, Processes and Materials (T. Dahmen, DTU PhD thesis)", "DTU", "2021",
           "https://doi.org/10.13140/rg.2.2.21672.85762", "not read (DTU's repository page is behind a bot check)",
           "the thesis behind the project; its record lists LPBF and binder jetting for large marine engine fuel injectors"),
    Source("S4", "Densification, microstructure, and mechanical properties of heat-treated MAR-M247 fabricated by Binder Jetting",
           "Additive Manufacturing (Elsevier)", "2021", "https://doi.org/10.1016/j.addma.2021.101912", "copyrighted, cited only (DOI only)",
           "the same author's binder jetting study of a high-temperature nickel superalloy; it does not say the tested nozzle was made of it"),
]
d = {
    "body_d": Dim(22.0, "est.: nozzle body of a large engine's fuel valve; no dimension is published (S1, S2)", "+-40 %"),
    "body_l": Dim(45.0, "est.: nozzle body length below the collar", "+-40 %"),
    "collar_d": Dim(30.0, "est.: seating collar diameter", "+-40 %"),
    "collar_h": Dim(6.0, "est.: seating collar height", "+-40 %"),
    "bore_d": Dim(5.0, "est.: central fuel bore", "+-40 %"),
    "n_holes": Dim(5.0, "est.: spray holes, spread over one side of the tip", "+-2", unit="count"),
    "hole_d": Dim(0.9, "est.: spray hole diameter", "+-40 %"),
    "sector": Dim(80.0, "est.: azimuthal spread of the spray holes", "+-40 deg", unit="deg"),
    "exit_angle": Dim(60.0, "est.: angle of the hole exits from the nozzle axis", "+-20 deg", unit="deg"),
}
v = lambda k: float(d[k].value)
R, L, hc = v("body_d") / 2, v("body_l"), v("collar_h")
z_tip_c = hc + L  # center of the hemispherical tip
collar = cq.Workplane("XY").circle(v("collar_d") / 2).extrude(hc)
body = cq.Workplane("XY").workplane(offset=hc).circle(R).extrude(L)
tip = cq.Workplane("XY").add(cq.Solid.makeSphere(R, cq.Vector(0, 0, z_tip_c), angleDegrees1=0, angleDegrees2=90))
s = collar.union(body).union(tip)
# central fuel bore ending in a spherical sac below the tip
z_sac = z_tip_c + 2.0
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore_d") / 2).extrude(z_sac + 1))
s = s.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(v("bore_d") / 2, cq.Vector(0, 0, z_sac))))


def curved_hole(phi_deg):
    """A spray hole that leaves the sac along the axis and bends out to the tip surface: a circular arc in the plane
    through the axis at azimuth phi, swept with the hole's circle (the curved flow path is what the printed design
    changed, S1)."""
    c, sn = math.cos(math.radians(phi_deg)), math.sin(math.radians(phi_deg))
    V = lambda r, z: cq.Vector(r * c, r * sn, z)
    th = math.radians(v("exit_angle"))
    r_out = R + 1.5  # run the hole past the surface so it breaks through
    p0, p1 = (0.0, z_sac - 0.5), (r_out * math.sin(th), z_tip_c + r_out * math.cos(th))
    pm = (0.42 * p1[0], p0[1] + 0.80 * (p1[1] - p0[1]))
    e = cq.Edge.makeThreePointArc(V(*p0), V(*pm), V(*p1))
    t0 = e.tangentAt(0)
    plane = cq.Plane(origin=V(*p0), xDir=cq.Vector(-sn, c, 0), normal=t0)
    return cq.Workplane(plane).circle(v("hole_d") / 2).sweep(cq.Workplane("XY").add(cq.Wire.assembleEdges([e])))


n = int(v("n_holes"))
for k in range(n):
    phi = -v("sector") / 2 + v("sector") * k / (n - 1)
    s = s.cut(curved_hole(phi))
SHAPE = s

part = Part(
    slug="man-es-dtu-am-marine-engine-fuel-injection-nozzle", sources=S, dims=d,
    name="Printed fuel injection nozzle for a large marine engine (DTU with MAN Energy Solutions)",
    catalog_id="man-es-dtu-am-marine-engine-fuel-injection-nozzle",
    material="Mar-M-247",
    process="Binder jetting or LPBF (not stated which made the tested nozzle)",
    grade="D",
    grade_reason="the sources describe the nozzle in words only: no photo with a scale, drawing or dimension is published, so it is "
                 "drawn at a typical size for a large engine's fuel valve nozzle.",
    plausible=["a collar, a cylindrical body and a hemispherical tip with a central bore and sac", "five curved spray holes on one side",
               "every dimension", "Mar-M-247 as the alloy (S2: 'special high-temperature materials'; S4 is the same author's binder "
               "jetting study of it)"],
    pins_down=["a printed fuel injection nozzle with a more curved internal geometry, developed by DTU with MAN Energy Solutions and "
               "tested in DTU's laboratory and then on MAN's full-scale test engine at Research Centre Copenhagen (S1)",
               "LPBF and binder jetting were compared, and binder jetting was judged best for the flow features and high-temperature "
               "alloys (S1, S2)"],
    still_guessed=["every dimension", "the number and layout of the spray holes", "the alloy and the process of the tested nozzle",
                   "which engine and which fuel valve it fits"],
    min_wall=2.0, min_hole=0.9,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="Atomizes fuel into the combustion chamber of a large marine engine: the nozzle at the end of the fuel valve injects the fuel "
         "that mixes with the air in the cylinder (S1).",
    method="A seating collar, a 22 mm body and a hemispherical tip with a 5 mm bore ending in a sac. Five 0.9 mm spray holes leave "
           "the sac along the axis and bend out to the tip surface, each a circular arc swept with the hole's circle; this curved path "
           "stands for the 'slightly more curved geometry' of the printed design (S1). Every dimension is an estimate.",
    section_suggestion="the tip (22 mm across, the top 14 mm) prints full size on the D40 plate: five curved 0.9 mm channels",
    print_note="Print the tip full size on D40 (22 mm across, 14.5 mm tall): it tests whether FT-1 can keep curved 0.9 mm channels "
               "open and clean them of powder, the feature that made this part a candidate for printing.",
    notes="A 2022 press release; the long-run engine test it announced has not been reported, nor any installation in a ship's engine.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.02, angtol=0.15)
