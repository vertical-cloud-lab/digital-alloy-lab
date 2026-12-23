"""Intuitive Machines Nova-C (IM-1 'Odysseus') VR900 main engine: the EBAM-built 'upper section of the main engine
nozzle' (Sciaky, refractory alloy). Sciaky's photo of the three parts shows what that section is: a flanged,
radiation-cooled chamber, its throat and the start of the expansion. Reconstruction for issue 430, grade D:
proportions read off two press photos; the absolute size rests on a throat estimated from the engine's 900 lbf
thrust class and an assumed chamber pressure. Every number is a Dim with its source; run with the CadQuery env:
python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

LBF = 4.448222
S = [
    Source("S1", "Metal Engine Nozzle 3D Printed for Intuitive Machines' Lunar Mission (M. Kremenetsky)", "3DPrint.com",
           "2024-06-12", "https://3dprint.com/310466/metal-engine-nozzle-3d-printed-for-intuitive-machines-lunar-mission/",
           "copyrighted, cited only (photos courtesy of Sciaky and of Intuitive Machines; not reused)",
           "text: three engine nozzles by Sciaky EBAM, two for hot-fire testing, in 'an expensive, difficult to "
           "deposit refractory alloy'. Photo 1 (Sciaky): the three parts standing on a table, flange up; photo 2 "
           "(Intuitive Machines): the engine hot-firing on a test stand. Proportions read off both (page read through "
           "the lab network, 2026-12-13)"),
    Source("S2", "Intuitive Machines Lands on the Moon Using Sciaky EBAM-Made Part (press release)", "Sciaky",
           "2024-02", "https://sciaky.com/news/press-releases/ebam-part-lands-on-moon-with-intuitive-machines",
           "copyrighted, cited only (search summary)",
           "upper section of the main engine nozzle in a refractory alloy, built in about 16 h by EBAM; two more "
           "sections for hot-fire testing; met expectations in flight"),
    Source("S3", "Intuitive Machines' Moon lander Odysseus reaches lunar orbit", "Spaceflight Now", "2024-02",
           "https://spaceflightnow.com/?p=65438", "copyrighted, cited only (search summary)",
           "VR900: a 900 lbf thrust class LOX/liquid-methane engine; 408 s lunar orbit insertion burn"),
]
d = {
    "thrust": Dim(900 * LBF, "S3 (900 lbf thrust class, stated as a class, not a measured value)", "+-15 %",
                  unit="N"),
    "chamber_pressure": Dim(1.2, "est.: pressure-fed LOX/methane lander engine (about 175 psia)", "+-40 %",
                            unit="MPa"),
    "thrust_coeff": Dim(1.80, "est.: vacuum Cf of LOX/methane for the flight nozzle", "+-0.1", unit="-"),
    "throat_dia": Dim(0.0, "derived: At = F / (Cf Pc) (estimate; sets the absolute scale)", "+-25 %"),
    "wall": Dim(3.0, "est.: machined EBAM refractory chamber wall", "+-1.5"),
    # proportions, as ratios of the chamber's outer diameter Dc, measured on S1 photo 1 (left part, 105 px wide;
    # camera about 15 deg above the parts, so lengths are foreshortened by under 4 %)
    "throat_od_ratio": Dim(46 / 105, "S1 photo 1: throat outside 46 px vs chamber 105 px", "+-12 %", unit="x Dc"),
    "flange_ratio": Dim(155 / 105, "S1 photo 1: top flange 155 px across", "+-5 %", unit="x Dc"),
    "flange_t_ratio": Dim(11 / 105, "S1 photo 1: flange rim about 11 px thick", "+-30 %", unit="x Dc"),
    "chamber_len_ratio": Dim(255 / 105, "S1 photo 1: straight chamber 255 px from the flange to the start of the "
                                        "convergence (S1 photo 2 reads 2.8 including the injector end)", "+-15 %",
                             unit="x Dc"),
    "conv_len_ratio": Dim(38 / 105, "S1 photo 1: convergence 38 px long", "+-25 %", unit="x Dc"),
    "div_len_ratio": Dim(60 / 95, "S1 photo 2: expansion cone 60 px long vs chamber 95 px", "+-20 %", unit="x Dc"),
    "exit_od_ratio": Dim(140 / 95, "S1 photo 2: exit rim 140 px across vs chamber 95 px", "+-10 %", unit="x Dc"),
    "exit_flange_w": Dim(8.0, "plausible: joint to the lower nozzle section (S2 calls this the upper section); "
                              "S1 photo 1 shows a large rough as-built ring there, machined away in photo 2",
                         "unknown"),
    "exit_flange_t": Dim(5.0, "plausible", "unknown"),
    "top_bolts": Dim(24, "plausible", "unknown", unit="count"),
    "bot_bolts": Dim(24, "plausible", "unknown", unit="count"),
    "bolt_hole": Dim(5.5, "plausible: M5 clearance", "unknown"),
}
At = d["thrust"].value / (d["thrust_coeff"].value * d["chamber_pressure"].value)
dt = math.sqrt(4 * At / math.pi)
d["throat_dia"].value = round(dt, 1)
t = d["wall"].value
Dc = (dt + 2 * t) / d["throat_od_ratio"].value  # chamber outside diameter
d["chamber_od"] = Dim(round(Dc, 1), "derived: throat outside diameter (dt + 2 wall) / throat_od_ratio", "+-30 %")
Rc_i = Dc / 2 - t
rt = dt / 2
re_o = d["exit_od_ratio"].value * Dc / 2
re_i = re_o - t
Lc = d["chamber_len_ratio"].value * Dc
Lv = d["conv_len_ratio"].value * Dc
Ld = d["div_len_ratio"].value * Dc
Ft = d["flange_t_ratio"].value * Dc
Fr = d["flange_ratio"].value * Dc / 2

# inner contour, z down from the top flange face (z = 0) to the exit (z = -H)
pts = [(Rc_i, 0.0), (Rc_i, -Lc)]
for i in range(1, 11):  # convergence: cosine blend from the chamber to the throat
    s = i / 10
    pts.append((rt + (Rc_i - rt) * (1 + math.cos(math.pi * s)) / 2, -Lc - Lv * s))
z_t = -Lc - Lv
for i in range(1, 11):  # expansion: steep start easing slightly toward the exit (the start of a bell)
    s = i / 10
    pts.append((rt + (re_i - rt) * (1.25 * s - 0.25 * s * s), z_t - Ld * s))
H = Lc + Lv + Ld
outer = [(r + t, z) for r, z in reversed(pts)]
prof = pts + outer
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
bh = d["bolt_hole"].value
tf = (cq.Workplane("XY").workplane(offset=-Ft).circle(Fr).circle(Rc_i + t / 2).extrude(Ft)
      .cut(cq.Workplane("XY").workplane(offset=-Ft - 1).polarArray(Rc_i + t + (Fr - Rc_i - t) * 0.55, 0, 360,
                                                                    int(d["top_bolts"].value))
           .circle(bh / 2).extrude(Ft + 2)))
ef_t, ef_w = d["exit_flange_t"].value, d["exit_flange_w"].value
bf = (cq.Workplane("XY").workplane(offset=-H).circle(re_o + ef_w).circle(re_i + t / 2).extrude(ef_t)
      .cut(cq.Workplane("XY").workplane(offset=-H - 1).polarArray(re_o + ef_w * 0.5, 0, 360, int(d["bot_bolts"].value))
           .circle(min(bh, ef_w * 0.6) / 2).extrude(ef_t + 2)))
noz = body.union(tf).union(bf)
eps = (re_i / rt) ** 2
cr = (Rc_i / rt) ** 2
Lstar = (math.pi * Rc_i ** 2 * Lc + math.pi * Lv * (Rc_i ** 2 + Rc_i * rt + rt ** 2) / 3) / (math.pi * rt ** 2)

part = Part(
    slug="intuitive-machines-nova-c-engine-nozzle-upper",
    name="Intuitive Machines Nova-C VR900 main engine: EBAM refractory upper section (chamber, throat and start of the "
         "expansion)",
    catalog_id="intuitive-machines-nova-c-engine-nozzle-upper",
    material="C103",
    process="DED-wire-EB (EBAM)",
    grade="D",
    grade_reason="stated: the part's role (upper section of the main engine nozzle), refractory alloy, EBAM process, "
                 "16 h build (S1, S2) and the engine's 900 lbf thrust class (S3). Read off photos (S1): the shape, a "
                 "flanged chamber about 2.4 diameters long, a throat 0.44 of its outside diameter and a steep "
                 "expansion cone, all as ratios. Estimated: the absolute size, which hangs on a throat derived from "
                 "the thrust class and an assumed 1.2 MPa chamber pressure (+-25 %), the wall, flanges and alloy. No "
                 "photo carries a known dimension, so grade D.",
    sources=S,
    dims=d,
    plausible=["alloy drawn as C-103 niobium (S1 and S2 say only 'refractory alloy')", "chamber pressure, hence the "
               "absolute size", "uniform 3 mm wall", "bolt circles of both flanges", "an exit flange to a lower "
               "nozzle section"],
    pins_down=["upper section of the main (descent) engine nozzle of the Nova-C lander, refractory alloy, Sciaky EBAM, "
               "about 16 h per part; three made, two hot-fired, one flew on IM-1, which landed in February 2024 (S1, S2)",
               "the section is the flanged chamber, the throat and the start of the expansion, as Sciaky's photo of "
               "the three parts and Intuitive Machines' hot-fire photo show (S1)",
               f"proportions (S1 photos): chamber {d['chamber_len_ratio'].value:.2f} Dc long, throat "
               f"{d['throat_od_ratio'].value:.2f} Dc outside, flange {d['flange_ratio'].value:.2f} Dc, expansion "
               f"{d['div_len_ratio'].value:.2f} Dc long to an exit of {d['exit_od_ratio'].value:.2f} Dc",
               f"with the estimated {dt:.0f} mm throat: contraction ratio {cr:.1f}, exit area ratio {eps:.0f} and "
               f"L* {Lstar / 1000:.1f} m, all plausible for a LOX/methane lander engine"],
    still_guessed=["thrust and chamber pressure of the VR900 (only the 900 lbf class is public)", "absolute size",
                   "wall, flange and bolt details", "the lower nozzle section that continues the expansion"],
    min_wall=t,
    min_hole=bh,
    section_axis="y",
    view=(1.0, -1.0, 0.35),
    role="Radiation-cooled upper section of the VR900 LOX/liquid-methane main engine of Intuitive Machines' Nova-C "
         "lander, the engine that braked IM-1 'Odysseus' to the first US lunar landing since 1972 (February 2024): "
         "the chamber bolted to the injector at its top flange, the throat and the start of the expansion, which a "
         "lower nozzle section continues. Sciaky built it by EBAM wire deposition in a refractory alloy in about "
         "16 h (S1, S2).",
    method=f"""
1. Shape from S1's two photos (copyrighted, cited only): Sciaky's photo of the three as-built parts gives the flange,
   chamber, convergence and throat as ratios of the chamber's outside diameter Dc; Intuitive Machines' hot-fire photo
   gives the finished expansion cone (length 0.63 Dc, exit 1.47 Dc).
2. Absolute scale: throat At = F / (Cf Pc) with F = 900 lbf (S3, thrust class), Cf = 1.80 and Pc = 1.2 MPa (est.):
   dt = {dt:.1f} mm. With a 3 mm wall the throat is {dt + 6:.0f} mm outside, so Dc = {Dc:.0f} mm.
3. Resulting section: {H:.0f} mm tall, flange {2 * Fr:.0f} mm, exit {2 * re_o:.0f} mm; contraction ratio
   {cr:.1f}, exit area ratio {eps:.0f}, L* {Lstar / 1000:.1f} m (consistency checks, not evidence).
4. Flanges, bolts and the 3 mm wall are plausible; C-103 is drawn for the unnamed refractory alloy.
""",
    section_suggestion="a 100 mm arc of the top flange with the first 9 mm of chamber wall, on the T3 plate; or the "
                       "throat region scaled to the D40 plate",
    print_note=f"""
At about {2 * Fr:.0f} mm across the flange and {H:.0f} mm tall, the section is far beyond FT-1 as a whole. Print
a full-size arc of the top flange with the start of the 3 mm chamber wall on the T3 plate, or a 0.1x chamber-throat-
expansion model on the D40 plate to check the contour. C-103 is not an FT-1 alloy; IN718 stands in for geometry.
""",
)

if __name__ == "__main__":
    print(f"throat {dt:.1f}, Dc {Dc:.1f}, H {H:.1f}, eps {eps:.1f}, CR {cr:.1f}, L* {Lstar:.0f} mm")
    finish(part, noz, HERE, tol=0.05, angtol=0.12)
