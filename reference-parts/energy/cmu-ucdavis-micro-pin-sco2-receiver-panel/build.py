"""UC Davis / CMU micro-pin-array solar receiver panel for direct sCO2 heating, Haynes 282 (LPBF at Carnegie Mellon's
Next Manufacturing Center). Reconstruction for issue 578 (grade B): the UC Davis thesis (S1) states the 170 x 170 mm
panel, the 166 x 165 mm pin channel, 2.1 mm tall 1.2 mm pins on a 2.16 / 1.87 mm staggered pitch (6,587 pins), the
0.5 mm flux plate and back wall, the back-face rib lattice and the 23 header tubes of 2.25 mm. The header bars and pipe
stubs are scaled from S1's CAD figures (about +-10-20 %). Pin fillets are not modeled. Run through the build wrapper
only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
import refpart  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design of additively manufactured micro-pin array solar thermal receiver panels for sCO2 power cycles "
           "(M.S. thesis)", "University of California, Davis (eScholarship)", "2023",
           "https://escholarship.org/uc/item/9nm643px", "copyrighted, cited only",
           "17 x 17 cm panel (p. 26, Table 4); pin channel 16.6 x 16.5 cm, pins over 158.8 mm (pp. 45-53); pins 1.2 mm "
           "diameter, 2.1 mm tall, ST 2.16 mm, SL 1.87 mm, 60 degree stagger, 0.4 mm fillets (Table 4, p. 29); 6,587 pins "
           "and 0.5 mm plates above and below them (p. 35); back ribs 1 mm tall, 0.5 mm thick, 10 mm spacing (p. 51); 2 mm "
           "flux-face overhang (p. 31); headers along two opposite edges with 23 tubes of 2.25 mm (2 of 2.125 mm) into "
           "the pins and one pipe from each header center (pp. 29-31, Fig. 14); LPBF of Haynes 282 at CMU, 40 um layers, "
           "heat treatments (pp. 68-71); the first panel cracked in hot testing, the second held 750 C at 200 bar for 2 h "
           "(pp. 77-80); design point 500 C in, about 720 C out, 200 bar, 100 W/cm2"),
    Source("S2", "Additively manufactured metallic micro-pin array receivers (DOE SETO Receivers and Reactors Workshop)",
           "UC Davis", "2024-02-15",
           "https://www.energy.gov/sites/default/files/2024-02/4.3%20VinodNarayanan_UCDavis_microchannel.pdf",
           "cited only", "project team (UC Davis, CMU and partners); EOS M290 build at CMU; four full-scale panels on one "
           "plate at a partner; five panels passed pressure tests at temperature; on-sun testing scheduled for early 2024"),
    Source("S3", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "panel": Dim(170.0, "S1 (stated: 17 x 17 cm flux face, with a 2 mm overhang all around)", "+-0.5"),
    "chan_x": Dim(165.0, "S1 (pin-array channel length in the flow direction)", "+-0.5"),
    "chan_y": Dim(166.0, "S1 (channel width; 16.6 x 16.5 cm)", "+-0.5"),
    "pin_len": Dim(158.8, "S1 (length of the pin field along the flow)", "+-0.5"),
    "gap": Dim(2.1, "S1 Table 4 (pin height, the channel gap)", "+-0.05"),
    "pin_d": Dim(1.2, "S1 Table 4", "+-0.05"),
    "st": Dim(2.16, "S1 Table 4 (transverse pitch; rows offset 60 degrees)", "+-0.01"),
    "sl": Dim(1.87, "S1 Table 4 (longitudinal pitch)", "+-0.01"),
    "n_pins": Dim(6587, "S1 p. 35 (stated; the model has 6,579)", "0", unit="count"),
    "plate": Dim(0.5, "S1 pp. 35, 51 (flux plate and back wall)", "+-0.05"),
    "rib_h": Dim(1.0, "S1 p. 51 (back-face rib lattice)", "+-0.1"),
    "rib_t": Dim(0.5, "S1 p. 51", "+-0.05"),
    "rib_s": Dim(10.0, "S1 p. 51 (rib spacing; diagonal grid, Fig. 14a)", "+-0.5"),
    "tube_n": Dim(23, "S1 pp. 30-31 (tubes from each header into the pin channel)", "0", unit="count"),
    "tube_d": Dim(2.25, "S1 pp. 30-31 (2 central tubes 2.125 mm)", "+-0.05"),
    "hdr_od": Dim(20.0, "S1 Fig. 16 (header top 17-19 mm above the panel, about 21-23 mm above the flux face; measured, "
                        "+-10 %), kept inside the panel edge", "+-3"),
    "hdr_id": Dim(15.0, "S1 Fig. 17b (header channel about 12-15 mm, measured from the CFD body, +-20 %)", "+-3"),
    "hdr_len": Dim(160.0, "S1 Fig. 16 (about 168 mm, measured) and p. 30 (capped a few millimeters before the side edges)", "+-8"),
    "pipe_od": Dim(21.3, "S1 Fig. 16 (inlet pipe about 21-22 mm, measured; close to 1/2 in NPS, which S1 does not state)", "+-1.5"),
    "pipe_id": Dim(15.8, "plausible: 1/2 in schedule 40 bore", "unknown"),
    "pipe_h": Dim(45.0, "plausible: printed pipe stub height above the flux face (S1's pipes bend along the header and "
                        "were welded to longer pipes or fittings)", "unknown"),
}
P, G = d["plate"].value, d["gap"].value
CX, CY = d["chan_x"].value / 2, d["chan_y"].value / 2
BX, BY = CX + P, CY + P  # body with 0.5 mm side walls
F2 = d["panel"].value / 2
ZB = P + G  # back wall bottom (channel ceiling)
ZT = ZB + P  # back face
ST, SL, R = d["st"].value, d["sl"].value, d["pin_d"].value / 2
# flux plate and the body around the pin channel
body = cq.Workplane("XY").box(2 * F2, 2 * F2, P, centered=(True, True, False))
body = body.union(cq.Workplane("XY").workplane(offset=P).rect(2 * BX, 2 * BY).extrude(G + P))
body = body.cut(cq.Workplane("XY").workplane(offset=P).rect(2 * CX, 2 * CY).extrude(G))
# header tubes through the back wall at the channel's entrance and exit zones (pre-cut, before the pins go in)
XH = 75.0  # header axis, over the pin-free ends
XT = 81.3  # tube axis: clear of the last pin row and inside the channel end
ny = int(d["tube_n"].value)
ty = [(k - (ny - 1) / 2) * (d["hdr_len"].value - 10.0) / (ny - 1) for k in range(ny)]
tubes = []
for sx in (-1, 1):
    for y in ty:
        dt = d["tube_d"].value if abs(y) > 4 else 2.125
        tubes.append(cq.Solid.makeCylinder(dt / 2, 9.0, cq.Vector(sx * XT, y, ZB - 0.6)))
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(tubes)))
# pins: 86 rows over 158.8 mm, alternating 77 and 76 pins across the channel; 0.05 mm into each plate
rows = int(round(d["pin_len"].value / SL)) + 1
x0 = -(rows - 1) * SL / 2
tools = []
for r in range(rows):
    n = 77 if r % 2 == 0 else 76
    for j in range(n):
        tools.append(cq.Solid.makeCylinder(R, G + 0.1, cq.Vector(x0 + r * SL, (j - (n - 1) / 2) * ST, P - 0.05)))
npins = len(tools)
# back-face rib lattice between the headers: 45 degree grid, 10 mm apart
rs = d["rib_s"].value * math.sqrt(2)
clip = cq.Solid.makeBox(2 * (XH - 8.0), 2 * BY, d["rib_h"].value + 0.05, cq.Vector(-(XH - 8.0), -BY, ZT - 0.05))
ribs = []
for sgn in (1, -1):
    for k in range(-12, 13):
        rib = cq.Solid.makeBox(400.0, d["rib_t"].value, d["rib_h"].value + 0.05, cq.Vector(-200.0, -d["rib_t"].value / 2, ZT - 0.05))
        rib = rib.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45 * sgn).translate(cq.Vector(-sgn * k * rs / 2, k * rs / 2, 0))
        piece = rib.intersect(clip)
        if piece.Volume() > 1e-6:
            ribs.append(piece)
# the ribs cross, so they are fused among themselves first (overlapping solids in one compound are not a valid
# boolean argument; that hung the first build)
tools.append(ribs[0].fuse(*ribs[1:]).clean())
# header bars with their foot, channel, tube holes and a pipe stub at the center
ZH = ZT + d["hdr_od"].value / 2 - 1.0
HL = d["hdr_len"].value
for sx in (-1, 1):
    h = cq.Workplane("XZ").center(sx * XH, ZH).circle(d["hdr_od"].value / 2).extrude(HL / 2, both=True)
    h = h.union(cq.Workplane("XY").box(14.0, HL, ZH - ZT + 0.1, centered=(True, True, False)).translate((sx * XH, 0, ZT - 0.1)))
    h = h.union(cq.Workplane("XY").workplane(offset=ZH).center(sx * XH, 0).circle(d["pipe_od"].value / 2).extrude(d["pipe_h"].value - ZH))
    h = h.cut(cq.Workplane("XZ").center(sx * XH, ZH).circle(d["hdr_id"].value / 2).extrude((HL - 4.0) / 2, both=True))
    h = h.cut(cq.Workplane("XY").workplane(offset=ZH).center(sx * XH, 0).circle(d["pipe_id"].value / 2).extrude(d["pipe_h"].value - ZH + 1.0))
    holes = [cq.Solid.makeCylinder((d["tube_d"].value if abs(y) > 4 else 2.125) / 2, 9.0, cq.Vector(sx * XT, y, ZT - 0.3)) for y in ty]
    h = h.cut(cq.Workplane().add(cq.Compound.makeCompound(holes)))
    tools.append(h.val())
pins, others = tools[:npins], tools[npins:]
core = body.val().fuse(*others).clean()
# The pins stay separate solids, each overlapping 0.05 mm into both plates (slicers merge them). Fused, they turn each
# plate face into a face with 6,579 holes, which took over 7 GB of memory to mesh; this way the STEP and STL stay
# cheap and the shape is the same.
panel = cq.Workplane().add(cq.Compound.makeCompound([core] + pins))


def _section_by_parts(shape, axis, at=None):
    """Half section for this part: cut the core with the box and keep, halve or drop each pin by where it sits, so the
    boolean never sees 6,579 pins at once."""
    i = "xyz".index(axis)
    big = 1000.0
    off = [0.0, 0.0, 0.0]
    off[i] = (at or 0.0) + big / 2
    box = cq.Solid.makeBox(big, big, big, cq.Vector(*[o - big / 2 for o in off]))
    keep = [core.cut(box)]
    for s in pins:
        c = s.Center()
        lo, hi = c.toTuple()[i] - R, c.toTuple()[i] + R
        if hi <= (at or 0.0):
            keep.append(s)
        elif lo < (at or 0.0):
            keep.append(s.cut(box))
    return cq.Workplane().add(cq.Compound.makeCompound(keep)), (i, at or 0.0)


refpart._section = _section_by_parts

part = Part(
    slug="cmu-ucdavis-micro-pin-sco2-receiver-panel",
    name="UC Davis / CMU micro-pin-array sCO2 solar receiver panel, Haynes 282 (LPBF), 170 x 170 mm, 6,587 pins",
    catalog_id="cmu-ucdavis-micro-pin-sco2-receiver-panel",
    material="Haynes 282",
    process="LPBF (EOS M290 at Carnegie Mellon, 40 um layers)",
    grade="B",
    grade_reason="S1 states the panel and channel sizes, the plate and wall thicknesses, the pin size, height, pitch, "
                 "stagger and count, the rib lattice and the header tube count and size. The header bars and pipe stubs "
                 "are scaled from S1's CAD figures (+-10-20 %), and the pin fillets are not modeled.",
    sources=S,
    dims=d,
    plausible=["round header bars 20 mm across on a 14 mm foot, over the pin-free ends", "the 23 tubes per header drawn "
               "straight down into the channel (S1 angles 12 of them at 90 degrees and 11 at 0 degrees)",
               "straight 1/2 in pipe stubs 45 mm tall at the header centers (S1's pipes bend along the header)",
               "no internal lattice diffuser in the inlet header", "pins without their 0.4 mm end fillets"],
    pins_down=["170 x 170 mm flux face over a 166 x 165 mm channel, 0.5 mm plates (S1)",
               "6,587 pins 1.2 mm across and 2.1 mm tall, ST 2.16 and SL 1.87 mm, 60 degree stagger (S1)",
               "back ribs 1 mm tall, 0.5 mm thick, 10 mm apart; 23 header tubes of 2.25 mm per header (S1)",
               "Haynes 282 by LPBF at CMU; the second panel held 750 C at 200 bar for 2 h (S1)"],
    still_guessed=["header cross-section and the pipe route", "tube angles", "edge details of the overhang"],
    min_wall=P,
    min_hole=round(ST - 2 * R, 2),
    section_axis="y",
    section_at=0.0,
    view=(0.9, -1.1, 0.9),
    role="Receiver panel of a solar tower that heats supercritical CO2 directly: concentrated sunlight (100 W/cm2) falls "
         "on a 0.5 mm Haynes 282 plate and heats the CO2 flowing through 6,587 pins behind it, from 500 C to about 720 C "
         "at 200 bar (S1).",
    method="""
1. S1 gives the 170 x 170 mm flux face (2 mm overhang), the 166 x 165 mm channel with pins over 158.8 mm of its length,
   1.2 mm pins 2.1 mm tall on a 2.16 mm transverse and 1.87 mm longitudinal pitch with rows offset 60 degrees (6,587
   pins), 0.5 mm plates, and a diagonal rib lattice on the back (1 mm tall, 0.5 mm thick, 10 mm apart).
2. The pins fill 86 rows of 77 and 76 (6,579 pins). Each is its own solid reaching 0.05 mm into both plates: fused,
   they make plate faces with 6,579 holes that need over 7 GB to mesh, so the STEP and STL hold them as separate
   bodies (a slicer merges them).
3. Two header bars run along the inlet and outlet edges over the pin-free ends; their size (about 20 mm across, a 15 mm
   channel) and the 21.3 mm pipes are scaled from S1's CAD figures. Each header drops 23 tubes of 2.25 mm (the central two
   2.125 mm) through the back wall into the channel.
""",
    section_suggestion="a 50 x 40 mm piece of the pin field with its ribs (4.1 mm tall), full size on T3",
    print_note="""
The panel is 170 mm square, too big for FT-1. A full-size 50 x 40 mm piece of the pin field with both 0.5 mm plates and
the back ribs fits T3 (4.1 mm tall): about 500 pins of 1.2 mm with 0.96 mm gaps in a 2.1 mm channel, open on all four
cut faces for powder removal, and the thin flux plate's flatness. (A piece up to 100 x 45 mm also fits T3, but its cut
is much heavier to compute.)
""",
)
if __name__ == "__main__":
    print(f"{npins} pins (S1: 6,587)", file=sys.stderr)
    finish(part, panel, HERE, tol=0.05, angtol=0.3)
