"""KSTAR ECH launcher: PPPL's printed 316 stainless steady-state fixed (focusing) mirror. The block was printed with
its 8 mm water channels inside, the face was machined thin, a 0.75 mm copper sheet was brazed on and machined to
thickness, and two tube stubs were welded on; it was shipped to NFRI (now KFE) in 2014 for pulses up to 300 s (S1).
Whether these printed mirrors are the ones KSTAR later ran is not confirmed: KSTAR describes its actively cooled
mirrors as copper brazed to stainless steel (S2).
Grade C: the channel diameter, the copper thickness and the printing accuracy are stated in S1; the face size comes
from PPPL's 2013 design of the same mirror (S3) and S1 fig. 4's ruler; channel count, pitch and the back wedge are
scaled from S1 figs. 3-4. The brazed copper sheet is not modeled (the printed part is the steel block).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive Manufacturing of Steady-State Mirrors for the KSTAR ECH Launchers (PPPL-5157; SOFE 2015)",
           "Princeton Plasma Physics Laboratory", "2015", "https://bp-pub.pppl.gov/pub_report/2015/PPPL-5157%20REPORT.pdf",
           "US government work (DOE contract report)",
           "sec. IV-V: printed 316 block with 8 mm channels, 0.75 mm brazed Cu face, 84 W/cm2 peak, 305 cm/s water, 10.6 "
           "psi drop; accuracy 0.2 mm internal and 0.4 mm overall; fig. 3 printed and sectioned blocks (six bores); fig. 4 "
           "block and finished weldment beside a 12 in rule; shipped to NFRI 2014"),
    Source("S2", "Design of ECH launcher for KSTAR advanced tokamak operation (Fusion Eng. Des. 151, 111395)",
           "National Fusion Research Institute (now KFE) and partners", "2020",
           "https://doi.org/10.1016/j.fusengdes.2019.111395", "copyrighted, cited only",
           "launcher mirrors described as copper brazed with stainless steel; 157 C predicted peak; 316L"),
    Source("S3", "Development of Steady-State Mirrors for the KSTAR ECH Launchers (PPPL-4916; SOFE 2013)",
           "Princeton Plasma Physics Laboratory", "2013", "https://bp-pub.pppl.gov/pub_report/2013/PPPL-4916.pdf",
           "US government work (DOE contract report)",
           "fixed-mirror face 3.00 x 4.50 in; six series channels; 0.24 cm minimum wall between coolant and surface"),
]
d = {
    "len": Dim(114.3, "est.: 4.50 in face length of PPPL's 2013 design of the same mirror (S3), consistent with S1 fig. 4's rule", "+-10"),
    "wid": Dim(76.2, "est.: 3.00 in face width (S3), consistent with S1 fig. 4", "+-8"),
    "thk": Dim(19.0, "est.: S1 fig. 3 sectioned block, about 2.4 channel diameters", "+-5"),
    "ch_d": Dim(8.0, "S1 sec. IV: 8 mm [0.31 in] coolant flow path", "+-0"),
    "ch_n": Dim(6.0, "est.: six bores on the sectioned block in S1 fig. 3; six series channels in S3", "+-0", unit="count"),
    "ch_pitch": Dim(12.0, "est.: S1 fig. 3, six bores across about 76 mm", "+-3"),
    "web": Dim(2.4, "est.: S3's 0.24 cm minimum wall between coolant and face", "+-1"),
    "end": Dim(7.0, "est.: channel ends and U-turns inside the block's short edges", "+-3"),
    "wedge_h": Dim(40.0, "est.: S1 figs. 3-4, sloped rear rib rising behind the plate", "+-10"),
    "wedge_base": Dim(34.0, "est.: S1 figs. 3-4", "+-10"),
    "wedge_top": Dim(8.0, "est.: flat top of the rib", "+-4"),
    "stub_od": Dim(9.5, "est.: 3/8 in tube, S1 fig. 4 against the 12 in rule", "+-2"),
    "stub_id": Dim(7.5, "est.", "+-1.5"),
    "stub_len": Dim(150.0, "est.: S1 fig. 4 against the 12 in rule", "+-20"),
    "tap": Dim(4.2, "est.: M5 tap drill for the mounting holes on the back (S1 fig. 3)", "+-1"),
}
v = {k: x.value for k, x in d.items()}
L, W, T = v["len"], v["wid"], v["thk"]
r = v["ch_d"] / 2
zc = T - v["web"] - r            # channel axis (face at z = T, back at z = 0)
n = int(v["ch_n"])
xs = [(-(n - 1) / 2 + i) * v["ch_pitch"] for i in range(n)]
ye = W / 2 - v["end"] - r        # channel ends

body = cq.Workplane("XY").box(L, W, T, centered=(True, True, False))
# sloped rib along one long edge on the back (the saddle that sets the 50 degree tilt in the launcher)
wy0 = W / 2
prof = [(wy0, 0.0), (wy0 - v["wedge_base"], 0.0), (wy0 - v["wedge_top"], -v["wedge_h"]), (wy0, -v["wedge_h"])]
wedge = cq.Workplane("YZ").workplane(offset=-L / 2).polyline(prof).close().extrude(L)
body = body.union(wedge)
# six channels across the short direction, in series: U-turns alternate ends; inlet and outlet at the -y end
ch = None
for x in xs:
    c = cq.Workplane("XY").add(cq.Solid.makeCylinder(r, 2 * ye, cq.Vector(x, -ye, zc), cq.Vector(0, 1, 0)))
    ch = c if ch is None else ch.union(c)
for i in range(n - 1):
    y = ye if i % 2 == 0 else -ye
    ch = ch.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(r, v["ch_pitch"], cq.Vector(xs[i], y, zc),
                                                                 cq.Vector(1, 0, 0))))
for x in xs:
    for y in (-ye, ye):
        ch = ch.union(cq.Workplane("XY").add(cq.Solid.makeSphere(r, cq.Vector(x, y, zc))))
# inlet and outlet bores out of the -y face, with welded tube stubs (modeled as part of the block)
for x in (xs[0], xs[-1]):
    ch = ch.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(v["stub_id"] / 2, ye + v["stub_len"] + W / 2 - ye + 1,
                                                                 cq.Vector(x, -W / 2 - v["stub_len"] - 0.5, zc),
                                                                 cq.Vector(0, 1, 0))))
    body = body.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(v["stub_od"] / 2, v["stub_len"],
                                                                     cq.Vector(x, -W / 2 - v["stub_len"], zc),
                                                                     cq.Vector(0, 1, 0))))
body = body.cut(ch)
# four tapped mounting holes on the back
for sx in (-1, 1):
    for y in (-W / 2 + 10.0, -W / 2 + 26.0):
        body = body.cut(cq.Workplane("XY").workplane(offset=-0.5).center(sx * (L / 2 - 12.0), y)
                        .circle(v["tap"] / 2).extrude(8.5))

part = Part(
    slug="kstar-pppl-am-316-steady-state-ech-fixed-mirror",
    name="KSTAR ECH launcher: PPPL printed 316 stainless steady-state fixed mirror (water-cooled; copper face brazed on)",
    catalog_id="kstar-pppl-am-316-steady-state-ech-fixed-mirror", material="316L", process="metal powder-bed "
    "printing (laser, est.)", grade="C",
    grade_reason="the 8 mm channels, the 0.75 mm copper face and the print accuracy are stated in S1; the 76 x 114 mm "
                 "face is from PPPL's 2013 design (S3) checked against S1 fig. 4's rule; the channel count and pitch, the "
                 "back rib and the stubs are scaled from S1 figs. 3-4.",
    sources=S, dims=d,
    plausible=["six straight channels in series with U-turns at alternating ends", "full-length sloped rib on the back",
               "inlet and outlet stubs leaving the same short side", "four tapped holes on the back",
               "flat face (the real face focuses the beam; its curvature is not published)"],
    pins_down=["printed 316 stainless block with 8 mm water channels inside; 0.75 mm copper face brazed on and machined "
               "(S1)", "84 W/cm2 peak; 305 cm/s water; 10.6 psi drop; accuracy 0.2 mm inside, 0.4 mm overall (S1)",
               "shipped to NFRI in 2014 for KSTAR's ECH launchers (S1)"],
    still_guessed=["the face curvature", "the back saddle's shape", "the series routing"],
    min_wall=v["web"], min_hole=v["ch_d"], section_axis="y", section_at=10.0,
    method="A 114.3 x 76.2 x 19 mm steel block with six 8 mm channels across it at 12 mm pitch, 2.4 mm under the face, "
           "joined in series by U-turns at alternating ends, so the inlet and outlet both leave one short side through "
           "two 150 mm tube stubs. A sloped rib along one long edge of the back sets the launcher tilt; four tapped holes "
           "mount it. The 0.75 mm brazed copper sheet is not modeled.",
    print_note="Print a full-size 11 mm slab of the face side (the 2.4 mm web over six 8 mm channels and two U-turns), "
               "face down, on T3; 316L is FT-1's second powder and the same family as the original.",
    section_suggestion="a 100 x 47 x 11 mm slab of the face side with the six channels",
    role="Water-cooled fixed mirror of a KSTAR electron cyclotron heating launcher, printed in 316 stainless steel.",
    view=(1.0, -1.2, 0.8),
)
finish(part, body, HERE)
