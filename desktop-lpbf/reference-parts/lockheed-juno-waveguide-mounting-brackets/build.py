"""Lockheed Martin / NASA Juno 3D-printed titanium waveguide brackets (EBM, flown 2011, in orbit at Jupiter since
2016): one of eight palm-size brackets that mount the X-band telecom waveguide to the spacecraft. Only 'palm-size',
titanium alloy, the count and the function are published; this is a plausible saddle bracket for WR-112, the
standard guide for Juno's 7.2/8.4 GHz X-band links. Issue 430.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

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
           "standard dimensions (cited only)", "guide the bracket holds (assumed from the band, S4)"),
    Source("S6", "Juno's 3D printed parts survive trip to Jupiter", "Fabbaloo", "2016-07",
           "https://www.fabbaloo.com/2016/07/junos-3d-printed-parts-survive-trip-to-jupiter", "copyrighted, cited only",
           "the brackets were made on an Arcam electron beam melting machine (search summary)"),
]
d = {
    "guide_w": Dim(31.75, "WR-112 outer width (28.50 + 2 x 1.63 wall), assumed from Juno's X-band telecom (S5, S4)",
                   "assumed"),
    "guide_h": Dim(15.88, "WR-112 outer height (12.62 + 2 x 1.63 wall) (S5, S4)", "assumed"),
    "base_l": Dim(80.0, "S3 'fits in the palm of your hand' (palm about 85 mm)", "+-15"),
    "base_w": Dim(52.0, "plausible: saddle for WR-112 plus 8 mm each side", "+-10"),
    "base_t": Dim(4.0, "plausible", "+-1.5"),
    "cradle_l": Dim(34.0, "plausible length along the waveguide", "+-10"),
    "wall": Dim(2.5, "plausible", "+-1"),
    "bolt": Dim(5.5, "plausible: clearance for M5 screws on the base", "+-1"),
    "clamp_screw": Dim(3.4, "plausible: M3 clearance for the clamp lugs", "+-0.5"),
}
BL, BW, BT = (d[k].value for k in ("base_l", "base_w", "base_t"))
CL, wall = d["cradle_l"].value, d["wall"].value
gw, gh = d["guide_w"].value, d["guide_h"].value
base = cq.Workplane("XY").box(BL, BW, BT, centered=(True, True, False)).edges("|Z").fillet(6)
base = base.cut(cq.Workplane("XY").pushPoints([(sx * (BL / 2 - 8), sy * (BW / 2 - 8)) for sx in (-1, 1) for sy in (-1, 1)])
                .circle(d["bolt"].value / 2).extrude(BT))
# lightening pockets in the base ends
for sx in (-1, 1):
    base = base.cut(cq.Workplane("XY").box(10, BW - 22, BT - 1.5, centered=(True, True, False)).translate((sx * (BL / 2 - 22), 0, 1.5)).edges("|Z").fillet(2))
# saddle: block with a channel the size of the waveguide, standing on the base, axis along Y
cw, ch = gw + 2 * wall, gh + wall + 2.0
cradle = cq.Workplane("XY").box(cw, CL, ch + 4, centered=(True, True, False)).translate((0, 0, BT))
chan = cq.Workplane("XY").box(gw, CL + 2, gh, centered=(True, True, False)).translate((0, 0, BT + 2.0))
cradle = cradle.cut(chan)
# clamp lugs on both sides of the channel, M3 holes
lugs = cq.Workplane("XY").box(cw + 2 * 8, CL - 6, 3.0, centered=(True, True, False)).translate((0, 0, BT + 2.0 + gh - 1.5))
lugs = lugs.cut(chan)
lugs = lugs.cut(cq.Workplane("XY").pushPoints([(sx * (gw / 2 + wall + 3.5), sy * (CL / 2 - 8)) for sx in (-1, 1) for sy in (-1, 1)])
                .circle(d["clamp_screw"].value / 2).extrude(BT + 20))
# triangular gussets from the saddle to the base ends along X
g = cq.Workplane("YZ").polyline([(-CL / 2 + 2, BT), (CL / 2 - 2, BT), (CL / 2 - 2, BT + 12), (-CL / 2 + 2, BT + 12)]).close().extrude(1)
solid = base.union(cradle).union(lugs)
for sx in (-1, 1):
    web = (cq.Workplane("XZ").polyline([(sx * (cw / 2), BT), (sx * (BL / 2 - 14), BT), (sx * (cw / 2), BT + 14)]).close()
           .extrude(2.5, both=True))
    solid = solid.union(web)
solid = solid.cut(chan)

part = Part(
    slug="lockheed-juno-waveguide-mounting-brackets",
    name="Juno waveguide bracket (plausible saddle bracket for X-band WR-112, palm size)",
    catalog_id="lockheed-juno-waveguide-mounting-brackets",
    material="Ti-6Al-4V (titanium alloy; grade not stated)", process="EBM in the original; LPBF here", grade="D",
    grade_reason="published: 'palm-size', titanium, eight brackets that attach the waveguide (S2, S3); the waveguide "
                 "plumbing is X band (S4), so the saddle is sized for the standard WR-112 guide (S5). The bracket's "
                 "own shape is not published, so everything else is plausible.",
    sources=S, dims=d,
    plausible=["the whole shape: base 80 x 52 x 4 mm, a saddle for WR-112, clamp lugs, gussets, lightening pockets, "
               "holes", "WR-112 itself (X band is stated; the guide size is the standard one for 7.2/8.4 GHz)"],
    pins_down=["titanium alloy, holds a rectangular waveguide, palm size (about 85 mm) (S2, S3); electron beam melted "
               "on an Arcam machine (S6)",
               "eight such brackets on Juno, per Lockheed Martin quoted in S2", "Juno's waveguide runs are X band "
               "(TWTAs, transfer switches and diplexers feeding five antennas; S4)"],
    still_guessed=["every dimension and the actual shape (the originals were topology-optimized for the printer)",
                   "the alloy grade, mass"],
    min_wall=wall, min_hole=d["clamp_screw"].value, section_axis="x", view=(1.2, -1.2, 0.9),
    role="Mounting bracket that holds a rectangular waveguide to Juno's structure; Juno's printed titanium brackets "
         "were among the first flown printed metal parts.",
    method="""
1. Size from 'palm-size' (80 mm). Juno's waveguide plumbing is X band (S4), so the guide is taken as WR-112
   (outer 31.75 x 15.88 mm), the standard size for 7.2/8.4 GHz (S5).
2. Base plate with four M5 holes and lightening pockets, a saddle block with a channel for the guide, clamp lugs
   with M3 holes, two gusset webs. All plausible.
""",
    section_suggestion="the base, lugs and lower saddle cut at 11 mm height (about 80 x 52 x 11 mm), full size on the T3 plate",
    print_note="""
The bracket is about 80 x 52 x 28 mm: wider than the T3 plate's usable 47 mm unless turned diagonally, and at 28 mm
tall above the 11 mm builds; the whole part fits only at about 0.4 scale. Full-size option: cut the bracket
at 11 mm height (base, lugs, the lower half of the saddle channel) to test the 2.5 mm walls, the M3 lug holes and the
channel. The original was electron-beam melted (Arcam), whose layer and feature size differ from FT-1's LPBF;
Ti-6Al-4V is not an FT-1 alloy yet, so use AlSi10Mg as a stand-in.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
