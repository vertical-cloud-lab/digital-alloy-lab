"""Lockheed Martin / NASA Juno 3D-printed titanium waveguide bracket (Arcam EBM, launched 2011, in orbit at Jupiter
since 2016): one of eight palm-size brackets that mount the X-band telecom waveguide to the spacecraft. Redrawn from
Lockheed Martin's photo of one bracket as built and as machined, side by side (S7, S8; copyrighted, cited only): a
stadium-shaped top block with two tapped holes on its top face, a cross-shaped column (a central web with a pocket on
each side, split by a transverse rib), and a stadium-shaped base flange with one hole at each end. The photo has no
scale and no source states a size, so the absolute scale is an estimate (palm size, #10 clearance holes). Issue 430.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

# Photo scale: the machined bracket in S7 (900 x 506 px). Horizontal lengths on the front face are read directly;
# heights are divided by cos(30 deg) and front-to-back depths by sin(30 deg) for the camera's elevation, which the
# base holes give (they image as ellipses with a 0.5 aspect ratio).
PX = 0.225  # mm per pixel, est.: base length 338 px = 76 mm, so the base holes (23 px) are 5.2 mm, a #10 clearance
COS_E, SIN_E = 0.866, 0.50
S = [
    Source("S2", "Juno launches with 3D-printed parts", "Digital Engineering 24/7 (trade press)", "2011",
           "https://www.digitalengineering247.com/article/juno-launches-with-3d-printed-parts", "copyrighted, cited only",
           "Lockheed Martin quoted: 'a set of eight titanium waveguide brackets' used 'to attach the waveguide'; "
           "flown 1.7 billion miles; the article does not name the process"),
    Source("S3", "Juno spacecraft page", "Lockheed Martin", "n/a", "https://www.lockheedmartin.com/en-us/products/juno.html",
           "copyrighted, cited only", "states a dozen printed waveguide brackets in titanium alloy; 'small enough to fit in the palm of your hand' "
           "(via search summaries)"),
    Source("S4", "Juno host catalog: telecommunications subsystem", "NASA Planetary Data System", "2024",
           "https://pds.nasa.gov/data/pds3/releases/latest/2024/202402-juno/zzold/HOST.CAT", "US-gov public domain",
           "X-band uplink and downlink (Ka-band carrier only) through a 2.5 m HGA and other antennas; two 25 W X-band "
           "TWTAs, five waveguide transfer switches and two X-band diplexers: the waveguide plumbing is X band"),
    Source("S5", "WR-112 rectangular waveguide (7.05-10 GHz): inner 28.50 x 12.62 mm, wall 1.63 mm (0.064 in)",
           "industry standard (EIA WR-112 / WG15)", "n/a", "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)",
           "standard dimensions (cited only)", "context only: the X-band guide the brackets carry (not used for the "
           "bracket's shape any more)"),
    Source("S6", "Juno's 3D printed parts survive trip to Jupiter", "Fabbaloo", "2016-07",
           "https://www.fabbaloo.com/2016/07/junos-3d-printed-parts-survive-trip-to-jupiter", "copyrighted, cited only",
           "the brackets were made on an Arcam electron beam melting machine (search summary)"),
    Source("S7", "Additive Manufactured Components Reach Jupiter (photo: one bracket as built and as machined, "
           "side by side)", "Additive Manufacturing magazine (Gardner Business Media); photo Lockheed Martin",
           "2016-07-05", "https://additivemanufacturing.media/articles/additive-manufactured-components-reach-jupiter",
           "copyrighted, cited only (photo kept in the lab's private cache; the page refuses the runner, 403)",
           "the topology and every proportion: top block, cross-shaped column with side pockets, base flange, the "
           "two tapped holes on top and the two base holes; read in pixels and scaled with the estimated 0.225 mm/px"),
    Source("S8", "Juno's 3D-printed parts survive trip to Jupiter", "engineering.com", "2016-07",
           "https://www.engineering.com/?p=17361", "copyrighted, cited only",
           "the same photo captioned '3D-printed waveguide bracket before and after post-processing (Image courtesy "
           "of Lockheed Martin)'; Arcam EBM machine with an 8 x 8 x 14 in build envelope, brackets stacked in it for "
           "batch builds; about 50 % cost and time savings"),
]
d = {
    "base_l": Dim(round(338 * PX, 1), "S7 photo, machined bracket's base flange 338 px tip to tip; sets the scale "
                  "(est.: 'small enough to fit in the palm of your hand' (S3), and the base holes then come out at a "
                  "#10 screw clearance)", "+-20 %"),
    "base_w": Dim(20.0, "S7 photo, flange depth read at its ends (74 px) and next to the column (100 px, through the "
                  "30 deg foreshortening): 17-22 mm, mid value", "+-25 %"),
    "base_t": Dim(round(10 / COS_E * PX, 1), "S7 photo, 9-10 px at the flange's front edge (machined; the as-built "
                  "flange is about three times thicker, machining stock)", "+-30 %"),
    "base_hole": Dim(round(23 * PX, 1), "S7 photo, base holes 22-24 px across (a #10 clearance at this scale)",
                     "+-25 %"),
    "base_hole_pitch": Dim(round(264 * PX, 1), "S7 photo, 264 px between the base hole centers", "+-20 %"),
    "col_l": Dim(round(190 * PX, 1), "S7 photo, column 190 px long, flush with the top block's left end in the "
                 "machined view and with its right end in the as-built view (photographed from the other side)",
                 "+-20 %"),
    "col_h": Dim(round(85 / COS_E * PX, 1), "S7 photo, column face 85 px tall below the top block", "+-25 %"),
    "web_t": Dim(3.6, "est.: the central web behind the pockets; the photo shows deep pockets on both faces but not "
                 "their depth", "+-1.5"),
    "rib_t": Dim(round(15 * PX, 1), "S7 photo, transverse rib about 15 px wide in the machined view", "+-40 %"),
    "pocket_r": Dim(round(14 * PX, 1), "S7 photo, the pocket's rounded corner next to the rib (about 14 px)",
                    "+-40 %"),
    "top_l": Dim(round(220 * PX, 1), "S7 photo, top block 220 px end to end (stadium in plan)", "+-20 %"),
    "top_w": Dim(round(25 / SIN_E * PX, 1), "S7 photo, top face 25 px deep, foreshortened by sin 30 deg", "+-30 %"),
    "top_h": Dim(round(66 / COS_E * PX, 1), "S7 photo, top block's front face 66 px tall", "+-25 %"),
    "top_offset": Dim(round(28 * PX, 1), "S7 photo, the top block's center sits 28 px off the base's center toward "
                      "the end where it overhangs the column (29 px the other way in the as-built view, taken from "
                      "the other side)", "+-40 %"),
    "tap_pitch": Dim(round(127 * PX, 1), "S7 photo, 127 px between the two tapped holes, centered on the block",
                     "+-20 %"),
    "tap_drill": Dim(3.45, "est.: #8-32 tap drill (the tapped holes image about 20 px across inside their chamfers, "
                     "4.5 mm at this scale; thread not stated)", "+-0.8"),
    "tap_depth": Dim(9.0, "est.: blind tapped holes about 2 diameters deep", "+-3"),
}
v = {k: float(x.value) for k, x in d.items()}
BL, BW, BT = v["base_l"], v["base_w"], v["base_t"]
TL, TW, TH = v["top_l"], v["top_w"], v["top_h"]
CL, CH = v["col_l"], v["col_h"]
x_top = v["top_offset"]
x_col0 = x_top - TL / 2 + 0.5  # column flush with the top block's end (just inside its rounded tip)
x_col1 = x_col0 + CL
x_rib = (x_col0 + x_col1) / 2
z_col, z_top = BT, BT + CH

# base flange: stadium in plan with a hole at each end
base = cq.Workplane("XY").slot2D(BL, BW).extrude(BT)
base = base.cut(cq.Workplane("XY").pushPoints([(-v["base_hole_pitch"] / 2, 0), (v["base_hole_pitch"] / 2, 0)])
                .circle(v["base_hole"] / 2).extrude(BT))
# column: full-depth block, then a pocket on each side of the central web, split by the transverse rib; the pockets
# run out through the column's ends, with rounded corners next to the rib
col = cq.Workplane("XY").box(CL, TW, CH, centered=(False, True, False)).translate((x_col0, 0, z_col))
pd = (TW - v["web_t"]) / 2  # pocket depth on each face
r = v["pocket_r"]
over = r + 1.0
for sy in (-1, 1):
    yc = sy * (v["web_t"] / 2 + pd / 2 + 0.5)
    for sx in (-1, 1):
        if sx < 0:
            xa, xb = x_col0 - over, x_rib - v["rib_t"] / 2
        else:
            xa, xb = x_rib + v["rib_t"] / 2, x_col1 + over
        pk = (cq.Workplane("XY").box(xb - xa, pd + 1.0, CH, centered=(False, True, False))
              .translate((xa, yc, z_col)).edges("|Y").fillet(r))
        col = col.cut(pk)
# top block: stadium in plan with two blind tapped holes (tap drill) in its top face
top = cq.Workplane("XY").slot2D(TL, TW).extrude(TH).translate((x_top, 0, z_top))
top = top.cut(cq.Workplane("XY").pushPoints([(x_top - v["tap_pitch"] / 2, 0), (x_top + v["tap_pitch"] / 2, 0)])
              .circle(v["tap_drill"] / 2).extrude(v["tap_depth"]).translate((0, 0, z_top + TH - v["tap_depth"])))
solid = base.union(col).union(top)

part = Part(
    slug="lockheed-juno-waveguide-mounting-brackets",
    name="Juno waveguide bracket (EBM titanium, redrawn from Lockheed Martin's photo; scale estimated, palm size)",
    catalog_id="lockheed-juno-waveguide-mounting-brackets",
    material="Ti-6Al-4V", process="EBM in the original (Arcam); LPBF here", grade="D",
    grade_reason="the shape and every proportion now come from Lockheed Martin's photo of one bracket as built and "
                 "as machined (S7, S8): stadium top block with two tapped holes, cross-shaped column with a pocket on "
                 "each side of the web, stadium base flange with two holes. Nothing in the photo or the text has a "
                 "known size, so the absolute scale (0.225 mm/px, base 76 mm) is an estimate from 'palm size' (S3) "
                 "cross-checked by the base holes coming out at a #10 clearance; the grade stays D until a stated "
                 "size or thread turns up.",
    sources=S, dims=d,
    plausible=["the absolute scale (every length scales with it, +-20 %)", "the web thickness and pocket depth",
               "the tapped holes' thread (#8-32 tap drill drawn) and depth",
               "the fillets between the web, the flange and the top block, and the spot faces around the base holes "
               "(seen in the photo, not drawn)"],
    pins_down=["topology from the photo (S7): stadium top block with two tapped holes on its top face, a column whose "
               "central web has a pocket on each face split by a transverse rib, a stadium base flange with one "
               "hole at each end; the top block overhangs the column at one end",
               "proportions to about +-10 % (length of base, column and top block, heights, hole pitches), read from "
               "the machined part with a 30 deg camera elevation from the base holes' ellipses",
               "titanium alloy, Arcam EBM, eight brackets that attach the X-band waveguide (S2, S4, S6, S8)",
               "the flown part is machined all over from a near-net EBM blank (as-built vs machined in S7)"],
    still_guessed=["the absolute size (no scale in the photo; 'palm size' only)", "the alloy grade (Ti-6Al-4V is "
                   "Arcam's standard titanium)", "how the waveguide fixes to the top block (a strap or clamp on the "
                   "two tapped holes is likely; not shown)", "the faces hidden in the photo"],
    min_wall=BT, min_hole=v["tap_drill"], section_axis="y", view=(1.0, -1.6, 0.7),
    role="Standoff bracket that holds a run of Juno's X-band telecom waveguide off the spacecraft structure: the base "
         "flange bolts to the structure with two screws and the waveguide's clamp screws into the two tapped holes "
         "on the top block. Juno's eight printed titanium brackets (Arcam EBM, machined after printing) were among "
         "the first printed metal parts to fly in deep space.",
    method="""
1. Topology and proportions from Lockheed Martin's photo of one bracket as built (left) and machined (right) (S7,
   the same photo in S8). The machined part is the flown shape, so it is the one measured. The two parts were
   photographed from opposite sides: the top block overhangs the column at the left in one and at the right in the
   other, and the pockets show on both faces.
2. Camera elevation about 30 deg from the base holes' ellipses (aspect ratio about 0.5). Horizontal lengths on the
   front face are read directly; heights are divided by cos 30 deg and front-to-back depths by sin 30 deg.
3. Scale (est.): base flange 338 px tip to tip taken as 76 mm, so that the bracket is 'small enough to fit in the
   palm of your hand' (S3); at 0.225 mm/px the base holes come out at 5.2 mm, a #10 screw clearance, which
   supports it. Every length scales with this (+-20 %).
4. Drawn: base flange 76 x 20 x 2.3 mm (stadium) with two 5.2 mm holes 59 mm apart; column 43 mm long and 22 mm
   tall, its 3.6 mm web pocketed on both faces either side of a 3.4 mm rib, the pockets running out through the
   ends with 3 mm corners at the rib; top block 49.5 x 11.3 x 17 mm (stadium), offset 6 mm toward its overhanging
   end, with two #8-32 tap-drill holes 28.6 mm apart.
""",
    section_suggestion="the base flange, the column and the rib cut at 11 mm height (about 76 x 20 x 11 mm, holes and "
                       "pockets included), full size on the T3 plate",
    print_note="""
The bracket is about 76 x 20 x 41 mm at the estimated scale: it fits the T3 plate's footprint lying on its side
(76 x 41 mm) but is 20 mm thick there against 11 mm builds; standing up it is 41 mm tall. Full-size option: the
lower 11 mm (flange, the pocketed column and the rib) on the T3 plate, which tests the 2.3 mm flange, the 3.6 mm web
and the pocket corners. Whole part: about 0.55 scale on the T3 plate lying on its side. The original was
electron-beam melted (Arcam) and machined all over; Ti-6Al-4V is not an FT-1 alloy yet, so use AlSi10Mg as a
stand-in.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
