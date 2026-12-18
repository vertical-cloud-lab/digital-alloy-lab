"""Consorzio RFX / INFN Padova: 5 x 17-beamlet LPBF CuCrZr acceleration-grid prototype for the DTT neutral beam
injector, printed on an AMCM 4K and fully machined (S1), photographed with a CT slice of its cooling channels in S2 fig. 1.
Grade C: the 13 mm apertures and the 15 mm grid thickness are stated (S2 fig. 10, S1); the plate, the aperture pitch and
the lugs are scaled from S2 fig. 1 against the 13 mm apertures; the channel shape follows the CT slice and is estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Implementation of the additive manufacturing for metals approach: the production of the acceleration "
           "grids for the DTT neutral beam injector (IPAC 2023, TUPM018)", "Consorzio RFX, INFN Padova and partners", "2023",
           "https://doi.org/10.18429/JACoW-IPAC2023-TUPM018", "CC BY 4.0 (JACoW); cited only",
           "AMCM 4K (450 x 450 x 1000 mm build) printed a 5 x 17-beamlet CuCrZr prototype, fully machined; CT showed the "
           "internal channels formed; full grid 810 x 860 mm as four 440 x 840 mm elements; grids thickened from 11 to "
           "15 mm so the thinnest wall at the cooling inlets and outlets grows from 1.5 to 3 mm; spherical faces; "
           "conformal cooling channels"),
    Source("S2", "The implementation of the metal additive manufacturing for the DTT experiment: NBI and ECRH components "
           "(Fusion Eng. Des. 115238)", "Consorzio RFX and partners", "2025", "https://doi.org/10.1016/j.fusengdes.2025.115238",
           "copyrighted, cited only", "figures read from the publisher's image files (text not read): fig. 1 photo of the "
           "printed 5 x 17-beamlet plate with eight lugs on each long edge and a CT slice of wavy channels wrapped round "
           "every other aperture column; fig. 10 aperture drawing: 13 mm diameter, grid 7.5 + 7.5 mm thick, one half "
           "straight and one tapered; figs. 2-3 straight and 'duned' channel samples"),
    Source("S3", "Laser powder bed fusion of CuCrZr for nuclear fusion acceleration components (IPAC 2023, THPM024)",
           "INFN Padova, Consorzio RFX, University of Padova", "2023", "https://doi.org/10.18429/jacow-ipac2023-thpm024",
           "CC BY 4.0 (JACoW); cited only", "EOS M280, 400 W fiber laser, N2; >99 % dense; 550 C / 60 min age: 165 HV0.3, "
           "~320 W/(m K); fig. 3 an earlier reduced 'Hyperlens' grid with tube stubs"),
]
d = {
    "ap_d": Dim(13.0, "S2 fig. 10: aperture diameter 13 mm", "+-0"),
    "t": Dim(15.0, "S1: grids thickened from 11 to 15 mm; S2 fig. 10: 7.5 + 7.5 mm (that this prototype is 15 mm thick is "
             "est.)", "+-0"),
    "taper_d": Dim(15.0, "est.: back-face diameter of the tapered half (S2 fig. 10 shows one half straight, one flared)",
                   "+-2"),
    "nx": Dim(17, "S1, S2 fig. 1: 17 beamlet columns", "+-0", unit="count"),
    "ny": Dim(5, "S1, S2 fig. 1: 5 beamlet rows", "+-0", unit="count"),
    "px": Dim(19.0, "est.: column pitch, scaled from S2 fig. 1 against the 13 mm apertures (94 px pitch, 64.5 px holes)",
              "+-1"),
    "py": Dim(17.7, "est.: row pitch, scaled the same way (88 px)", "+-1.5"),
    "w": Dim(347.0, "est.: plate width, scaled from S2 fig. 1 (1720 px)", "+-15"),
    "h": Dim(168.0, "est.: plate height without the lugs, scaled from S2 fig. 1 (832 px)", "+-10"),
    "lug_w": Dim(14.0, "est.: lug width, scaled from S2 fig. 1", "+-2"),
    "lug_l": Dim(14.0, "est.: lug length beyond the plate edge, scaled from S2 fig. 1", "+-2"),
    "lug_hole": Dim(6.0, "est.: water connection hole in each lug", "+-2"),
    "ch_w": Dim(2.0, "est.: radial width of the channel wrapped round each aperture (CT slice in S2 fig. 1)", "+-1"),
    "ch_h": Dim(3.0, "est.: channel height", "+-1"),
    "ch_wall": Dim(1.0, "est.: wall between aperture and channel", "+-0.5"),
    "groove": Dim(1.0, "est.: width and depth of the grooves that frame each aperture's square cell on the front face",
                  "+-0.5"),
}
v = {k: x.value for k, x in d.items()}
W, H, T = v["w"], v["h"], v["t"]
nx, ny, px, py = int(v["nx"]), int(v["ny"]), v["px"], v["py"]
r_ap, r_back = v["ap_d"] / 2, v["taper_d"] / 2
r_in, r_out = r_ap + v["ch_wall"], r_ap + v["ch_wall"] + v["ch_w"]
z_ch = 4.0                                     # channel from z_ch to z_ch + ch_h, inside the straight half (est.)
xs = [(i - (nx - 1) / 2) * px for i in range(nx)]
ys = [(j - (ny - 1) / 2) * py for j in range(ny)]
wet = xs[1::2]                                 # every other column carries a wrapped channel (8 of them)

plate = cq.Workplane("XY").box(W, H, T, centered=(True, True, False)).edges("|Z").fillet(4)
lug_x = wet                                    # one lug per channel on each long edge (S2 fig. 1: eight per edge)
for sy in (-1, 1):
    for x in lug_x:
        lug = (cq.Workplane("XY").center(x, sy * (H / 2 + v["lug_l"] / 2 - 1)).rect(v["lug_w"], v["lug_l"] + 2)
               .extrude(T).edges("|Z and >Y" if sy > 0 else "|Z and <Y").fillet(v["lug_w"] / 2 - 0.5))
        plate = plate.union(lug)
# corner tabs with alignment marks (S2 fig. 1), top right and bottom left
for sx, sy in ((1, 1), (-1, -1)):
    plate = plate.union(cq.Workplane("XY").center(sx * (W / 2 - 10), sy * (H / 2 + 5)).rect(12, 12).extrude(T))

# apertures: 13 mm straight through the front half (z 0 .. 7.5), flaring to the back face
aps = []
for x in xs:
    for y in ys:
        aps.append(cq.Solid.makeCylinder(r_ap, T / 2 + 0.01, cq.Vector(x, y, 0), cq.Vector(0, 0, 1)))
        aps.append(cq.Solid.makeCone(r_ap, r_back, T / 2 + 0.02, cq.Vector(x, y, T / 2), cq.Vector(0, 0, 1)))
# channels: annuli round each aperture of the wet columns (they overlap into one wavy band per column), run on to each
# edge and up into a lug hole
ch = []
for x in xs[1::2]:
    for y in ys:
        ring = (cq.Workplane("XY").workplane(offset=z_ch).center(x, y).circle(r_out).circle(r_in).extrude(v["ch_h"]))
        ch.append(ring.val())
    for sy in (-1, 1):
        y0 = sy * (ys[-1] + r_in)
        run = H / 2 + v["lug_l"] / 2 - abs(y0)
        ch.append(cq.Solid.makeBox(2.0, run, v["ch_h"], cq.Vector(x - 1.0, min(y0, y0 + sy * run), z_ch)))
        ch.append(cq.Solid.makeCylinder(v["lug_hole"] / 2, T + 0.02, cq.Vector(x, sy * (H / 2 + v["lug_l"] / 2), -0.01),
                                        cq.Vector(0, 0, 1)))
# grooves framing each aperture's square cell on the front face (z = 0)
g = v["groove"]
x_lines = [xs[0] - px / 2 + i * px for i in range(nx + 1)]
y_lines = [ys[0] - py / 2 + j * py for j in range(ny + 1)]
fx0, fx1, fy0, fy1 = x_lines[0], x_lines[-1], y_lines[0], y_lines[-1]
for xl in x_lines:
    ch.append(cq.Solid.makeBox(g, fy1 - fy0 + g, g, cq.Vector(xl - g / 2, fy0 - g / 2, -0.01)))
for yl in y_lines:
    ch.append(cq.Solid.makeBox(fx1 - fx0 + g, g, g, cq.Vector(fx0 - g / 2, yl - g / 2, -0.01)))
tool = aps[0].fuse(*(aps[1:] + ch)).clean()   # one fused tool (a compound of overlapping solids leaves them behind)
grid = plate.cut(cq.Workplane("XY").add(tool))
assert len(grid.val().Solids()) == 1 and grid.val().isValid()

part = Part(
    slug="dtt-nbi-am-acceleration-grid",
    name="5 x 17-beamlet LPBF CuCrZr acceleration-grid prototype for the DTT neutral beam injector",
    catalog_id="dtt-nbi-am-acceleration-grid", material="CuCrZr", process="LPBF", grade="C",
    grade_reason="the 13 mm apertures and the 15 mm thickness are stated (S2 fig. 10, S1); the plate, pitches and lugs "
                 "are scaled from the photo in S2 fig. 1 against the apertures; the channel follows its CT slice.",
    sources=S, dims=d,
    plausible=["a flat 347 x 168 x 15 mm plate (the full grid's faces are spherical; the prototype looks flat)",
               "eight lugs on each long edge, one per channel, each with a 6 mm water hole",
               "the channels as 2 x 3 mm annuli wrapped round the apertures of every other column, merging into one wavy "
               "band per column", "the tapered back half flaring to 15 mm", "1 mm grooves framing each aperture's cell"],
    pins_down=["5 x 17 beamlets, printed in CuCrZr on an AMCM 4K and fully machined; CT confirmed the internal channels "
               "(S1, S2 fig. 1)", "13 mm apertures, grid 7.5 + 7.5 mm thick, one half straight and one tapered (S2 fig. 10)",
               "full grids are 810 x 860 mm, printed as four 440 x 840 mm elements (S1)",
               "the earlier reduced 'Hyperlens' prototype was printed on an EOS M280, > 99 % dense, 165 HV0.3 and "
               "~320 W/(m K) after a 550 C / 60 min age (S3)"],
    still_guessed=["the plate's exact size and the pitches (scaled, about 5 %)", "the channel cross-section and depth",
                   "what the lug holes connect to", "the aperture offsets that steer each beamlet (S2 fig. 10 gives angles "
                   "of 0.105 and 0.19 degrees)"],
    min_wall=v["ch_wall"], min_hole=v["ch_w"], section_axis="y", section_at=0.0,
    method="A 347 x 168 x 15 mm CuCrZr plate scaled from the photo in S2 fig. 1, with 5 rows of 17 apertures (13 mm "
           "straight through the front 7.5 mm, flaring to 15 mm at the back) at 19.0 x 17.7 mm pitch. A 2 x 3 mm channel "
           "is wrapped round each aperture of every other column with a 1 mm wall; the rings overlap into one wavy band "
           "per column, as in the CT slice, and each band runs on to both long edges and up into a 6 mm hole in a lug. "
           "1 mm grooves frame each aperture's square cell on the front face, and two corner tabs carry the alignment marks.",
    print_note="Does not fit FT-1 whole (347 x 196 mm with lugs). Two full-size pieces are cut (print/): one wet column "
               "with its five apertures and the wavy channel, the front 11 mm on T3, and one aperture cell at the full "
               "15 mm thickness on the 40 mm plate; the channels are open at the cut faces for flushing.",
    section_suggestion="one wet column, 24 x 90 mm, the front 11 mm",
    role="Water-cooled copper-alloy grid that accelerates the negative-ion beamlets in a neutral beam injector.",
    view=(0.8, -1.4, -1.6),
)
finish(part, grid, HERE)
