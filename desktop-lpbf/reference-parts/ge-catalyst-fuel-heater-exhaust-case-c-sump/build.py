"""GE Catalyst fuel heater, exhaust case and C-sump (LPBF). D-grade envelopes of three parts. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

def frame(r_ring, t_ring, len_ring, r_hub, t_hub, len_hub, n, chord, thk, z0=0.0):
    """Hub, outer ring and n lens-section radial struts; axis Z."""
    ring = cq.Workplane("XY").workplane(offset=z0).circle(r_ring).circle(r_ring - t_ring).extrude(len_ring)
    hub = cq.Workplane("XY").workplane(offset=z0 + (len_ring - len_hub) / 2).circle(r_hub).circle(r_hub - t_hub).extrude(len_hub)
    out = ring.union(hub)
    span = r_ring - t_ring - r_hub + 2
    strut = (cq.Workplane("YZ").workplane(offset=r_hub - 1).center(0, z0 + len_ring / 2).ellipse(thk / 2, chord / 2).extrude(span))
    for i in range(n):
        out = out.union(strut.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / n))
    return out


S = [
    Source("S1", "A flying start: GE Aerospace's additive manufacturing journey", "TCT Magazine", "2023",
           "https://www.tctmagazine.com/ge-aerospace-additive-manufacturing-journey/", "copyrighted, cited only",
           "the Catalyst's printed parts include a fuel heater, an exhaust case and a C-sump; no dimensions"),
    Source("S2", "Catalyst engine certification testing about to begin", "GE Aerospace", "2018-05-28",
           "https://www.geaerospace.com/press-release/business-general-aviation/catalysttm-engine-certification-testing-about-begin",
           "copyrighted, cited only", "12 additive parts replace 855 conventionally made parts; 850 shp class turboprop"),
]
d = {
    "case_od": Dim(300.0, "est.: Catalyst (about 850 shp) turbine exhaust, a few hundred mm across", "+-80 mm"),
    "case_wall": Dim(2.5, EST, "+-1 mm"), "case_len": Dim(90.0, EST, "+-30 mm"),
    "hub_od": Dim(120.0, EST, "+-40 mm"), "hub_wall": Dim(3.0, EST, "+-1 mm"),
    "strut_n": Dim(6, EST, "+-2", unit="count"), "strut_chord": Dim(40.0, EST, "unknown"), "strut_thk": Dim(10.0, EST, "unknown"),
    "sump_od": Dim(100.0, EST, "+-30 mm"), "sump_len": Dim(70.0, EST, "+-25 mm"), "sump_wall": Dim(2.5, EST, "unknown"),
    "heater_l": Dim(110.0, EST, "+-40 mm"), "heater_w": Dim(60.0, EST, "+-20 mm"), "heater_h": Dim(40.0, EST, "+-15 mm"),
    "heater_ch": Dim(2.0, EST, "unknown"), "heater_wall": Dim(0.8, EST, "unknown"),
}
case = frame(d["case_od"].value / 2, d["case_wall"].value, d["case_len"].value, d["hub_od"].value / 2, d["hub_wall"].value,
             d["case_len"].value, int(d["strut_n"].value), d["strut_chord"].value, d["strut_thk"].value)
# C-sump: a cup (open one end) on its own, placed beside the case
so, sl, sw = d["sump_od"].value / 2, d["sump_len"].value, d["sump_wall"].value
sump = (cq.Workplane("XY").circle(so).circle(so - sw).extrude(sl).faces("<Z").workplane().circle(so).extrude(sw))
sump = sump.union(cq.Workplane("XY").workplane(offset=sl - 6).circle(so + 6).circle(so - sw).extrude(6))
sump = sump.translate((d["case_od"].value / 2 + so + 30, 0, 0))
# fuel heater: a block with serpentine-like parallel fuel passages through it
hl, hw, hh = d["heater_l"].value, d["heater_w"].value, d["heater_h"].value
heater = cq.Workplane("XY").box(hl, hw, hh, centered=(True, True, False))
pitch = d["heater_ch"].value + d["heater_wall"].value
n_ch = int((hh - 4) // pitch)
cuts = [cq.Workplane("XY").box(hl + 2, hw - 12, d["heater_ch"].value, centered=(True, True, False)).translate((0, 0, 2 + i * pitch))
        for i in range(n_ch)]
heater = heater.cut(cq.Workplane("XY").add(cq.Compound.makeCompound([c.val() for c in cuts])))
heater = heater.translate((0, -(d["case_od"].value / 2 + hw / 2 + 30), 0))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([case.val(), sump.val(), heater.val()]))
part = Part(
    slug="ge-catalyst-fuel-heater-exhaust-case-c-sump", name="GE Catalyst fuel heater, exhaust case and C-sump (three envelopes)",
    catalog_id="ge-catalyst-fuel-heater-exhaust-case-c-sump", material="not named (titanium and steel in the engine's printed set)",
    process="LPBF", grade="D",
    grade_reason="the press names the three parts and nothing about their size or shape; each is a plausible type-shape: "
                 "a strutted exhaust case, a cup sump with a flange and a block heater with parallel fuel passages.",
    sources=S, dims=d,
    plausible=["300 mm strutted exhaust case with six struts", "100 mm cup sump", "110 x 60 x 40 mm heater block with parallel passages",
               "every dimension; the three are placed side by side only for display"],
    pins_down=["the engine uses a printed fuel heater, an exhaust case and a C-sump"],
    still_guessed=["every dimension, alloy, strut count, passage layout"],
    min_wall=d["heater_wall"].value, min_hole=d["heater_ch"].value, section_axis="y", view=(1, -1, 0.8),
    role="Three of the Catalyst turboprop's additive parts: the exhaust case (hot-gas flowpath and load path), the C-sump "
         "(bearing oil cavity) and the fuel heater (S1, S2); the Catalyst has 12 additive parts replacing 855.",
    method="No dimensions are public. Three stand-in solids are drawn side by side: a hub-and-strut exhaust case, a cup "
           "sump and a block heater with 2 mm fuel passages and 0.8 mm walls (grade D).",
    section_suggestion="a 40 x 40 x 10 mm slice of the heater block (2 mm passages, 0.8 mm walls) at full size on T3",
    print_note="The three stand-ins are about 450 mm apart across the display layout; print them one at a time. The case "
               "needs 0.12x or less. At full size, print a 40 x 40 x 10 mm heater coupon on T3 (2.0 mm passages and 0.8 mm "
               "walls) and a 3 mm sump wall sector with its flange.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.15, angtol=0.3)
