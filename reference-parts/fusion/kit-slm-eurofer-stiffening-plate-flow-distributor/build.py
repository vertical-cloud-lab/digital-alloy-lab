"""KIT HCPB breeding-blanket stiffening-plate (SP) segment: a quarter-disc flow distributor made by selective laser
melting from powder of EUROFER composition, full of internal cavities and channels (void about 30 %, S1; more than
50 % for the SP segment, S2), with three inlet stubs, electron-beam welded to an EDM-cut straight segment with parallel
channels (the straight segment is not printed and not modeled).
Grade C: the outline is scaled from the ruler in S1 fig. 3 and the envelope (about 200 x 200 x 20 mm) is stated in S2;
the internal manifold and channels are plausible, not published. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Fabrication of HCPB breeding blanket components using the additive manufacturing processes of "
           "selective laser melting and cold spray (Fusion Eng. Des. 160 (2020) 112026; KIT postprint)",
           "Karlsruhe Institute of Technology (KIT) with BKL Lasertechnik, Rosswag and TU Braunschweig", "2020",
           "https://doi.org/10.1016/j.fusengdes.2020.112026", "CC BY-NC-ND 4.0, cited only",
           "fig. 3: SLM flow distributor (EUROFER-composition mixed powder, fully penetrated by cavities and channels, "
           "void about 30 %) EB welded to an EDM straight segment, weld checked by CT; cm ruler in the photo; three "
           "inlet stubs; channels 1 to a few mm with walls of the same order"),
    Source("S2", "Status of the EU DEMO breeding blanket manufacturing R&D activities (SOFT 2018; EUROfusion preprint "
           "WPBB-CPR(18) 21155)", "CEA, KIT and EUROfusion WPBB", "2018",
           "https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPBBCPR18_21155_submitted-3.pdf",
           "EUROfusion preprint, cited only",
           "HCPB BB relevant SP segment about 200 x 200 x 20 mm, cavities for channels above 50 %, fig. 7 left (cooling "
           "plate made by laser PBF); hybrid SP of PBF lateral parts and a conventionally made segment with parallel "
           "channels; maximum dimensional deviation below 0.5 mm; strength within 20 % of EUROFER"),
]
d = {
    "R": Dim(178.0, "S1 fig. 3: the SLM part's straight edge runs about 178 mm along the cm ruler (S2: about 200 x 200 "
             "mm segment)", "+-10"),
    "t_band": Dim(20.0, "S2: about 200 x 200 x 20 mm segment (the raised manifold band taken as the 20 mm)", "+-2"),
    "t_plate": Dim(15.0, "est.: the flat channel region steps down from the band in S1 fig. 3", "+-3"),
    "band_w": Dim(55.0, "S1 fig. 3: the raised band is about 55-60 mm wide at the inlet end (ruler)", "+-8"),
    "band_end": Dim(110.0, "est.: the band ends short of the top edge (S1 fig. 3), modeled as a radial end at 110 deg",
                    "+-10", unit="deg"),
    "stub_od": Dim(8.5, "S1 fig. 3: inlet stubs about 8-9 mm OD (ruler)", "+-1"),
    "stub_id": Dim(5.5, "est.", "+-1"),
    "stub_len": Dim(25.0, "S1 fig. 3: stubs stand about 25 mm off the edge (ruler, foreshortened); est.", "+-5"),
    "stub_pitch": Dim(17.0, "S1 fig. 3: about 17 mm between stubs (ruler)", "+-2"),
    "stub_x0": Dim(11.0, "S1 fig. 3: first stub about 11 mm from the left end (ruler)", "+-3"),
    "man_h": Dim(12.0, "est.: manifold height inside the 20 mm band", "+-3"),
    "man_w": Dim(40.0, "est.: manifold radial width inside the band", "+-10"),
    "ch_w": Dim(5.0, "est.: parallel channel width (S1: channels of 1 to a few mm, walls of the same order)", "+-2"),
    "ch_h": Dim(9.0, "est.: parallel channel height", "+-2"),
    "ch_pitch": Dim(9.0, "est.: channel pitch (S2: cavities above 50 % of the segment)", "+-2"),
}
R, tb, tp, bw = d["R"].value, d["t_band"].value, d["t_plate"].value, d["band_w"].value
th_end = math.radians(d["band_end"].value)
so, si, sl, sp, sx0 = (d[k].value for k in ("stub_od", "stub_id", "stub_len", "stub_pitch", "stub_x0"))
mh, mw, cw, chh, cp = (d[k].value for k in ("man_h", "man_w", "ch_w", "ch_h", "ch_pitch"))
ri = R - bw
cx = R  # quarter-disc center at (R, 0): the straight edges are y = 0 (bottom) and x = R (the EB weld to the EDM part)


def pt(r, th):
    return (cx + r * math.cos(th), r * math.sin(th))


def sector(r0, r1, th0, th1, h, z0=0.0):
    """Annular sector between radii r0..r1 and angles th0..th1 (th0 > th1), extruded h from z0."""
    tm = 0.5 * (th0 + th1)
    w = (cq.Workplane("XY").workplane(offset=z0).moveTo(*pt(r1, th0)).threePointArc(pt(r1, tm), pt(r1, th1))
         .lineTo(*pt(r0, th1)).threePointArc(pt(r0, tm), pt(r0, th0)).close())
    return w.extrude(h).val()


plate = (cq.Workplane("XY").moveTo(cx, 0).lineTo(0, 0).threePointArc(pt(R, math.radians(135)), pt(R, math.pi / 2))
         .close().extrude(tp).val())
band = sector(ri, R, math.pi, th_end, tb)
body = plate.fuse(band).clean()

# internal manifold along the band (closed 7 mm short of the bottom edge), fed by the three stubs
z_m = (tb - mh) / 2
manifold = sector(ri + 8, ri + 8 + mw, math.pi - math.radians(2.5), th_end + math.radians(4), mh, z_m)
tools = [manifold]
# parallel channels from inside the manifold to the weld edge (x = R), mid-thickness of the plate
z_c = (tp - chh) / 2
r_feed = ri + 8 + mw / 2
y = 8.0
while y + cw / 2 < R - 6:
    if y > r_feed * math.sin(th_end + math.radians(6)):
        break
    x0 = cx - math.sqrt(r_feed ** 2 - y ** 2)
    tools.append(cq.Solid.makeBox(R + 1 - x0, cw, chh, cq.Vector(x0, y - cw / 2, z_c)))
    y += cp
n_ch = len(tools) - 1
stubs, bores = [], []
for k in range(3):
    x = sx0 + k * sp
    zc = tb / 2
    stubs.append(cq.Solid.makeCylinder(so / 2, sl + 1, cq.Vector(x, 1, zc), cq.Vector(0, -1, 0)))
    bores.append(cq.Solid.makeCylinder(si / 2, sl + 14, cq.Vector(x, 12, zc), cq.Vector(0, -1, 0)))
body = body.fuse(*stubs).clean()
body = body.cut(*(tools + bores)).clean()
body = cq.Workplane("XY").add(body)

part = Part(
    slug="kit-slm-eurofer-stiffening-plate-flow-distributor",
    name="KIT HCPB stiffening-plate flow distributor: SLM EUROFER-composition quarter-disc segment with internal channels",
    catalog_id="kit-slm-eurofer-stiffening-plate-flow-distributor", material="Eurofer97", process="LPBF", grade="C",
    grade_reason="the outline, band and stubs are scaled from the ruler in S1 fig. 3 and the 200 x 200 x 20 mm envelope "
                 "is stated in S2; the internal manifold and channel layout are plausible only.",
    sources=S, dims=d,
    plausible=["the manifold inside the band and the parallel channels (count, size, pitch)", "the 15 mm plate "
               "thickness", "where the raised band ends at the top"],
    pins_down=["SLM part of EUROFER-composition powder, fully penetrated by cavities and channels (S1)", "EB welded to "
               "an EDM straight segment with parallel channels; weld checked by CT (S1, S2)", "about 200 x 200 x 20 mm, "
               "channel cavities above 50 %, deviation below 0.5 mm (S2)"],
    still_guessed=["the real channel layout (not published)", "inlet bore size"],
    min_wall=3.0, min_hole=si, section_axis="x", section_at=150.0,
    method=f"Quarter disc of radius {R:.0f} mm centered on the weld corner, a raised 20 mm band along the arc holding "
           f"an internal manifold fed by three stubs, and {n_ch} parallel {cw:.0f} x {chh:.0f} mm channels running from "
           "the manifold to the welded edge.",
    print_note="178 mm across: print the inlet corner on T3, a full-size 11 mm slab cut through the band at the stub "
               "height, so it carries the three stubs, the manifold and the channel starts.",
    section_suggestion="the inlet corner of the band, 11 mm slab at stub height",
    role="Internal coolant flow distributor of a helium-cooled pebble bed (HCPB) breeding blanket stiffening plate.",
    view=(-0.8, -1.3, 1.1),
)
finish(part, body, HERE)
