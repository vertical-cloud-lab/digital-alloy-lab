"""Bilge strainer for US Navy attack submarines (SSN), metal AM, shown as an approved part in NAVSEA 05's briefing at
the Surface Navy Association symposium, January 2023. Grade D: the slide's photo gives the form (a hemispherical
bowl with a plain rim and round holes on a staggered pattern) but no readable scale, so the 150 mm size, the wall and
the hole size are estimates for a bilge suction strainer. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive Manufacturing: NAVSEA 05 Additive Manufacturing Overview (Surface Navy Association 2023 symposium)",
           "NAVSEA", "2023-01",
           "https://www.navsea.navy.mil/Portals/103/Images/Exhibits/SNA%202023/SNA2023_Wed%201500_Additive%20Manufacturing_AUDIO.pdf",
           "US-gov public domain (Distribution Statement A)",
           "slide 2 caption 'Approved metal bilge strainer for SSN'; the photo (177 x 135 px as embedded) shows a gray "
           "hemispherical bowl about 165 px across with about ten round holes across its middle and a steel rule at the "
           "photo's lower-left edge, too blurred to read"),
]
# Photo readings (S1, 177 px wide as embedded, viewed 4x): bowl rim about 165 px across; the far inside wall shows
# rows of holes on a staggered pattern, about 10-11 holes across the middle row, holes about 55-60 % of the pitch;
# the depth from rim to bottom is close to a hemisphere (the bottom rows are seen nearly face-on); a plain lip about
# 3-4 % of the diameter wide; the near outside wall is plain for a band below the rim.
d = {
    "outer_d": Dim(150.0, "est.: a bowl for a 2-3 in bilge suction; the rule beside it in S1's photo cannot be read "
                          "(its apparent width, if 1/2-1 in, would put the bowl at about 150-300 mm)", "+-50 mm"),
    "depth_ratio": Dim(0.47, "S1 photo: close to a hemisphere (depth about 0.45-0.5 of the diameter)", "+-0.05", unit="-"),
    "wall": Dim(5.0, "S1 photo: the rim lip is about 3-4 % of the diameter across", "+-2 mm"),
    "hole_d": Dim(10.0, "S1 photo: holes about 55-60 % of their pitch; about 10-11 across the middle row", "+-3 mm"),
    "pitch": Dim(15.0, "S1 photo: about 10-11 holes across the 150 mm bowl's middle row, staggered rows", "+-3 mm"),
    "plain_band": Dim(12.0, "S1 photo: plain band below the rim, about the height of one row of holes", "+-5 mm"),
    "lip_w": Dim(8.0, "est.: flat seating lip around the rim, a little wider than the wall", "+-3 mm"),
    "lip_t": Dim(4.0, "est.: lip thickness", "+-2 mm"),
}
v = lambda k: float(d[k].value)
R = v("outer_d") / 2
t = v("wall")
depth = v("depth_ratio") * 2 * R  # bottom (z = 0) to the rim plane (z = depth); depth < R, so a little under a hemisphere
cz = R  # sphere center; the bowl opens upward (+Z)
outer = cq.Workplane("XY").sphere(R).translate((0, 0, cz))
inner = cq.Workplane("XY").sphere(R - t).translate((0, 0, cz))
keep = cq.Workplane("XY").box(4 * R, 4 * R, depth + 10).translate((0, 0, (depth - 10) / 2))  # z from -10 to the rim
body = outer.cut(inner).intersect(keep)
# flat lip around the rim (outward), its top face in the rim plane
r_rim_out = math.sqrt(max(R ** 2 - (R - depth) ** 2, 1.0))
lip = (cq.Workplane("XY").workplane(offset=depth - v("lip_t")).circle(r_rim_out + v("lip_w")).circle(r_rim_out - t)
       .extrude(v("lip_t")))
body = body.union(lip)
# holes: rings of radial holes, staggered, from the pole up to the plain band below the rim
center = cq.Vector(0, 0, cz)
p = v("pitch")
r_mid = R - t / 2
z_top = depth - v("plain_band")  # highest hole center
phi_max = math.acos(max(-1.0, min(1.0, (z_top - cz) / r_mid)))  # polar angle from +Z of the highest ring
holes = []
# the pole (bottom) hole
holes.append(cq.Solid.makeCylinder(v("hole_d") / 2, 3 * t, cq.Vector(0, 0, cz - R - t), cq.Vector(0, 0, 1)))
k = 1
while True:
    ang = math.pi - k * p / r_mid  # polar angle from +Z, starting at the bottom pole (pi) and moving up
    if ang < phi_max:
        break
    ring_r = r_mid * math.sin(ang)
    n = max(6, int(2 * math.pi * ring_r / p))
    off = 0.5 if k % 2 else 0.0
    for i in range(n):
        th = 2 * math.pi * (i + off) / n
        dvec = cq.Vector(math.sin(ang) * math.cos(th), math.sin(ang) * math.sin(th), math.cos(ang))
        start = center + dvec * (R - t - 2)
        holes.append(cq.Solid.makeCylinder(v("hole_d") / 2, t + 4, start, dvec))
    k += 1
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(holes)))
SHAPE = cq.Workplane("XY").add(body.val())
N_HOLES = len(holes)

part = Part(
    slug="navsea-ssn-am-metal-bilge-strainer", sources=S, dims=d,
    name="Bilge strainer for US Navy attack submarines (SSN): metal AM, approved by NAVSEA (2023)",
    catalog_id="navsea-ssn-am-metal-bilge-strainer",
    material="316L",
    process="Metal AM (process not stated; the bowl's form and surface suggest laser powder bed fusion)",
    grade="D",
    grade_reason="the form (a hemispherical bowl with a plain rim and staggered round holes) is read from NAVSEA's photo "
                 "(S1), but nothing in it can be read for scale, so the 150 mm size, the wall and the holes are "
                 "estimates for a bilge suction strainer.",
    plausible=["150 mm outside diameter (+-50 mm)", f"{N_HOLES} holes of 10 mm on rings at 15 mm pitch",
               "a flat seating lip around the rim", "316L (S1 says only 'metal'; the photo shows a gray surface)"],
    pins_down=["a hemispherical perforated bowl, open at the top, with round holes on a staggered pattern up to a "
               "plain band below the rim (S1 photo)", "metal, AM, approved by NAVSEA for attack submarines (S1 caption)"],
    still_guessed=["absolute size", "alloy and process", "how it is held in the bilge suction (lip, bolts or a housing)"],
    min_wall=5.0, min_hole=10.0,
    section_axis="y", section_at=0.0, view=(0.9, -1.0, 0.9),
    role="Strainer on a submarine's bilge suction, keeping debris out of the drain pump's suction (S1 names it a bilge "
         "strainer; its mounting is not shown).",
    method="NAVSEA's slide (S1) shows the part once, as a 177 x 135 px photo. Read at 4x: a gray bowl about 165 px "
           "across, close to a hemisphere, with round holes on a staggered pattern (about 10-11 across the middle row, "
           "holes about 55-60 % of the pitch) up to a plain band below a narrow rim. A steel rule lies at the photo's "
           "lower-left edge, but its graduations cannot be read. The model is a 150 mm spherical shell cut at 0.47 of "
           "its diameter, 5 mm thick, with a pole hole and staggered rings of radial 10 mm holes at 15 mm pitch, and a "
           "flat 8 mm lip for seating.",
    section_suggestion="a 108 x 47 x 11 mm slab across the rim and the upper rows of holes, or the whole bowl at about 0.24x on D40",
    print_note="About 166 x 166 x 71 mm in the model: larger than FT-1's beds. The whole bowl fits at about 0.2x on D40, "
               "but the holes then shrink to 2 mm. A full-size piece is better: an 11 mm-tall ring cut from the rim "
               "down, or a curved patch of the shell with a few holes, which tests the perforated overhang of a bowl "
               "built rim-down or pole-down.",
    notes="The alloy, process, size, boat and approval route are not published. Only NAVSEA's caption identifies the part; "
          "the same slide's deck drain (USS Laboon), alarm horn (DDG) and fuse cover (LHDs) look polymer and are not "
          "cataloged, and its CVN 75 drain strainer orifice valve is screened out (naval nuclear propulsion).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
