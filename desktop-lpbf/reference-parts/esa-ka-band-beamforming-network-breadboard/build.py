"""ESA miniaturized Ka-band beam-forming network (BFN) breadboard built by selective laser melting (SWISSto12 with
Thales Alenia Space France). ESA's project page states the layout: 5 TX and 5 RX BFN elements, interleaved, each a
hybrid E-H divider (one common port to the four horns of a beam's cluster), common ports in standard WR-51 (TX) and
WR-34 (RX), 360-400 g against about 1.15 kg conventional. Drawn as a 5 x 2 checkerboard of divider cells in those
guides; the cell layout and size are plausible, and the model's mass lands in the stated range. Issue 430.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Miniaturised Ka Band Beam Forming Networks Using Additive Manufacturing Techniques", "ESA (ARTES "
           "project page; SWISSto12 S.A., Thales Alenia Space - France)", "2021",
           "https://resilience.esa.int/?p=18496", "copyrighted, cited only (project summary; no figures used)",
           "stated: a breadboard of 5 TX and 5 RX BFN elements, interleaved to shrink the footprint; each element a "
           "hybrid E-H divider (a 5-port device), each beam made by a cluster of 4 horns, 2 antennas; common ports "
           "standard WR51 (TX) and WR34 (RX); SLM, all-metal monolithic; 360-400 g vs about 1.15 kg conventional"),
    Source("S2", "Rectangular waveguide standards: WR-51 (15-22 GHz) inner 12.954 x 6.477 mm; WR-34 (22-33 GHz) inner "
           "8.636 x 4.318 mm", "industry standard (EIA)", "n/a", "https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)",
           "standard dimensions (cited only)", "guide cross-sections of the TX and RX networks"),
]
d = {
    "tx_a": Dim(12.954, "S2 WR-51 inner width; S1 names WR51 for the TX common port (stated)", "standard"),
    "tx_b": Dim(6.477, "S2 WR-51 inner height", "standard"),
    "rx_a": Dim(8.636, "S2 WR-34 inner width; S1 names WR34 for the RX common port (stated)", "standard"),
    "rx_b": Dim(4.318, "S2 WR-34 inner height", "standard"),
    "n_tx": Dim(5, "S1 (stated)", "exact", unit="count"),
    "n_rx": Dim(5, "S1 (stated)", "exact", unit="count"),
    "n_out": Dim(4, "S1: each beam from a cluster of 4 horns, each element a 5-port E-H divider (stated)", "exact",
                 unit="count"),
    "tx_pitch": Dim(16.0, "est.: TX output pitch, about one wavelength at 19-20 GHz and room for WR-51 side by side",
                    "+-3"),
    "rx_pitch": Dim(11.0, "est.: RX output pitch, about one wavelength at 28-30 GHz", "+-2"),
    "cell": Dim(31.0, "est.: square cell per element (TX divider plus 1 mm walls); RX cells drawn the same size so "
                "the two kinds interleave as a checkerboard", "+-5"),
    "height": Dim(22.0, "est.: floor, first split, second splits and output stubs stacked with 1.5-3 mm walls; "
                  "chosen with the cell size so the block's mass falls in S1's 360-400 g", "+-5"),
    "floor": Dim(3.0, "est.: floor around the common ports (flange face)", "+-1"),
    "web": Dim(1.5, "est.: wall between the two divider levels", "+-0.5"),
    "mass_stated": Dim(380.0, "S1: 360-400 g (stated); the model's AlSi10Mg mass is checked against it", "+-20",
                       unit="g"),
}
v = {k: float(x.value) for k, x in d.items()}
C, H = v["cell"], v["height"]
NX, NY = 5, 2
block = cq.Workplane("XY").box(NX * C, NY * C, H, centered=(True, True, False))


def divider(cx, cy, a, b, p):
    """Channel tools of one 1:4 divider: common port up from the bottom face, split along X (level 1), risers, splits
    along Y (level 2) and four output stubs out through the top face."""
    z1 = v["floor"]
    z2 = z1 + b + v["web"]
    t = []
    t.append(cq.Workplane("XY").box(a, b, z1 + b / 2, centered=(True, True, False)).translate((cx, cy, -0.5)))
    t.append(cq.Workplane("XY").box(p + a, a, b, centered=(True, True, False)).translate((cx, cy, z1)))
    for sx in (-1, 1):
        x = cx + sx * p / 2
        t.append(cq.Workplane("XY").box(a, b, z2 - z1 + b, centered=(True, True, False)).translate((x, cy, z1)))
        t.append(cq.Workplane("XY").box(a, p + a, b, centered=(True, True, False)).translate((x, cy, z2)))
        for sy in (-1, 1):
            t.append(cq.Workplane("XY").box(a, b, H - z2 + 0.5, centered=(True, True, False))
                     .translate((x, cy + sy * p / 2, z2)))
    return t


tools = []
cells = []
for i in range(NX):
    for j in range(NY):
        cx, cy = (i - (NX - 1) / 2) * C, (j - (NY - 1) / 2) * C
        tx = (i + j) % 2 == 0
        cells.append(("TX" if tx else "RX", cx, cy))
        if tx:
            tools += divider(cx, cy, v["tx_a"], v["tx_b"], v["tx_pitch"])
        else:
            tools += divider(cx, cy, v["rx_a"], v["rx_b"], v["rx_pitch"])
tool = tools[0]
for t_ in tools[1:]:
    tool = tool.union(t_)
solid = block.cut(tool)
mass_g = solid.val().Volume() / 1000 * 2.67  # AlSi10Mg, same density as refpart
in_range = "inside" if 360 <= mass_g <= 400 else "outside"
assert sum(1 for c in cells if c[0] == "TX") == int(v["n_tx"]) and sum(1 for c in cells if c[0] == "RX") == int(v["n_rx"])

part = Part(
    slug="esa-ka-band-beamforming-network-breadboard",
    name="ESA miniaturized Ka-band beam-forming network breadboard (5 TX + 5 RX E-H dividers, WR-51 / WR-34)",
    catalog_id="esa-ka-band-beamforming-network-breadboard",
    material="AlSi10Mg", process="LPBF (SLM)", grade="D",
    grade_reason="ESA's project page states the element count (5 TX, 5 RX, interleaved), the element type (a hybrid "
                 "E-H divider feeding a 4-horn cluster), the common-port waveguides (WR-51 TX, WR-34 RX, so those "
                 "cross-sections are exact) and the mass (360-400 g) (S1, S2); no photo, drawing or size is public, so "
                 f"the cell layout, pitches and block size are plausible. The drawn block weighs about {mass_g:.0f} g in "
                 f"AlSi10Mg, {in_range} the stated range.",
    sources=S, dims=d,
    plausible=["the 5 x 2 checkerboard layout and the 31 mm square cells (S1 says only that TX and RX elements are "
               "interleaved)", "output pitches, the two-level divider routing and the 1.5-3 mm walls",
               "the output guides drawn in the same size as each element's common port",
               "AlSi10Mg (S1 says all-metal, SLM)"],
    pins_down=["5 TX and 5 RX elements, interleaved, each a 5-port hybrid E-H divider feeding 4 horns (S1)",
               "common ports WR-51 (TX) and WR-34 (RX) (S1), so 12.954 x 6.477 mm and 8.636 x 4.318 mm (S2)",
               "mass 360-400 g against about 1.15 kg conventional; one monolithic SLM part (S1)"],
    still_guessed=["the real layout and envelope", "the output interfaces to the horns", "mounting features"],
    min_wall=v["web"], min_hole=v["rx_b"], section_axis="y", section_at=-C / 2, view=(0.8, -1.3, 1.0),
    role="Beam-forming network behind a Ka-band multi-beam satellite antenna: each element splits one transmit or "
         "receive channel among the four horns of a beam's cluster. SWISSto12 and Thales Alenia Space France printed "
         "the ten elements (five transmit, five receive) as one interleaved metal block for ESA, cutting the mass "
         "from about 1.15 kg to 360-400 g (S1).",
    method=f"""
1. Stated (S1): 5 TX and 5 RX elements, interleaved; each a hybrid E-H divider, one common port to four horns; common
   ports WR51 (TX) and WR34 (RX); 360-400 g, one SLM part.
2. Each element is drawn as a two-level divider in its own guide size (S2): the common port enters through the floor,
   splits along X, rises and splits along Y, and four output stubs leave through the top face at a 16 mm (TX) or
   11 mm (RX) pitch (about one wavelength at 20 and 30 GHz).
3. Ten 31 mm square cells in a 5 x 2 checkerboard (TX and RX alternating), 22 mm tall: 155 x 62 x 22 mm. The
   AlSi10Mg mass of this block, about {mass_g:.0f} g, is {in_range} the stated 360-400 g: a check on the envelope,
   not proof of it.
""",
    section_suggestion="one TX and one RX cell side by side, cut 11 mm tall from the floor (62 x 31 x 11 mm, common "
                       "ports and the first split), on the T3 plate",
    print_note="""
The block is 155 x 62 x 22 mm: longer and deeper than the T3 plate (108 x 47 mm usable) and taller than its 11 mm
builds. Full-size option: two cells (one TX, one RX) cut 11 mm tall from the floor, which holds the WR-51 and WR-34
common ports and the first split (6.5 and 4.3 mm tall channels with 1.5-3 mm walls). Ka-band losses need smooth walls
(roughness well under 1 um); as-printed walls are rougher, so use the print for geometry and powder removal, and
plate or smooth for RF.""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
