"""Replacement bow-thruster propeller blade in NAB, wire-arc printed for BW Epic Kosan's gas carrier Epic Salina
(Pelagus 3D, fitted by Kawasaki Heavy Industries, 2024). Grade D: no dimension is published; the blade outline,
palm, bolt pockets, hub ratio and blade width are proportioned from the two press photos (the blade alone, and the
four-blade thruster propeller in its tunnel), and the absolute size is a typical controllable-pitch bow thruster
of a small gas carrier. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import math  # noqa: E402
from marine_shapes import _interp, _section_wire  # noqa: E402

S = [
    Source("S1", "Kawasaki Heavy Industries installs 3D printed propeller blade from Pelagus 3D", "TCT Magazine", "2024-11-06",
           "https://www.tctmagazine.com/kawasaki-heavy-industries-installs-3d-printed-propeller-blade-pelagus-3d/",
           "copyrighted, cited only",
           "NAB, WAAM, delivered in six weeks, 'WAAM propeller blade and sleeve of the bow thruster'; photo (Pelagus 3D/KHI): "
           "top, the machined blade on its palm with three bolt pockets; bottom, the four-blade thruster propeller in its "
           "tunnel with the printed blade fitted (used for every proportion)"),
    Source("S2", "Additive Manufacturing for the Maritime Industry", "To Vima", "2026-05-31",
           "https://www.tovima.com/finance/additive-manufacturing-for-the-maritime-industry/", "copyrighted, cited only",
           "thruster blade; DNV-ST-B203 AMC 2 with an EN 10204 3.2 certificate witnessed by DNV; in service as of 2025"),
    Source("S3", "The Wageningen Propeller Series (G. Kuiper)", "MARIN", "1992",
           "https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper", "copyrighted, cited only",
           "chord distribution and section conventions used for the blade (shape of its class)"),
]
d = {
    "D": Dim(1500.0, "est.: controllable-pitch bow thruster of a small gas carrier (tunnel about 1.5-1.8 m); no size is published", "+-30 %"),
    "Z": Dim(4, "S1 bottom photo (four blades in the tunnel)", "exact", unit="blades"),
    "hub_d": Dim(435.0, "S1 bottom photo: hub about 97 px across a 340 px tip circle, so 0.29 D", "+-15 %"),
    "palm_d": Dim(200.0, "S1 top photo: palm about 117 px against about 300 px of blade from palm to tip (about 0.33 D), so 0.13 D", "+-25 %"),
    "palm_t": Dim(45.0, "est.: blade-foot flange of a thruster blade (edge seen in S1 top photo, about 0.2 palm diameters)", "+-15 mm"),
    "n_bolts": Dim(6, "S1 top photo shows three bolt pockets on the face side; three more assumed behind the root", "+-2", unit="bolts"),
    "bolt_d": Dim(30.0, "S1 top photo: center pocket about 20 px across a 117 px palm, so 0.15 palm diameters", "+-8 mm"),
    "bolt_circle": Dim(125.0, "S1 top photo: side pockets about 0.43 palm radii off center horizontally; drawn as an even circle of 0.62 palm diameters", "+-25 mm"),
    "c_max": Dim(555.0, "S1 bottom photo: widest blade about 250 px of a 680 px tip circle (2x crop), 0.37 D (blades seen near zero pitch)", "+-15 %"),
    "c_root": Dim(235.0, "S1 top photo: blade root about 140 px wide where it meets the 117 px palm, so 1.2 palm diameters", "+-20 %"),
    "pitch_ratio": Dim(0.9, "est.: full-pitch P/D of a controllable-pitch thruster (the blade turns about its spindle in service)", "+-0.2", unit=""),
    "skew": Dim(25.0, "S1 photos: the outline leans well over to one side at mid-span (balanced skew, as on CPP thruster blades)", "+-10", unit="deg"),
    "t_root": Dim(60.0, "est.: 0.04 D at the root, typical of a thruster blade that takes reversing loads", "+-15 mm"),
    "t_tip": Dim(8.0, "est.", "+-3 mm"),
}
v = lambda k: float(d[k].value)
# chord shape of a tunnel-thruster blade read off S1's outline (narrow root on the palm, widest near 0.8 R, broad
# rounded tip), as c / c_max at r / R; the root value is set by c_root
CHORD = [(0.0, d["c_root"].value / d["c_max"].value), (0.40, 0.58), (0.50, 0.74), (0.60, 0.87), (0.70, 0.96),
         (0.80, 1.00), (0.90, 0.95), (0.95, 0.83), (1.00, 0.62)]


def thruster_blade(D, r_root, r_hub, pitch_ratio, skew_deg, t_root, t_tip, c_max, r_tip_frac=0.985):
    """Blade loft (blade axis +Z, shaft X) through `_section_wire` sections with the CHORD table above."""
    R, P = D / 2, pitch_ratio * D
    st = [r_root / R] + [x for x in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95) if x * R > r_root * 1.05] + [r_tip_frac]
    wires = []
    for i, s in enumerate(st):
        r = s * R
        c = c_max * _interp(CHORD, s if i else 0.0)
        frac = (s - st[0]) / (st[-1] - st[0])
        t = t_root + (t_tip - t_root) * frac
        phi = math.atan2(P, 2 * math.pi * r)
        y_shift = r * math.radians(skew_deg) * frac ** 2
        if i == 0:
            wires.append(_section_wire(r, c, t, phi, y_shift, 0.0, wrap=False))
        elif i == len(st) - 1:
            half = c * math.cos(phi) / 2
            wires.append(_section_wire(r, c, t, phi, y_shift, 0.0, wrap=False, z_plane=math.sqrt(max(r * r - half * half, (0.9 * r) ** 2))))
        else:
            wires.append(_section_wire(r, c, t, phi, y_shift, 0.0))
    return cq.Solid.makeLoft(wires, False)


D_, r_h, palm_t = v("D"), v("hub_d") / 2, v("palm_t")
palm = cq.Workplane("XY").workplane(offset=r_h).circle(v("palm_d") / 2).extrude(palm_t)
nb = int(v("n_bolts"))
pts = [(v("bolt_circle") / 2 * math.cos(2 * math.pi * (i + 0.5) / nb), v("bolt_circle") / 2 * math.sin(2 * math.pi * (i + 0.5) / nb)) for i in range(nb)]
palm = palm.cut(cq.Workplane("XY").workplane(offset=r_h - 1).pushPoints(pts).circle(v("bolt_d") / 2).extrude(palm_t + 2))
blade = cq.Workplane("XY").add(thruster_blade(D_, r_h + palm_t * 0.5, r_h, v("pitch_ratio"), v("skew"), v("t_root"), v("t_tip"), v("c_max")))
SHAPE = palm.union(blade)
if not SHAPE.solids().vals():
    SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([palm.val(), blade.val()]))

part = Part(
    slug="pelagus-khi-epic-salina-waam-nab-blade", sources=S, dims=d,
    name="Replacement bow-thruster propeller blade in NAB, wire-arc printed for the gas carrier Epic Salina (Pelagus 3D, Kawasaki Heavy Industries)",
    catalog_id="pelagus-khi-epic-salina-waam-nab-blade",
    material="NAB (C95800)",
    process="WAAM (wire-arc DED), machined",
    grade="D",
    grade_reason="no dimension is published; outline, palm, bolt pockets, hub ratio and blade width are proportioned from the "
                 "S1 photos, but the absolute size (1.5 m thruster) is an estimate for a small gas carrier's bow thruster.",
    plausible=["propeller diameter 1.5 m (scales every length)", "flat-face, circular-arc-back sections (a reversible thruster blade "
               "often has symmetric sections)", "six palm bolts on an even circle (three pockets are visible)",
               "constant pitch P/D 0.9 at full pitch"],
    pins_down=["one bolted blade with a circular palm and counterbored bolt pockets, from a four-blade controllable-pitch "
               "bow thruster (S1 photos)", "NAB, WAAM, six-week delivery, DNV AMC 2 with a 3.2 certificate, in service since 2024 (S1, S2)",
               "hub about 0.29 D, widest chord about 0.37 D, strong skew (S1 bottom photo)"],
    still_guessed=["absolute size", "pitch, section shape and thickness", "palm thickness and bolt pattern"],
    min_wall=8.0, min_hole=30.0,
    section_axis="z", section_at=500.0, view=(0.9, -0.7, 0.55),
    role="One blade of the controllable-pitch bow thruster of the gas carrier Epic Salina, printed as a spare and bolted to the "
         "existing hub alongside three cast blades (S1).",
    method="The blade is a loft of `_section_wire()` sections from `_lib/marine_shapes.py` (flat face, circular-arc back, wrapped on "
           "cylinders, skew growing with the square of the radius) on a circular palm with bolt holes, like `cpp_blade()` but "
           "with the chord shape of a tunnel-thruster blade read off S1's outline: narrow on the palm (1.2 palm diameters), "
           "widest near 0.8 R and broad at the tip. S1's bottom "
           "photo looks down the thruster tunnel: in a 2x crop the tip circle is about 680 px across, the hub about 195 px "
           "(0.29 D) and the widest blade about 250 px (0.37 D). S1's top "
           "photo of the blade alone gives the palm (about 117 px) against the blade from palm to tip (about 300 px) and "
           "shows three counterbored bolt pockets on the face side. Nothing in either photo has a known size, so the "
           "diameter is set at 1.5 m, a typical bow thruster for a gas carrier of this size, and every length scales with it.",
    section_suggestion="a 100 x 45 x 11 mm slab across the outer blade (about 0.85 R, 10-20 mm thick) fits T3 at full size",
    print_note="One blade is about 0.55 m long at the estimated size; FT-1 prints it whole only at about 0.08x on T3 (laid flat). "
               "The useful full-size piece is a T3 slab across the thin outer blade, which tests NAB's leading-edge definition "
               "and porosity where cavitation erosion starts; a D40 coupon of the palm's bolt pocket tests a counterbore in NAB.",
    notes="The vessel manager quoted in S1 mentions a printed 'sleeve of the bow thruster' as well; only the blade is modeled.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
