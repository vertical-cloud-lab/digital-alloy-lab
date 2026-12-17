"""JT-60SA alternative tungsten divertor target (EUROfusion WPDIV, CEA): LPBF CuCrZr flat-tile heat sink with a
rectangular channel and fins (hypervapotron-type), 98 x 98 mm mock-up; W armor 3 mm on a 1 mm Cu interlayer goes on top.
Grade C/D: mock-up footprint, W and interlayer thicknesses and channel widths are on S2's slides; the heights and fin
pitch are estimated. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor "
           "(IAEA FEC 2025 synopsis)", "CEA IRFM and partners", "2025",
           "https://conferences.iaea.org/event/392/contributions/35734/attachments/19767/33819/RICHOU_TECH.pdf",
           "copyrighted, cited only", "flat-tile alternative for > 15 MW/m2, AM heat sink; fig. 2 right (98 mm mock-up)"),
    Source("S2", "Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)",
           "CEA IRFM for EUROfusion WPDIV", "2024-10-15",
           "https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf",
           "copyrighted, cited only", "98 x 98 mm mock-up; flat tile with rectangular + fin channel; W 3 mm; interlayer 1 mm; "
           "channel widths 27/40/50 mm (HV27/HV40/HV50); 98.2 % dense; 20 bar, 7 m/s, 40 C"),
]
d = {
    "size": Dim(98.0, "S2: 98 x 98 mm mock-up", "+-0"),
    "hs_h": Dim(30.0, "S2 sketch: heat sink about 30 mm (est. reading)", "+-5"),
    "ch_w": Dim(40.0, "S2: channel width variants 27, 40 and 50 mm; the 40 mm one modeled", "+-0"),
    "ch_h": Dim(7.0, "est.: channel height (bulk flow plus fins)", "+-2"),
    "fin_h": Dim(3.0, "est.: hypervapotron-type fins", "+-1"),
    "fin_pitch": Dim(5.0, "est.", "+-2"),
    "fin_t": Dim(2.0, "est.", "+-1"),
    "roof": Dim(4.0, "est.: CuCrZr between fin roots and the interlayer", "+-1.5"),
    "w_thk": Dim(3.0, "S2: W armor 3 mm (not modeled)", "+-0"),
    "cu_thk": Dim(1.0, "S2: interlayer 1 mm (not modeled)", "+-0"),
}
A, Hh = d["size"].value, d["hs_h"].value
cw, chh, fh, fp, ft, rf = (d[k].value for k in ("ch_w", "ch_h", "fin_h", "fin_pitch", "fin_t", "roof"))
hs = cq.Workplane("XY").box(A, A, Hh, centered=(True, True, False))
z_top_ch = Hh - rf
ch = cq.Workplane("XY").box(A + 2, cw, chh, centered=(True, True, False)).translate((0, 0, z_top_ch - chh))
hs = hs.cut(ch)
nf = int(A / fp)
for i in range(nf):  # transverse fins hanging from the channel roof (heated side)
    x = -A / 2 + fp / 2 + i * fp
    hs = hs.union(cq.Workplane("XY").box(ft, cw, fh, centered=(True, True, False)).translate((x, 0, z_top_ch - fh)))

part = Part(
    slug="jt60sa-lpbf-cucrzr-flat-tile-heat-sink",
    name="JT-60SA alternative W divertor target: LPBF CuCrZr flat-tile heat sink with finned rectangular channel (98 mm mock-up)",
    catalog_id="jt60sa-lpbf-cucrzr-flat-tile-heat-sink", material="CuCrZr", process="LPBF", grade="D",
    grade_reason="the 98 x 98 mm footprint, the 3 mm W / 1 mm interlayer stack and the channel-width variants are on S2's "
                 "slides; the heights, fins and roof are estimated.",
    sources=S, dims=d,
    plausible=["fin height, pitch and thickness", "the 30 mm heat-sink height", "the channel running straight through"],
    pins_down=["98 x 98 mm LPBF CuCrZr mock-up, 98.2 % dense (S2)", "flat tile concept with a rectangular finned channel "
               "for more than 15 MW/m2 (S1, S2)", "cooling 20 bar, 7 m/s, 40 C (S2)"],
    still_guessed=["the internal fin geometry", "the water connections"],
    min_wall=ft, min_hole=chh - fh, section_axis="y",
    method="Square CuCrZr block with a 40 mm wide rectangular channel; transverse fins hang from the channel roof on the "
           "heated side, as in hypervapotron designs. The 1 mm Cu interlayer and 3 mm W tiles sit on top (not modeled).",
    print_note="98 mm square does not fit T3 (47 mm deep); print a 45 mm wide full-size slice across the channel, 11 mm "
               "tall from the top: the roof, fins and channel side walls.",
    section_suggestion="a 98 x 45 x 11 mm top slice across the channel (roof and fins)",
    role="Heat sink of a flat-tile tungsten divertor target designed for more than 15 MW/m2 in JT-60SA.",
    view=(1, -1.2, 0.9),
)
finish(part, hs, HERE)
