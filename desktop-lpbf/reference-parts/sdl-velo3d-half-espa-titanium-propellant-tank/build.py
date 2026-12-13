"""Space Dynamics Laboratory / Velo3D half-ESPA-class volume-optimized (cuboid) Ti-6Al-4V propellant tank with an
integral printed propellant management device (PMD). Reconstruction for issue 430 (grade D: the paper with the
figures refused the runner; only the abstract was read). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

PSI = 0.00689476  # MPa
S = [
    Source("S1", "Qualification of 3D-Printed Titanium Volume-Optimized Propulsion Tanks for Small Satellites "
           "(SmallSat 2024, paper 128; abstract)", "Space Dynamics Laboratory and Velo3D", "2024",
           "https://digitalcommons.usu.edu/smallsat/2024/all2024/128", "copyrighted, cited only",
           "abstract: Ti-6Al-4V, cuboid volume-optimized tank with integral printed PMD, MEOP 400 psi, half-ESPA "
           "size, heat-treated, post-machined, precision cleaned, qualification tested; a full-ESPA tank also printed"),
]
d = {
    "meop": Dim(400 * PSI, "S1 abstract 'maximum expected operating pressure of 400 psi' (stated)", "+-0", unit="MPa"),
    "length": Dim(350.0, "est.: cuboid sized for a half-ESPA satellite (about 15 L); not published", "+-30 %"),
    "width": Dim(300.0, "est.", "+-30 %"),
    "height": Dim(150.0, "est.", "+-30 %"),
    "edge_radius": Dim(30.0, "est.: rounded cuboid edges", "+-15"),
    "wall": Dim(2.5, "est.", "+-1"),
    "tie_pitch": Dim(55.0, "derived: flat plate between ties, 0.5 p (s/t)^2 <= 600 MPa at 2.5 x MEOP gives s <= 33 mm "
                           "at proof-burst margins; 55 mm with the 2.5 mm wall at MEOP only (est.)", "+-15"),
    "tie_dia": Dim(6.0, "plausible: internal tension posts carrying the flat walls", "unknown"),
    "port_od": Dim(16.0, "plausible: welded boss for a 1/4 in tube", "unknown"),
    "port_bore": Dim(6.4, "plausible: 1/4 in tube bore", "unknown"),
    "port_height": Dim(15.0, "plausible", "unknown"),
    "pmd_vanes": Dim(4, "plausible: S1 says an integral printed PMD; vane PMD drawn", "unknown", unit="count"),
    "vane_thk": Dim(1.0, "plausible", "unknown"),
    "tab_thk": Dim(6.0, "plausible: mounting tabs at mid-height", "unknown"),
    "tab_hole": Dim(5.5, "plausible: M5 clearance", "unknown"),
}
L, W, H = d["length"].value, d["width"].value, d["height"].value
t = d["wall"].value
re = d["edge_radius"].value

outer = cq.Workplane("XY").box(L, W, H).edges().fillet(re)
inner = cq.Workplane("XY").box(L - 2 * t, W - 2 * t, H - 2 * t).edges().fillet(re - t)
tank = outer.cut(inner)

# internal tension posts on a grid (top to bottom wall)
p = d["tie_pitch"].value
nx, ny = int((L - 2 * re) // p) + 1, int((W - 2 * re) // p) + 1
xs = [-(nx - 1) * p / 2 + i * p for i in range(nx)]
ys = [-(ny - 1) * p / 2 + j * p for j in range(ny)]
pts = [(x, y) for x in xs for y in ys if not (abs(x) < p * 0.6 and abs(y) < p * 0.6)]  # leave the PMD sump clear
posts = (cq.Workplane("XY").workplane(offset=-H / 2 + t / 2).pushPoints(pts)
         .circle(d["tie_dia"].value / 2).extrude(H - t))
tank = tank.union(posts)

# vane PMD: thin vanes standing on the bottom wall, radiating from the outlet at the bottom center
vt = d["vane_thk"].value
for k in range(int(d["pmd_vanes"].value)):
    ang = 45 + 90 * k
    vane = (cq.Workplane("XY").box(p * 0.55, vt, H - 2 * t - 4).translate((p * 0.55 / 2 + 4, 0, 0))
            .rotate((0, 0, 0), (0, 0, 1), ang))
    tank = tank.union(vane)

# ports: propellant outlet at the bottom center, pressurant inlet on the top near a corner
po, pb, ph = d["port_od"].value, d["port_bore"].value, d["port_height"].value
for (x, y, z, sgn) in ((0.0, 0.0, -H / 2, -1), (L / 2 - re - 20, W / 2 - re - 20, H / 2, 1)):
    boss = cq.Workplane("XY").workplane(offset=z - (t if sgn > 0 else -t)).center(x, y).circle(po / 2).extrude(sgn * (ph + t))
    tank = tank.union(boss)
    tank = tank.cut(cq.Workplane("XY").workplane(offset=z - sgn * (t + 2)).center(x, y).circle(pb / 2)
                    .extrude(sgn * (ph + t + 4)))

# mounting tabs at mid-height on the two long sides
tt, th = d["tab_thk"].value, d["tab_hole"].value
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * (L / 2 - re - 25), sy * (W / 2 + 10)
        tab = cq.Workplane("XY").box(30, 24, tt).translate((cx, cy - sy * 4, 0))
        tank = tank.union(tab).cut(cq.Workplane("XY").center(cx, cy).circle(th / 2).extrude(tt * 2, both=True))

v_int = (L - 2 * t) * (W - 2 * t) * (H - 2 * t) / 1e6
part = Part(
    slug="sdl-velo3d-half-espa-titanium-propellant-tank",
    name="SDL / Velo3D half-ESPA volume-optimized Ti-6Al-4V propellant tank with integral printed PMD (envelope model)",
    catalog_id="sdl-velo3d-half-espa-titanium-propellant-tank",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="only the topology (cuboid tank with an integral printed PMD), alloy and MEOP are known (S1 abstract); "
                 "the paper with figures and dimensions refused the runner, so size, wall, internal ties, PMD and ports "
                 "are plausible.",
    sources=S,
    dims=d,
    plausible=["the 350 x 300 x 150 mm envelope", "a grid of 6 mm internal tension posts carrying the flat walls",
               "a four-vane PMD around a bottom-center outlet", "port bosses and mounting tabs"],
    pins_down=["cuboid ('volume-optimized ... in the desired cuboid mission geometries') Ti-6Al-4V tank with an integral "
               "printed PMD, MEOP 400 psi (2.76 MPa), heat-treated, post-machined, precision cleaned and qualification "
               "tested (S1)", "half-ESPA satellite class; a full-ESPA tank was also designed, printed and heat treated (S1)"],
    still_guessed=["all dimensions and internal volume", "how the flat walls carry pressure (ties, ribs or lobes)",
                   "PMD type (vanes, sponge, screens)", "ports, mounts, wall thickness"],
    min_wall=d["vane_thk"].value,
    min_hole=d["port_bore"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.8),
    role="Propellant tank for a half-ESPA-class small satellite, printed by Velo3D (Sapphire LPBF) for the Space Dynamics "
         "Laboratory in Ti-6Al-4V as a cuboid that fills the bus volume better than a sphere or capsule, with the "
         "propellant management device printed inside; MEOP 400 psi, for hydrazine or green monopropellant (S1).",
    method="""
1. S1's abstract gives the topology (cuboid tank, integral printed PMD), alloy, MEOP and processing; the paper's
   figures were not reachable (403).
2. A plausible 350 x 300 x 150 mm rounded cuboid (about 15 L) with a 2.5 mm wall is drawn; at 400 psi a flat wall
   needs support, so a 55 mm grid of tension posts is drawn (flat-plate estimate in the dims table).
3. A four-vane PMD around a bottom outlet, a top pressurant port and four mounting tabs are plausible only.
""",
    section_suggestion="a 100 x 45 mm corner patch of wall with two tension posts, 11 mm tall, on the T3 plate",
    print_note="""
The envelope (about 380 x 300 x 165 mm with tabs) is far beyond FT-1; at 0.07x the 1 mm PMD vane would be 0.07 mm.
Print a full-size wall-and-post patch (100 x 45 mm, 11 mm tall) on the T3 plate to test the post-to-wall junctions,
the detail that sets a cuboid tank's burst strength.
""",
)

if __name__ == "__main__":
    print(f"posts {len(pts)}, internal volume about {v_int:.1f} L")
    finish(part, tank, HERE, tol=0.08, angtol=0.2)
