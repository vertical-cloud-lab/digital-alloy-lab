"""McGill / NRC / Siemens Energy Canada five-nozzle premix/micromix hydrogen injector array (IN625, LPBF on EOS M290).
Reconstruction for issue 578 (grade C): the paper (S1) says each injector was printed on its own and seated in a
machined dump plate, in a cross pattern. The layout (27.4 mm pitch, 23.5 mm injector face, 15.9 mm exit, bluff body)
is scaled from its dimensioned rig figure (Fig. 1, labels in mm) and its Fig. 7 (pitch in units of D); the injector
length, swirler and fuel-hole pattern are plausible. Only the five printed injectors are modeled; the machined dump
plate and fuel plenum are not. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Characterization of a 5-nozzle array using premix/micromix injection for hydrogen (Applications in "
           "Energy and Combustion Science 18, 100260)", "McGill University, National Research Council Canada and "
           "Siemens Energy Canada", "2024", "https://doi.org/10.1016/j.jaecs.2024.100260",
           "CC BY-NC-ND 4.0; the paper adds that its content is copyrighted by NRC and Siemens Energy Canada and "
           "licensed for publication and distribution only; cited only, no figure copied",
           "read in full from the NRC Publications Archive copy (https://nrc-publications.canada.ca/eng/view/ft/?id=937ee951-"
           "ac8f-4ef5-9a3b-1e76728730bb). Sec. 2.1: individual injectors printed in Inconel 625 on EOS M290 machines "
           "(L-PBF), surfaces that mate with the fuel plenum or the dump plate machined; five nozzles in a cross pattern, "
           "nozzles 1-3 with the same clocking of injection holes and nozzles 4 and 5 rotated 180 deg; primary (premix) "
           "fuel injected upstream of a swirling section, secondary (micromix) jets in crossflow near the exit; a bluff "
           "body at the center of each injector (Fig. 1d); 4 primary and 5 secondary 8 mm fuel lines. Fig. 1 is the rig "
           "CAD with dimensions in mm (184, 181, 92), the scale for our measurements of Fig. 1c"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "injectors": Dim(5, "S1 (stated: five-nozzle array; each injector printed separately)", "0", unit="count"),
    "pitch": Dim(27.4, "S1 Fig. 1c, measured: 40.1 px between nozzle centers at 1.463 px/mm (the 184 and 181 mm labels "
                 "of Fig. 1b); also 1.72 D in Fig. 7", "+-0.7"),
    "face_od": Dim(23.5, "S1 Fig. 1c, measured: the drawn nozzle circles are 34-35 px across (23.2-23.9 mm)", "+-0.8"),
    "exit_dia": Dim(15.9, "S1 Fig. 7 (pitch = 1.72 D) with the measured pitch; 16.0 mm from Fig. 8a's field against the "
                    "stated 60 mm laser-sheet height", "+-0.8"),
    "bluff_dia": Dim(5.1, "S1 Fig. 1d, measured ratio 0.32 of the drawn circle, taken as the exit (schematic, not "
                     "dimensioned)", "+-1.5"),
    "dump_plate_dia": Dim(99.5, "S1 Fig. 1c, measured (machined part, not modeled)", "+-1.5"),
    "dump_plate_bolts": Dim(60.3, "S1 Fig. 1c, measured: four bolts at 45 deg to the nozzle arms on a 60.3 mm square "
                            "(not modeled)", "+-1.5"),
    "length": Dim(50.0, "est.: the injectors sit inside the rig's internal fuel plenum (Fig. 1a schematic outline, "
                  "not dimensioned)", "+-20"),
    "swirl_vanes": Dim(8, "plausible: vanes of the swirling section", "+-4", unit="count"),
    "swirl_angle": Dim(45.0, "plausible", "+-15", unit="deg"),
    "vane_t": Dim(0.8, "plausible", "+-0.3"),
    "primary_holes": Dim(8, "plausible: radial premix holes fed from the fuel plenum around the injector base", "+-4",
                         unit="count"),
    "primary_dia": Dim(0.8, "plausible", "+-0.3"),
    "micromix_holes": Dim(12, "plausible: secondary jets in crossflow near the exit", "+-6", unit="count"),
    "micromix_dia": Dim(0.6, "plausible", "+-0.2"),
    "gallery": Dim(1.5, "plausible: square annular gallery in the wall feeding the micromix jets", "+-0.5"),
    "feed_dia": Dim(1.2, "plausible: axial passage from the base to the gallery (one dedicated secondary line per "
                    "injector, S1)", "+-0.4"),
}
V = cq.Vector
P, R, rb = d["pitch"].value, d["face_od"].value / 2, d["exit_dia"].value / 2
rc, L = d["bluff_dia"].value / 2, d["length"].value
nv, sa, vt = int(d["swirl_vanes"].value), d["swirl_angle"].value, d["vane_t"].value
npr, dpr = int(d["primary_holes"].value), d["primary_dia"].value
nmm, dmm = int(d["micromix_holes"].value), d["micromix_dia"].value
g, df = d["gallery"].value, d["feed_dia"].value
z_sw0, z_sw1 = -L + 12.0, -L + 22.0     # swirling section (vanes)
z_pr, z_mm = -L + 6.0, -4.0             # primary hole plane, micromix plane and gallery center
rg0, rg1 = 10.0 - g / 2, 10.0 + g / 2   # gallery radii (1.3 mm of wall to the bore, 1.1 mm to the outside)


def injector():
    body = cq.Workplane("XY").workplane(offset=-L).circle(R).circle(rb).extrude(L)
    # bluff body: a center rod flush with the exit, with a short cone below the vanes
    rod = cq.Workplane("XY").workplane(offset=z_sw0).circle(rc).extrude(-z_sw0)
    cone = cq.Solid.makeCone(0.4, rc, 4.0, V(0, 0, z_sw0 - 4.0))
    rod = rod.union(cq.Workplane().add(cone))
    # swirl vanes: flat plates tilted by the swirl angle about their radial axis, trimmed to the annulus
    vanes = []
    for k in range(nv):
        a = 360.0 * k / nv
        v = cq.Solid.makeBox(rb - rc + 1.0, vt, 2 * (z_sw1 - z_sw0), V(rc - 0.5, -vt / 2, -(z_sw1 - z_sw0)))
        v = v.rotate(V(0, 0, 0), V(1, 0, 0), sa).translate(V(0, 0, 0.5 * (z_sw0 + z_sw1))).rotate(V(0, 0, 0), V(0, 0, 1), a)
        vanes.append(v)
    vfuse = vanes[0].fuse(*vanes[1:])
    annulus = cq.Workplane("XY").workplane(offset=z_sw0).circle(rb + 0.05).circle(rc - 0.05).extrude(z_sw1 - z_sw0).val()
    vanes_t = vfuse.intersect(annulus)
    inj = body.union(rod).union(cq.Workplane().add(vanes_t))
    # micromix gallery (square ring inside the wall), its jets into the bore, and its axial feed from the base
    gal = cq.Workplane("XY").workplane(offset=z_mm - g / 2).circle(rg1).circle(rg0).extrude(g).val()
    tools = [gal]
    for k in range(nmm):
        a = 2 * math.pi * (k + 0.5) / nmm
        tools.append(cq.Solid.makeCylinder(dmm / 2, rg0 + 0.3 - (rb - 0.5), V((rb - 0.5) * math.cos(a), (rb - 0.5) * math.sin(a), z_mm),
                                           V(math.cos(a), math.sin(a), 0)))
    tools.append(cq.Solid.makeCylinder(df / 2, z_mm + L + 1.0, V(10.0, 0, -L - 1.0)))
    for k in range(npr):  # primary holes straight through the wall, fed from the fuel plenum outside the injector
        a = 2 * math.pi * (k + 0.5) / npr
        tools.append(cq.Solid.makeCylinder(dpr / 2, R - rb + 1.0, V((rb - 0.5) * math.cos(a), (rb - 0.5) * math.sin(a), z_pr),
                                           V(math.cos(a), math.sin(a), 0)))
    tool = tools[0].fuse(*tools[1:])
    return inj.cut(cq.Workplane().add(tool)).val()


one = injector()
# cross pattern: 1 at the center, 2 and 3 along y (the laser sheet), 4 and 5 along x, rotated 180 deg (S1)
places = [((0, 0), 0.0), ((0, P), 0.0), ((0, -P), 0.0), ((-P, 0), 180.0), ((P, 0), 180.0)]
solids = [one.rotate(V(0, 0, 0), V(0, 0, 1), rot).translate(V(x, y, 0)) for (x, y), rot in places]
array = cq.Compound.makeCompound(solids)

part = Part(
    slug="mcgill-nrc-premix-micromix-h2-injector-array",
    name="McGill/NRC five-nozzle premix/micromix hydrogen injector array (five IN625 LPBF injectors)",
    catalog_id="mcgill-nrc-premix-micromix-h2-injector-array",
    material="IN625",
    process="LPBF (EOS M290)",
    grade="C",
    grade_reason="S1 states the five separately printed injectors, the cross pattern and the hole clocking; the pitch, "
                 "injector face, exit diameter and bluff body are measured from its rig CAD figure, scaled from the "
                 "figure's mm labels, and from its Fig. 7 (pitch in D). The injector length, swirler and fuel holes are "
                 "plausible, since S1 gives no hole count or size.",
    sources=S,
    dims=d,
    plausible=["injector length 50 mm", "eight 0.8 mm swirl vanes at 45 deg between the bluff-body rod and the bore",
               "eight 0.8 mm primary holes through the wall upstream of the swirler", "twelve 0.6 mm micromix jets 4 mm "
               "below the exit, fed by a 1.5 mm square gallery and one 1.2 mm axial passage from the base",
               "a plain cylindrical outside (the machined seats on the dump plate and fuel plenum are not drawn)"],
    pins_down=["five injectors, each printed separately in IN625 on EOS M290 machines, mating surfaces machined (S1)",
               "cross pattern; nozzles 1-3 share the hole clocking, 4 and 5 are rotated 180 deg (S1)",
               "27.4 mm pitch, about 23.5 mm injector face, about 15.9 mm exit, a bluff body at each center, a 99.5 mm "
               "dump plate with four bolts (S1 Fig. 1c, 1d and 7, measured)",
               "primary fuel upstream of a swirling section, secondary jets in crossflow near the exit; four primary "
               "lines share an internal fuel plenum, each injector has its own secondary line (S1)",
               "roughness 5-20 um supported and 40-80 um unsupported; effective areas within +-4 % (S1)"],
    still_guessed=["injector length and outside shape", "swirler design", "fuel-hole counts and sizes",
                   "the micromix gallery and feed path"],
    min_wall=1.1,
    min_hole=dmm,
    section_axis="y",
    section_at=0.0,
    view=(0.9, -1.2, 0.8),
    role="Fuel injectors of a hydrogen-capable gas-turbine burner research rig at NRC: each injector premixes part of "
         "the fuel upstream of a swirler and adds the rest as micromix jets near its exit, so the split can run from "
         "premix to micromix on fuels from natural gas to pure hydrogen (S1).",
    method="""
1. S1 (Sec. 2.1) says the injectors were printed one by one in IN625 and seated in a machined dump plate in a cross
   pattern, with nozzles 4 and 5 clocked 180 deg from nozzles 1-3. All five are modeled; the dump plate is not.
2. S1's Fig. 1 is the rig's CAD with labels in mm (184, 181, 92 mm), which gives 1.463 px/mm. In its top cut (Fig. 1c)
   the nozzle centers are 40.1 px apart (27.4 mm) and the drawn nozzle circles 34-35 px (about 23.5 mm, taken as the
   injector face). Fig. 7 puts the side nozzles at 1.72 D from the center, so D = 15.9 mm, the exit diameter here.
   Fig. 1d's bluff body is 0.32 of the circle drawn around it (5.1 mm if that circle is the exit).
3. Each injector is a 50 mm long tube (length estimated) with the 15.9 mm bore, a 5.1 mm bluff-body rod flush with the
   exit held by eight 45 deg swirl vanes, eight primary holes through the wall below the vanes, and twelve micromix
   jets near the exit fed by a gallery in the wall and an axial passage from the base. Hole counts and sizes are
   plausible: S1 gives none.
""",
    section_suggestion="a 9 x 21 x 14.5 mm segment of the center injector's exit wall with the micromix gallery, jets "
                       "and feed passage, full size in the D40 circle",
    print_note="""
Each injector is 50 mm long, taller than any FT-1 bed (15 mm), and the bluff-body rod is held only by the swirl vanes,
so a slice at the exit would leave it loose. Print a segment of the center injector's exit wall instead: it carries the
1.5 mm gallery, the 0.6 mm micromix jets and the 1.2 mm feed passage, the finest features here. IN625 is a nickel alloy
outside FT-1's first alloys.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(array), HERE, tol=0.02, angtol=0.2)
