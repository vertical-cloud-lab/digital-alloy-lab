"""Lufthansa Technik IAE V2500 inlet-cowl anti-ice duct 'A-Link' spare part: LPBF titanium by Premium Aerotec, EASA
certified 2022; nine per inlet cowl fix the hot-air duct ring. Envelope reconstruction for issue 430 (grade D): no
dimension is published; drawn as an A-shaped link with three bushing eyes.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Load-bearing metal 3D printed A-Link spare part approved by EASA", "VoxelMatters", "2022-06-09",
           "https://www.voxelmatters.com/load-bearing-metal-3d-printed-a-link-spare-part-approved-by-easa/",
           "copyrighted, cited only", "V2500 anti-icing, nine per inlet cowl, titanium to 300 C, LPBF, replaces a forging"),
    Source("S2", "Lufthansa Technik and Premium AEROTEC reach milestone in additive manufacturing", "Lufthansa Technik", "2022-06",
           "https://www.lufthansa-technik.com/en/lufthansa-technik-and-premium-aerotec-reach-milestone-in-additive-manufacturing-6126cb796458a46b",
           "copyrighted, cited only", "release with photo (not opened)"),
]
d = {
    "base_span": Dim(50.0, "est.: distance between the two cowl-side eyes", "+-20 mm"),
    "apex_h": Dim(45.0, "est.: height of the duct-side eye above the base line", "+-20 mm"),
    "eye_od": Dim(16.0, "est.: eye boss diameter", "+-5 mm"),
    "bore": Dim(6.4, "est.: 1/4 in bolt or bushing bore", "+-1.5 mm"),
    "thick": Dim(8.0, "est.: eye thickness", "+-3 mm"),
    "web_w": Dim(7.0, "est.: leg width", "+-2 mm"),
    "web_t": Dim(5.0, "est.: leg thickness", "+-2 mm"),
}
b, h, eo, bo = d["base_span"].value, d["apex_h"].value, d["eye_od"].value / 2, d["bore"].value / 2
t, ww, wt = d["thick"].value, d["web_w"].value, d["web_t"].value
eyes = [(-b / 2, 0.0), (b / 2, 0.0), (0.0, h)]
body = cq.Workplane("XY").pushPoints(eyes).circle(eo).extrude(t)


def leg(p, q, width, thick):
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    return (cq.Workplane("XY").rect(L, width).extrude(thick).translate(((x0 + x1) / 2, (y0 + y1) / 2, (t - thick) / 2))
            .rotate(((x0 + x1) / 2, (y0 + y1) / 2, 0), ((x0 + x1) / 2, (y0 + y1) / 2, 1), ang))


body = body.union(leg(eyes[0], eyes[2], ww, wt)).union(leg(eyes[1], eyes[2], ww, wt))
cb = [(-b / 4 - 2, h * 0.42), (b / 4 + 2, h * 0.42)]  # cross bar of the 'A'
body = body.union(leg(cb[0], cb[1], ww * 0.8, wt))
body = body.cut(cq.Workplane("XY").pushPoints(eyes).circle(bo).extrude(t + 2).translate((0, 0, -1)))

part = Part(
    slug="lufthansa-technik-v2500-anti-ice-a-link",
    name="Lufthansa Technik V2500 inlet-cowl anti-ice duct A-Link (LPBF titanium spare part, Premium Aerotec, EASA 2022)",
    catalog_id="lufthansa-technik-v2500-anti-ice-a-link",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="the source gives the function, material, process and count per engine but no dimension or drawing; the "
                 "A-shaped three-eye link and its size are estimates.",
    sources=S,
    dims=d,
    plausible=["the A shape with three eyes and a cross bar (from the name)", "every dimension", "Ti-6Al-4V: the source says titanium"],
    pins_down=["titanium LPBF replacement for a forged link; nine per V2500 inlet cowl fix the anti-ice duct ring; up to 300 C (S1)"],
    still_guessed=["shape, size and hole sizes", "bushings"],
    min_wall=wt, min_hole=2 * bo,
    section_axis="x", view=(0.4, -1.0, 1.2),
    role="A small load-bearing link in the inlet cowl of the IAE V2500 engine: nine of them hold the ring-shaped hot-air "
         "anti-ice duct, and vibration wears their holes so they are replaced every few years. Lufthansa Technik designed a "
         "titanium LPBF replacement for the forged original, Premium Aerotec prints it at Varel, and EASA certified it in "
         "2022 (S1).",
    method="""
1. S1 gives the function, the count (nine per inlet cowl), titanium and LPBF; no size.
2. Drawn as an A: two cowl-side eyes 50 mm apart and a duct-side eye 45 mm above them, 16 mm bosses with 6.4 mm bores,
   8 mm thick, joined by 7 x 5 mm legs and a cross bar (all est.).
""",
    section_suggestion="the whole link full size lying flat would need 66 x 61 mm: print it at 0.75x on the T3 plate, or a full-size 11 mm slab of the apex eye and legs",
    print_note="""
The link (about 66 x 61 x 8 mm, est.) is a little wider than the T3 plate's 47 mm usable depth when lying flat, so
print it at 0.75x or turn it on edge as an 11 mm slab; the 5 mm legs and 6.4 mm bores are well within FT-1's range.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.01, angtol=0.15)
