"""NASA Psyche solar electric propulsion (SEP) chassis: an EBM Ti-6Al-4V truss node (Maxar design, Zenith Tecnica
build) joining carbon-composite tubes. Reconstruction for issue 430 (grade D: topology from photos, no dimensions
published). Every number is a Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additively manufactured titanium components on NASA's Psyche", "Metal AM magazine (text read through "
           "the lab network)", "2023-11-13",
           "https://www.metal-am.com/additively-manufactured-titanium-components-on-nasas-psyche/",
           "copyrighted, cited only", "Ti6Al4V nodes by PBF-EB joining the carbon composite tubes of the SEP chassis; "
           "Maxar design, strut-truss heritage"),
    Source("S2", "Zenith Tecnica announces manufacture of 3D printed Ti6Al4V hardware with Maxar Space Systems for NASA "
           "Psyche Mission", "Zenith Tecnica", "2023-11-06",
           "https://zenithtecnica.com/zenith-tecnica-announces-manufacture-of-3d-printed-ti6al4v-hardware-with-maxar-space-systems-for-nasa-psyche-mission/",
           "copyrighted, cited only (photos NASA/JPL-Caltech)",
           "Fig. 1: SEP chassis with the CFRP strut truss and its nodes, people for scale (strut diameter estimate)"),
    Source("S3", "NASA's Psyche spacecraft chassis arrives at the agency's JPL (PIA24474)", "NASA/JPL-Caltech",
           "2021-03-28", "https://www.jpl.nasa.gov/images/pia24474-nasas-psyche-spacecraft-chassis-arrives-at-the-agencys-jpl/",
           "NASA/JPL-Caltech image (cited only; page refused the runner)",
           "SEP chassis built by Maxar Palo Alto: primary and secondary structure, about 80 % of the spacecraft's mass"),
]
d = {
    "strut_od": Dim(40.0, "S2 Fig. 1: struts about 8 px wide where a standing person is about 335 px (1.75 m, est.)",
                    "+-15"),
    "tube_wall": Dim(2.0, "est.: CFRP strut wall", "+-1"),
    "bond_length": Dim(55.0, "est.: bonded spigot about 1.4 x the tube diameter", "+-20"),
    "spigot_wall": Dim(2.0, "est.: thin EBM spigot wall", "+-0.8"),
    "collar_od": Dim(46.0, "est.: tube stop shoulder 3 mm proud of the strut", "+-5"),
    "collar_len": Dim(6.0, "est.", "+-3"),
    "hub_radius": Dim(32.0, "est.: hub just large enough for four spigots to meet", "+-8"),
    "hub_cavity_r": Dim(22.0, "plausible: hollow hub (EBM powder escapes through the spigot bores)", "unknown"),
    "spigot_offset": Dim(36.0, "est.: hub center to the collar", "+-8"),
    "n_spigots": Dim(4, "S2 Fig. 1: three to five struts meet at a node (four drawn)", "+-1", unit="count"),
    "pad": Dim(90.0, "plausible: square pad bolted to a chassis panel insert", "unknown"),
    "pad_thk": Dim(10.0, "plausible", "unknown"),
    "pad_bolt": Dim(6.6, "plausible: M6 clearance, four bolts", "unknown"),
    "neck_r": Dim(24.0, "plausible", "unknown"),
}
Rt = d["strut_od"].value / 2 - d["tube_wall"].value  # spigot OD = tube ID
Rb = Rt - d["spigot_wall"].value
Rh = d["hub_radius"].value
off = d["spigot_offset"].value
Lb = d["bond_length"].value
cl = d["collar_len"].value
pad, pt = d["pad"].value, d["pad_thk"].value
z_pad = -Rh - 18.0  # top of the pad below the hub

dirs = [(0.0, 0.0, 1.0), (math.cos(math.radians(40)), 0.0, math.sin(math.radians(40))),
        (0.0, math.cos(math.radians(40)), math.sin(math.radians(40))), (-1.0, 0.0, 0.12)]


def V(x, y, z):
    return cq.Vector(x, y, z)


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return V(*(c / n for c in v))


node = cq.Workplane("XY").add(cq.Solid.makeSphere(Rh, V(0, 0, 0), V(0, 0, 1), -90, 90, 360))
node = node.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(d["neck_r"].value, -z_pad, V(0, 0, z_pad), V(0, 0, 1))))
node = node.union(cq.Workplane("XY").box(pad, pad, pt).translate((0, 0, z_pad - pt / 2)).edges("|Z").fillet(8))
for v in dirs[: int(d["n_spigots"].value)]:
    u = unit(v)
    node = node.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(d["collar_od"].value / 2, off + cl, V(0, 0, 0), u)))
    node = node.union(cq.Workplane("XY").add(cq.Solid.makeCylinder(Rt, Lb, u * (off + cl), u)))
for v in dirs[: int(d["n_spigots"].value)]:
    u = unit(v)
    node = node.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(Rb, off + cl + Lb + 1, V(0, 0, 0), u)))
node = node.cut(cq.Workplane("XY").add(cq.Solid.makeSphere(d["hub_cavity_r"].value, V(0, 0, 0), V(0, 0, 1), -90, 90, 360)))
bp = pad / 2 - 12
node = node.cut(cq.Workplane("XY").pushPoints([(bp, bp), (-bp, bp), (bp, -bp), (-bp, -bp)])
                .circle(d["pad_bolt"].value / 2).extrude(pt + 2).translate((0, 0, z_pad - pt - 1)))

part = Part(
    slug="psyche-titanium-sep-chassis-nodes",
    name="NASA Psyche SEP chassis: EBM Ti-6Al-4V strut-truss node (one representative 4-way node)",
    catalog_id="psyche-titanium-sep-chassis-nodes",
    material="Ti-6Al-4V",
    process="EBM",
    grade="D",
    grade_reason="the role (nodes joining CFRP tubes of a strut truss), alloy and process are stated (S1, S2); the node "
                 "geometry is not published, so this is a plausible 4-way node sized from the strut diameter read off a "
                 "photo with people for scale (S2 Fig. 1).",
    sources=S,
    dims=d,
    plausible=["the whole node shape: hub, four bonded spigots with tube-stop collars, a bolted pad and a hollow hub",
               "strut directions (one vertical, two at 40 deg, one near-horizontal)"],
    pins_down=["Ti-6Al-4V, electron-beam powder bed fusion, Zenith Tecnica (Auckland) for Maxar (S1, S2)",
               "the nodes join carbon-composite tubes in the SEP chassis truss (S1, S2); flown on Psyche, launched "
               "2023-10-13",
               "struts about 40 mm across (S2 Fig. 1, scaled from people; +-15 mm)"],
    still_guessed=["how many nodes and how many node types; their size and arms", "joint type (bonded spigot vs. "
                   "sleeve vs. clevis)", "wall thicknesses and the interface to the chassis panels"],
    min_wall=d["spigot_wall"].value,
    min_hole=d["pad_bolt"].value,
    section_axis="y",
    view=(1.0, -1.3, 0.6),
    role="Structural node of the strut truss on Psyche's solar electric propulsion (SEP) chassis, the Maxar-built "
         "(Palo Alto) bus that carries the primary and secondary structure, power, Hall-thruster propulsion, thermal and "
         "guidance hardware and the high-gain antenna (S3). Each Ti-6Al-4V node, printed by EBM at Zenith Tecnica, joins "
         "several carbon-composite tubes and ties the truss to the chassis (S1, S2). Psyche launched on 2023-10-13.",
    method="""
1. Role, alloy and process from S1 and S2 (text). No node dimension or drawing is published.
2. Strut diameter about 40 mm, read off S2 Fig. 1 (struts about 8 px wide; a standing person about 335 px for an
   assumed 1.75 m, at about the same depth): grade D, +-15 mm.
3. A representative 4-way node is drawn: a hollow hub, four spigots sized to the tube bore (tube wall 2 mm assumed)
   with 55 mm bond lands and tube-stop collars, and a bolted pad. All of this is plausible, not evidence.
""",
    section_suggestion="one spigot with its collar and a 20 mm stub of hub (36 mm OD, 2 mm wall) standing upright on "
                       "the D40 plate, cut to 15 mm tall",
    print_note="""
The node is about 184 x 131 x 157 mm, so whole-part prints are about 0.1x (0.115x on the D40 plate). The useful full-size print is the
bonded-joint geometry: a spigot ring (36 mm OD, 2 mm wall, collar 46 mm) cut 15 mm tall on the D40 plate, which
checks a 2 mm thin wall and a collar overhang. EBM Ti-6Al-4V leaves a rough surface; a bond land would be machined.
""",
)

if __name__ == "__main__":
    finish(part, node, HERE, tol=0.05, angtol=0.15)
