"""ITER ICRF antenna: the full-scale strap prototype built by laser powder-bed fusion ("Sintering Laser Melting") from
316L powder and tested under high vacuum at elevated temperature and high heat flux (S1). Each of ITER's ICRF
antennas is a 6 x 4 array of 24 radiating straps grouped in poloidal triplets, fed through a strap transition from a
four-port junction (S1, S2).
Grade D: S1 publishes only the process, the powder, "full-scale" and a photo with no scale (fig. 2). The model is a
stand-in with the photo's layout (a flat strap with two raised, round-ended edge bars, and a hollow feeder tube behind
it joined by a lofted transition). The 220 mm width is one strap width from a 2008 design scan (S3), and the 9 mm
cooling channels are the size in UKAEA's 2021 strap design (S2); every other size is assumed.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The ITER ICRF System: Latest Technological Developments, Coupling Studies and Compatibility with High "
           "Z Wall (29th IAEA Fusion Energy Conference, FEC 2023, synopsis)", "ITER Organization, with LPP-ERM/KMS, "
           "IPP, Politecnico di Torino, CEA IRFM, ITER India and CCFE", "2023",
           "https://conferences.iaea.org/event/316/contributions/29371/attachments/15525/25419/"
           "v1.0_IAEA-FEC-2023_W-Helou_Synopsis.pdf", "copyrighted, cited only",
           "a full-scale strap has been built by additive manufacturing (Sintering Laser Melting process, 316L powder) "
           "and successfully tested under high vacuum at elevated temperatures and high heat fluxes; fig. 2 shows it "
           "under geometrical inspection; antennas of 6 poloidal x 4 toroidal straps in triplets, 40-55 MHz CW, 45 kV "
           "peak; final design review planned for the second half of 2026"),
    Source("S2", "Thermal design of ITER ICH antenna straps (UKAEA preprint UKAEA-CCFE-PR(21)74, submitted to Fusion "
           "Engineering and Design)", "Culham Centre for Fusion Energy (UKAEA), Fusion for Energy", "2021",
           "https://scientific-publications.ukaea.uk/wp-content/uploads/UKAEA-CCFE-PR2174.PDF",
           "UKAEA preprint, cited only",
           "strap surface heat flux 29-245 kW/m2 (PDR) and 56-74 kW/m2 (v12a); 0.35 MW/m2 maximum on the antenna front "
           "face; 2.29 MW/m3 neutron heating in the straps; water at 83.5 C mean flow temperature, 5 MPa on the channel "
           "walls, 3 kg/s; 4 channels of 22 mm (PDR) or 28 channels of 9 mm with 1 mm walls (v12a); 316L(N) or Inconel "
           "625; SDC-IC, 30,000 normal-operation cycles and 830 category II events"),
    Source("S3", "Recent Progress in 3D Electromagnetic Modeling of the ITER ICRH Antenna (35th EPS Conference on Plasma "
           "Physics, P-4.107)", "LPP-ERM/KMS (Royal Military Academy, Brussels)", "2008",
           "https://lac913.epfl.ch/epsppd3/2008/pdf/P4_107.pdf", "conference paper, cited only",
           "strap widths of 170-280 mm compared; one case with a lofted transition and a 220 mm strap"),
]
d = {
    "width": Dim(220.0, "est.: S3's 220 mm strap width in a 2008 design scan (the prototype's width is not published)",
                 "+-50"),
    "length": Dim(300.0, "est.: strap plate length (not published)", "+-80"),
    "plate_t": Dim(24.0, "est.: plate thickness, enough for 9 mm channels (not published)", "+-8"),
    "bar_w": Dim(40.0, "est.: width of each raised, round-ended edge bar (fig. 2 of S1; no scale)", "+-15"),
    "bar_proud": Dim(16.0, "est.: how far the edge bars stand proud of the plate face", "+-8"),
    "bar_over": Dim(30.0, "est.: how far the edge bars run past the plate's end", "+-15"),
    "chan_d": Dim(9.0, "S2: 9 mm cooling channels in the 2021 strap design (count and layout here assumed)", "+-4"),
    "chan_pitch": Dim(11.0, "S2: 9 mm channels with 1 mm walls, so an 11 mm pitch in one row (est.)", "+-3"),
    "tube_od": Dim(160.0, "est.: feeder tube outer diameter (fig. 2 of S1; no scale)", "+-40"),
    "tube_wall": Dim(8.0, "est.: feeder tube wall", "+-4"),
    "tube_gap": Dim(30.0, "est.: gap between the plate's back face and the feeder tube", "+-20"),
    "loft_bot": Dim(40.0, "est.: height where the lofted transition meets the plate", "+-20"),
    "loft_top": Dim(150.0, "est.: height where the lofted transition becomes the round tube", "+-40"),
}
v = {k: x.value for k, x in d.items()}
W, L, t = v["width"], v["length"], v["plate_t"]
bw, bp, bo = v["bar_w"], v["bar_proud"], v["bar_over"]
R, tw, gap = v["tube_od"] / 2, v["tube_wall"], v["tube_gap"]
zb, zt = v["loft_bot"], v["loft_top"]
ztop = L + bo  # top of the edge bars and of the feeder tube

# the strap plate: plasma face at y = 0, back face at y = t; z runs along the strap
plate = cq.Workplane("XY").box(W - 2 * bw, t, L, centered=(True, False, False))
# raised edge bars, round-ended past the plate's top end (fig. 2 of S1)
bars = None
for sx in (-1, 1):
    xc = sx * (W / 2 - bw / 2)
    bar = (cq.Workplane("XZ").center(xc, 0).rect(bw, 2 * (ztop - bw / 2), centered=(True, False))
           .extrude(-(t + bp)).translate((0, -bp, 0)))
    cap = cq.Workplane("XZ").center(xc, ztop - bw / 2).circle(bw / 2).extrude(-(t + bp)).translate((0, -bp, 0))
    bar = bar.intersect(cq.Workplane("XY").box(W * 2, 4 * t, ztop - bw / 2, centered=(True, True, False))).union(cap)
    bars = bar if bars is None else bars.union(bar)
body = plate.union(bars)
# feeder tube behind the plate, its axis along z, open at the top
yc = t + gap + R
tube = cq.Workplane("XY").workplane(offset=zt).center(0, yc).circle(R).extrude(ztop - zt)
# lofted transition from a flat foot on the plate's back face up to the tube's round section
loft = (cq.Workplane("XY").workplane(offset=zb).center(0, t + 10).rect(W - 2 * bw, 36)
        .workplane(offset=zt - zb).center(0, yc - (t + 10)).circle(R).loft())
foot = cq.Workplane("XY").box(W - 2 * bw, 46, zt - zb, centered=(True, False, False)).translate((0, t - 10, zb))
body = body.union(loft).union(tube).union(foot.intersect(loft.union(plate)))
body = body.cut(cq.Workplane("XY").workplane(offset=zt).center(0, yc).circle(R - tw).extrude(ztop - zt + 1))
# a row of straight cooling channels through the plate, open at both ends (count and layout assumed)
n = int((W - 2 * bw - 2 * 4) // v["chan_pitch"])
x0 = -(n - 1) / 2 * v["chan_pitch"]
chan = (cq.Workplane("XY").workplane(offset=-1)
        .pushPoints([(x0 + i * v["chan_pitch"], t / 2) for i in range(n)]).circle(v["chan_d"] / 2).extrude(L + 2))
body = body.cut(chan)

part = Part(
    slug="iter-icrf-slm-316l-antenna-strap-prototype",
    name="ITER ICRF antenna: full-scale strap prototype, laser powder-bed fused in 316L (stand-in)",
    catalog_id="iter-icrf-slm-316l-antenna-strap-prototype", material="316L",
    process="L-PBF (\"Sintering Laser Melting\")", grade="D",
    grade_reason="S1 gives the process, the 316L powder, 'full-scale' and an unscaled photo, but no dimension; the model "
                 "is a stand-in with the photo's layout, a 220 mm width from a 2008 design scan (S3) and S2's 9 mm "
                 "channel size.",
    sources=S, dims=d,
    plausible=["a 220 mm wide, 300 mm long, 24 mm thick strap plate", "two 40 mm edge bars standing 16 mm proud and "
               "running 30 mm past the plate's end, with round ends", "a 160 mm feeder tube with an 8 mm wall behind "
               "the plate, joined by a lofted transition", "one row of 9 mm channels at 11 mm pitch through the plate"],
    pins_down=["a full-scale ITER ICRF strap printed by laser powder-bed fusion from 316L powder (S1)",
               "tested under high vacuum at elevated temperature and high heat flux (S1)",
               "the general layout in fig. 2 of S1: a flat strap with two raised, round-ended edge bars, and a hollow "
               "round tube behind it joined to the strap by a curved transition",
               "the loads and coolant conditions for the ITER straps (S2)"],
    still_guessed=["every dimension (S3's 220 mm width is from a 2008 design scan, not the prototype)",
                   "the internal cooling channels: their number, size, layout and routing (S2's 9 mm is one design's)",
                   "the shape of the transition and how the strap mounts to the housing and four-port junction"],
    min_wall=(v["chan_pitch"] - v["chan_d"]), min_hole=v["chan_d"], section_axis="z", section_at=100.0,
    method="Stand-in after the photo in S1 (fig. 2): a 220 x 300 x 24 mm strap plate with two 40 mm edge bars that "
           "stand 16 mm proud of its face and end 30 mm past its top in half-round ends; behind it, a 160 mm feeder tube "
           "(8 mm wall, open at the top) whose lower end lofts into a flat foot on the plate's back. One row of 9 mm "
           "channels at 11 mm pitch runs the length of the plate, open at both ends. Only the 220 mm width (a 2008 "
           "design value, S3) and the 9 mm channel size (S2) come from sources.",
    print_note="About 220 x 230 x 330 mm, so it does not fit FT-1 whole. A full-size 10 mm slice across the plate is cut "
               "(print/): one edge bar and five 9 mm channels with 2 mm webs, printed with the channels vertical. It "
               "tests thin webs between round channels next to a thick bar, in 316L like the prototype; the sizes are "
               "stand-ins.",
    section_suggestion="a 10 mm slice across the plate: one edge bar and five cooling channels",
    role="Radiating current strap of ITER's ICRF heating antenna: carries the RF current that launches waves into the "
         "plasma, cooled by internal water channels against RF losses, plasma radiation and neutron heating.",
    view=(1.1, 1.3, 0.9),
)
finish(part, cq.Workplane("XY").add(body.val()), HERE)
