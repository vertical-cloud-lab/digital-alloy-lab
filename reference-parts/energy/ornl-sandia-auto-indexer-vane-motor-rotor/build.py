"""ORNL / Sandia Auto Indexer vane-motor rotor for geothermal percussion drilling, topology optimized for low rotational
inertia (about 50% less), LPBF in 18Ni300 maraging steel on an AddUp FormUp 350, then machined and nitrided. Reconstruction
for issue 578 (grade D): the OSTI report (S1, US government work) gives the process, alloy, the inertia saving and that
printed masses agree with CAD within 1.6%; no dimension was read. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Geothermal additive manufacturing case study (Geothermal Rising 2021; Polsky et al.)", "ORNL and Sandia National Laboratories, OSTI", "2021",
           "https://doi.org/10.2172/1888139", "US government work",
           "topology-optimized Auto Indexer vane-motor rotor; LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel; post-machined and nitrided; about 50% lower rotational inertia; printed masses within 1.6% of CAD; read through the Edison literature answer"),
    Source("S2", "Study of additive manufacturing applications to geothermal technologies: final project report", "ORNL and Sandia, OSTI", "2021",
           "https://doi.org/10.2172/1778076", "US government work", "context: AM for geothermal drilling tools"),
    Source("S3", "Edison literature search: geothermal, hydropower, wind, grid and plant spares",
           "this repository, edison/geothermal-hydro-plant-spares/answer.md", "2026-12-17",
           "edison/geothermal-hydro-plant-spares/answer.md", "search summary (ours)", "summary"),
]
d = {
    "rotor_dia": Dim(60.0, "est.: downhole vane motor for a ~100 mm tool", "+-25 %"),
    "rotor_len": Dim(90.0, "est.", "+-25 %"),
    "stub_dia": Dim(28.0, "est.", "+-6"),
    "stub_len": Dim(22.0, "est.", "+-8"),
    "vane_slots": Dim(6, "plausible", "+-2", unit="count"),
    "slot_w": Dim(3.2, "plausible", "+-0.6"),
    "slot_d": Dim(11.0, "plausible", "+-3"),
    "lighten_holes": Dim(6, "plausible: stand-in for the topology-optimized voids", "+-2", unit="count"),
    "lighten_dia": Dim(14.0, "plausible", "+-4"),
    "lighten_pcd": Dim(34.0, "plausible", "+-6"),
    "inertia_saving": Dim(50.0, "S1 (stated, topology optimization)", "+-10", unit="%"),
}
Dr, L, Ds, Ls = d["rotor_dia"].value, d["rotor_len"].value, d["stub_dia"].value, d["stub_len"].value
ns, sw, sd = int(d["vane_slots"].value), d["slot_w"].value, d["slot_d"].value
nh, dh, pcd = int(d["lighten_holes"].value), d["lighten_dia"].value, d["lighten_pcd"].value
V = cq.Vector
body = cq.Workplane("XY").circle(Dr / 2).extrude(L)
body = body.union(cq.Workplane("XY").circle(Ds / 2).extrude(Ls + 1).translate((0, 0, -Ls)))
body = body.union(cq.Workplane("XY").circle(Ds / 2).extrude(Ls + 1).translate((0, 0, L - 1)))
slots = []
for k in range(ns):
    a = math.radians(360.0 * k / ns)
    s = cq.Workplane("XY").box(sd + 3.0, sw, L - 12.0, centered=(False, True, False)).translate((Dr / 2 - sd, 0, 6.0))
    slots.append(s.rotate((0, 0, 0), (0, 0, 1), 360.0 * k / ns).val() if False else
                 cq.Solid.makeBox(sd + 3.0, sw, L - 12.0, V(Dr / 2 - sd, -sw / 2, 6.0)).rotate(V(0, 0, 0), V(0, 0, 1), 360.0 * k / ns))
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(slots)))
holes = [cq.Solid.makeCylinder(dh / 2, L - 24.0 + 0.0, V(pcd / 2 * math.cos(math.radians(30 + 360.0 * k / nh)), pcd / 2 * math.sin(math.radians(30 + 360.0 * k / nh)), 12.0)) for k in range(nh)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(holes)))
# lightening cavities get a 4 mm radial depowdering port each, out through the land between two slots (plugged after printing)
ports = [cq.Solid.makeCylinder(2.0, Dr / 2, V(0, 0, L / 2), V(math.cos(math.radians(30 + 360.0 * k / nh)), math.sin(math.radians(30 + 360.0 * k / nh)), 0)) for k in range(nh)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(ports)))
# through bore for the drive shaft
body = body.cut(cq.Workplane("XY").circle(6.0).extrude(L + 2 * Ls + 2).translate((0, 0, -Ls - 1)))

part = Part(
    slug="ornl-sandia-auto-indexer-vane-motor-rotor",
    name="ORNL/Sandia Auto Indexer vane-motor rotor (18Ni300 maraging steel, LPBF, topology optimized)",
    catalog_id="ornl-sandia-auto-indexer-vane-motor-rotor",
    material="Maraging 300",
    process="LPBF (AddUp FormUp 350)",
    grade="D",
    grade_reason="S1 (a US government work) states the process, alloy, machine, post-processing, the topology-optimization goal (about 50% less rotational inertia) and that printed masses were within 1.6% of CAD. No overall size or drawing was read; a 60 mm x 90 mm slotted rotor with lightening voids is a typical vane-motor rotor shape, with the voids standing in for the optimized topology.",
    sources=S,
    dims=d,
    plausible=["60 mm rotor, 90 mm long, with 28 mm journals", "six 3.2 mm vane slots 11 mm deep", "six 14 mm lightening cavities with 4 mm radial depowdering ports", "6 mm shaft bore"],
    pins_down=["topology-optimized rotor of the Auto Indexer downhole vane motor, which turns a percussion bit between blows (S1)", "LPBF on an AddUp FormUp 350 in gas-atomized 18Ni300 maraging steel (S1)", "machined and nitrided after printing (S1)", "about 50% lower rotational inertia; printed masses within 1.6% of CAD (S1)"],
    still_guessed=["all dimensions", "the optimized voids' shape", "vane slot count and geometry", "journal and shaft details"],
    min_wall=round(d["rotor_dia"].value / 2 - (pcd / 2 + dh / 2), 1),
    min_hole=4.0,
    section_axis="x",
    section_at=0.0,
    view=(1.0, -1.1, 0.7),
    role="Rotor of the Auto Indexer, a downhole vane motor in a geothermal percussion-drilling tool: it rotates the bit between hammer blows, and topology optimization cut the inertia by about half (S1, S3).",
    method="""
1. S1 gives the process, alloy and the inertia result; the rotor's size and shape are not read.
2. A 60 mm x 90 mm cylinder with 28 mm journals at both ends carries six axial vane slots and a shaft bore.
3. Six 14 mm lightening cavities (with 4 mm radial depowdering ports through the lands) stand in for the topology-optimized voids.
""",
    section_suggestion="a 35.8 mm circle, 15 mm tall, cut from the rotor's cross-section through the slots and cavities, full size on D40 (the rotor is 60 mm across, so cut a 15 mm slab and trim)",
    print_note="""
The rotor (60 mm across, 90 mm long) does not fit FT-1 whole. The most useful print is a 15 mm slab of the rotor, trimmed
to the D40 circle, with the cavities and slots at full size, standing on its axis. 18Ni300 maraging steel is close to FT-1's
steel targets (316L and 17-4PH first). Cavities of 14 mm with 4 mm ports are easy for FT-1.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
