"""ASIPP (Institute of Plasma Physics, Chinese Academy of Sciences): a small-scale breeding-blanket mock-up printed in
LA-IPS, a low-activation 9Cr-1W-Ti RAFM steel strengthened by interphase precipitation that ASIPP designed for additive
manufacturing, for the water-cooled ceramic breeder (WCCB) blanket of CFETR and BEST (S1). Slide 28 of S1 shows the
CAD and the printed part: a box whose U-shaped first wall wraps the front and sides, with serpentine cooling channels
inside and a row of ports at the back; slide 27 shows large LA-IPS parts printed crack-free with substrate heating and
post-fusion heat treatment.
Grade D: S1 gives no dimension of the mock-up. The model is a stand-in with the slide's layout; every size is assumed.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "R&D Status in Manufacturing and Assembly of Tritium Breeding Blanket Component (IAEA Technical "
           "Meeting on Tritium Breeding Blankets and Associated Neutronics, 2025, abstract and slides)",
           "Institute of Plasma Physics, Chinese Academy of Sciences (ASIPP)", "2025",
           "https://conferences.iaea.org/event/406/contributions/37069/", "abstract and slides, cited only",
           "an additive manufacturing route for blanket modules (integrated forming of steel parts, then W coating); "
           "LA-IPS steel designed for AM, with tensile, creep and He-irradiation data; large LA-IPS parts printed "
           "crack-free with substrate heating and post-fusion heat treatment; a small-scale mock-up printed with the "
           "optimized process (slide 28); an L-PBF machine (2 x 2 x 2.5 m) for large blanket RAFM parts and EB-PBF for "
           "W coating; WCCB coolant water at 15.5 MPa, 285/325 C; 2 mm W armor"),
]
d = {
    "width": Dim(120.0, "est.: mock-up width (not published)", "+-60"),
    "depth": Dim(110.0, "est.: front-to-back depth (not published)", "+-60"),
    "height": Dim(100.0, "est.: height (not published)", "+-60"),
    "fw_t": Dim(20.0, "est.: U-shaped first-wall thickness", "+-8"),
    "back_t": Dim(20.0, "est.: back plate with the channel ports", "+-8"),
    "floor_t": Dim(20.0, "est.: floor under the breeder cavity", "+-8"),
    "corner_r": Dim(25.0, "est.: outer radius where the first wall turns from front to side (slide 28 of S1)", "+-10"),
    "chan": Dim(8.0, "est.: square cooling channel (S1 says the blanket's channels are square; size not given)", "+-4"),
    "chan_in": Dim(6.0, "est.: steel between a channel and the plasma-side face", "+-3"),
    "chan_z": Dim(30.0, "est.: height of the lowest of three channel loops (loops 20 mm apart)", "+-10"),
}
v = {k: x.value for k, x in d.items()}
W, D, H = v["width"], v["depth"], v["height"]
t, tb, tf, rc, c, ci = v["fw_t"], v["back_t"], v["floor_t"], v["corner_r"], v["chan"], v["chan_in"]

# plasma side at y = 0, back plate at y = D; the first wall's front corners are rounded
body = cq.Workplane("XY").box(W, D, H, centered=(True, False, False)).edges("|Z and <Y").fillet(rc)
cav = (cq.Workplane("XY").box(W - 2 * t, D - t - tb, H, centered=(True, False, False))
       .edges("|Z and <Y").fillet(5.0).translate((0, t, tf)))
body = body.cut(cav)


def outline(o, z0, h):
    """The body's outline inset by o, run past the back face so a band between two insets is a U open at the back."""
    return (cq.Workplane("XY").box(W - 2 * o, D + 20 - o, h, centered=(True, False, False))
            .edges("|Z and <Y").fillet(max(rc - o, 0.5)).translate((0, o, z0)))


for k in range(3):
    z0 = v["chan_z"] + 20 * k
    band = outline(ci, z0, c).cut(outline(ci + c, z0 - 1, c + 2))
    body = body.cut(band)

part = Part(
    slug="asipp-am-la-ips-rafm-blanket-first-wall-mockup",
    name="ASIPP small-scale breeding-blanket mock-up printed in LA-IPS low-activation steel, U-shaped first wall with "
         "cooling channels (stand-in)",
    catalog_id="asipp-am-la-ips-rafm-blanket-first-wall-mockup", material="LA-IPS RAFM steel",
    process="Metal AM (process for the mock-up not stated; ASIPP lists L-PBF for blanket steel parts)", grade="D",
    grade_reason="S1 shows the mock-up's CAD and a photo of the printed part but gives no dimension; the model is a "
                 "stand-in with that layout and assumed sizes.",
    sources=S, dims=d,
    plausible=["a 120 x 110 x 100 mm box with a 20 mm U-shaped first wall and 25 mm outer corners",
               "three U-shaped loops of 8 mm square channel in the first wall, 6 mm under its face, open at the back",
               "an 80 x 70 mm breeder cavity, open at the top, over a 20 mm floor"],
    pins_down=["a small-scale blanket mock-up printed in LA-IPS low-activation RAFM steel by ASIPP (S1, slide 28)",
               "its layout: a box with a first wall wrapping the front and sides, serpentine cooling channels inside, "
               "and ports at the back (S1, slide 28)",
               "large LA-IPS parts printed crack-free with substrate heating and post-fusion heat treatment (S1, slide 27)",
               "the WCCB blanket's coolant (water at 15.5 MPa, 285/325 C) and 2 mm tungsten armor (S1)"],
    still_guessed=["every dimension", "the channels' number, shape, size and routing (the CAD shows serpentines)",
                   "whether the mock-up carries a tungsten layer or any test"],
    min_wall=ci, min_hole=c, section_axis="x", section_at=0.0,
    method="Stand-in after slide 28 of S1: a 120 x 110 x 100 mm box whose 20 mm first wall wraps the front and both "
           "sides with 25 mm outer corners, a 20 mm back plate and floor, and an 80 x 70 mm breeder cavity open at the "
           "top. Three U-shaped loops of 8 mm square channel run 6 mm under the first wall's face, 20 mm apart, and "
           "exit through the back plate as six ports. Every size is assumed.",
    print_note="About 120 x 110 x 100 mm, so it does not fit FT-1 whole. A full-size 11 mm slice of one first-wall "
               "corner is cut (print/): the 20 mm wall turning a 25 mm corner with one 8 mm channel opened as a groove "
               "by the cut. FT-1 would print it in 316L, not LA-IPS; the sizes are stand-ins.",
    section_suggestion="an 11 mm slice of one first-wall corner through a channel loop",
    role="First wall and box of a water-cooled breeding-blanket module: the plasma-facing wall carries the cooling "
         "channels, and the box holds the ceramic breeder and beryllide multiplier.",
    view=(1.2, -1.0, 0.9),
)
finish(part, cq.Workplane("XY").add(body.val()), HERE)
