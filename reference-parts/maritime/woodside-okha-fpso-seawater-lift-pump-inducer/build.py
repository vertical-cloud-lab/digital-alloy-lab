"""Super Duplex 2507 inducer for a seawater lift pump on Woodside's Okha FPSO, vanes laser-metal-deposited onto a
central hub (voestalpine High Performance Metals, reverse engineering by Geographe Australia), in service since May
2022. Grade C: no dimension is published; the outer diameter is scaled from a photo of the part held by a person
(head height as the reference), and the hub, bore, vane count, wrap and swept leading edge from the three
voestalpine photos. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "An impelling case: 3D printing on-demand parts for oil & gas", "voestalpine High Performance Metals", "2022",
           "https://www.voestalpine.com/highperformancemetals/en/blogposts/an-impelling-case-3d-printing-on-demand-parts-for-oil-gas/",
           "copyrighted, cited only",
           "Super Duplex 2507, hybrid LMD vanes on a hub, machined, balanced, NDT; photo 1: the finished inducer held by a "
           "person (diameter scaled from his head); photo 2: the as-printed inducer on the LMD machine (vane shape, swept "
           "leading edges); photo 3: the finished inducer in its case, seen from the inlet (four leading edges, hub, bore, keyway)"),
    Source("S2", "First Metal 3D Printed Product, Up and Running", "Woodside Energy", "2022-03-11",
           "https://www.woodside.com/media-centre/news-stories/story/first-metal-3d-printed-product-up-and-running",
           "copyrighted, cited only", "the inducer named as the next printed part, for the Okha FPSO"),
]
d = {
    "D": Dim(235.0, "S1 photo 1: inducer about 141 px across (900 px wide copy) against the holder's head, chin to crown about 130 px "
                    "taken as 230 mm (adult average), so 1.77 mm/px, less about 5 % for the part being nearer the camera", "+-15 %"),
    "Z": Dim(4, "S1 photo 3: four vane leading edges about 90 deg apart, seen from the inlet; four vanes also fit photos 1 and 2", "exact", unit="vanes"),
    "hub_d": Dim(85.0, "S1 photos 1 and 3: hub tube 0.35-0.37 of the tip diameter", "+-10 mm"),
    "bore_d": Dim(66.0, "S1 photos 1 and 3: bore 0.28 of the tip diameter, with a keyway", "+-8 mm"),
    "key_w": Dim(18.0, "standard: DIN 6885 parallel key for a 65 mm shaft (18 mm wide, hub groove 4.4 mm deep)", "+-2 mm"),
    "key_t": Dim(4.4, "standard: DIN 6885 hub groove depth for 18 x 11 key", "+-1 mm"),
    "hub_len": Dim(125.0, "S1 photo 1: hub about 0.5 of the tip diameter long, standing above the vane roots", "+-25 mm"),
    "vane_len": Dim(100.0, "S1 photos 1 and 2: vanes run most of the hub length at the root (est. 0.43 D)", "+-20 mm"),
    "wrap": Dim(120.0, "S1 photos 1-3: each vane wraps about a third of a turn (vanes overlap, solidity above 1)", "+-30", unit="deg"),
    "t_tip": Dim(6.0, "est.: machined vane tip, as thin as photo 1's edges look", "+-2 mm"),
    "le_r": Dim(65.0, "S1 photo 2: leading edges swept back, meeting the vane top about 0.3 of the vane height out from the hub", "+-15 mm"),
}
v = lambda k: float(d[k].value)
R, r_h, L_v = v("D") / 2, v("hub_d") / 2, v("vane_len")
lead = L_v * 360.0 / v("wrap")
beta_tip = math.atan2(lead, 2 * math.pi * R)
t_c = v("t_tip") / math.sin(beta_tip)  # circumferential width of the vane in a horizontal plane (constant)
z0 = 0.5 * (v("hub_len") - L_v) - 8.0  # vanes sit a little below the hub's mid-length (hub stands above them)


def vane(a0):
    wires = []
    n = 9
    for i in range(n):
        f = i / (n - 1)
        z = z0 + f * L_v
        r_out = R if f <= 0.5 else R - (R - v("le_r")) * ((f - 0.5) / 0.5) ** 1.5
        r_in = r_h - 3.0
        th = a0 + math.radians(v("wrap")) * f
        pts = [(r_in, -t_c / 2), (r_out, -t_c / 2), (r_out, t_c / 2), (r_in, t_c / 2)]
        pts = [cq.Vector(x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th), z) for x, y in pts]
        wires.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.makeLoft(wires, False)


hub = cq.Workplane("XY").circle(r_h).extrude(v("hub_len"))
vanes = [vane(2 * math.pi * k / int(v("Z"))) for k in range(int(v("Z")))]
body = hub
for vn in vanes:
    body = body.union(cq.Workplane("XY").add(vn))
bore = cq.Workplane("XY").workplane(offset=-1).circle(v("bore_d") / 2).extrude(v("hub_len") + 2)
key = cq.Workplane("XY").workplane(offset=-1).center(v("bore_d") / 2, 0).rect(2 * v("key_t"), v("key_w")).extrude(v("hub_len") + 2)
SHAPE = body.cut(bore).cut(key)
if not SHAPE.solids().vals():
    SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([hub.cut(bore).cut(key).val()] + vanes))

part = Part(
    slug="woodside-okha-fpso-seawater-lift-pump-inducer", sources=S, dims=d,
    name="Super Duplex 2507 inducer for a seawater lift pump, Woodside Okha FPSO (voestalpine LMD, Geographe reverse engineering)",
    catalog_id="woodside-okha-fpso-seawater-lift-pump-inducer",
    material="Super duplex 2507",
    process="laser metal deposition (powder DED) of the vanes onto a machined hub, heat treated, machined, balanced",
    grade="C",
    grade_reason="no dimension is published; the diameter is scaled from S1's photo of the part held by a person (head height), "
                 "and hub, bore, vane count, wrap and swept leading edges are proportioned from S1's three photos.",
    plausible=["helicoidal vanes of constant lead (a real inducer's lead often grows from inlet to outlet)",
               "keyway drawn to DIN 6885 for a 65 mm shaft", "vane thickness"],
    pins_down=["Super Duplex 2507 vanes deposited by LMD onto a hub of the same alloy, machined, balanced, NDT, in service since "
               "May 2022 (S1)", "four overlapping helical vanes with swept leading edges on a keyed hub tube (S1 photos)",
               "hand-held size, about 0.24 m across (S1 photo 1)"],
    still_guessed=["exact diameter (scaled from a head height)", "vane lead, thickness and length", "hub length"],
    min_wall=6.0, min_hole=66.0,
    section_axis="y", section_at=0.0, view=(1.0, -0.8, 0.9),
    role="Inlet inducer of a seawater lift pump on the Okha FPSO: it raises suction pressure ahead of the first impeller so the "
         "pump does not cavitate; Woodside's first printed rotating part in service (S1).",
    method="The hub is a tube; each vane is a loft of nine radial rectangles in horizontal planes, turned through the vane's "
           "wrap so the vane is a helicoid of constant lead (wrap 120 deg over 100 mm, a lead of 300 mm, 22 deg at the tip). "
           "The rectangles keep one circumferential width, so the vane's true thickness is 6 mm at the tip and about 12 mm at "
           "the hub. Above mid-height the rectangles stop short of the tip radius, which sweeps the leading edge back as in "
           "S1 photo 2. Scale: in S1 photo 1 (900 px wide copy) the holder's head measures about 130 px from chin to crown, "
           "taken as 230 mm, so 1.77 mm/px; the inducer spans about 141 px, 248 mm, reduced about 5 % because it is held in "
           "front of his body, giving 235 mm. Photo 3 gives hub and bore as 0.37 and 0.28 of the tip diameter; photo 1 gives "
           "0.36 and 0.28.",
    section_suggestion="the whole inducer at 0.2x fits D40 (47 mm across); a full-size 47 x 47 x 11 mm slice through one vane's "
                       "tip (6-8 mm thick) and the hub wall fits T3",
    print_note="At 235 mm across it is too big for FT-1 at full size. On FT-1: the whole inducer at about 0.15x on D40 tests the "
               "overlapping helical vanes as overhangs, or a full-size T3 slice of one vane from the hub out to the swept tip tests "
               "a thin super duplex edge, the feature that sets the inducer's suction performance.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
