"""SLM CoCr custom bar over two parallel implants (Scheftner Co-Cr powder on a Hanbang HBD 100D), from the in-vitro
fit study of Nassar and Fateen 2023. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and
other devices). The implant spacing and diameter are stated in the paper's Methods; the bar's own section is not, so
it is drawn as a typical rounded-top custom bar between two screw-retained sleeves.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Accuracy of fit for cobalt-chromium bar over two implants fabricated with different manufacturing "
           "techniques: an in-vitro study (BMC Oral Health 23:946)", "Nassar HI, Fateen A", "2023-11-29",
           "https://doi.org/10.1186/s12903-023-03700-w", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods: two Neobiotic IS-II active bone-level implants (internal Morse taper over a hex), 4 mm x 10 mm, "
           "parallel, 14 mm apart, 3 mm left exposed above an 8 x 18 x 8 mm resin block; bar designed in 3Shape on "
           "scan bodies, screw-retained into the implants' internal connection (abutment screws tightened to 30 "
           "N(cm)); SLM on an HBD 100D, 200 W, 1200 mm/s, 0.03 mm hatch, 30 um layers; argon heat treatment to "
           "1000 C. Fig. 1 bar on the implants; Fig. 2 and 3 vertical sections of the bar-implant interface. The bar's "
           "cross-section is not stated"),
]
d = {
    "implant_spacing": Dim(14.0, "S1 Methods (stated): two parallel implants 14 mm apart (taken center to center)",
                           "+-0.2 mm"),
    "implant_dia": Dim(4.0, "S1 Methods (stated): implants 4 mm in diameter; the sleeve meets the implant platform at "
                            "this diameter", "exact"),
    "sleeve_od": Dim(4.6, "est.: a screw-retained bar cylinder flares slightly past a 4 mm platform (0.3 mm a side)",
                     "+-0.4 mm"),
    "flare_h": Dim(0.8, "est.: height over which the sleeve flares from the platform to its full width", "+-0.4 mm"),
    "sleeve_h": Dim(4.5, "est.: cylinder height above the implant platform, a little taller than the bar so the "
                         "screw access opens on top", "+-1.0 mm"),
    "bar_w": Dim(2.5, "est.: typical custom bar width (catalog note: 2-3 mm); S1 gives no section", "+-0.5 mm"),
    "bar_h": Dim(4.0, "est.: typical custom bar height (catalog note: 3-4 mm), rounded on top like a Hader-type "
                      "profile; S1 gives no section", "+-0.7 mm"),
    "post_top_dia": Dim(3.0, "est.: top of the conical post that engages the implant's internal Morse taper "
                             "(typical for a 4 mm conical-connection implant)", "+-0.3 mm"),
    "post_len": Dim(1.8, "est.: depth of the post in the implant's internal cone", "+-0.5 mm"),
    "post_half_angle": Dim(5.5, "est.: an 11 deg Morse taper (5.5 deg a side), common for internal conical "
                                "connections; S1 says only 'internal morse connection'", "+-2 deg", unit="deg"),
    "access_dia": Dim(2.5, "est.: screw-access channel for a 2.3-2.4 mm abutment-screw head", "+-0.3 mm"),
    "shank_dia": Dim(1.8, "est.: clearance for an M1.6-M2 abutment screw through the post", "+-0.2 mm"),
    "seat_z": Dim(1.2, "est.: height of the screw-head seat above the implant platform", "+-0.5 mm"),
    "top_chamfer": Dim(0.3, "est.: broken top edge of each cylinder", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
xs = v("implant_spacing") / 2
r_imp, r_sl = v("implant_dia") / 2, v("sleeve_od") / 2
r_pt = v("post_top_dia") / 2
r_tip = r_pt - v("post_len") * math.tan(math.radians(v("post_half_angle")))
hs, ch = v("sleeve_h"), v("top_chamfer")

# one screw-retained cylinder: conical post below the platform (z < 0), flare, straight wall, chamfered top
prof = [(0.0, -v("post_len")), (r_tip, -v("post_len")), (r_pt, 0.0), (r_imp, 0.0), (r_sl, v("flare_h")),
        (r_sl, hs - ch), (r_sl - ch, hs), (0.0, hs)]
sleeve = dental.revolve_profile(prof)

# the bar: a rounded-top section between the two implant axes, its underside on the platform plane
w, h = v("bar_w"), v("bar_h")
bar = (cq.Workplane("YZ").workplane(offset=-xs)
       .moveTo(-w / 2, 0).lineTo(w / 2, 0).lineTo(w / 2, h - w / 2)
       .threePointArc((0, h), (-w / 2, h - w / 2)).close()
       .extrude(2 * xs))
body = bar
for sx in (-1, 1):
    body = body.union(sleeve.translate((sx * xs, 0, 0)))
# screw channels: access hole from the top down to the head seat, then the shank hole through the post
for sx in (-1, 1):
    access = (cq.Workplane("XY").workplane(offset=v("seat_z")).center(sx * xs, 0)
              .circle(v("access_dia") / 2).extrude(hs - v("seat_z") + 1))
    shank = (cq.Workplane("XY").workplane(offset=-v("post_len") - 1).center(sx * xs, 0)
             .circle(v("shank_dia") / 2).extrude(v("post_len") + v("seat_z") + 1.01))
    body = body.cut(access).cut(shank)

min_wall = r_tip - v("shank_dia") / 2  # the post's wall at its tip

part = Part(
    slug="scheftner-cocr-hbd100d-slm-two-implant-bar-nassar-2023",
    name="SLM CoCr custom bar over two parallel implants 14 mm apart (Scheftner Co-Cr powder, Hanbang HBD 100D; "
         "in-vitro fit study)",
    catalog_id="scheftner-cocr-hbd100d-slm-two-implant-bar-nassar-2023", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the layout: two parallel 4 mm implants 14 mm apart, so the bar is about 18.6 mm long. "
                 "Everything else is estimated from a typical screw-retained custom bar: the 2.5 x 4.0 mm rounded-top "
                 "section, the 4.6 mm x 4.5 mm cylinders, the conical post that engages the implant's Morse taper and "
                 "the screw channel. S1's Fig. 1 photo could not be read from the runner to scale the section, so "
                 "the grade is D rather than C.",
    sources=S, dims=d,
    plausible=["the rounded-top (Hader-type) bar section, 2.5 mm wide and 4.0 mm tall",
               "the cylinders' size, flare and top chamfer",
               "the conical post (11 deg taper) under each cylinder; the implant's hex below the cone is not drawn",
               "the screw channel: 2.5 mm access, a seat 1.2 mm above the platform, 1.8 mm shank hole"],
    pins_down=["two screw-retained cylinders on parallel axes 14 mm apart, each seated on a 4 mm implant platform, "
               "joined by one straight bar: about 18.6 mm long (S1)",
               "screw retention directly into the implants' internal (Morse taper) connection, no separate "
               "abutments (S1)",
               "the build: HBD 100D, 200 W, 1200 mm/s, 30 um layers, then argon heat treatment at 1000 C (S1)"],
    still_guessed=["the bar's real section and height, and whether the cylinders stand above it (S1 Fig. 1 shows the "
                   "bar but states no section)",
                   "the screw size, seat height and the post's exact taper and length",
                   "the build orientation and supports (not stated)"],
    min_wall=round(min_wall, 2), min_hole=v("shank_dia"), section_axis="y", view=(1, -1.3, 0.9),
    role="A one-piece CoCr bar that splints two implants and gives a removable overdenture something to clip onto. "
         "S1 printed ten of them by SLM to compare their fit on the implants with cast and milled bars: the SLM "
         "bars' micro-gap at the implant was 4.98 um, between milled (3.22 um) and cast (7.95 um).",
    method="""
1. S1 places two 4 mm bone-level implants parallel and 14 mm apart in a resin block with 3 mm of each left exposed,
   and screws the bar directly into their internal Morse taper connections. The model's origin is midway between the
   implant axes on the platform plane; the axes are at x = +-7 mm.
2. Each implant position gets a revolved cylinder: a conical post below the platform (3.0 mm at the top, 11 deg
   taper, 1.8 mm long) that engages the implant, a seat on the 4 mm platform, a flare to 4.6 mm and a 4.5 mm tall
   wall with a chamfered top (all estimated).
3. The bar is a 2.5 mm wide, 4.0 mm tall section with a semicircular top, extruded between the two axes with its
   underside on the platform plane, so it stands 3 mm clear of the block surface as S1's exposed implants require.
4. Each cylinder is bored for its abutment screw: a 2.5 mm access hole from the top down to a seat 1.2 mm above the
   platform, then a 1.8 mm shank hole through the post.
""",
    section_suggestion="the whole bar at full size: about 18.6 x 4.6 x 6.3 mm, on any FT-1 bed",
    print_note="""
At about 18.6 x 4.6 x 6.3 mm the whole bar fits FT-1 at full size on every bed: lying on its side on the T3 plate,
or upright (posts down, on supports) on the D40 plate or D25 sleeve. Dental labs usually tilt bars so the implant
seats and the screw seats do not face down; printed upright the screw-head seats are flat overhangs inside the
channels and need either a 45 deg countersink in the design or supports. The thinnest wall is the post's tip (about
0.4 mm around the shank hole), near FT-1's resolution; the 1.8 mm shank hole is well above it. CoCr is the real
alloy; 316L or 17-4PH are FT-1's stand-ins until a CoCr powder is run.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.01, angtol=0.1)
