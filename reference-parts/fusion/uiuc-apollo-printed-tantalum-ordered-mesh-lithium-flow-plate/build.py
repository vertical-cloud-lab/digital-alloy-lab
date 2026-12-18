"""UIUC / Tokamak Energy APOLLO (Actively Pumped Open-surface Lithium LOop): the free-surface liquid-lithium PFC's
3D-printed refractory-metal (tantalum) ordered-mesh flow plate, about 7.5 cm (3 in) wide, fed by a computationally
optimized distributor (an earlier one DMLS-printed in 316 stainless steel) and run with flowing lithium (up to 10 cm/s,
12 g/s) under an ECR hydrogen or deuterium plasma (S1-S4).
Grade D: only the 7.5 cm width, the material and "ordered mesh" are published; the length, base, mesh height, strut
size and pitch are stand-ins (the strut and pitch borrow UIUC's earlier printed lattices).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Deuterium Implantation and Thermal Extraction in the Actively Pumped Open-Surface Lithium LOop "
           "(APOLLO) (27th PSI conference, 2026, poster 2.063 abstract)", "University of Illinois Urbana-Champaign, "
           "Tokamak Energy", "2026", "https://plan.events.mpg.de/event/187/contributions/2905/", "abstract, cited only",
           "a computationally optimized distributor spreads lithium from an inlet pipe across a 7.5 cm-wide, "
           "additively manufactured refractory metal ordered mesh in a free-surface flow channel; up to 10 cm/s and "
           "12 g/s under an ECR H/D plasma; HyDE distillation at up to 700 C"),
    Source("S2", "APOLLO doctoral dissertation (University of Illinois, 2025; IDEALS item 139569)",
           "University of Illinois Urbana-Champaign", "2025", "https://www.ideals.illinois.edu/items/139569",
           "thesis, cited only (read via search summary; the repository refuses the runner)",
           "a new 3D ordered-mesh flow plate printed from tantalum and installed in the APOLLO PFC, wetted over its "
           "whole surface; APOLLO commissioned January 2024"),
    Source("S3", "PFC Distributor Design and Testing for Integration in a Flowing Liquid Lithium Loop (APS DPP 2023, "
           "TO08.4)", "University of Illinois Urbana-Champaign", "2023", "https://meetings-archive.aps.org/dpp/2023/to08/4",
           "copyrighted, cited only (read via search summary; the page shows the runner a browser check)",
           "the earlier distributor was printed in 316 stainless steel by DMLS"),
    Source("S4", "Recent Results from the Actively Pumped Open-surface Lithium Loop (APOLLO) (APS DPP 2024, PO05.7)",
           "University of Illinois Urbana-Champaign", "2024", "https://meetings-archive.aps.org/dpp/2024/po05/7",
           "copyrighted, cited only (read via search summary; the page shows the runner a browser check)",
           "24 h of continuous flow as of July 2024; a 3D ordered foam flow plate for TEMHD drive"),
]
d = {
    "width": Dim(75.0, "S1: 7.5 cm-wide ordered mesh (3 in in the 2025 APS abstract)", "+-1"),
    "length": Dim(150.0, "est.: stand-in length of the flow plate along the flow (not published)", "+-50"),
    "base_t": Dim(2.0, "est.: base under the mesh", "+-1"),
    "mesh_h": Dim(4.0, "est.: one cell of mesh above the base", "+-2"),
    "strut": Dim(1.0, "est.: strut size borrowed from UIUC's printed LiMIT lattices (1 mm struts)", "+-0.5"),
    "pitch": Dim(3.0, "est.: pitch borrowed from UIUC's printed LiMIT lattices (3 mm)", "+-1"),
    "rim": Dim(2.0, "est.: solid rim around the mesh", "+-1"),
}
v = {k: x.value for k, x in d.items()}
L, W, tb, s, p = v["length"], v["width"], v["base_t"], v["strut"], v["pitch"]

plate = cq.Workplane("XY").box(L, W, tb, centered=(True, True, False))
zl, zw = L - 2 * v["rim"], W - 2 * v["rim"]
nx, ny = int((zl - s) // p), int((zw - s) // p)
nz = max(int(round((v["mesh_h"] - s) / p)), 1)
fx, fy, fh = nx * p + s, ny * p + s, nz * p + s
pore = p - s
mesh = cq.Workplane("XY").box(fx, fy, fh, centered=(True, True, False)).translate((0, 0, tb))
mesh = mesh.cut(cq.Workplane("XY").workplane(offset=tb + s).rarray(p, p, nx, ny).rect(pore, pore).extrude(fh))
tools = []
for k in range(nz):
    z = tb + s + pore / 2 + k * p
    for j in range(ny):
        y = -(ny - 1) / 2 * p + j * p
        tools.append(cq.Solid.makeBox(fx + 2, pore, pore, cq.Vector(-fx / 2 - 1, y - pore / 2, z - pore / 2)))
    for i in range(nx):
        x = -(nx - 1) / 2 * p + i * p
        tools.append(cq.Solid.makeBox(pore, fy + 2, pore, cq.Vector(x - pore / 2, -fy / 2 - 1, z - pore / 2)))
mesh = mesh.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools)))
body = plate.union(mesh)

part = Part(
    slug="uiuc-apollo-printed-tantalum-ordered-mesh-lithium-flow-plate",
    name="UIUC / Tokamak Energy APOLLO free-surface lithium PFC: 3D-printed tantalum ordered-mesh flow plate "
         "(7.5 cm wide; stand-in)",
    catalog_id="uiuc-apollo-printed-tantalum-ordered-mesh-lithium-flow-plate", material="Ta",
    process="Metal AM (3D-printed; process not stated)", grade="D",
    grade_reason="only the 7.5 cm width, the tantalum and the ordered-mesh form are published (S1, S2); the length, base, "
                 "mesh height, strut and pitch are stand-ins.",
    sources=S, dims=d,
    plausible=["a 150 mm long plate", "one cell of simple cubic mesh, 1 mm struts at 3 mm pitch", "a 2 mm base and rim"],
    pins_down=["a 3D-printed refractory-metal ordered mesh, 7.5 cm wide, in a free-surface lithium flow channel (S1)",
               "printed from tantalum and installed in the APOLLO PFC, where lithium wetted the whole plate (S2)",
               "lithium flowed at up to 10 cm/s and 12 g/s under an ECR H/D plasma (S1)"],
    still_guessed=["the plate's length and outline", "the mesh's cell type, strut size, pitch and height",
                   "how the plate mounts in the channel and meets the distributor"],
    min_wall=s, min_hole=pore, section_axis="y", section_at=0.0,
    method="A 150 x 75 x 2 mm stand-in plate carrying one cell of simple cubic mesh (1 mm square struts at 3 mm pitch) "
           "inside a 2 mm rim: a block minus three orthogonal arrays of square pores, as in the UIUC LiMIT plate's "
           "lattices. Only the 75 mm width is published.",
    print_note="150 x 75 mm, so it does not fit FT-1 whole. A full-size 36 x 36 mm corner of the mesh is cut (print/), "
               "6 mm tall: 1 mm struts bridging 2 mm pores over a 2 mm base, the kind of open lattice a lithium flow "
               "plate needs. The strut and pitch are stand-ins, so it tests the form, not APOLLO's exact mesh; FT-1 "
               "would print it in 316L, the alloy of APOLLO's earlier printed distributor (S3), not tantalum.",
    section_suggestion="a 36 x 36 mm corner of the mesh with its base, 6 mm tall",
    role="Flow plate of a free-surface liquid-lithium PFC: the printed mesh spreads and holds the flowing lithium "
         "surface under plasma.",
    view=(1, -1.3, 1.0),
)
finish(part, cq.Workplane("XY").add(body.val()), HERE)
