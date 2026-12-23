"""Eaton vane-pump cartridge port and pressure plate P/N 859339, redesigned for laser powder bed fusion in AlSi10Mg
(EOS M400-4), HIPed and heat treated, its face cold-spray coated with tungsten carbide (VRC Gen 3) and machined, then
low-cycle-fatigue tested to 141,246 cycles of 0 to 2,000 psid without a crack, under the GVSC-sponsored AM of
Critical Components Phase II project (NCMS, final report Nov 2024, Distribution A).
Reconstruction for issue 575 from the report's CAD side views (Figures 60 and 61) and its photos of the machined
face (Figures 62 and 63). The report gives no dimension and no figure carries a scale, so every proportion is read
from the figures and the absolute size is an estimate (grade D). Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive Manufacturing of Critical Components - Phase II, Final Report (NCMS Project No. 142094, "
           "Cooperative Agreement HQ0034-20-2-0007, CTMA Program), Distribution Statement A, OPSEC#9316",
           "National Center for Manufacturing Sciences, for US Army DEVCOM Ground Vehicle Systems Center", "2024-11",
           "https://ncms.org/wp-content/uploads/2025/08/142094-AM-of-Critical-Components-II-Final-Report-OPSEC9316.pdf",
           "copyrighted (NCMS; Distribution A, approved for public release), cited only",
           "section 3.4 (pp. 70-73): Figure 60 (CAD side view of the additive design: a stepped plate with a top "
           "hub, grooves and a band of 'teardrop' radial cores, '45 deg build angles'), Figure 61 (additive vs "
           "wrought side views; the wrought part has oblong radial ports), Figures 62-63 (the face in machining: "
           "bore, two pairs of arc-shaped kidney slots, two small holes near the rim, a round spot face), Figure "
           "65 (FPI of the high-stress pocket); Table 24 and the text for the process, coating and LCF results"),
]
d = {
    "od": Dim(180.0, "est.: no dimension is published and no figure carries a scale. S1 Figure 62's lathe-jaw cap "
                     "screw reads about 1/13.6 of the plate (about 175-245 mm for the M8-M12 screws of a 6-10 in "
                     "chuck); mid-size vane-pump cartridge plates are about 100-170 mm; 180 mm is taken between",
              "+-30 %", note="sets the scale of everything else, which is read from the figures as a fraction of "
                             "the outside diameter"),
    "body_h": Dim(0.339, "S1 Figure 61 (additive, left): body height without the hub, 161 of 475 px", "+-0.02",
                  unit="x od"),
    "hub_d": Dim(0.50, "S1 Figure 61: hub diameter, 238 of 475 px", "+-0.03", unit="x od"),
    "hub_h": Dim(0.097, "S1 Figure 61: hub height, 46 of 475 px", "+-0.01", unit="x od"),
    "upper_d": Dim(0.92, "S1 Figure 61: the body above the port band is narrower, 437 of 475 px, with two grooves",
                   "+-0.02", unit="x od"),
    "band_z": Dim(0.089, "S1 Figure 61: the full-diameter port band runs from 0.089 to 0.207 of the diameter above "
                         "the face, over a groove and a bottom land", "+-0.01", unit="x od"),
    "band_h": Dim(0.118, "S1 Figure 61: port band height, 56 of 475 px", "+-0.01", unit="x od"),
    "port_w": Dim(0.108, "S1 Figure 61: teardrop port width, about 51 px corrected for the cylinder's curvature",
                  "+-0.015", unit="x od"),
    "port_h": Dim(0.084, "S1 Figure 61: teardrop port height, 40 px; pointed top, so the core builds without supports "
                         "(S1 text: 'teardrop core shape', '45 deg build angles')", "+-0.012", unit="x od"),
    "port_n": Dim(16, "S1 Figure 61: seven ports on the visible half, about 22 deg apart once the projection is "
                      "undone", "+-2", unit="ports"),
    "port_r_in": Dim(0.25, "est.: the cores run in from the rim to the outer kidney slots (their inner ends are not "
                           "shown)", "+-0.05", unit="x od"),
    "bore_d": Dim(0.215, "S1 Figure 63: shaft bore about 215 of 1000 px across the face", "+-0.02", unit="x od"),
    "kid_out_r": Dim(0.245, "S1 Figure 63: mid radius of the two large (outer) kidney slots", "+-0.02",
                     unit="x od"),
    "kid_in_r": Dim(0.175, "S1 Figure 63: mid radius of the two inner arc slots (undervane feed, est.)", "+-0.02",
                    unit="x od"),
    "kid_w": Dim(0.035, "S1 Figure 63: slot width", "+-0.01", unit="x od"),
    "kid_depth": Dim(0.16, "est.: the outer slots run up into the radial cores; the inner ones are shallow "
                           "(0.06 x od)", "+-0.05", unit="x od"),
    "spot_d": Dim(0.22, "S1 Figure 63: round spot face at the bottom of the face, 0.29 of the diameter off center, "
                        "where the slots end", "+-0.03", unit="x od"),
    "dowel_d": Dim(0.03, "S1 Figure 63: two small holes near the rim, about 164 deg apart (146 and -18 deg)", "+-0.01",
                   unit="x od"),
}
v = lambda k: float(d[k].value)
OD = v("od")
f = lambda k: v(k) * OD  # a figure ratio in mm
R = OD / 2

# 1. revolved outer profile (r, z), face down at z = 0, hub on top
zb, zt = f("band_z"), f("band_z") + f("band_h")
H, ru = f("body_h"), f("upper_d") / 2
g = 0.01 * OD  # groove depth (radial), est.
prof = [(0, 0), (R, 0), (R, 0.059 * OD), (R - 0.0125 * OD, 0.059 * OD), (R - 0.0125 * OD, zb), (R, zb), (R, zt),
        (ru - g, zt), (ru - g, 0.255 * OD), (ru, 0.255 * OD), (ru, 0.276 * OD), (ru - g, 0.276 * OD),
        (ru - g, 0.312 * OD), (ru, 0.312 * OD), (ru, H), (f("hub_d") / 2, H), (f("hub_d") / 2, H + f("hub_h")),
        (0, H + f("hub_h"))]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
Htot = H + f("hub_h")

# 2. shaft bore
body = body.cut(cq.Workplane("XY").circle(f("bore_d") / 2).extrude(Htot + 2).translate((0, 0, -1)))


# 3. kidney slots in the face: annular sectors with round ends, cut up from z = 0
def arc_slot(rm, w, a0, a1, depth):
    a0r, a1r, amr = math.radians(a0), math.radians(a1), math.radians((a0 + a1) / 2)
    ro, ri = rm + w / 2, rm - w / 2
    p = lambda r, a: (r * math.cos(a), r * math.sin(a))
    s = (cq.Workplane("XY").moveTo(*p(ro, a0r)).threePointArc(p(ro, amr), p(ro, a1r)).lineTo(*p(ri, a1r))
         .threePointArc(p(ri, amr), p(ri, a0r)).close().extrude(depth))
    for a in (a0r, a1r):
        s = s.union(cq.Workplane("XY").center(*p(rm, a)).circle(w / 2).extrude(depth))
    return s.translate((0, 0, -1))


kd = f("kid_depth") + 1
for a0, a1 in ((-85.0, 64.0), (92.0, 244.0)):  # outer pair, S1 Figure 63 (+-15 deg)
    body = body.cut(arc_slot(f("kid_out_r"), f("kid_w"), a0, a1, kd))
for a0, a1 in ((-70.0, 45.0), (100.0, 230.0)):  # inner pair, S1 Figure 63 (+-20 deg)
    body = body.cut(arc_slot(f("kid_in_r"), f("kid_w"), a0, a1, 0.06 * OD + 1))

# 4. round spot face where the slots end (6 o'clock), with a center hole
sx, sy = 0.0, -0.29 * OD
body = body.cut(cq.Workplane("XY").center(sx, sy).circle(f("spot_d") / 2).extrude(0.02 * OD + 1).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").center(sx, sy).circle(0.04 * OD).extrude(0.12 * OD + 1).translate((0, 0, -1)))

# 5. two small holes near the rim
for a in (146.0, -18.0):
    x, y = 0.44 * OD * math.cos(math.radians(a)), 0.44 * OD * math.sin(math.radians(a))
    body = body.cut(cq.Workplane("XY").center(x, y).circle(f("dowel_d") / 2).extrude(0.05 * OD + 1)
                    .translate((0, 0, -1)))

# 6. teardrop radial cores through the port band: rounded triangle, point up, from the rim in to port_r_in
pw, ph = f("port_w"), f("port_h")
rcn = 0.22 * pw  # corner rounding, est. from the figure
zc = zb + f("band_h") / 2
tri = [(-(pw / 2 - rcn), -ph / 2 + rcn), (pw / 2 - rcn, -ph / 2 + rcn), (0, ph / 2 - 1.35 * rcn)]
r_in = f("port_r_in")
cores = None
n = int(d["port_n"].value)
for i in range(n):
    ang = 360.0 / n * i  # one core on each side of the section plane (y = 0)
    c = (cq.Workplane("YZ").polyline(tri).close().offset2D(rcn).extrude(R + 2 - r_in)
         .translate((r_in, 0, zc)).rotate((0, 0, 0), (0, 0, 1), ang))
    cores = c if cores is None else cores.union(c)
body = body.cut(cores)

part = Part(
    slug="eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339",
    name="Eaton vane-pump cartridge port and pressure plate P/N 859339, LPBF AlSi10Mg with a cold-sprayed WC face "
         "(GVSC AMoCC Phase II)",
    catalog_id="eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339", material="AlSi10Mg",
    process="LPBF (EOS M400-4), HIP and heat treatment, cold-sprayed WC face (VRC Gen 3), machined",
    grade="D",
    grade_reason="the report (S1) gives the shape but no size: the layout and every proportion are read from its CAD "
                 "side views of the additive design (Figures 60-61) and its photos of the machined face (Figures "
                 "62-63), but no dimension is stated, P/N 859339 has no public listing, and no figure carries a "
                 "known scale. The outside diameter, 180 mm, is an estimate (+-30 %) from the lathe-jaw cap screw "
                 "in Figure 62 and the size of mid-size vane-pump cartridge plates. Grade C if a size turns up.",
    sources=S, dims=d,
    plausible=["the absolute size", "where the radial cores end and how they meet the kidney slots (hidden in every "
               "figure)", "the kidney slots' angular extents (+-15-20 deg) and depths", "the spot face and its "
               "hole", "plain round hub (Figure 61 shows it faceted, perhaps flats)", "the 0.5 mm WC coating is not "
               "modeled"],
    pins_down=["a round plate with a central bore, a smaller hub on its back and a band of teardrop-section radial "
               "cores between grooves on its rim (S1 Figures 60-61)", "teardrop cores and 45 deg angles so it builds "
               "without supports (S1 text)", "two outer and two inner arc slots, two small holes near the rim and a "
               "round spot face on the pressure face (S1 Figure 63)", "AlSi10Mg on an EOS M400-4, HIP and heat "
               "treatment to Eaton's qualified processes, VRC WC02 cold-spray coating on the face (S1)",
               "LCF: 141,246 cycles of 0 to 2,000 psid (minimum) to Eaton spec 02-2771, no crack, FPI clean at 80,479 "
               "and 141,246 cycles (S1 Table 24)"],
    still_guessed=["the size (+-30 %)", "the internal passages", "the back face's pockets (Figure 65 shows a pocket "
                   "with two holes and a slot at the high-stress location, not placed here)"],
    min_wall=0.012 * OD, min_hole=f("dowel_d"), section_axis="y", view=(1.0, -1.2, -0.9),
    role="Port and pressure plate of an Eaton vane-pump cartridge: it routes the inlet and discharge flow to and from "
         "the rotor and vanes and carries the pumping pressure (S1). Redesigned for LPBF in AlSi10Mg with "
         "self-supporting teardrop cores, coated with cold-sprayed tungsten carbide on its wear face and fatigue "
         "tested at Eaton under the Army GVSC-sponsored AM of Critical Components program; the report names no "
         "vehicle (S1).",
    method="""
1. S1 section 3.4 gives the part, its role, process, coating and test, but no dimension; P/N 859339 has no public
   listing.
2. The CAD side view of the additive design (S1 Figure 61, left; Figure 60 is a closer crop) gives the profile as
   fractions of the outside diameter: a body 0.34 of the diameter tall, a hub half the diameter across and 0.1 tall,
   a narrower upper body with two grooves, a full-diameter band 0.12 tall carrying the teardrop cores, a groove
   and a bottom land. About seven cores show on the visible half, so 16 around.
3. The photo of the machined face (S1 Figure 63) gives the bore (0.215 of the diameter), two large outer kidney
   slots, two inner arc slots, two small holes near the rim and a round spot face where the slots end. The angles
   are read off the photo, which is oblique (+-15-20 deg).
4. The outside diameter, 180 mm, is an estimate: the lathe-jaw cap screw in Figure 62 suggests about 175-245 mm,
   and mid-size vane-pump plates are about 100-170 mm.
5. The cores run in from the rim to the outer slots' radius, so the discharge path reads in the section; their
   true inner ends are hidden in every figure.
""",
    section_suggestion="a full-size 47 x 106 x 11 mm strip of the pressure face from the bore to the rim (both slot "
                       "rings, the spot face), on the T3 plate; the whole plate fits at about 0.2x",
    print_note="""
At about 180 mm across and 78 mm tall (an estimated size) the plate fits FT-1 whole only at about 0.2x. A full-size
11 mm strip of the pressure face, from the bore out to the rim through the spot face, fits the T3 plate (47 x 106
mm): it keeps the kidney slots and the rim, which is what the WC coating and the machining work on. The teardrop
cores need a piece at least 19 mm tall, so print them at about 0.6x on the T3 plate (axis vertical, points up,
as the real part was built). AlSi10Mg is FT-1's own alloy, the one the real plate was printed in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
