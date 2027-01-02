"""UC Davis / Carnegie Mellon molten-chloride-salt to sCO2 primary heat exchanger, Gen 2: one of the four printed PHE
units of five hot-cold plate pairs (Haynes 282, LPBF on an EOS M290 at CMU's Next Manufacturing Center).
Reconstruction for issue 578 (grade B core): the project's final report (S1) and its ASME paper (S2) state the plate
length, taper and height, the channel widths, the wall, and the sCO2 pin diameter and pitches. The header's 43 mm length
is labeled in S1's CAD figure and its 31 mm height is scaled from the same figure; the salt-side lattice pitch, the header
wall and the ports are plausible. Run through the build wrapper only.

The 6,140 sCO2 pins and 1,408 salt-side struts are separate solids that reach 0.05 mm into the plates (as in the
receiver panel's build): fused, the plate faces would carry thousands of holes, which takes many GB to mesh.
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
    Source("S1", "Additively Manufactured Molten Salt to Supercritical Carbon Dioxide Heat Exchanger (final technical "
           "report, DOE SETO award DE-EE0008536)", "University of California, Davis with Carnegie Mellon University "
           "(OSTI 2448103, doi 10.2172/2448103)", "2024", "https://www.osti.gov/biblio/2448103",
           "US government-funded report; cited, no figure copied",
           "Table 22 (sCO2 pins: ST 2.46, D 1.2, SL 2.13 mm, wall 0.5 mm, pin height 1.8 mm, fillets 0.8-0.4 mm); Table 26 "
           "(LHE 18 cm, H 5 cm, salt and sCO2 channel widths 1.80 mm, salt-side pin 1.00 mm, wall 0.50 mm); Fig. 47 (Gen 2 "
           "CAD: 24 cm long with headers, 5 cm plates, header 4.3 cm, 26 plates, 17 cm header length); Sec. VII and "
           "Fig. 84: four PHE units of five hot-cold plate pairs printed in Haynes 282 on an EOS M290 at CMU, pressure "
           "tested to 200 bar at 720 C, then stacked and welded with side headers for the hot-air test"),
    Source("S2", "A Scalable Compact Additively Manufactured Molten Salt to Supercritical Carbon Dioxide Heat Exchanger "
           "for Solar Thermal Application (ASME J. Sol. Energy Eng.)", "UC Davis and CMU (accepted manuscript on OSTI, "
           "id 2441277); doi 10.1115/1.4063081", "2023", "https://www.osti.gov/biblio/2441277", "copyrighted, cited only",
           "Sec. 2: stack 24 cm long including the headers; pin-array plates 18 cm long with 2.3 cm diverging and "
           "converging sections and a 13.4 cm rectangular section 5 cm tall; 26 plates for 20.7 kW; salt channel 1.8 mm "
           "with a lattice of slanted pin fins tilted 45 deg in both the flow and the transverse direction; elongated "
           "ribs near the pin-array entrance; aerodynamically shaped sCO2 headers inside the salt flow path"),
    Source("S3", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "pairs": Dim(5, "S1 Sec. VII (stated: each printed PHE unit has five hot-cold pairs of plates)", "0", unit="count"),
    "plate_len": Dim(180.0, "S1 Table 26 and S2 Sec. 2 (stated: 18 cm)", "0"),
    "rect_len": Dim(134.0, "S2 Sec. 2 (stated: 13.4 cm rectangular section)", "0"),
    "taper_len": Dim(23.0, "S2 Sec. 2 (stated: 2.3 cm diverging and converging sections)", "0"),
    "plate_h": Dim(50.0, "S1 Table 26 and S2 Sec. 2 (stated: 5 cm)", "0"),
    "co2_gap": Dim(1.8, "S1 Table 22 (pin height 1.8 mm) and Table 26 (WC 1.80 mm)", "0"),
    "salt_gap": Dim(1.8, "S1 Table 26 and S2 Sec. 2 (stated: 1.8 mm)", "0"),
    "wall": Dim(0.5, "S1 Tables 22 and 26 (stated)", "0"),
    "pair_pitch": Dim(4.6, "derived: 1.8 + 1.8 + 2 x 0.5 mm", "0"),
    "pin_d": Dim(1.2, "S1 Table 22 (stated)", "0"),
    "pin_st": Dim(2.46, "S1 Table 22 (stated: transverse pitch, ST/D 2.05)", "0"),
    "pin_sl": Dim(2.13, "S1 Table 22 (stated: longitudinal pitch, SL/D 1.775)", "0"),
    "salt_pin_d": Dim(1.0, "S1 Table 26 (stated: salt-side pin 1.00 mm)", "0"),
    "salt_tilt": Dim(45.0, "S2 Sec. 2 (stated: tilted 45 deg in the flow and in the transverse direction)", "0", unit="deg"),
    "salt_pitch": Dim(4.0, "plausible: salt-side lattice spacing (not stated)", "+-1.5"),
    "overall_len": Dim(240.0, "S1 Fig. 47a and S2 Sec. 2 (stated: 24 cm including the headers)", "0"),
    "header_len": Dim(43.0, "S1 Fig. 47a (labeled 4.3 cm along the flow direction)", "+-1"),
    "header_h": Dim(31.0, "S1 Fig. 47c, measured: the header is 0.62 of the labeled 5 cm plate height", "+-3"),
    "plate_end_h": Dim(28.0, "plausible: plate height where the tapers enter the headers", "+-4"),
    "header_wall": Dim(2.0, "plausible (S1 Fig. 47b shows internal pillars and arches, not modeled)", "+-1"),
    "port_od": Dim(12.0, "plausible: sCO2 port on each header", "+-4"),
    "port_id": Dim(8.0, "plausible", "+-3"),
}
V = cq.Vector
NP = int(d["pairs"].value)
Lp, Lr, Lt, Hp = d["plate_len"].value, d["rect_len"].value, d["taper_len"].value, d["plate_h"].value
gc, gs, w, pp = d["co2_gap"].value, d["salt_gap"].value, d["wall"].value, d["pair_pitch"].value
pd, st, sl = d["pin_d"].value, d["pin_st"].value, d["pin_sl"].value
spd, tilt, spp = d["salt_pin_d"].value, d["salt_tilt"].value, d["salt_pitch"].value
hl, hh, he, hw = d["header_len"].value, d["header_h"].value, d["plate_end_h"].value, d["header_wall"].value
pod, pid = d["port_od"].value, d["port_id"].value
tp = gc + 2 * w                        # plate thickness 2.8 mm
xr, xe = Lr / 2, Lp / 2                # 67, 90
xh = d["overall_len"].value / 2 - hl / 2   # header center, 98.5
zs = [k * pp for k in range(NP)]       # plate k spans z in [zs, zs + tp]
z_lo, z_hi = 0.0, zs[-1] + tp          # 0 .. 21.2
slope = (Hp / 2 - he / 2) / Lt         # taper slope of the half-height


def outline(half_rect, half_end, x_end):
    """Plate outline in XY: rectangle +-xr by +-half_rect, tapering linearly to +-half_end at +-x_end."""
    return [(-x_end, -half_end), (-xr, -half_rect), (xr, -half_rect), (x_end, -half_end),
            (x_end, half_end), (xr, half_rect), (-xr, half_rect), (-x_end, half_end)]


x_in = xe + 2.0                                     # inner gap runs 2 mm past the plate end, into the header cavity
h_in_end = (Hp / 2 - w) - slope * (x_in - xr)
outer_pts = outline(Hp / 2, he / 2, xe)
inner_pts = outline(Hp / 2 - w, h_in_end, x_in)

solids = []
for z in zs:
    solids.append(cq.Workplane("XY").workplane(offset=z).polyline(outer_pts).close().extrude(tp).val())
for sx in (-1, 1):
    solids.append(cq.Workplane("XY").workplane(offset=z_lo - 2.5).center(sx * xh, 0).ellipse(hl / 2, hh / 2)
                  .extrude(z_hi - z_lo + 5.0).val())
    solids.append(cq.Workplane("XY").workplane(offset=z_hi + 2.5).center(sx * xh, 0).circle(pod / 2).extrude(10.0).val())
body = solids[0].fuse(*solids[1:])
voids = [cq.Workplane("XY").workplane(offset=z + w).polyline(inner_pts).close().extrude(gc).val() for z in zs]
for sx in (-1, 1):
    voids.append(cq.Workplane("XY").workplane(offset=z_lo + w).center(sx * xh, 0).ellipse(hl / 2 - hw, hh / 2 - hw)
                 .extrude(z_hi - z_lo - 2 * w).val())
    voids.append(cq.Workplane("XY").workplane(offset=z_hi - 1.0).center(sx * xh, 0).circle(pid / 2).extrude(14.0).val())
core = body.cut(voids[0].fuse(*voids[1:]))

# sCO2 pins: staggered rows over the 134 mm rectangular section (the tapers hold flow ribs in S2, not modeled)
R = pd / 2
nrow = int((Lr - pd - 0.6) // sl) + 1
x0 = -(nrow - 1) * sl / 2
ymax = Hp / 2 - w - R - 0.3
proto = cq.Solid.makeCylinder(R, gc + 0.1, V(0, 0, 0))
pins = []
for z in zs:
    for i in range(nrow):
        x = x0 + i * sl
        off = 0.0 if i % 2 == 0 else st / 2
        n = int((ymax - off) // st)
        ys = [off + j * st for j in range(-n - (1 if off else 0), n + 1)] if off else [j * st for j in range(-n, n + 1)]
        for y in ys:
            if abs(y) <= ymax:
                pins.append(proto.translate(V(x, y, z + w - 0.05)))

# salt side: slanted 1.0 mm struts, 45 deg to the plates, leaning +x, +y, -x or -y in turn, between neighboring plates
t = math.tan(math.radians(tilt)) * gs     # horizontal run across the gap (1.8 mm)
protos = []
for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
    u = V(dx * t, dy * t, gs)
    ln = u.Length
    c = cq.Solid.makeCylinder(spd / 2, 2 * ln, V(dx * t / 2, dy * t / 2, gs / 2) - u * (1.0 / ln) * ln, u * (1.0 / ln))
    slab = cq.Solid.makeBox(20, 20, gs + 0.1, V(-10, -10, -0.05))
    protos.append(c.intersect(slab))
nsx = int((Lr - 2 * 3.0 - t) // spp) + 1
nsy = int((Hp - 2 * 3.0 - t) // spp) + 1
struts = []
for g in range(NP - 1):
    zb = zs[g] + tp
    for i in range(nsx):
        for j in range(nsy):
            k = (i + 2 * j) % 4
            sx_ = -(nsx - 1) * spp / 2 + i * spp
            sy_ = -(nsy - 1) * spp / 2 + j * spp
            struts.append(protos[k].translate(V(sx_ - 0.5 * t * (1, 0, -1, 0)[k], sy_ - 0.5 * t * (0, 1, 0, -1)[k], zb)))

parts = [core] + pins + struts


def _section_by_parts(shape, axis, at=None):
    """Half section: cut the plate-and-header body with the box and keep, cut or drop each pin and strut by its
    bounding box, so the boolean never sees 7,500 small solids at once."""
    i = "xyz".index(axis)
    a = at or 0.0
    big = 1000.0
    off = [0.0, 0.0, 0.0]
    off[i] = a + big / 2
    box = cq.Solid.makeBox(big, big, big, V(*[o - big / 2 for o in off]))
    keep = [core.cut(box)]
    for s in pins + struts:
        bb = s.BoundingBox()
        lo, hi = (bb.xmin, bb.ymin, bb.zmin)[i], (bb.xmax, bb.ymax, bb.zmax)[i]
        if hi <= a:
            keep.append(s)
        elif lo < a:
            keep.append(s.cut(box))
    return cq.Workplane().add(cq.Compound.makeCompound(keep)), (i, a)


refpart._section = _section_by_parts
d["model_pins"] = Dim(len(pins), "count in this model (5 plates of 1,228)", "0", unit="count")
d["model_struts"] = Dim(len(struts), "count in this model (4 salt gaps)", "0", unit="count")

part = Part(
    slug="ucdavis-cmu-molten-salt-sco2-primary-hx",
    name="UC Davis / CMU molten-salt to sCO2 primary heat exchanger (Gen 2), one printed unit of five plate pairs, "
         "Haynes 282 (LPBF)",
    catalog_id="ucdavis-cmu-molten-salt-sco2-primary-hx",
    material="Haynes 282",
    process="LPBF (EOS M290 at Carnegie Mellon)",
    grade="B",
    grade_reason="S1 and S2 state the plate length, taper and height, both channel widths, the wall, and the sCO2 pin "
                 "diameter and pitches, and S1 that each printed unit has five hot-cold plate pairs. The header length is "
                 "labeled in S1's CAD figure and its height is scaled from it; the salt-side lattice spacing, the "
                 "plate-end height, the header wall and the ports are plausible, and pin fillets and flow ribs are not "
                 "modeled.",
    sources=S,
    dims=d,
    plausible=["salt-side struts on a 4 mm grid, each leaning 45 deg one way (S2 states the 45 deg tilt in both "
               "directions, not the spacing or pattern)", "plates tapering to 28 mm where they enter the headers",
               "elliptical headers 43 x 31 mm with 2 mm walls, no internal pillars or arches",
               "a 12 mm port on top of each header", "no pins or flow ribs in the tapers, no pin fillets",
               "the fifth salt channel (against the next unit or the shroud) not drawn"],
    pins_down=["four printed PHE units of five hot-cold plate pairs, Haynes 282 on an EOS M290 at CMU, each pressure "
               "tested to 200 bar at 720 C, then welded into a stack with hot-air side headers (S1)",
               "plates 180 mm long with 23 mm tapers and a 134 x 50 mm rectangular section; 1.8 mm sCO2 and salt "
               "channels; 0.5 mm walls (S1, S2)", "sCO2 pins 1.2 mm on ST 2.46 and SL 2.13 mm, 1.8 mm tall (S1)",
               "salt-side lattice of 1.0 mm pins tilted 45 deg (S1, S2)", "24 cm overall with the headers; headers "
               "4.3 cm along the flow (S1 Fig. 47)", "the full design: 26 plate pairs, 20.7 kW (S2)"],
    still_guessed=["salt-side lattice spacing and pattern", "header cross-section and its internal supports",
                   "port size and position", "the integrated flange of the two end units"],
    min_wall=w,
    min_hole=round(st - pd, 2),
    section_axis="y",
    section_at=0.0,
    view=(0.9, -1.2, 1.0),
    role="Primary heat exchanger of a concentrating-solar power plant: it moves heat from 720 C molten chloride salt from "
         "storage into the supercritical-CO2 power cycle at 200 bar. The sCO2 flows through pin-filled plates fed by "
         "aerodynamic headers that sit in the salt stream, so stacks can be added in height (S1, S2).",
    method="""
1. S1 (Sec. VII) says four PHE units of five hot-cold plate pairs were printed in Haynes 282 and welded into the
   tested stack; one middle unit (no flange) is modeled.
2. Each sCO2 plate is 180 mm long: a 134 x 50 mm rectangular section with 23 mm tapers at both ends (S2), two 0.5 mm
   walls around a 1.8 mm channel (S1 Tables 22 and 26). Plates repeat every 4.6 mm, leaving 1.8 mm salt channels.
3. The channel holds 1.2 mm pins on a 2.46 mm transverse and 2.13 mm longitudinal staggered pitch (S1 Table 22): 63 rows,
   1,228 pins per plate over the rectangular section. The salt channels hold 1.0 mm struts at 45 deg (S1 Table 26, S2);
   their 4 mm spacing and the alternating lean are plausible. Pins and struts are separate solids 0.05 mm into the walls.
4. The headers are elliptical tubes across the stack, 43 mm along the flow (labeled in S1 Fig. 47a) and 31 mm tall
   (scaled from Fig. 47c), centered so the unit is 240 mm long; the plates' channels open into them. The 2 mm wall and
   the 12 mm ports are plausible.
""",
    section_suggestion="two plates and the salt channel between them over a 50 x 46 mm area (7.4 mm thick), full size on "
                       "the T3 plate",
    print_note="""
The unit (240 x 50 x 33 mm with ports) exceeds every FT-1 bed in height. Print two plates and the salt channel between
them, laid flat: 50 x 46 mm and 7.4 mm tall on T3. It holds about 940 of the report's 1.2 mm pins (two plates) in
closed 1.8 mm channels and about 140 of the 45 deg struts; the cut edges open the channels for powder removal. Haynes 282 is not an FT-1 alloy,
so print the geometry in 316L first.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(cq.Compound.makeCompound(parts)), HERE, tol=0.03, angtol=0.25)
