"""Keppel / AML3D deck-mounted Panama chock, SWL 150 t, WAAM in ER70S-6 steel (DNV verified 2021). Grade C: the shape
and proportions come from DNV's two test photos; the absolute size is set so the solid weighs the stated 1,450 kg.
Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Keppel receives DNV verification certificate for the world's largest 3D printed shipboard fitting", "DNV", "2021-09-14",
           "https://www.dnv.com/news/2021/keppel-receives-dnv-verification-certificate-for-the-world-s-largest-3d-printed-shipboard-fitting-206884/",
           "copyrighted, cited only",
           "1,450 kg, deck-mounted type, SWL 150 t, ER70S-6, proof load +20 %; photos 'panama-chock-testing(2)-in-singapore-laboratory' "
           "(the chock on timbers, and an inspection sheet with five views) used for shape and proportions"),
    Source("S2", "Additive Manufacturing enters the maritime mainstream", "DNV", "2022-03-24",
           "https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/",
           "copyrighted, cited only", "WAAM-produced non-class Panama chock, 'a special type of hawse hole'"),
]
RHO = 7.85e-6  # kg/mm3, carbon steel (ER70S-6 deposit), handbook
d = {
    "mass": Dim(1450.0, "S1 (stated)", "+-2 %", unit="kg", note="the model is scaled so its solid volume x 7.85 g/cm3 gives this"),
    "H": Dim(0.0, "S1 mass: overall height (deck to top of the lip) solved so the solid weighs 1,450 kg", "+-10 %",
             note="value filled in at build time; see part.yaml"),
    "base_len": Dim(1.45, "S1 photo 1: straight deck edge about 1.45 x the height (555 px vs 370 px, oblique view)", "+-0.15", unit="x H"),
    "hole_d": Dim(0.45, "S1 photo 1: throat about 178 px of 370 px height", "+-0.05", unit="x H"),
    "lip_r": Dim(0.45, "S1 photos: the round end follows the hole with a ring about as wide as the throat radius", "+-0.05", unit="x H"),
    "thick": Dim(0.55, "S1 photo 2 (side panels): face-to-face thickness along the line about 0.55 x the height", "+-0.1", unit="x H"),
    "bell_r": Dim(0.12, "S1 photo 2: generously rounded throat (bell mouth) on both faces", "+-0.04", unit="x H"),
    "pocket": Dim(0.22, "S1 photo 2 (lower right panel): open box with a central web in the sloping side; pocket depth about 0.22 x H", "+-0.08", unit="x H"),
}
v = lambda k: float(d[k].value)


def chock(H):
    B, R, T = v("base_len") * H, v("lip_r") * H, v("thick") * H
    rh, rb = v("hole_d") * H / 2, v("bell_r") * H
    xc, zc = 0.0, H - R
    x_back = xc + R - B
    # D outline: hull of the lip circle and the deck edge from x_back to xc + R
    P = (x_back, 0.0)
    vx, vz = P[0] - xc, P[1] - zc
    dist = math.hypot(vx, vz)
    phi = math.atan2(vz, vx) - math.acos(R / dist)  # upper tangent point
    T1 = (xc + R * math.cos(phi), zc + R * math.sin(phi))
    if T1[1] < zc:
        phi = math.atan2(vz, vx) + math.acos(R / dist)
        T1 = (xc + R * math.cos(phi), zc + R * math.sin(phi))
    poly = [P, (xc + R, 0.0), (xc + R, zc), (xc, zc), T1]
    body = (cq.Workplane("XZ").polyline(poly).close().extrude(T / 2, both=True)
            .union(cq.Workplane("XZ").center(xc, zc).circle(R).extrude(T / 2, both=True)))
    # bell-mouth throat about the Y axis through the hole center
    y0 = T / 2
    m = 1 - math.sqrt(0.5)
    prof = (cq.Workplane("XY").moveTo(0, -y0 - 5).lineTo(rh + rb + 5, -y0 - 5).lineTo(rh + rb, -y0)
            .threePointArc((rh + rb * m, -y0 + rb * m), (rh, -y0 + rb)).lineTo(rh, y0 - rb)
            .threePointArc((rh + rb * m, y0 - rb * m), (rh + rb, y0)).lineTo(rh + rb + 5, y0 + 5).lineTo(0, y0 + 5).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)))
    body = body.cut(prof.translate((xc, 0, zc)))
    # open box with a central web in the sloping side: two pockets normal to that face
    ang = math.atan2(T1[1] - P[1], T1[0] - P[0])
    Ls = math.hypot(T1[0] - P[0], T1[1] - P[1])
    dep, web, wall = v("pocket") * H, 0.06 * H, 0.06 * H
    mid = ((P[0] + T1[0]) / 2, (P[1] + T1[1]) / 2)
    nx, nz = math.sin(ang), -math.cos(ang)  # outward normal of the sloping face
    for sgn in (-1, 1):
        w = T / 2 - web / 2 - wall
        box = (cq.Workplane("XY").box(0.55 * Ls, w, 2 * dep)
               .rotate((0, 0, 0), (0, 1, 0), -math.degrees(ang))
               .translate((mid[0] + nx * 0.0, sgn * (web / 2 + w / 2), mid[1] + nz * 0.0)))
        body = body.cut(box)
    return body


s0 = chock(1000.0)
k = (v("mass") / (RHO * s0.val().Volume())) ** (1.0 / 3.0)
H = round(1000.0 * k, 1)
d["H"].value = H
SHAPE = chock(H)

part = Part(
    slug="aml3d-keppel-panama-chock-150t", sources=S, dims=d,
    name="Keppel / AML3D deck-mounted Panama chock, SWL 150 t (WAAM ER70S-6 steel, DNV verified)",
    catalog_id="aml3d-keppel-panama-chock-150t",
    material="Low-carbon steel",
    process="WAAM (AML3D WAM, ER70S-6 wire), machined",
    grade="C",
    grade_reason="shape and proportions from DNV's two photos of the printed chock (S1); absolute size set so the solid "
                 "weighs the stated 1,450 kg (S1).",
    plausible=["round throat (the real one may be slightly oval, like the 250 x 310 mm minimum often quoted for Panama chocks)",
               "flat faces; the photos show slightly concave (waisted) faces between the flared lips",
               "two pockets either side of a central web in the sloping side, depth guessed"],
    pins_down=["deck-mounted Panama chock, SWL 150 t, 1,450 kg, ER70S-6 WAAM by AML3D for Keppel, DNV verification 2021 (S1)",
               "D-shaped body: round lip around the throat, flat deck base, a sloping side with an open box and a web (S1 photos)",
               "proof load tested to 20 % above the working load; yield strength twice the cast original's (S1)"],
    still_guessed=["exact throat size and shape, lip radius", "pocket layout and wall thickness", "weld preparation at the deck edge"],
    min_wall=40.0, min_hole=300.0,
    section_axis="x", section_at=0.0, view=(-0.8, -1.0, 0.55),
    role="Closed fairlead welded to the deck edge, through which mooring and towing lines (including Panama Canal "
         "lines) are led; 150 t safe working load. Billed as the world's largest printed shipboard fitting (2021).",
    method="S1's first photo shows the chock on timbers, face-on but oblique: the straight deck edge spans about 555 px and "
           "the height about 370 px (1.45:1); the throat spans about 178 px (0.45 of the height); the lip around the throat "
           "is about as wide as the throat radius. The inspection sheet (second photo) shows the side view, about 0.55 of "
           "the height thick, rounded bell-mouth lips on both faces, and an open box split by a web in the sloping side. "
           "The body is the hull of the lip circle and the deck edge, extruded through the thickness, with a revolved "
           "bell-mouth throat and two pockets in the sloping face. The model is built at a 1 m height, its volume "
           "measured, and scaled by (1,450 kg / (7.85 g/cm3 x V))^(1/3) so the solid weighs the stated mass.",
    section_suggestion="a full-size 11 mm slab of the lip with the bell-mouth radius (about 108 x 47 mm) fits T3; or the whole chock at 0.07x",
    notes="Panama chocks are often quoted with a minimum opening of about 250 x 310 mm (Panama Canal rules, from memory, not "
          "checked here); the scaled throat here is round, see part.yaml for its size.",
    print_note="A 1.45 t WAAM part; on FT-1 print the whole chock at about 0.07x on T3 (lying on a face), or a full-size "
               "11 mm coupon through the lip and bell mouth, which carries the line load and wear.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.2)
