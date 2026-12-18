"""Stabilizer fin of a ferry, one of a pair, about 25 t each, whose worn sealing surfaces MarineShaft rebuilt by laser
cladding (four layers, the cladding head moving in a circle around the fin on the workshop floor) and machined with a
purpose-built tool on a horizontal boring machine, with RINA as the class society involved (press release, image
dated February 2023). Grade D: the source (S1) states the mass and the cladding but no size, and not where on the fin
the sealing surfaces are. A typical fin is drawn, hollow, with its skin thickness solved so the fin and its shaft weigh
the stated 25 t. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import DENSITY, Dim, Part, Source, finish, volume_mm3  # noqa: E402

S = [
    Source("S1", "Repair of Sealing Surface of a Heavy Stabiliser Fin", "Ship Technology (MarineShaft press release)",
           "undated (feature image uploaded 2023-02)",
           "https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/repair-sealing-surface-heavy-stabiliser-fin/",
           "copyrighted, cited only",
           "a ferry's stabilizer system leaked; the fins' sealing surfaces were worn; 'Each stabiliser fin weighed 25 tons and was too big "
           "to place in our lathes'; the numerically controlled cladding head was programmed to move in a circle; 0.8 mm per layer; 'We used "
           "a stainless-steel material/powder to build up the surface' and 'we welded up four layers of Inconel 625 for this repair'; the "
           "sealing surface machined before and after cladding with a tool fitted to a horizontal boring machine; liquid penetrant "
           "inspection before and after; 'The involved classification society in this case was RINA'; finished within the planned docking"),
]
d = {
    "mass": Dim(25000.0, "S1 stated: each fin weighed 25 tons (taken as metric tonnes, fin with its shaft)", "+-5 %", unit="kg"),
    "n_layers": Dim(4, "S1 stated: four layers", "stated", unit="count"),
    "layer_t": Dim(0.8, "S1 stated: 0.8 mm of material per layer", "+-0 (stated)"),
    "chord": Dim(3200.0, "est.: a large ferry's fin of about 15 m2", "+-25 %"),
    "span": Dim(4800.0, "est.: aspect ratio about 1.5", "+-25 %"),
    "tc": Dim(0.20, "est.: NACA 0020 section, about 20 % thick", "0.15 to 0.25", unit="ratio"),
    "shaft_d": Dim(560.0, "est.: fin shaft, where the hull seal runs (the sealing surface taken to be on it)", "+-25 %"),
    "shaft_len": Dim(1400.0, "est.: shaft standing inboard of the fin's root", "+-30 %"),
    "shaft_x": Dim(0.30, "est.: shaft axis at 30 % of the chord, near the center of pressure", "0.25 to 0.35", unit="ratio"),
    "cav_x0": Dim(0.08, "est.: front spar at 8 % of the chord", "+-0.04", unit="ratio"),
    "cav_x1": Dim(0.80, "est.: rear spar at 80 % of the chord", "+-0.05", unit="ratio"),
    "t": Dim(0.0, "S1 mass: skin thickness solved so the fin and its shaft weigh 25 t; it stands for the plating and the internal "
                  "frames, which are not drawn", "+-40 %", note="filled in at build time"),
}
v = lambda k: float(d[k].value)
RHO = DENSITY["HSLA steel"] * 1e-6  # kg/mm3
c, span, tc = v("chord"), v("span"), v("tc")


def y_naca(x):
    """Half thickness (mm) of a NACA 00xx section at x mm from the leading edge (finite trailing edge, about 0.4 % of c)."""
    s = min(max(x / c, 0.0), 1.0)
    return 5 * tc * c * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s ** 2 + 0.2843 * s ** 3 - 0.1015 * s ** 4)


def fin(t):
    n = 36
    xs = [c * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]  # 0 (LE) .. c (TE), dense at both ends
    upper = [(x, y_naca(x)) for x in reversed(xs)]  # TE -> LE
    lower = [(x, -y_naca(x)) for x in xs[1:]]  # LE -> TE
    outer = cq.Workplane("XY").spline(upper + lower, includeCurrent=False).close().extrude(span)
    # cavity between the spars, a skin of thickness t (measured across the section) and end plates of thickness t
    x0, x1 = v("cav_x0") * c, v("cav_x1") * c
    xi = [x0 + (x1 - x0) * i / 24 for i in range(25)]
    up = [(x, y_naca(x) - t) for x in reversed(xi)]
    lo = [(x, -(y_naca(x) - t)) for x in xi]
    cav = (cq.Workplane("XY").workplane(offset=t).moveTo(*up[0]).spline(up[1:], includeCurrent=True)
           .lineTo(*lo[0]).spline(lo[1:], includeCurrent=True).close().extrude(span - 2 * t))
    body = outer.cut(cav)
    shaft = (cq.Workplane("XY").workplane(offset=-v("shaft_len")).center(v("shaft_x") * c, 0)
             .circle(v("shaft_d") / 2).extrude(v("shaft_len") + 0.5 * t))
    return body.union(shaft)


# secant on the skin thickness so that the drawn fin weighs the stated mass
ta, tb = 50.0, 90.0
ma, mb = volume_mm3(fin(ta)) * RHO, volume_mm3(fin(tb)) * RHO
for _ in range(4):
    tn = tb + (v("mass") - mb) * (tb - ta) / (mb - ma)
    ta, ma = tb, mb
    tb, mb = tn, volume_mm3(fin(tn)) * RHO
    if abs(mb - v("mass")) < 10.0:
        break
t = round(tb, 0)
d["t"].value = t
SHAPE = fin(t)

part = Part(
    slug="marineshaft-rina-ferry-stabilizer-fin-sealing-surface", sources=S, dims=d,
    name="Stabilizer fin of a ferry (about 25 t), sealing surfaces rebuilt by laser cladding, four layers (RINA, about 2023)",
    catalog_id="marineshaft-rina-ferry-stabilizer-fin-sealing-surface",
    material="HSLA steel",
    process="Powder laser cladding (DED), four layers of 0.8 mm on the sealing surfaces, the head moving in a circle around the fin; "
            "machined with a tool fitted to a horizontal boring machine",
    grade="D",
    grade_reason="S1 states the fin's mass and the cladding but no size or shape, and not where the sealing surfaces are; a typical "
                 "fin and shaft are drawn, with the skin thickness solved from the stated 25 t (a stated mass and a plausible shape).",
    plausible=["a rectangular fin 3.2 m in chord and 4.8 m in span with a NACA 0020 section (not stated)",
               "hollow between two spars, with a skin thickness solved from the mass that stands for the plating and internal frames",
               "a 560 mm shaft 1.4 m long at 30 % of the chord, taken to carry the sealing surface (S1 does not say where it is)",
               "steel drawn as HSLA steel (7.85 g/cm3); the fin's metal is not stated"],
    pins_down=["a ferry's stabilizer fins, about 25 t each, too large for MarineShaft's lathes (S1)",
               "worn sealing surfaces rebuilt with four layers of 0.8 mm by laser cladding and machined on a horizontal boring machine (S1)",
               "liquid penetrant inspection before and after; RINA the class society involved; done within the planned docking (S1)"],
    still_guessed=["every size of the fin and its shaft", "where the sealing surfaces are",
                   "the cladding alloy: S1 names both 'a stainless-steel material/powder' and 'four layers of Inconel 625'",
                   "the ferry and the stabilizer's maker (not named)"],
    min_wall=None, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.8, -1.0, 0.5),
    role="Active fin stabilizer of a ferry: the fin, turned on its shaft through a seal in the hull, damps the ship's roll. The worn "
         "sealing surfaces let the stabilizer system leak (S1).",
    method="A rectangular fin with a NACA 0020 section, extruded along its span, hollow between spars at 8 % and 80 % of the chord, with "
           "a solid shaft standing inboard of the root at 30 % of the chord. Every size is an estimate; the skin and end plates have one "
           "thickness, solved so the fin and its shaft weigh the stated 25 t (S1). The clad sealing surface (four layers of 0.8 mm, S1, "
           "machined afterward) is taken to be on the shaft and is not marked.",
    section_suggestion="the fin is 4.8 m in span; a full-size 11 mm slab through the clad sealing surface (cladding over the shaft steel, about 100 x 30 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of the clad sealing surface (four 0.8 mm layers over the base steel, up "
               "to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.",
    notes="S1 also says laser cladding suits hub seal surfaces and that two layers of bronze were applied 'for this repair'; it is not "
          "clear whether that refers to this ferry. The hub case cataloged as "
          "marineshaft-abs-zf-cpp-hub-blade-carriers-bronze-in625 is a different ship (a chemical tanker, ABS).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.5, angtol=0.3)
