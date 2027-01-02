"""KIT with Hermle: HCPB breeding-blanket first-wall demonstrator. Three parallel helium channels are machined into a
Cr-steel substrate, filled, covered by a cold-sprayed P92 layer (the pressure barrier), then HIPed; SLM-printed
semi-detached ribs sit on riveting pins on the heated side of each channel with ~0.1 mm clearance (S1). S1 gives the
three-channel layout and the > 500 mm channel length but no cross-section: grade D. A 100 mm length is modeled.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Advances in additive manufacturing of fusion materials (KIT repository version)", "Karlsruhe Institute of "
            "Technology with Hermle", "2021", "https://publikationen.bibliothek.kit.edu/1000135038/150421104",
            "copyrighted, cited only", "cold-spray process chain (fig. 1-6), three-channel plate, channels > 500 mm, "
            "semi-detached SLM ribs on riveting pins with ~0.1 mm clearance (fig. 7)")]
d = {
    "len": Dim(100.0, "est.: a 100 mm length of the > 500 mm channels (S1)", "+-0"),
    "n_ch": Dim(3, "S1: three parallel channels", "+-0", unit="count"),
    "ch_w": Dim(15.0, "est.: helium channel width", "+-5"),
    "ch_h": Dim(12.0, "est.: helium channel height", "+-4"),
    "pitch": Dim(20.0, "est.: channel pitch", "+-5"),
    "fw_t": Dim(3.0, "est.: heated wall between the channel and the plasma side", "+-1"),
    "cover_t": Dim(4.0, "est.: cold-sprayed P92 cover above the channels", "+-2"),
    "rib_t": Dim(1.0, "est.: rib thickness", "+-0.5"),
    "rib_h": Dim(3.0, "est.: rib height above the heated wall", "+-1"),
    "rib_gap": Dim(0.1, "S1: about 1/10 mm between the rib wings and the channel surface", "+-0.05"),
    "pin_d": Dim(2.0, "est.: riveting pin diameter", "+-1"),
    "rib_pitch": Dim(25.0, "est.: rib spacing along the channel", "+-10"),
}
L, n = d["len"].value, int(d["n_ch"].value)
cw, chh, p, fw, cv = (d[k].value for k in ("ch_w", "ch_h", "pitch", "fw_t", "cover_t"))
W = n * p
Ht = fw + chh + cv
plate = cq.Workplane("XY").box(L, W, Ht, centered=(True, True, False))
ys = [(-(n - 1) / 2 + i) * p for i in range(n)]
for y in ys:
    plate = plate.cut(cq.Workplane("XY").box(L + 2, cw, chh, centered=(True, True, False)).translate((0, y, fw)))
rt, rh, rg, pd, rp = (d[k].value for k in ("rib_t", "rib_h", "rib_gap", "pin_d", "rib_pitch"))
for y in ys:  # V-shaped semi-detached ribs, wings clear of the heated wall by rib_gap, standing on a central pin
    for x in [(-(int(L / rp) - 1) / 2 + i) * rp for i in range(int(L / rp))]:
        pin = cq.Workplane("XY").circle(pd / 2).extrude(rg + 0.5).translate((x, y, fw))
        wing_len = (cw - 1.0) / 2 / math.cos(math.radians(45))
        rib = None
        for sgn in (-1, 1):
            wing = (cq.Workplane("XY").box(rt, wing_len, rh, centered=(True, False, False))
                    .rotate((0, 0, 0), (0, 0, 1), sgn * 45).translate((x, y, fw + rg)))
            rib = wing if rib is None else rib.union(wing)
        rib = rib.intersect(cq.Workplane("XY").box(L, cw - 0.4, 50, centered=(True, True, False)).translate((0, y, 0)))
        plate = plate.union(pin).union(rib)
part = Part(
    slug="kit-hcpb-first-wall-cold-spray-slm-ribs",
    name="KIT HCPB first-wall demonstrator: three helium channels under a cold-sprayed P92 cover, with SLM semi-detached ribs",
    catalog_id="kit-hcpb-first-wall-cold-spray-slm-ribs", material="P92 (cold spray) on 9Cr steel, Eurofer-type SLM ribs",
    process="Cold spray + LPBF ribs", grade="D",
    grade_reason="the three-channel layout, the process chain, the ribs on pins and their ~0.1 mm clearance are stated (S1); "
                 "the channel size, wall thicknesses and rib shape are estimated.",
    sources=S, dims=d,
    plausible=["15 x 12 mm channels at 20 mm pitch", "V-shaped ribs every 25 mm", "3 mm heated wall, 4 mm cover"],
    pins_down=["three parallel helium channels, > 500 mm long, closed by a cold-sprayed P92 cover then HIPed (S1)",
               "SLM semi-detached ribs on riveting pins on the heated side, ~0.1 mm clear of the wall (S1)"],
    still_guessed=["all cross-section dimensions", "the rib shape and spacing"],
    min_wall=rt, min_hole=rg, section_axis="x", section_at=0.0,
    method="A 100 mm length of a three-channel first-wall plate (heated side at the bottom), with a V-shaped rib on a pin "
           "every 25 mm in each channel, its wings held 0.1 mm off the heated wall as S1 describes. The cold-spray cover is "
           "the top 4 mm and is not separated from the substrate in the model.",
    print_note="100 x 60 x 19 mm. A full-size 11 mm tall slice across the channels does not include the ribs; better, "
               "print one channel's rib-and-pin cell (about 25 x 20 x 8 mm) at full size to test the 0.1 mm clearance, "
               "which is far below FT-1's resolution and would fuse; it shows where the limit is.",
    section_suggestion="one channel cell with a rib (25 x 20 x 8 mm), full size",
    role="Helium-cooled first wall of a breeding-blanket module, with ribs that raise heat transfer on the plasma side.",
    view=(1, -1.3, 1.1),
)
finish(part, plate, HERE)
