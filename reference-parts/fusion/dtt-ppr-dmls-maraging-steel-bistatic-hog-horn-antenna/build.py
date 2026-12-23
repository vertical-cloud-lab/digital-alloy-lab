"""DTT high-field-side plasma position reflectometry (PPR): the bistatic hog-horn antenna block, printed by DMLS in
maraging steel as a prototype. Two pyramidal horns side by side (transmit and receive), each fed from the top by a WR42
waveguide, flare over 47.18 mm and end in a flat mirror at 45 degrees that turns the 18-110 GHz beam through 90 degrees
and out of a mouth in the front (plasma-facing) face. The block has to fit a 41.5 x 51 mm space between the inboard
first-wall tiles and the vacuum vessel, where it replaces a length of a first-wall cooling pipe.
Grade B: S1 fig. 1 is a dimensioned drawing of both horns (WR42 feed, 47.18 mm flare at 12.21 and 11.6 degrees full
angle, 23.25 mm mirror section, 18.61 mm mouths, 0.5 mm septum, 19.11 mm horn pitch, 40.23 mm block width); the block's
height is scaled from the same drawing's outline, and its depth, the front face position and the adapter are estimates.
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
    Source("S1", "Design and performance analysis of a High Field Side antenna for Plasma Position Reflectometry control "
           "on DTT (Fusion Engineering and Design 201 (2024) 114275)",
           "IPFN-IST Lisbon with Consorzio RFX, ENEA, proMetheus (IPVC), Universite de Lorraine and IPP", "2024",
           "https://doi.org/10.1016/j.fusengdes.2024.114275",
           "CC BY-NC-ND 4.0; open copy read at the CNR institutional repository (iris.cnr.it)",
           "fig. 1: dimensioned drawing of the monostatic and bistatic hog-horn antennas and the 40.23 mm antenna block; "
           "text: 41.5 x 51 mm space between the HFS tiles and the vessel, block in place of a segment of the central "
           "first-wall cooling pipe; fig. 6: CAD and photo of the DMLS maraging-steel prototype (TruPrint 1000, layers "
           "under 20 um, Ra about 7.2 um) and the 18-110 GHz bench test"),
]
d = {
    "wg_a": Dim(10.7, "S1 fig. 1: WR42 feed, broad wall 10.7 mm (side view)", "+-0 (drawing)"),
    "wg_b": Dim(4.3, "S1 fig. 1: WR42 feed, narrow wall 4.3 mm (front view)", "+-0 (drawing)"),
    "flare_len": Dim(47.18, "S1 fig. 1: flare length 47.18 mm", "+-0 (drawing)"),
    "mirror_len": Dim(23.25, "S1 fig. 1: mirror section 23.25 mm tall, mirror at 45 degrees", "+-0 (drawing)"),
    "ang_side": Dim(12.21, "S1 fig. 1: 12.21 degree full flare angle in the side view (broad-wall plane)", "+-0 (drawing)",
                    unit="deg"),
    "ang_front": Dim(11.6, "S1 fig. 1: 11.6 degree full flare angle in the front view (narrow-wall plane)",
                     "+-0 (drawing)", unit="deg"),
    "pitch": Dim(19.11, "S1 fig. 1: 19.11 mm between the two horn axes (14.81 mm between the feeds' inner walls)",
                 "+-0 (drawing)"),
    "block_w": Dim(40.23, "S1 fig. 1: antenna block 40.23 mm wide (two 18.61 mm mouths and a 0.5 mm septum)",
                   "+-0 (drawing)"),
    "top_above_flare": Dim(23.8, "scaled from S1 fig. 1 (front view): the block outline's top edge above the flare start, "
                           "against the 47.18 and 23.25 mm dimensions (about 3.2 px/mm)", "+-2"),
    "below_mirror": Dim(5.5, "scaled from S1 fig. 1 (front view): the block outline's bottom edge below the horns' lowest "
                        "point", "+-2"),
    "back_wall": Dim(4.0, "est.: wall behind the horns; the block must fit the 51 mm deep space (S1)", "+-2"),
    "boss_w": Dim(16.0, "est.: printed waveguide adapter neck on one feed, from S1 fig. 6's photo", "+-4"),
    "boss_h": Dim(14.0, "est.: adapter neck height, from S1 fig. 6's photo", "+-4"),
    "flange": Dim(20.0, "est.: square flange, within the block's width as in S1 fig. 6's photo (a standard WR42 UG-595/U flange is 22.2 mm)", "+-3"),
    "flange_t": Dim(4.0, "est.: flange thickness", "+-1"),
}
v = {k: x.value for k, x in d.items()}
ts = math.tan(math.radians(v["ang_side"] / 2))
tf = math.tan(math.radians(v["ang_front"] / 2))
Lf, Lm = v["flare_len"], v["mirror_len"]
Lt = Lf + Lm
a_bot = v["wg_a"] + 2 * Lt * ts  # broad-wall size at the horns' lowest point
b_bot = v["wg_b"] + 2 * Lt * tf  # narrow-wall size there: 18.61 mm, the mouth width
x_m = v["wg_a"] / 2 + Lf * ts  # half-width at the mirror start: the back end of the mirror and the front face
c_mirror = -x_m - Lf  # mirror plane x + z = c (it starts at x = -x_m, z = -Lf and drops at 45 degrees)

x_front, x_back = x_m, -x_m - v["back_wall"]
z_top, z_bot = v["top_above_flare"], -Lt - v["below_mirror"]
W = v["block_w"]
block = cq.Workplane("XY").box(x_front - x_back, W, z_top - z_bot, centered=False).translate((x_back, -W / 2, z_bot))

# the part of space above the 45-degree mirror plane (x + z >= c), as a big prism in the x-z plane
big = 300.0
keep = (cq.Workplane("XZ").polyline([(-big, c_mirror + big), (big, c_mirror - big), (big, big), (-big, big)]).close()
        .extrude(big / 2, both=True))
body = block
for yc in (-v["pitch"] / 2, v["pitch"] / 2):
    horn = (cq.Workplane("XY").rect(v["wg_a"], v["wg_b"]).workplane(offset=-Lt).rect(a_bot, b_bot).loft()
            .translate((0, yc, 0)))
    cavity = horn.intersect(keep)
    feed = cq.Workplane("XY").rect(v["wg_a"], v["wg_b"]).extrude(z_top + v["boss_h"] + v["flange_t"] + 1).translate((0, yc, -0.5))
    body = body.cut(cavity).cut(feed)

# printed WR42 adapter neck and flange on one feed (S1 fig. 6 photo)
yc = v["pitch"] / 2
neck = cq.Workplane("XY").rect(v["boss_w"], v["boss_w"]).extrude(v["boss_h"]).translate((0, yc, z_top))
fl = cq.Workplane("XY").rect(v["flange"], v["flange"]).extrude(v["flange_t"]).translate((0, yc, z_top + v["boss_h"]))
bore = cq.Workplane("XY").rect(v["wg_a"], v["wg_b"]).extrude(v["boss_h"] + v["flange_t"] + 2).translate((0, yc, z_top - 1))
body = body.union(neck.union(fl).cut(bore))

mouth_h = 2 * x_m  # front face to the mirror's lower edge, along z
part = Part(
    slug="dtt-ppr-dmls-maraging-steel-bistatic-hog-horn-antenna",
    name="DTT high-field-side plasma position reflectometry: bistatic hog-horn antenna block (DMLS maraging steel "
         "prototype)",
    catalog_id="dtt-ppr-dmls-maraging-steel-bistatic-hog-horn-antenna", material="Maraging 300", process="LPBF",
    grade="B",
    grade_reason="S1 fig. 1 is a dimensioned drawing of both horns (WR42 feed, 47.18 mm flare at 12.21 and 11.6 degrees "
                 "full angle, 23.25 mm mirror section, 18.61 mm mouths, 0.5 mm septum, 19.11 mm pitch) and gives the "
                 "40.23 mm block width; the block's height is scaled from that drawing, and its depth, the front face "
                 "position and the printed adapter are estimates.",
    sources=S, dims=d,
    plausible=["the block's depth (a 4 mm wall behind the horns)",
               "the front face in the plane of the horns' front walls at the mirror start, so each mouth opens over "
               f"the mirror section ({mouth_h:.1f} mm tall)",
               "the adapter neck and flange (sizes from the photo, WR42 standard flange)"],
    pins_down=["two pyramidal horns fed by WR42 (10.7 x 4.3 mm), 19.11 mm apart (S1 fig. 1)",
               "a 47.18 mm flare at 12.21 degrees (broad-wall plane) and 11.6 degrees (narrow-wall plane) full angle, "
               "then a 23.25 mm section ending in a flat 45-degree mirror (S1 fig. 1)",
               "18.61 mm mouths with a 0.5 mm septum, in a 40.23 mm wide block (S1 fig. 1)",
               "a 41.5 x 51 mm space between the inboard tiles and the vessel (S1)"],
    still_guessed=["the block's depth and the exact front-face plane", "the block's height (scaled from the drawing's "
                   "outline, about 100 mm)", "the adapter's size and the flange holes (not modeled)",
                   "how the block is fixed in the first-wall module (not shown)"],
    min_wall=0.5, min_hole=v["wg_b"], section_axis="y", section_at=v["pitch"] / 2,
    method="A 40.23 mm wide block; each horn is a loft from the 10.7 x 4.3 mm WR42 bore to its size 70.43 mm lower "
           f"({a_bot:.2f} x {b_bot:.2f} mm, from the two flare angles), cut by the 45-degree mirror plane that starts "
           f"at the back wall of the flare's end; the front face sits {x_m:.2f} mm in front of the horn axis, so the "
           "cavity opens through it over the mirror section. The feeds run out through the top; one carries a printed "
           "neck and WR42 flange, as in the photo.",
    print_note="About 100 x 40 x 25 mm (with the adapter, 118 mm tall), so it does not fit FT-1 whole. The front 11 mm "
               "of the block, laid face-down on T3, holds both mouths, the 0.5 mm septum (near FT-1's limit) and the "
               "lower part of both 45-degree mirrors, with the flares opened as channels on the cut face. The "
               "original is maraging steel; FT-1 would print it in 316L or AlSi10Mg, and the horns' surface finish "
               "(Ra 7.2 um as printed in S1) is what matters at 110 GHz.",
    section_suggestion="the front 11 mm slab (100 x 40 x 11 mm) laid face-down: both mouths and the 0.5 mm septum",
    role="Transmit and receive antennas behind DTT's inboard first wall that measure the plasma edge position by "
         "microwave reflectometry for real-time position control.",
    view=(1.4, -1.0, 0.3),
)
finish(part, body, HERE)
