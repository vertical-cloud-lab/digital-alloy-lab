"""McGill / Canadian partners five-injector premix/micromix hydrogen injector array (IN625, LPBF on an EOS M290).
Reconstruction for issue 578 (grade D): the paper (S1, CC BY) states five injectors combining primary premixed injection
with secondary micromix passages, the alloy, the machine and the rig flows (up to about 2,500 SLPM); no dimension is
used from it, so all sizes are estimates. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Characterization of a 5-nozzle array using premix/micromix injection", "Applications in Energy and Combustion Science",
           "2024", "https://doi.org/10.1016/j.jaecs.2024.100260", "CC BY 4.0",
           "five-injector array in IN625 by LPBF on an EOS M290; primary premix injection plus secondary micromix passages for hydrogen-rich fuels; atmospheric rig, hydrogen, natural gas and air up to about 2,500 SLPM; surface roughness 5-20 um supported and 40-80 um unsupported; effective areas within +-4% between units; external mating surfaces machined; read through the Edison literature answer"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "injectors": Dim(5, "S1 (stated: five-nozzle array)", "0", unit="count"),
    "pitch": Dim(26.0, "est.", "+-8"),
    "plate_y": Dim(34.0, "est.", "+-10"),
    "plate_t": Dim(14.0, "est.", "+-4"),
    "bore": Dim(10.0, "est.: premix air passage per injector", "+-3"),
    "primary_holes": Dim(8, "plausible: primary radial fuel holes per injector", "+-4", unit="count"),
    "primary_dia": Dim(1.0, "plausible", "+-0.4"),
    "micromix_holes": Dim(12, "plausible: secondary micromix axial holes per injector", "+-6", unit="count"),
    "micromix_dia": Dim(0.8, "plausible", "+-0.3"),
    "gallery_dia": Dim(4.0, "plausible: fuel galleries along the plate", "+-1"),
}
N, P, Wy, T = int(d["injectors"].value), d["pitch"].value, d["plate_y"].value, d["plate_t"].value
rb = d["bore"].value / 2
npr, dpr = int(d["primary_holes"].value), d["primary_dia"].value
nmm, dmm = int(d["micromix_holes"].value), d["micromix_dia"].value
rg = d["gallery_dia"].value / 2
Lx = (N - 1) * P + 2 * 14.0
plate = cq.Workplane("XY").box(Lx, Wy, T, centered=(True, True, False))
V = cq.Vector
xs = [(i - (N - 1) / 2) * P for i in range(N)]
zp, zm = 4.25, 9.0  # primary and micromix cavity heights
tools = []
for x in xs:
    t = cq.Workplane("XY").center(x, 0).circle(rb).extrude(T + 2).translate((0, 0, -1))  # premix passage
    ring_p = cq.Workplane("XY").workplane(offset=zp - 1.25).center(x, 0).circle(8.2).circle(rb + 1.2).extrude(2.5)
    ring_m = cq.Workplane("XY").workplane(offset=zm - 1.0).center(x, 0).circle(8.2).circle(rb + 1.2).extrude(2.0)
    t = t.union(ring_p).union(ring_m)
    for k in range(npr):  # primary radial holes into the bore
        a = 2 * math.pi * k / npr
        t = t.union(cq.Workplane().add(cq.Solid.makeCylinder(dpr / 2, 3.0, V(x + (rb - 0.5) * math.cos(a), (rb - 0.5) * math.sin(a), zp),
                                                             V(math.cos(a), math.sin(a), 0))))
    for k in range(nmm):  # micromix axial holes at the exit face
        a = 2 * math.pi * (k + 0.5) / nmm
        r = rb + 2.7
        t = t.union(cq.Workplane().add(cq.Solid.makeCylinder(dmm / 2, T - zm + 1.0 + 0.5, V(x + r * math.cos(a), r * math.sin(a), zm))))
    t = t.union(cq.Workplane().add(cq.Solid.makeCylinder(1.2, 6.0, V(x, 7.5, zp), V(0, 1, 0))))   # primary feed from gallery 1
    t = t.union(cq.Workplane().add(cq.Solid.makeCylinder(1.2, 6.0, V(x, -7.5, zm), V(0, -1, 0))))  # micromix feed from gallery 2
    plate = plate.cut(t)
g1 = cq.Workplane().add(cq.Solid.makeCylinder(rg, Lx - 3.0 + 1.0, V(-Lx / 2 - 1.0, 12.0, zp), V(1, 0, 0)))
g2 = cq.Workplane().add(cq.Solid.makeCylinder(rg, Lx - 3.0 + 1.0, V(-Lx / 2 + 2.0, -12.0, zm), V(1, 0, 0)))
plate = plate.cut(g1).cut(g2)

part = Part(
    slug="mcgill-nrc-premix-micromix-h2-injector-array",
    name="McGill five-injector premix/micromix hydrogen injector array (IN625, LPBF)",
    catalog_id="mcgill-nrc-premix-micromix-h2-injector-array",
    material="IN625",
    process="LPBF (EOS M290)",
    grade="D",
    grade_reason="S1 states five injectors, each with primary premix injection and secondary micromix passages, the alloy, machine and rig flows; no dimension was read from a figure. The plate, the bores, the fuel galleries and the hole patterns are plausible shapes sized for a laboratory rig.",
    sources=S,
    dims=d,
    plausible=["132 x 34 x 14 mm plate with five 10 mm premix passages on a 26 mm pitch", "eight 1.0 mm radial primary fuel holes per injector from an annular cavity", "twelve 0.8 mm axial micromix holes per injector at the exit face", "two 4 mm fuel galleries along the plate, one for primary and one for micromix fuel, entered from opposite ends"],
    pins_down=["five-injector array combining primary premix and secondary micromix injection (S1)", "IN625 by LPBF on an EOS M290; external mating surfaces machined (S1)", "roughness 5-20 um on supported surfaces, 40-80 um unsupported; effective areas within +-4% between units (S1)", "rig flows up to about 2,500 SLPM of hydrogen, natural gas and air (S1)"],
    still_guessed=["all dimensions", "fuel-hole counts and sizes", "the gallery and cavity layout", "any swirl features in the premix passage"],
    min_wall=1.2,
    min_hole=dmm,
    section_axis="y",
    section_at=0.0,
    view=(0.8, -1.2, 0.9),
    role="Fuel-injection array of a hydrogen-capable gas-turbine burner research rig: each of five injectors mixes primary premixed fuel with a micromix stage so that the fuel split can be tuned from 0 to 100% micromix (S1).",
    method="""
1. S1 gives the concept, alloy, machine and rig flows; no dimensions.
2. A 132 x 34 x 14 mm plate carries five 10 mm premix passages; around each is an annular cavity feeding eight 1.0 mm
   radial primary holes and a second cavity feeding twelve 0.8 mm axial micromix holes that exit on the downstream face.
3. Two 4 mm galleries along the plate feed the two stages through short ducts; the primary gallery is entered
   from one end and the micromix gallery from the other.
""",
    section_suggestion="one injector with both fuel cavities, a 24 x 24 x 14 mm block around one bore (diagonal 34 mm), full size in the D40 circle",
    print_note="""
The array is 132 mm long: print a 24 x 24 mm block around one injector (diagonal 34 mm) at full size on the D40 plate; it is 14 mm
tall, which fits D40 (15 mm) but not T3 (11 mm). The 0.8 mm micromix holes sit at FT-1's powder-clearing threshold; print
the holes vertical (exit face up) so they stay round. IN625 is a nickel alloy outside FT-1's first alloys.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(plate.val()), HERE, tol=0.03, angtol=0.2)
