"""Norsk Titanium Rapid Plasma Deposition (RPD) Ti-6Al-4V structural part for the Boeing 787: the first FAA-approved
3D-printed structural titanium part on a commercial airplane (2017), drawn as the in-process preform in Norsk's photo
(S8: a long L-section on a wrought substrate, a deposited stiffener with a stepped top and a deposited end rib, partly
machined). Grade C: length and section heights are scaled from the two hands holding it (about +-20 %); the depth of
the section is not visible and is estimated. Reconstruction for issue 430; run with the CadQuery env.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

K = 0.60  # mm per photo pixel at the part (S8), from the hands: thumbnails about 15.5 mm wide = 25-27 px on both
#           hands, a thumb about 22 mm wide = 40 px, a fingertip about 16 mm deep = 27 px
HS = "S8 photo, scaled from the hands holding the part (0.60 mm/px, +-20 %)"
EST = "est.: not visible in S8 (the view is from the front and slightly above)"
S = [
    Source('S1', "Norsk Titanium to deliver the world's first FAA-approved 3D-printed structural titanium components to Boeing", 'Norsk Titanium (Business Wire)', '2017-04-10', 'https://web.archive.org/web/20210126143431/http://www.businesswire.com/news/home/20170410005330/en/Norsk-Titanium-Deliver-World%E2%80%99s-FAA-Approved-3D-Printed-Structural', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S2', 'Norsk Titanium delivers 3D printed titanium components for Boeing 787 Dreamliner (Leonardo)', '3DPrint.com', '2021-01-11', 'https://3dprint.com/277658/norsk-titanium-delivers-3d-printed-titanium-components-for-boeing-787-dreamliner/', "copyrighted, cited only", 'context and stated facts only; no image committed'),
    Source('S3', 'Norsk Titanium starts qualification of 3D printed production at Spirit', '3D Printing Industry', '2018', 'https://3dprintingindustry.com/news/norsk-titanium-starts-qualification-of-3d-printed-production-at-spirit-136380/', "copyrighted, cited only", 'hosts the S8 photo with the caption naming it the first FAA-approved 3D-printed structural titanium part certified for flight on a 787 (2017)'),
    Source('S5', 'Spirit AeroSystems to deliver first 3D printed commercial aircraft part', 'AIN', '2018-12-26', 'https://www.ainonline.com/aviation-news/air-transport/2018-12-26/spirit-aero-norsk-add-3-d-titanium-part-boeing-787', "copyrighted, cited only", 'the later part: a back-up fitting for an access door on the 787 forward fuselage, machined by Spirit'),
    Source('S8', 'RPD In Process 787 Component (photo via Norsk Titanium, published with S3)', 'Norsk Titanium', '2017-06',
           'https://3dprintingindustry.com/app/uploads/2017/06/RPD-In-Process-787-Component.jpg', "copyrighted, cited only",
           'the part in two hands: L-section on a wrought substrate, deposited stiffener with a stepped top, deposited '
           'end rib, machined faces; length and heights scaled from the hands (private copy, not committed)'),
]
d = {
    "length": Dim(round(487 * K), HS + ": 487 px end to end", "+-20 %"),
    "web_h": Dim(round(126 * K), HS + ": substrate plate top to the bottom edge, 126 px", "+-20 %"),
    "web_t": Dim(7.0, EST + "; the top face of the plate reads about 10 px but is foreshortened", "+-3 mm"),
    "block_h": Dim(round(53 * K), HS + ": machined front face, 53 px tall at the left end", "+-20 %"),
    "block_d": Dim(38.0, EST + ": depth of the machined front block", "+-15 mm"),
    "block_x0": Dim(round(27 * K), HS + ": the front block starts 27 px in from the left end", "+-20 %"),
    "block_x1": Dim(round(430 * K), HS + ": the front block ends 430 px from the left end, short of the end rib", "+-20 %"),
    "stiff_t": Dim(18.0, EST + ": thickness of the deposited stiffener (several RPD beads)", "+-8 mm"),
    "stiff_hi": Dim(round(58 * K), HS + ": stiffener face height above the block, left and right segments (58 px)", "+-20 %"),
    "stiff_lo": Dim(round(30 * K), HS + ": stiffener height in the low middle segment (30 px)", "+-30 %"),
    "seg1_x1": Dim(round(150 * K), HS + ": end of the high left segment, 150 px from the left end", "+-20 %"),
    "seg2_x1": Dim(round(290 * K), HS + ": end of the low middle segment, 290 px", "+-20 %"),
    "seg3_x1": Dim(round(367 * K), HS + ": top of the ramp, 367 px", "+-20 %"),
    "rib_t": Dim(round(42 * K), HS + ": deposited end rib, about 42 px along the length", "+-30 %"),
    "rib_rise": Dim(round(19 * K), HS + ": end rib tip above the substrate plate top (19 px)", "+-40 %"),
    "notch_x": Dim(round(87 * K), HS + ": machined notch in the shelf, 87 to 117 px from the left end", "+-20 %"),
    "notch_w": Dim(round(30 * K), HS, "+-30 %"),
    "notch_d": Dim(9.0, EST + ": notch depth", "+-5 mm"),
}
v = {k: float(x.value) for k, x in d.items()}
L, H, tw = v["length"], v["web_h"], v["web_t"]
D = v["block_d"] + tw                      # overall section depth (Y), front at y = 0
hb = v["block_h"]
x_rib = L - v["rib_t"]

web = cq.Workplane("XY").box(x_rib + 1.0, tw, H, centered=False).translate((0, D - tw, 0))
block = cq.Workplane("XY").box(v["block_x1"] - v["block_x0"], D - tw + 0.5, hb, centered=False) \
    .translate((v["block_x0"], 0, 0))

# deposited stiffener on the block, against the web: stepped top profile (x, z) extruded through its thickness
zb, hi, lo = hb, hb + v["stiff_hi"], hb + v["stiff_lo"]
x1, x2, x3 = v["seg1_x1"], v["seg2_x1"], v["seg3_x1"]
prof = [(12.0, zb), (x_rib + 0.5, zb), (x_rib + 0.5, hi - 4.0), (x3, hi), (x2, lo - 6.0), (x1 + 10.0, lo),
        (x1, hi), (12.0, hi)]
y1 = D - tw + 0.5
stiff = cq.Workplane("XZ", origin=(0, y1, 0)).polyline(prof).close().extrude(v["stiff_t"])
# stiffener runs from y1 - stiff_t to y1 (the XZ workplane extrudes toward -Y)

# deposited end rib across the full section, its tip rising above the plate at the back
rib = cq.Workplane("YZ", origin=(x_rib, 0, 0)).polyline(
    [(-4.0, 0.0), (D, 0.0), (D, H + v["rib_rise"]), (D - 14.0, H + v["rib_rise"]), (-4.0, hb + 8.0)]).close() \
    .extrude(v["rib_t"])

shape = web.union(block).union(stiff).union(rib)
nx = v["notch_x"]
shape = shape.cut(cq.Workplane("XY").box(v["notch_w"], D - tw - v["stiff_t"] + 1.0, v["notch_d"] + 1.0, centered=False)
                  .translate((nx, -0.5, hb - v["notch_d"])))

part = Part(
    slug="norsk-787-structural-titanium-fittings",
    name="Norsk Titanium RPD Ti-6Al-4V 787 structural part, in-process preform as photographed (first FAA-approved, 2017)",
    catalog_id="norsk-787-structural-titanium-fittings",
    material='Ti-6Al-4V',
    process='DED-wire-plasma',
    grade="C",
    grade_reason="the outline in the photographed view (length, plate and block heights, the stiffener's stepped top, "
                 "the end rib and the notch) is scaled from the two hands holding the part in Norsk's photo (S8, "
                 "about +-20 %); the section depths (plate, block and stiffener thickness) cannot be seen and are "
                 "estimated. S3 ties the photo to the first FAA-approved 3D-printed structural titanium 787 part; "
                 "whether it is the access-door latch back-up fitting is not stated.",
    sources=S,
    dims=d,
    plausible=["section depths: substrate plate thickness, front block depth and stiffener thickness",
               "the far side and underside (not visible)", "the end rib's lean and tip shape (drawn straight)",
               "the finished, fully machined part (the photo shows a partly machined preform; machining stock not drawn)"],
    pins_down=["an L-section about 290 mm long and about 75 mm tall on a wrought substrate plate, with a deposited "
               "stiffener whose top steps high-low-ramp-high along the length and a deposited end rib rising above "
               "the plate (S8, scaled from the hands)",
               "first FAA-approved 3D-printed structural titanium part on a 787, 2017 (S3 caption, S1)"],
    still_guessed=["all depths into the photo", "the hand-based scale (+-20 %)",
                   "which 787 part it is (the row's access-door latch back-up fitting is a later Spirit part, S5)"],
    min_wall=v["web_t"],
    min_hole=None,
    section_axis='x',
    section_at=v["seg1_x1"] / 2,
    view=(-0.35, -1.0, 0.45),
    role="Structural Ti-6Al-4V fitting for the Boeing 787 airframe made by Norsk Titanium's Rapid Plasma Deposition "
         "(wire fed into a plasma arc, deposited onto a wrought titanium substrate, then machined); in 2017 the first "
         "3D-printed structural titanium part FAA-approved for a commercial airplane (S1, S3). The photographed part "
         "is the near-net preform with part of its faces machined.",
    method="1. Photo S8 (published with S3): the preform held in two hands, seen from the front and slightly above. "
           "2. Scale from the hands at the part's two ends: the thumbnails (about 15.5 mm wide on an adult "
           "hand) span 25 to 27 px on both hands, a thumb about 22 mm wide spans about 40 px and a fingertip about "
           "16 mm deep spans about 27 px, so 0.60 mm/px (+-20 %, hand size and perspective; both thumbnails read "
           "alike, so the part is close to square to the camera). 3. Lengths along the part and heights in the view measured in pixels and "
           "scaled. 4. Depths into the photo (plate, block and stiffener thickness) are estimates. 5. Drawn as the "
           "in-process preform, not the finished fitting.",
    section_suggestion="a 100 mm length of the left end cut to an 11 mm tall slice of the L-section (plate, block and "
                       "stiffener foot), lying flat on T3",
    print_note="About 292 x 49 x 87 mm as drawn: far beyond FT-1 at full size (the whole part fits at about 0.22x on T3). "
               "RPD is a wire-arc process with 3 to 5 mm beads, so an LPBF print is a geometry stand-in only; print a "
               "full-size slice of the L-section on T3 to compare wall and fillet sizes.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.3)
