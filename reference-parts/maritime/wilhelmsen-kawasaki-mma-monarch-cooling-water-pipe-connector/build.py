"""Cooling water pipe connector for a Kawasaki-built engine on an MMA Offshore vessel (Wilhelmsen's printed spare, delivered
by drone in 2021). Grade D: the photo (S1, 1000 x 750 px) shows the form clearly (an oval two-bolt flange with a round
spigot standing off it, two O-ring grooves near the spigot end and a small hole in the end face) but has no object of known
size and no dimension is published; proportions are read from the photo as ratios to the spigot diameter and the absolute
size (DN25 spigot) is an estimate. An earlier version drew a four-bolt DN50 two-way flanged tube, which the photo
contradicts. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
S = [
    Source("S1", "Kawasaki's 3D printed spare part flown to ship via drone", "3DPrint.com", "2021-04-27",
           "https://3dprint.com/281008/kawasakis-3d-printed-spare-part-flown-to-ship-via-drone/", "copyrighted, cited only",
           "photo 'The 3D printed cooling water pipe connector' (credit Wilhelmsen, 1000 x 750 px): an oval two-bolt flange, a round "
           "spigot with two O-ring grooves near its machined end and a small hole in the end face, on a white surface; no dimensions "
           "and no object of known size"),
    Source("S2", "Wilhelmsen: 3D printing, a stronger and more resilient supply chain for spare parts", "Wilhelmsen", "2021-04-22",
           "https://www.wilhelmsen.com/marine-products/digital-ventures-mp/3d-printing-Offering-A-Stronger-and-More-Resilient-Supply-Chain-for-Spare-Parts/",
           "copyrighted, cited only", "photo captioned '3D Printed Cooling Water Pipe Connector'"),
    Source("S3", "Wilhelmsen, On-demand manufacturing of spare parts (NAMC 2023 slides)", "Wilhelmsen / SINTEF", "2023",
           "https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf",
           "copyrighted, cited only", "slide 3: obsolete legacy part with a 135-day lead time"),
]
# Photo ratios (S1, read against the spigot's end-face width of about 250 px; the flange is farther from the camera, so its
# ratios are reduced by perspective): flange length about 480 px (1.9 x), each bolt boss about 115 px across (0.46 x) with a
# hole about 55 px (0.22 x), flange thickness about 0.2 x, spigot length about 0.9 x, the two grooves in the last 0.2 x of the
# spigot, end-face hole about 40 px (0.16 x).
d = {
    "spigot_d": Dim(33.7, "est.: DN25 pipe OD (ASME B36.10) as the size of a small engine cooling-water connection; S1 gives no scale", "+-40 %"),
    "flange_l": Dim(63.0, "S1 photo: flange length about 1.9 x the spigot diameter (perspective-reduced)", "+-40 %"),
    "boss_d": Dim(15.5, "S1 photo: bolt boss about 0.46 x the spigot diameter", "+-40 %"),
    "hole_d": Dim(7.4, "S1 photo: bolt hole about 0.22 x the spigot diameter", "+-40 %"),
    "flange_t": Dim(7.0, "S1 photo: flange thickness about 0.2 x the spigot diameter", "+-40 %"),
    "spigot_len": Dim(30.0, "S1 photo: spigot stands about 0.9 x its diameter off the flange face", "+-40 %"),
    "groove_w": Dim(2.4, "S1 photo: two O-ring grooves, each about 0.07 x the spigot diameter wide", "+-40 %"),
    "groove_depth": Dim(1.8, "S1 photo: groove depth, shallow", "+-50 %"),
    "end_hole": Dim(5.4, "S1 photo: small hole in the end face, about 0.16 x the spigot diameter", "+-40 %"),
}
v = lambda k: float(d[k].value)
SD, FL, FT, SL = v("spigot_d"), v("flange_l"), v("flange_t"), v("spigot_len")
BD = v("boss_d")
flange = cq.Workplane("XY").slot2D(FL, BD, 0).extrude(FT)
flange = flange.union(cq.Workplane("XY").circle(SD / 2 + 4).extrude(FT))  # widened around the spigot
spigot = cq.Workplane("XY").workplane(offset=FT).circle(SD / 2).extrude(SL)
body = flange.union(spigot)
for k in range(2):  # O-ring grooves near the free end
    z1 = FT + SL - 3.0 - k * (v("groove_w") + 1.8)
    ring = (cq.Workplane("XY").workplane(offset=z1 - v("groove_w")).circle(SD / 2 + 1).circle(SD / 2 - v("groove_depth"))
            .extrude(v("groove_w")))
    body = body.cut(ring)
cx = (FL - BD) / 2
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(-cx, 0), (cx, 0)]).circle(v("hole_d") / 2).extrude(FT + 2))
# small blind hole in the end face (14 mm deep; the photo shows only the opening)
body = body.cut(cq.Workplane("XY").workplane(offset=FT + SL - 14).circle(v("end_hole") / 2).extrude(15))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector", sources=S, dims=d,
    name="Cooling water pipe connector, Kawasaki engine on an MMA Offshore vessel (Wilhelmsen printed spare)",
    catalog_id="wilhelmsen-kawasaki-mma-monarch-cooling-water-pipe-connector",
    material="316L",
    process="AM, metal (process not stated; the as-built flange and machined spigot suggest laser powder bed fusion)",
    grade="D",
    grade_reason="the photo (S1) gives the form and its proportions as ratios, but nothing in it has a known size and no dimension, "
                 "material or process is published, so the absolute size (a DN25 spigot) is an estimate.",
    plausible=["a DN25-class spigot of 33.7 mm", "the blind end-face hole depth and whether it opens into the part",
               "stainless steel 316L (the surface looks like stainless; not stated)", "flange thickness and the fillets between flange and spigot"],
    pins_down=["a printed cooling water pipe connector, a legacy part with a 135-day lead time, delivered by drone to a vessel in 2021 (S1, S3)",
               "oval two-bolt flange, a round spigot with two O-ring grooves and a small hole in its end face (S1 photo)"],
    still_guessed=["absolute size", "material and process", "the inside (bore, how the end-face hole connects)"],
    min_wall=3.0, min_hole=5.4,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Joins a cooling-water line to the engine's casing with a two-bolt flange and an O-ring spigot; an obsolete part replaced by a printed one (S1, S3).",
    method="Plain CadQuery from ratios read off S1's photo: an oval two-bolt flange 1.9 spigot diameters long, a spigot of 0.9 diameters with two "
           "O-ring grooves near its end, and a small end-face hole. No object of known size is in the photo, so the spigot is set at DN25 (33.7 mm); "
           "every length scales with it. An earlier version drew a DN50 four-bolt flanged tube that the photo contradicts.",
    section_suggestion="the whole connector (63 x 42 x 37 mm) fits D40 only at about 0.4x; a full-size 11 mm slice through the flange and the spigot base fits T3",
    print_note="About 63 x 42 x 37 mm if the DN25 estimate is right: standing on its flange it fits D40 at about 0.4x (the 15 mm height is the limit) "
               "and T3 at about 0.3x; a full-size 11 mm slab through the flange and spigot base fits T3. The 5.4 mm end hole and 1.8 mm grooves are the fine features to check.",
    notes="Earlier versions drew a DN50 four-bolt tube; the photo (S1) shows an oval two-bolt flange with an O-ring spigot. The row's note that the material may not be metal still stands: the part in the photo is silvery, likely stainless.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
