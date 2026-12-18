"""LPBF pure copper 'helix' heat-sink mockup for a high-current cyclotron solid target (INFN Legnaro, LARAMED project for
medical radionuclides; Sciacca et al., Materials & Design 214 (2022) 110415, CC BY). Reconstruction for digital-alloy-lab
issue 580. The paper states the block (19.35 x 18 x 6 mm), the 11 channels in two rows at 3.1 mm center spacing and 2.8 mm
diameter, and the twisted cross divider in each channel (half pitch 18 mm, twist ratio 6.4, half a turn). The divider
thickness is derived from the stated 0.9 mm hydraulic diameter and the row stagger is read from Fig. 4. Grade B.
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
    Source("S1", "Experimental and numerical characterization of pure copper heat sinks produced by laser powder bed fusion "
           "(Materials & Design 214 (2022) 110415)", "Sciacca G, Sinico M, Cogo G, Bigolaro D, Pepato A, Esposito J "
           "(INFN-LNL, Univ. Padova, INFN Padova, KU Leuven)", "2022-01", "https://doi.org/10.1016/j.matdes.2022.110415",
           "CC BY 4.0",
           "read in full (KU Leuven repository copy): sec. 2.1 and Figs. 2 and 4 give the helix mockup's 19.35 x 18 x 6 mm "
           "block, 11 channels on two rows at 3.1 mm center to center, 2.8 mm diameter, and the twisted cross divider (half "
           "pitch 18 mm, twist ratio 6.4, 0.5 revolutions); sec. 4 gives the 0.9 mm channel hydraulic diameter; sec. 2.2 the "
           "process (SISMA MySint100 PM, 99.8 % Cu 10-35 um powder, 20 um layers, grown on a machined OFHC copper support)"),
]
d = {
    "len_x": Dim(19.35, "S1 Fig. 2 and Fig. 4 (dimensioned): block width across the channels", "exact"),
    "len_y": Dim(18.0, "S1 Fig. 2 and Fig. 4 (dimensioned): block length along the channels (= the 18 mm half pitch)", "exact"),
    "len_z": Dim(6.0, "S1 Fig. 2 and Fig. 4 (dimensioned): block height", "exact"),
    "n_ch": Dim(11, "S1 sec. 2.1 (stated): 11 channels arranged on two rows", "exact", unit="-"),
    "ch_d": Dim(2.8, "S1 sec. 2.1 and Fig. 4 (stated): channel diameter", "exact"),
    "ch_pitch": Dim(3.1, "S1 sec. 2.1 (stated): channels 3.1 mm apart center to center; taken as the spacing within a row "
                         "and between the staggered rows", "exact (layout read from Fig. 4)"),
    "half_pitch": Dim(18.0, "S1 Fig. 4 table (stated): twisted cross half pitch 18 mm, twist ratio 6.4, 0.5 revolutions",
                      "exact"),
    "cross_t": Dim(0.5, "derived: a 0.5 mm cross in a 2.8 mm channel gives the 0.9 mm hydraulic diameter S1 states for the "
                        "helix channels (each quarter: area 0.90 mm2, wetted perimeter 4.0 mm)", "+-0.1 mm"),
    "rows": Dim("6 + 5, staggered", "S1 Fig. 4 (read): six channels in one row and five in the other, offset by half a "
                                    "pitch; the rows are 2.68 mm apart so every neighbor is 3.1 mm away", "layout as drawn"),
}
v = lambda k: float(d[k].value)
LX, LY, LZ = v("len_x"), v("len_y"), v("len_z")
r, p, t = v("ch_d") / 2, v("ch_pitch"), v("cross_t")
dz = math.sqrt(p ** 2 - (p / 2) ** 2)               # 2.685 mm between the staggered rows
z1, z2 = (LZ - dz) / 2, (LZ + dz) / 2
centers = [((i - 2.5) * p, z1) for i in range(6)] + [((i - 2) * p, z2) for i in range(5)]
assert len(centers) == int(v("n_ch"))
block = cq.Workplane("XY").box(LX, LY, LZ, centered=(True, True, False))
holes = cq.Workplane("XY")
for (x, z) in centers:
    holes = holes.add(cq.Workplane("XZ", origin=(0, LY / 2, 0)).center(x, z).circle(r).extrude(LY).val())
body = block.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(holes.vals())))
a, h = r + 0.05, t / 2                               # arms run 0.05 mm into the wall so they fuse with it
plus = [(a, h), (h, h), (h, a), (-h, a), (-h, h), (-a, h), (-a, -h), (-h, -h), (-h, -a), (h, -a), (h, -h), (a, -h)]
crosses = []
for (x, z) in centers:
    cr = (cq.Workplane("XZ", origin=(x, LY / 2, z)).polyline(plus).close()   # twist about the channel's own axis
          .twistExtrude(LY, 180.0 * LY / v("half_pitch")))   # half a turn over the 18 mm half pitch
    crosses.append(cr.val())
body = body.union(cq.Workplane("XY").add(cq.Compound.makeCompound(crosses)))
solid = body.val()
assert solid.isValid(), "invalid solid"
assert len(body.solids().vals()) == 1, len(body.solids().vals())
shape = body

part = Part(
    slug="infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup",
    name="LPBF pure copper helix heat-sink mockup for a high-current cyclotron solid target (INFN-LNL LARAMED, medical "
         "radionuclides)",
    catalog_id="infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup", material="pure copper (99.8 wt% Cu)",
    process="LPBF (SISMA MySint100 PM), grown on a machined OFHC copper support", grade="B",
    grade_reason="S1 dimensions the block (19.35 x 18 x 6 mm) and states the channel count, rows, diameter and spacing and the "
                 "divider's twist (half pitch 18 mm, half a turn), so the model follows stated values. The divider thickness "
                 "is derived from the stated 0.9 mm hydraulic diameter and the row stagger is read from Fig. 4. The slight "
                 "curvature of the top face in Fig. 4 and the machined support disc are not modeled.",
    sources=S, dims=d,
    plausible=["0.5 mm cross divider (derived from the hydraulic diameter)", "staggered rows 2.68 mm apart",
               "flat top face"],
    pins_down=["19.35 x 18 x 6 mm block (S1 Figs. 2, 4)", "11 channels of 2.8 mm on two rows at 3.1 mm (S1)",
               "a cross divider in each channel turning half a turn over the 18 mm length (S1 Fig. 4)",
               "pure copper by LPBF on a SISMA MySint100 PM, 20 um layers, grown onto a machined OFHC support (S1)"],
    still_guessed=["the divider thickness", "the exact row positions", "the top face's slight curvature"],
    min_wall=0.25, min_hole=0.9, section_axis="y", section_at=0.0, view=(1.0, -1.3, 0.8),
    role="Test piece for the water-cooled heat sink behind an isotope-enriched solid target in a 70 MeV, up to 500 uA "
         "cyclotron (up to 35 kW of beam) that INFN-LNL's LARAMED project uses to make medical radionuclides such as "
         "67Cu, 47Sc and 155Tb. Each channel carries a printed, twisted cross that swirls the water; of the three printed "
         "mockups (two lattices and this one) it dissipated the most heat, with an effective heat transfer coefficient of "
         "26.2 kW/m2K.",
    method="""
1. S1 dimensions the block (19.35 x 18 x 6 mm) and states 11 channels on two rows at 3.1 mm center to center, 2.8 mm
   across; Fig. 4 shows six channels in one row and five in the other, staggered, so the rows are placed 2.68 mm apart
   (every neighbor 3.1 mm away) and centered in the 6 mm height, leaving 0.26 mm skins top and bottom.
2. Each channel holds a cross-shaped divider that turns half a revolution over the 18 mm length (S1: half pitch 18 mm,
   twist ratio 6.4). Its 0.5 mm thickness is derived from the 0.9 mm hydraulic diameter S1 gives for the channels.
3. The crosses are twist-extruded and fused to the channel walls; the machined OFHC support disc under the block is not
   part of the printed piece and is left out.
""",
    section_suggestion="the whole mockup, 19.35 x 18 x 6 mm, lying flat on D40 or T3",
    print_note="""
The whole mockup is 19.35 x 18 x 6 mm and fits D40 and T3 lying flat. Pure copper reflects about 70 % of a 1070 nm laser,
which S1 overcame with fine powder and 20 um layers; FT-1 can print the same geometry in one of its alloys to test the
twisted 0.5 mm dividers inside 2.8 mm channels, the 0.26 mm skins, and whether the powder clears from the four helical
sub-channels of each bore.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
