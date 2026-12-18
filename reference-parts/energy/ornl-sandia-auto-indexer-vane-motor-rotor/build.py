"""ORNL / Sandia Auto Indexer vane-motor rotor for geothermal percussion drilling, topology optimized for low rotational
inertia (polar moment about half the original), LPBF in 18Ni300 maraging steel on an AddUp FormUp 350, then machined and
nitrided. Reconstruction for issue 578 (grade C): Sandia's Auto Indexer final report (S4) states the 3 in. rotor with six
vanes and that it is hollow; its cross-section (Fig. 7.1) and exploded view (Fig. 8.16, the same rotor as S2's Fig. 58a)
are scaled from that 3 in. for the bore, slots, body length and both ends. The optimized interior is not published: six
columns of closed cells, sized so the polar moment comes out about half the solid rotor's (S2), stand in for it.
Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

LIC = "DOE report on OSTI, cited only (figures measured, not copied)"
S = [
    Source("S1", "Geothermal additive manufacturing case study (2021 Geothermal Rising Conference slides)", "ORNL and Sandia National Laboratories, OSTI", "2021-10",
           "https://doi.org/10.2172/1888139", LIC,
           "slides read in full: the Auto Indexer (an elastomer-free downhole vane motor that turns a percussion hammer's bit) and its rotor, redesigned by topology optimization to cut rotating mass and inertia; LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel, machined after printing and nitrided; masses of both parts within 1.6% of the solid models; testing on a Sandia dynamometer planned"),
    Source("S2", "Study of additive manufacturing applications to geothermal technologies: final project report", "ORNL and Sandia National Laboratories, OSTI", "2021",
           "https://doi.org/10.2172/1778076", LIC,
           "section 8.7 and Fig. 58: the original and the topology-optimized rotor of a vane motor in a drilling tool; polar moment of inertia roughly half the original, rotor speed up 27% and the motor's maximum speed up 5%"),
    Source("S3", "Edison literature search: geothermal, hydropower, wind, grid and plant spares",
           "this repository, edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17",
           "edison/geothermal-hydro-plant-spares/answer.md", "search summary (ours)", "summary"),
    Source("S4", "Auto indexer for percussive hammers: final report (SAND2022-0046)", "Sandia National Laboratories, OSTI", "2022-01",
           "https://www.osti.gov/biblio/1838582", LIC,
           "section 8.3: a 3 in. (~7.6 cm) rotor with 6 vanes; section 8.2: the rotor is hollow to carry the hammer's air; Fig. 7.1 (motor cross-section) and Fig. 8.16 (exploded view) measured for the bore, vane slots, body length and the threaded and splined ends; Fig. 7.4: a 6.0 in. long vane motor in the modeling; Table 9.2: a 3 in. vane motor tested in Sandia's HOT facility"),
]
d = {
    "body_dia": Dim(76.2, "S4 sec. 8.3: a 3 in. (~7.6 cm) rotor with 6 vanes (stated)", "+-0.5"),
    "vanes": Dim(6, "S4 sec. 8.3 (stated); six in S4 Fig. 7.1", "exact", unit="count"),
    "body_len": Dim(144.0, "S4 Fig. 8.16: the vane edge spans 242 px along the axis against a 134 px body diameter; the end faces "
                    "(minor/major about 0.28) put the axis about 74 deg from the line of sight, so 242/0.96 = 252 px; "
                    "S4's modeling (Fig. 7.4) used a 6.0 in. (152 mm) motor", "+-8"),
    "bore_body": Dim(26.4, "S4 Fig. 7.1: a 133 px bore in the 384 px rotor (0.346 of 76.2)", "+-2"),
    "slot_w": Dim(4.0, "S4 Fig. 7.1: vane slots 20 px wide (0.052 of 76.2)", "+-0.5"),
    "slot_d": Dim(16.7, "S4 Fig. 7.1: slots 84 px deep (0.219 of 76.2)", "+-1.5"),
    "thread_end_dia": Dim(34.1, "S4 Fig. 8.16: 60 px against the 134 px body", "+-2"),
    "thread_end_len": Dim(40.7, "S4 Fig. 8.16: 69 px along the axis (0.593 mm per px after the tilt)", "+-4"),
    "drive_end_dia": Dim(38.7, "S4 Fig. 8.16: 68 px", "+-2"),
    "drive_end_len": Dim(56.9, "S4 Fig. 8.16: 96 px, a plain journal then splines", "+-4"),
    "spline_len": Dim(35.6, "S4 Fig. 8.16: 60 px", "+-4"),
    "splines": Dim(8, "plausible: four slots show on the near half in S4 Fig. 8.16", "+-2", unit="count"),
    "tip_dia": Dim(33.0, "S4 Fig. 8.16: 58 px", "+-2"),
    "tip_len": Dim(13.6, "S4 Fig. 8.16: 23 px", "+-3"),
    "bore_ends": Dim(22.0, "S4 Fig. 8.16: the open end shows a bore about two-thirds of the 33 mm tip", "+-3"),
    "inertia_ratio": Dim(0.5, "S2 sec. 8.7: polar moment roughly half the original (stated); the cells below are sized to it", "+-0.1", unit="ratio"),
    "cell_rows": Dim(5, "plausible: S2 Fig. 58b shows a lattice of round cells along the body", "+-2", unit="count"),
    "skin": Dim(3.0, "plausible", "+-1"),
    "web": Dim(2.0, "plausible: wall each side of a vane slot", "+-1"),
    "end_wall": Dim(6.0, "plausible", "+-2"),
    "rib": Dim(3.0, "plausible", "+-1"),
    "drain_hole": Dim(4.0, "plausible: one depowdering channel per cell column, out through both end faces, plugged after printing", "+-1"),
}
V = cq.Vector
Rb, Lb = d["body_dia"].value / 2, d["body_len"].value
ri_b, ri_e = d["bore_body"].value / 2, d["bore_ends"].value / 2
sw, sd, nv = d["slot_w"].value, d["slot_d"].value, int(d["vanes"].value)
rt, Lt = d["thread_end_dia"].value / 2, d["thread_end_len"].value
rd, Ld, Lsp, nsp = d["drive_end_dia"].value / 2, d["drive_end_len"].value, d["spline_len"].value, int(d["splines"].value)
rp, Lp = d["tip_dia"].value / 2, d["tip_len"].value
skin, web, ew, rib, dh = d["skin"].value, d["web"].value, d["end_wall"].value, d["rib"].value, d["drain_hole"].value
rows = int(d["cell_rows"].value)
z_b0, z_b1 = Lt, Lt + Lb
z_d1 = z_b1 + Ld
z_end = z_d1 + Lp

# outer profile (r, z) revolved about z; the threaded end gets two grooves next to its chamfer
g = 1.5
pts = [(ri_e, 0.0), (rt - 1.5, 0.0), (rt, 1.5), (rt, 4.0), (rt - g, 4.0), (rt - g, 6.0), (rt, 6.0), (rt, 9.0), (rt - g, 9.0),
       (rt - g, 11.0), (rt, 11.0), (rt, z_b0), (Rb - 1.0, z_b0), (Rb, z_b0 + 1.0), (Rb, z_b1 - 1.0), (Rb - 1.0, z_b1),
       (rd, z_b1), (rd, z_d1), (rp, z_d1), (rp, z_end - 1.0), (rp - 1.0, z_end),
       (ri_e, z_end), (ri_e, z_b1), (ri_b, z_b1), (ri_b, z_b0), (ri_e, z_b0)]
solid = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))

# six radial vane slots over the body's length, at 30 + 60k deg so a y = 0 section runs through two cell columns
slot_ang = [30.0 + 360.0 * k / nv for k in range(nv)]
slots = [cq.Solid.makeBox(sd + 2.0, sw, Lb + 2.0, V(Rb - sd, -sw / 2, z_b0 - 1.0)).rotate(V(0, 0, 0), V(0, 0, 1), a) for a in slot_ang]
solid = solid.cut(cq.Workplane().add(cq.Compound.makeCompound(slots)))

# drive end: eight milled spline slots with round ends, 4.5 mm wide and 2 mm deep, on the outer part of the journal
sp_w, sp_d = 4.5, 2.0
zc = z_d1 - Lsp / 2
spl = []
for k in range(nsp):
    s_ = (cq.Workplane("YZ", origin=(rd - sp_d, 0, zc)).slot2D(Lsp, sp_w, angle=90).extrude(sp_d + 2.0)
          .rotate((0, 0, 0), (0, 0, 1), 360.0 * k / nsp))
    spl.append(s_.val())
solid = solid.cut(cq.Workplane().add(cq.Compound.makeCompound(spl)))
original = solid  # the solid rotor's envelope (S2 Fig. 58a, S4 Fig. 8.16), kept for the inertia ratio

# topology-optimized interior (not published): six columns of closed cells between the vane slots, each column split by
# ribs into rows, skinned 3 mm under the rotor's surface and 3.8 mm over the bore, with 2 mm walls beside each slot
r_in, r_out = ri_b + 3.8, Rb - skin
cell_len = (Lb - 2 * ew - (rows - 1) * rib) / rows
cells = []
for j in range(rows):
    z0 = z_b0 + ew + j * (cell_len + rib)
    ring = cq.Workplane("XY").circle(r_out).circle(r_in).extrude(cell_len).translate((0, 0, z0))
    spokes = [cq.Solid.makeBox(2 * r_out + 4, sw + 2 * web, cell_len + 2, V(-2.0, -(sw + 2 * web) / 2, z0 - 1.0))
              .rotate(V(0, 0, 0), V(0, 0, 1), a) for a in slot_ang]
    cells.append(ring.cut(cq.Workplane().add(cq.Compound.makeCompound(spokes))).val())
solid = solid.cut(cq.Workplane().add(cq.Compound.makeCompound(cells)))
rc = (r_in + r_out) / 2
drains = [cq.Solid.makeCylinder(dh / 2, Lb + 2.0, V(rc * math.cos(math.radians(a - 30.0)), rc * math.sin(math.radians(a - 30.0)), z_b0 - 1.0))
          for a in slot_ang]
solid = solid.cut(cq.Workplane().add(cq.Compound.makeCompound(drains)))


def jz(shape):
    return cq.Shape.matrixOfInertia(shape)[2][2]


ratio = jz(solid.val()) / jz(original.val())
print(f"polar moment ratio (cells / solid) = {ratio:.3f}")
body = cq.Workplane("XY").add(solid.val().rotate(V(0, 0, 0), V(0, 1, 0), 90))  # laid along x for the render

part = Part(
    slug="ornl-sandia-auto-indexer-vane-motor-rotor",
    name="ORNL/Sandia Auto Indexer vane-motor rotor (18Ni300 maraging steel, LPBF, topology optimized)",
    catalog_id="ornl-sandia-auto-indexer-vane-motor-rotor",
    material="Maraging 300",
    process="LPBF (AddUp FormUp 350)",
    grade="C",
    grade_reason="Sandia's Auto Indexer final report (S4) states the 3 in. rotor, its six vanes and its bore, and its cross-section and "
                 "exploded-view figures, scaled from that 3 in., give the bore, slots, body length and both ends (S2's Fig. 58a shows the same "
                 "rotor). The topology-optimized interior is not published: closed cells sized to the stated halving of the polar moment "
                 "(S1, S2) stand in for it, and the spline count is plausible.",
    sources=S,
    dims=d,
    plausible=["the interior: six columns of five closed cells (3 mm skin, 3.8 mm over the bore, 2 mm walls beside each slot, 3 mm ribs, "
               "6 mm end walls) and a 4 mm depowdering channel per column, sized so the polar moment is about half the solid rotor's",
               "eight 4.5 mm x 2 mm spline slots", "two 2 mm grooves next to the threaded end's chamfer", "the 22 mm bore through both ends"],
    pins_down=["rotor of the Auto Indexer, Sandia's elastomer-free downhole vane motor that turns a percussion hammer's bit (S1, S4)",
               "3 in. (76.2 mm) rotor with six vanes, hollow to pass the hammer's air (S4)",
               "bore, vane slots, body length, threaded end and splined drive end scaled from S4's Figs. 7.1 and 8.16",
               "LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel, machined after printing and nitrided (S1)",
               "polar moment of inertia roughly half the original, rotor speed up 27% (S2); printed masses within 1.6% of the models (S1)"],
    still_guessed=["the optimized interior's real topology", "the spline count and size", "thread form and grooves",
                   "the body length to about 8 mm (S4's figure is drawn at an angle)"],
    min_wall=web,
    min_hole=dh,
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.5),
    role="Rotor of the Auto Indexer, a downhole vane motor in a geothermal percussion-drilling tool: air drives its six vanes, it turns "
         "the hammer's bit between blows, and its hollow core passes the hammer's air. Topology optimization roughly halved its "
         "polar moment of inertia (S1, S2, S4).",
    method=f"""
1. S4 (Sandia's Auto Indexer final report) states a 3 in. (76.2 mm) rotor with 6 vanes, hollow to carry the hammer's air.
2. S4 Fig. 7.1 (the motor's cross-section, rotor 384 px across) gives the 26.4 mm bore and the 4.0 mm x 16.7 mm vane slots.
3. S4 Fig. 8.16 (the exploded view; the same rotor is S2's Fig. 58a) gives the 144 mm body, the 34 mm threaded end (41 mm long),
   the 38.7 mm splined drive end (57 mm) and the 33 mm tip (14 mm), scaled from the 134 px body diameter. The view is about
   16 deg off side-on (from its end ellipses), so lengths along the axis are divided by 0.96.
4. The interior is plausible: six columns of five closed cells between the slots, with a depowdering channel each, sized so
   the polar moment is {ratio:.2f} of the same rotor solid (S2 states roughly half). The real optimized topology is not published.
""",
    section_suggestion="an 11 mm slab across the body through the middle row of cells, 66 x 34 mm on T3 (print/cell-slab-11mm): three cells, two vane slots and half the bore",
    print_note="""
The rotor (76 mm across, 255 mm long) does not fit FT-1 whole at a useful scale. The print piece is an 11 mm slab cut
across the body through the middle row of cells, 66 x 34 mm on T3 (print/cell-slab-11mm): three closed cells cut open
at both faces, two 4.0 mm x 16.7 mm vane slots with 2 mm walls beside them, the 3 mm skin and half the 26.4 mm bore.
18Ni300 maraging steel is close to FT-1's steel targets (316L and 17-4PH first).
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.04, angtol=0.2)
