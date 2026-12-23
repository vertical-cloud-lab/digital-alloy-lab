"""Airbus Defence and Space titanium retaining bracket (satellite body to the carbon panel of a feed and sub-reflector
assembly; three per telecom satellite; DMLS titanium on an EOSINT M 280, ESA-supported). Reconstruction for issue 430,
grade C: shape from the one published close-up photo in the EOS case study (a wedge-shaped block with the panel edge
bonded into a slot at its top, grooves in its sloped back, a keyhole recess in its front face), scaled from the M5
nuts and the thin blade in that photo (about 0.4 mm per pixel, +-30 %).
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
    Source("S1", "Airbus Defence and Space: satellite titanium brackets (EOS customer success story, web page and PDF "
           "CS_M_Aerospace_Airbus_en.pdf)", "EOS GmbH / Airbus Defence and Space", "2017 (PDF dated 2017-10-05)",
           "https://www.eos.info/industries/customer-success-stories/airbus-space-satellite-titanium-brackets",
           "copyrighted, cited only (photos kept in the private cache)",
           "close-up photo of a bracket holding the edge of a carbon honeycomb panel; satellite render with the feed "
           "assemblies; text: three brackets per satellite, titanium on an EOSINT M 280, -180 to +150 C service, "
           "withstand 'a margin of 330 C under a force of 20 kN', about 300 g lighter, cost down more than 20 %, "
           "assembly of feed and sub-reflector units five days shorter, three brackets made in under a month"),
]
PX = 0.4  # mm per photo pixel (S1 close-up, 377 x 476 px)
d = {
    "px": Dim(PX, "S1 close-up photo: the hex nuts (about 20 px across) read as M5 (8 mm across flats) and the blade "
                  "rising from the slot (about 7 px) as 3 mm (est.)", "+-30 %", unit="mm/px"),
    "height": Dim(110.0, "S1 photo: about 275 px from the base to the top of the front block, x PX", "+-30 %"),
    "depth": Dim(90.0, "S1 photo: sloped back about 2.5 x the front block depth (est., foreshortened)", "+-35 %"),
    "front_d": Dim(25.0, "S1 photo: solid front block before the grooves begin (est.)", "+-35 %"),
    "width": Dim(44.0, "S1 photo: three fins and two grooves (est.)", "+-35 %"),
    "fin_t": Dim(8.0, "S1 photo: fins about 20 px wide (est.)", "+-3 mm"),
    "groove_w": Dim(10.0, "est.: wide enough for an M5 socket head in each groove", "+-3 mm"),
    "back_h": Dim(12.0, "S1 photo: the sloped back runs nearly down to the base (est.)", "+-5 mm"),
    "chamfer": Dim(18.0, "S1 photo: top front corner cut square to the panel (est.)", "+-6 mm"),
    "panel_angle": Dim(40.0, "S1 photo: the panel rises at about 35-45 deg from the slot (est.)", "+-10 deg",
                       unit="deg"),
    "slot_w": Dim(6.0, "est.: panel edge insert plus bond line", "+-2 mm"),
    "slot_d": Dim(22.0, "est.", "+-8 mm"),
    "base_t": Dim(6.0, "est.", "+-2 mm"),
    "base_w": Dim(70.0, "est.: base plate wider than the body for two side bolts each side", "+-15 mm"),
    "hole": Dim(5.5, "est.: M5 clearance", "+-1 mm"),
    "keyhole": Dim(45.0, "S1 photo: tapered recess on the front face, about 110 px long (est.)", "+-30 %"),
}
H, D, FD, W = d["height"].value, d["depth"].value, d["front_d"].value, d["width"].value
ft, gw, bh, ch = d["fin_t"].value, d["groove_w"].value, d["back_h"].value, d["chamfer"].value
pa = math.radians(d["panel_angle"].value)
bt, bw, hole = d["base_t"].value, d["base_w"].value, d["hole"].value

# side profile in the YZ plane (y back from the front face, z up), extruded across X
n = (-math.cos(pa), math.sin(pa))  # panel direction: forward and up
y_top = (n[1] * H - (n[1] * (H - ch))) / -n[0]  # where the chamfer plane (square to the panel) meets the top
prof = [(0, 1), (0, H - ch), (y_top, H), (FD, H), (D, bh), (D, 1)]
body = cq.Workplane("YZ").polyline(prof).close().extrude(W).translate((-W / 2, 0, 0))
base = cq.Workplane("XY").box(bw, D + 10, bt, centered=(True, False, False)).translate((0, -5, 0))
part_ = body.union(base)
# grooves in the sloped back: open at the top and back, floor 2 mm above the base plate
for xc in (-(gw + ft) / 2, (gw + ft) / 2):
    part_ = part_.cut(cq.Workplane("XY").box(gw, D, H, centered=(True, False, False))
                      .translate((xc, FD, bt + 2)))
# panel slot: enters through the chamfer face, square to it, running across the block
mid = ((0 + y_top) / 2, (H - ch + H) / 2)
sd, sw = d["slot_d"].value, d["slot_w"].value
ax = (-n[0], -n[1])  # into the block
cy, cz = mid[0] + ax[0] * (sd / 2 - 2), mid[1] + ax[1] * (sd / 2 - 2)
slot = (cq.Workplane("YZ").center(cy, cz).rect(sd + 4, sw).extrude(W + 2).translate((-W / 2 - 1, 0, 0)))
slot = slot.rotate((-W, cy, cz), (W, cy, cz), math.degrees(math.atan2(ax[1], ax[0])))
part_ = part_.cut(slot)
# tapered keyhole recess on the front face (6 mm deep)
kl = d["keyhole"].value
kz0, kz1, r0, r1 = H - ch - 8 - kl, H - ch - 8, 2.5, 4.5
# hull of a circle r1 at the top and r0 at the bottom, drawn on the XZ plane and cut 6 mm into the front face
dz = kz1 - kz0
sp = (r1 - r0) / dz
cp = math.sqrt(1 - sp * sp)
# tangent points (u = down the slot from the top circle, normal +-x)
pts_ = [(cp * r1, kz1 + sp * r1), (cp * r0, kz0 + sp * r0), (-cp * r0, kz0 + sp * r0), (-cp * r1, kz1 + sp * r1)]
key = (cq.Workplane("XZ").moveTo(*pts_[0]).lineTo(*pts_[1]).threePointArc((0, kz0 - r0), pts_[2])
       .lineTo(*pts_[3]).threePointArc((0, kz1 + r1), pts_[0]).close().extrude(6, both=True))
part_ = part_.cut(key)
# bolt holes: two in each groove floor, two in each side flange of the base plate
pts = [(sx * (gw + ft) / 2, y) for sx in (-1, 1) for y in (FD + 22, D - 12)]
pts += [(sx * (W / 2 + (bw - W) / 4), y) for sx in (-1, 1) for y in (12, D - 15)]
for x, y in pts:
    part_ = part_.cut(cq.Workplane("XY").circle(hole / 2).extrude(bt + 4).translate((x, y, -1)))
solid = part_.val()

part = Part(
    slug="airbus-satellite-titanium-retaining-bracket",
    name="Airbus Defence and Space satellite titanium retaining bracket (feed and sub-reflector panel to satellite "
         "body; EOS DMLS titanium): wedge block with panel slot, from one close-up photo",
    catalog_id="airbus-satellite-titanium-retaining-bracket",
    material="Ti-6Al-4V",
    process="LPBF (DMLS, EOSINT M 280)",
    grade="C",
    grade_reason="one clear close-up photo (S1) gives the shape; the scale rests on reading its nuts as M5 and its "
                 "blade as 3 mm (+-30 %), and hidden faces (back, underside, bolt pattern) are guesses.",
    sources=S,
    dims=d,
    plausible=["scale (+-30 %)", "depth of the sloped back and the base plate", "bolt pattern",
               "alloy (S1 says titanium; Ti-6Al-4V assumed)"],
    pins_down=["a solid wedge-shaped titanium block, sloped and grooved at the back, a keyhole recess in the front "
               "face, the carbon honeycomb panel edge bonded into a slot at the top (S1 photo)",
               "three brackets per satellite, EOSINT M 280, 20 kN with a 330 C margin, about 300 g lighter (S1)"],
    still_guessed=["all dimensions within +-30 %", "how the base is bolted to the satellite body"],
    min_wall=ft, min_hole=hole,
    section_axis="x", section_at=9.0, view=(-1.0, -0.6, 1.5),
    role="One of three titanium brackets on an Airbus Defence and Space telecom satellite that tie the carbon panel of "
         "the feed and sub-reflector assembly to the satellite body. Besides carrying the load (20 kN), the bracket "
         "acts as a thermal break between the -180 to +150 C carbon structure and the body; the bonded panel joint "
         "was the weak point of the earlier, conventionally made bracket (S1).",
    method="""
1. S1's close-up photo (377 x 476 px) shows the bracket from the front left with the panel edge in place.
2. Scale: the two hex nuts (about 20 px) read as M5 and the blade rising from the slot (about 7 px) as 3 mm, giving
   about 0.4 mm per pixel; the block is then about 110 mm tall.
3. The side profile (front block, top corner cut square to the panel, sloped back) is extruded across the width;
   two grooves split the back into three fins; the panel slot, the front keyhole recess and M5 holes in the groove
   floors and base flanges are cut out.
""",
    section_suggestion="a 10 mm slice through the front block with the panel slot (about 44 x 25 x 10 mm, fits the "
                       "T3 plate full size)",
    print_note="""
About 70 x 100 x 110 mm, so it does not fit FT-1 full size. A slice through the panel slot fits the T3 plate. The
part is titanium; FT-1 would print it in AlSi10Mg, so only the geometry carries over.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(solid), HERE, tol=0.05, angtol=0.25)
