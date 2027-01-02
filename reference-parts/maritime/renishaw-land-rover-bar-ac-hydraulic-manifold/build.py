"""Hydraulic manifold for the Land Rover BAR America's Cup catamaran (Renishaw, LPBF, 2017). Grade D: S1 gives volumes and
masses only (original drilled block 9,600 cm3 and 25.6 kg; 316L redesign 2,040 cm3 and 16.3 kg); the redesign is drawn as a
lattice of main and cross tubes with port bosses and a web, sized to the 316L volume. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "Renishaw manifold redesign: volumes 9,600 / 4,650 / 2,040 cm3, masses 25.6 / 12.3 / 16.3 kg"),
    Source("S2", "Springer book chapter on the Land Rover BAR manifold", "Springer", "2022", "https://doi.org/10.1007/978-3-031-05863-9_6",
           "copyrighted, cited only", "the manifold raced in the 2017 America's Cup campaign"),
]
d = {
    "V_orig": Dim(9600.0, "S1 text: 9,600 cm3 (original drilled block)", "stated", unit="cm3"),
    "V_316L": Dim(2040.0, "S1 text: 2,040 cm3 (316L redesign)", "stated", unit="cm3"),
    "L": Dim(400.0, "est.: the original block as 400 x 200 x 120 mm = 9,600 cm3, the stated volume; the box shape is assumed", "+-30 %"),
    "W": Dim(200.0, "est.: as above", "+-30 %"),
    "H": Dim(120.0, "est.: as above", "+-30 %"),
    "tube_od": Dim(34.0, "est.: main gallery OD for a 24 mm bore (SAE-16 class ports, typical foil hydraulics)", "+-30 %"),
    "tube_id": Dim(24.0, "est.: gallery bore", "+-30 %"),
    "boss_od": Dim(44.0, "est.: port boss OD", "+-30 %"),
    "port_d": Dim(16.0, "est.: port bore, 8 ports on the top face", "+-30 %"),
    "web_t": Dim(8.0, "est.: connecting web between the galleries", "+-40 %"),
    "mount_d": Dim(11.0, "est.: M10 mounting holes through the web corners", "+-30 %"),
}
v = lambda k: float(d[k].value)
L, W, H, od, idd = v("L"), v("W"), v("H"), v("tube_od"), v("tube_id")
ys = [-60.0, -20.0, 20.0, 60.0]
zs = [-20.0, 20.0]
solid = None
def U(a, b):
    return b if a is None else a.union(b)
tubes_x = [cq.Workplane("YZ").workplane(offset=-L / 2).center(y, z).circle(od / 2).extrude(L) for y, z in [(ys[0], zs[0]), (ys[1], zs[1]), (ys[2], zs[0]), (ys[3], zs[1])]]
xs = [-120.0, -40.0, 40.0, 120.0]
tubes_y = [cq.Workplane("XZ").workplane(offset=W * 0.4).center(x, z).circle(od / 2 * 0.9).extrude(-W * 0.8) for x, z in [(xs[0], 0.0), (xs[1], 0.0), (xs[2], 0.0), (xs[3], 0.0)]]
web = cq.Workplane("XY").box(L * 0.92, W * 0.8, v("web_t")).edges("|Z").fillet(20.0)
for t in tubes_x + tubes_y:
    solid = U(solid, t)
solid = solid.union(web)
# port bosses on top at the gallery crossings
bosses = [(x, y) for x in (-120.0, 120.0) for y in (-60.0, -20.0, 20.0, 60.0)]
for x, y in bosses:
    solid = solid.union(cq.Workplane("XY").workplane(offset=-10).center(x, y).circle(v("boss_od") / 2).extrude(H / 2 + 10))
cuts = None
for t, (y, z) in zip(tubes_x, [(ys[0], zs[0]), (ys[1], zs[1]), (ys[2], zs[0]), (ys[3], zs[1])]):
    cuts = U(cuts, cq.Workplane("YZ").workplane(offset=-L / 2 - 1).center(y, z).circle(idd / 2).extrude(L + 2))
for x, z in [(xs[0], 0.0), (xs[1], 0.0), (xs[2], 0.0), (xs[3], 0.0)]:
    cuts = U(cuts, cq.Workplane("XZ").workplane(offset=W * 0.4 + 1).center(x, z).circle(idd / 2 * 0.9).extrude(-W * 0.8 - 2))
for x, y in bosses:
    cuts = U(cuts, cq.Workplane("XY").workplane(offset=-15).center(x, y).circle(v("port_d") / 2).extrude(H / 2 + 20))
for sx in (-1, 1):
    for sy in (-1, 1):
        cuts = U(cuts, cq.Workplane("XY").workplane(offset=-20).center(sx * (L * 0.46 - 14), sy * 78).circle(v("mount_d") / 2).extrude(40))
SHAPE = solid.cut(cuts)

part = Part(
    slug="renishaw-land-rover-bar-ac-hydraulic-manifold", sources=S, dims=d,
    name="Hydraulic manifold for the Land Rover BAR America's Cup catamaran (Renishaw, LPBF, 316L redesign)",
    catalog_id="renishaw-land-rover-bar-ac-hydraulic-manifold",
    material="316L",
    process="LPBF (Renishaw)",
    grade="D",
    grade_reason="S1 gives volumes and masses (9,600 / 4,650 / 2,040 cm3; 25.6 / 12.3 / 16.3 kg) but no drawing or photo was read; "
                 "the lattice of galleries, bosses and web is a plausible form sized to the 316L volume.",
    plausible=["four main galleries along X, four cross galleries along Y, eight top-face port bosses, a thin connecting web, four mounting holes",
               "the 400 x 200 x 120 mm envelope (the stated 9,600 cm3 read as one box)", "all gallery and port diameters"],
    pins_down=["LPBF manifold for foil and wing hydraulics of the 2017 America's Cup boat; aluminum (4,650 cm3, 12.3 kg) and then 316L (2,040 cm3, 16.3 kg) iterations replaced a 9,600 cm3, 25.6 kg drilled block (S1, S2)"],
    still_guessed=["the whole geometry: port count and positions, gallery routing, the outer envelope"],
    min_wall=5.0, min_hole=16.0,
    section_axis="y", section_at=-20.0, view=(1.0, -1.0, 0.8),
    role="Distributes hydraulic fluid to the foil and wing actuators of the racing catamaran with smoother passages and a lower pressure loss than the drilled block it replaced (S1).",
    method="Plain CadQuery: four X galleries (34 mm OD, 24 mm bore), four Y galleries, a filleted web plate, eight port bosses on the top face and "
           "four corner holes. The only evidence is volume and mass (S1); the real manifold is an organic, topology-optimized form that "
           "was not seen. The model's volume is listed in part.yaml for comparison with the stated 2,040 cm3.",
    section_suggestion="a full-size 11 mm slice through one gallery crossing (about 44 x 50 mm) fits T3 and tests 5 mm walls and 24 mm bores",
    print_note="Print a full-size 11 mm slab through a boss and gallery crossing on T3 (shows the 5 mm walls and powder removal from the 24 mm bore) "
               "or the whole manifold at 0.1x on D40.",
    notes="Aluminum iteration is not drawn (S1 does not say the alloy). Density is 316L; the 316L iteration's stated mass is 16.3 kg for 2,040 cm3, "
          "i.e. 8.0 g/cm3.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
