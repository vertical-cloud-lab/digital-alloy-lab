"""Integrated 18-element Ku-band multibeam feed cluster printed in one LPBF build (aluminum alloy): spline-profile
horns, side-coupling OMTs and waveguide routing (Airbus Defence and Space demonstrator, EuCAP 2019). Reconstruction
for issue 430 (grade D: overall envelope, mass and element topology stated; the feed layout is a plausible 3 x 6
grid that the stated envelope fits). Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "How 3D-Printing Is Changing RF Front-End Design for Space Applications (Peverini, Lumia, Addamo, "
           "Virone, Fonseca)", "IEEE Journal of Microwaves 3(2)", "2023",
           "https://doi.org/10.1109/JMW.2023.3250343",
           "CC BY 4.0 article text; its Fig. 18 is credited (c) 2019 Airbus Defence and Space, so not reused (cited only)",
           "Sec. IV-C and Fig. 18 (page text read through the lab network 2026-12-13): eighteen Ku-band Tx/Rx feed "
           "chains, each a spline-profile horn, a side-coupling OMT and waveguide routing to the test interface, one "
           "LPBF aluminum-alloy part; 191 mm x 392 mm x 305 mm; about 2270 g, almost 90 % lighter than machining; "
           "40-beam European coverage from a three-reflector single-feed-per-beam antenna"),
    Source("S2", "Ku-band SFB-cluster manufactured by additive manufacturing techniques (Kilian et al.)",
           "Proc. 13th European Conference on Antennas and Propagation (EuCAP 2019), Airbus Defence and Space",
           "2019", "https://ieeexplore.ieee.org/search/searchresult.jsp?queryText=Ku-band%20SFB-cluster%20manufactured%20by%20additive%20manufacturing%20techniques",
           "copyrighted, cited only (S1 ref. [82]; original not retrieved)",
           "original report of the cluster (S1 ref. [82]); URL is an IEEE Xplore title search"),
    Source("S3", "Multiple spot beam reflector antenna for high throughput satellites using additive manufacturing "
           "technology (Sommer et al.)", "Proc. EuCAP 2019, Airbus Defence and Space", "2019",
           "https://ieeexplore.ieee.org/search/searchresult.jsp?queryText=Multiple%20spot%20beam%20reflector%20antenna%20for%20high%20throughput%20satellites%20using%20additive%20manufacturing%20technology",
           "copyrighted, cited only (S1 ref. [81]; original not retrieved)",
           "the antenna the cluster serves (S1 ref. [81]); URL is an IEEE Xplore title search"),
    Source("S4", "Ku-band sidearm orthomode transducer manufactured by additive layer manufacturing (Szymkiewicz, "
           "Konkel, Hartwanger, Schneider)", "EuCAP 2016, Airbus Defence and Space", "2016",
           "https://doi.org/10.1109/EuCAP.2016.7481434", "copyrighted, cited only",
           "the same group's printed Ku-band side-arm OMT, the OMT type drawn here (topology only)"),
    Source("S5", "Additive manufacturing of RF components for multiple beam antennas (abstract, ESA 5B.121 ADMAC)",
           "Airbus Defence and Space at an ESA/ESTEC workshop (indico)", "2018-10",
           "https://indico.esa.int/event/236/contributions/2237/", "copyrighted, cited only",
           "context: single-feed-per-beam horn clusters for VHTS; Airbus designed, printed and measured feed chains "
           "including network and horn under ESA's ADMAC activity"),
]
d = {
    "env_w": Dim(191.0, "S1 (stated envelope)", "+-1"),
    "env_l": Dim(392.0, "S1 (stated envelope)", "+-1"),
    "env_h": Dim(305.0, "S1 (stated envelope)", "+-1"),
    "mass": Dim(2270.0, "S1 (stated, about)", "+-5 %", unit="g"),
    "grid": Dim(18, "plausible: 3 x 6 grid; at a 63.7 mm pitch it fills the stated 191 x 392 mm face exactly "
                    "(191/3 = 63.7, 392/6 = 65.3)", "unknown", unit="count"),
    "pitch_x": Dim(65.3, "derived: 392 mm / 6", "+-2"),
    "pitch_y": Dim(63.7, "derived: 191 mm / 3", "+-2"),
    "horn_aperture": Dim(58.0, "est.: aperture inner diameter just inside the pitch (about 2.2 wavelengths at 11.7 GHz)",
                         "+-5"),
    "horn_len": Dim(130.0, "est.: spline-profile horn length (S1 states the profile type, not its size)", "+-30"),
    "spline_a": Dim(0.75, "est.: weight of the sine-squared term in the spline profile r(u) = Rt + (Ra - Rt) * "
                          "((1 - a) u + a sin^2(pi u / 2)); gives the S-shaped flare typical of spline horns",
                    "unknown", unit="-"),
    "throat_dia": Dim(18.0, "est.: circular waveguide carrying the Ku-band TE11 mode (cutoff 9.8 GHz)", "+-1.5"),
    "omt_len": Dim(60.0, "est.: side-coupled OMT section", "+-15"),
    "wg_a": Dim(19.05, "standard WR-75 (10-15 GHz), chosen from the band", "+-0"),
    "wg_b": Dim(9.525, "standard WR-75", "+-0"),
    "wall": Dim(1.0, "est.: printed aluminum waveguide wall, set so the model's mass comes near the stated 2,270 g", "+-0.5"),
    "plate_t": Dim(2.0, "est.: aperture and back plates", "+-1"),
}
W, Lx, H = d["env_w"].value, d["env_l"].value, d["env_h"].value
px, py = d["pitch_x"].value, d["pitch_y"].value
t = d["wall"].value
pt = d["plate_t"].value
Ra, Rt = d["horn_aperture"].value / 2, d["throat_dia"].value / 2
Lh, Lo = d["horn_len"].value, d["omt_len"].value
a, b = d["wg_a"].value, d["wg_b"].value

# one feed element at the origin, aperture at z = 0, pointing +z; built as outer solid minus inner channels
z_th = -Lh
z_omt = z_th - Lo
z_back = -H + pt
A_sp = d["spline_a"].value


def r_spline(u):  # u = 0 at the throat, 1 at the aperture
    return Rt + (Ra - Rt) * ((1 - A_sp) * u + A_sp * math.sin(math.pi * u / 2) ** 2)


us = [i / 14 for i in range(15)]
prof = [(r_spline(u), z_th + u * Lh) for u in us]  # throat (z_th) to aperture (0)
horn_o = (cq.Workplane("XZ").polyline([(0, z_th)] + [(r + t, z) for r, z in prof] + [(0, 0)]).close()
          .revolve(360, (0, 0, 0), (0, 1, 0)))
horn_i = (cq.Workplane("XZ").polyline([(0, z_th)] + prof + [(Ra, 1), (0, 1)]).close()
          .revolve(360, (0, 0, 0), (0, 1, 0)))
omt_o = cq.Workplane("XY").workplane(offset=z_omt).circle(Rt + t).extrude(Lo + 0.5)
omt_i = cq.Workplane("XY").workplane(offset=z_omt + t).circle(Rt).extrude(Lo + 1)
z_arm = z_th - Lo * 0.45
arm_o = cq.Workplane("YZ").workplane(offset=0).center(0, z_arm).rect(b + 2 * t, a + 2 * t).extrude(px / 2 - 1)
arm_i = cq.Workplane("YZ").workplane(offset=0).center(0, z_arm).rect(b, a).extrude(px / 2 + 1)
# straight-down rectangular guide from the OMT end (second polarization) to the back plate, and from the arm end
g1_o = cq.Workplane("XY").workplane(offset=z_back).rect(a + 2 * t, b + 2 * t).extrude(z_omt - z_back + t)
g1_i = cq.Workplane("XY").workplane(offset=z_back - 1).rect(a, b).extrude(z_omt - z_back + t + 1.5)
xg = px / 2 - 1 - (b + 2 * t) / 2
g2_o = cq.Workplane("XY").workplane(offset=z_back).center(xg, 0).rect(b + 2 * t, a + 2 * t).extrude(z_arm - z_back + a / 2 + t)
g2_i = cq.Workplane("XY").workplane(offset=z_back - 1).center(xg, 0).rect(b, a).extrude(z_arm - z_back + a / 2 + 1)
elem = horn_o.union(omt_o).union(arm_o).union(g1_o).union(g2_o)
elem = elem.cut(horn_i).cut(omt_i).cut(arm_i).cut(g1_i).cut(g2_i)

xs = [-Lx / 2 + px / 2 + i * px for i in range(6)]
ys = [-W / 2 + py / 2 + j * py for j in range(3)]
front = cq.Workplane("XY").box(Lx, W, pt).translate((0, 0, -pt / 2))
front = front.cut(cq.Workplane("XY").workplane(offset=-pt - 1).pushPoints([(x, y) for x in xs for y in ys])
                  .circle(Ra).extrude(pt + 2))
back = cq.Workplane("XY").box(Lx, W, pt).translate((0, 0, -H + pt / 2))
cluster = front.union(back)
for x in xs:
    for y in ys:
        cluster = cluster.union(elem.translate((x, y, 0)))
# open the waveguide ports through the back plate
ports = [(x, y) for x in xs for y in ys]
cluster = cluster.cut(cq.Workplane("XY").workplane(offset=-H - 1).pushPoints(ports).rect(a, b).extrude(pt + 2))
cluster = cluster.cut(cq.Workplane("XY").workplane(offset=-H - 1).pushPoints([(x + xg, y) for x, y in ports])
                      .rect(b, a).extrude(pt + 2))
# four corner posts tie the plates (plausible)
posts = (cq.Workplane("XY").workplane(offset=-H + pt).pushPoints([(sx * (Lx / 2 - 6), sy * (W / 2 - 6))
                                                                  for sx in (-1, 1) for sy in (-1, 1)])
         .rect(6, 6).extrude(H - 2 * pt))
cluster = cluster.union(posts)

part = Part(
    slug="lpbf-18-element-ku-band-feed-cluster",
    name="Integrated 18-element Ku-band multibeam feed cluster (spline horns, side-coupling OMTs, routing) in one LPBF build",
    catalog_id="lpbf-18-element-ku-band-feed-cluster",
    material="AlSi10Mg",
    process="LPBF",
    grade="D",
    grade_reason="stated (S1): the envelope 191 x 392 x 305 mm, the mass (about 2270 g), the element count (18) and "
                 "each element's topology (spline-profile horn, side-coupling OMT, waveguide routing). Estimated: the "
                 "layout (an 18-feed 3 x 6 grid fills the stated face exactly), horn size and profile, OMT and routing "
                 "geometry. The photo (S1 Fig. 18(a), (c) Airbus DS) was not available to scale from, so grade D.",
    sources=S,
    dims=d,
    plausible=["3 x 6 grid", "spline horns 58 mm across and 130 mm long with an S-shaped profile (the type is "
               "stated, the size and profile are not)", "side-coupled OMTs with one side arm and one in-line port each "
               "(type stated, geometry not)", "straight WR-75 routing to a back plate", "corner posts"],
    pins_down=["envelope 191 x 392 x 305 mm and about 2270 g, almost 90 % lighter than a machined equivalent (S1)",
               "18 Ku-band Tx/Rx feed chains, each a spline-profile horn, a side-coupling OMT and waveguide routing to "
               "the measurement interface, printed as one LPBF part in an aluminum alloy (S1, citing S2 and S3)",
               "18 elements were printed because that size fits the printer's build volume; the antenna it demonstrates "
               "is a 40-beam European coverage from a three-reflector single-feed-per-beam antenna (S1)",
               "a 3 x 6 grid at 65.3 x 63.7 mm pitch matches the 392 x 191 mm face"],
    still_guessed=["the real feed arrangement (could be hexagonal or staggered)", "horn type and size", "OMT type, the "
                   "routing paths and port positions", "wall thickness"],
    min_wall=t,
    min_hole=d["wg_b"].value,
    section_axis="y",
    view=(1.0, -1.6, 0.9),
    role="Feed cluster demonstrator (Airbus Defence and Space, EuCAP 2019) for a single-feed-per-beam multibeam "
         "antenna: a 40-beam European Ku-band coverage from three reflectors (S1). Each of the 18 spline horns "
         "illuminates its reflector to form one spot beam, its side-coupling orthomode transducer separates Tx and Rx "
         "polarizations, and the waveguide routing brings the ports to the test interface; printing all of it as "
         "one aluminum part removes flanges and bolts and cuts mass by almost 90 % (S1).",
    method="""
1. Envelope, mass, element count and element topology from S1's text (read through the lab network on 2026-12-13;
   its Fig. 18(a) photo is (c) 2019 Airbus DS and its sources S2 and S3 are paywalled EuCAP papers, none retrieved).
2. 18 feeds on a 3 x 6 grid fill the 191 x 392 mm face at 63.7 x 65.3 mm pitch, so that layout is drawn; spline
   horns (type from S1) with an S-shaped sine-squared profile, apertures 58 mm, length 130 mm, 18 mm circular throats
   (TE11 cutoff 9.8 GHz).
3. WR-75 (from the band) side-coupled OMTs and straight routing to a back plate; 1.0 mm walls and 2 mm plates,
   chosen so the model weighs close to the stated 2,270 g in AlSi10Mg. All plausible.
""",
    section_suggestion="one horn's throat-to-OMT junction (about 40 mm tall, 25 mm across) cut 11 mm tall on the T3 "
                       "plate, or a 60 mm WR-75 bend",
    print_note="""
At 392 x 305 x 191 mm the cluster is about 0.04x on FT-1, which is meaningless for RF. Print full-size RF details:
a WR-75 straight or bend section (22 x 12.5 mm outside) on the T3 plate lying flat, or an OMT junction cut to 11 mm,
to check internal surface roughness and the 1.0 mm walls. AlSi10Mg is FT-1-compatible.
""",
)

if __name__ == "__main__":
    finish(part, cluster, HERE, tol=0.08, angtol=0.2)
