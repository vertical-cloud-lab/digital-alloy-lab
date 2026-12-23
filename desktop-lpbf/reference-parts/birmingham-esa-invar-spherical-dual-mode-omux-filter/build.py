"""University of Birmingham (ESA-supported) narrowband 4th-order spherical dual-mode OMUX channel filter, printed in
Invar 36 (Concept Laser M2) and silver plated, 11.483 GHz, 0.47 % bandwidth. Reconstruction for issue 430 (grade C:
cavity radii stated; ports, irises and walls estimated). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

C0 = 299.792458  # mm GHz
S = [
    Source("S1", "A Narrowband 3-D Printed Invar Spherical Dual-Mode Filter With High Thermal Stability for OMUXs",
           "University of Birmingham (Qian, Wang et al.), IEEE Trans. Microwave Theory Tech.", "2022",
           "https://doi.org/10.1109/tmtt.2022.3152795", "copyrighted, cited only",
           "cavity radii 10.954-11.025 mm; 4th order; 11.483 GHz, 0.47 % FBW; Concept Laser M2; post-processing; "
           "porosity 2.3 %; IL about 1 dB; Qu about 5,800; tempco < 2 ppm/K over 20-160 C (row data; the accepted "
           "manuscript at research.birmingham.ac.uk refused the runner)"),
]
d = {
    "f0": Dim(11.483, "S1 (stated)", "+-0", unit="GHz"),
    "cavity_r1": Dim(10.954, "S1 (stated, smaller of the two radii)", "+-0.005"),
    "cavity_r2": Dim(11.025, "S1 (stated, larger of the two radii)", "+-0.005"),
    "wall": Dim(2.0, "est.: printed Invar shell around each sphere", "+-0.7"),
    "iris_dia": Dim(7.0, "est.: inter-cavity coupling aperture for 0.47 % FBW", "+-2"),
    "iris_thk": Dim(2.0, "est.", "+-1"),
    "wg_a": Dim(19.05, "standard WR-75 (Ku band, 10-15 GHz) broad wall, chosen from the band", "+-0"),
    "wg_b": Dim(9.525, "standard WR-75 narrow wall", "+-0"),
    "wg_len": Dim(15.0, "est.: waveguide stub to the flange", "+-5"),
    "port_iris_w": Dim(9.0, "est.: input/output coupling slot width", "+-3"),
    "flange": Dim(38.3, "est.: square WR-75 flange (UBR120-size); at this cavity spacing the two flanges merge into one port plate", "+-3"),
    "flange_t": Dim(5.0, "est.", "+-2"),
    "flange_hole": Dim(3.4, "est.: M3 clearance, 4 holes", "+-0.5"),
    "bump_r": Dim(1.2, "plausible: mode-coupling perturbations at 45 deg instead of tuning screws", "unknown"),
}
r1, r2 = d["cavity_r1"].value, d["cavity_r2"].value
t = d["wall"].value
ti = d["iris_thk"].value
x1, x2 = -(r1 + ti / 2), (r2 + ti / 2)


def sph(r, x):
    return cq.Workplane("XY").add(cq.Solid.makeSphere(r, cq.Vector(x, 0, 0), cq.Vector(0, 0, 1), -90, 90, 360))


body = sph(r1 + t, x1).union(sph(r2 + t, x2))
# web between the shells so the iris plate is solid
body = body.union(cq.Workplane("YZ").circle(min(r1, r2) * 0.75).extrude(ti + 2 * t, both=False).translate((-ti / 2 - t, 0, 0)))
# I/O waveguide stubs on top of each cavity (along +z), with flanges
a, b = d["wg_a"].value, d["wg_b"].value
Lw = d["wg_len"].value
for xc, r in ((x1, r1), (x2, r2)):
    stub = cq.Workplane("XY").workplane(offset=r * 0.6).center(xc, 0).rect(a + 2 * t, b + 2 * t).extrude(r * 0.4 + t + Lw)
    fl = (cq.Workplane("XY").workplane(offset=r + t + Lw - d["flange_t"].value).center(xc, 0)
          .rect(d["flange"].value, d["flange"].value).extrude(d["flange_t"].value))
    body = body.union(stub).union(fl)
# hollow everything: spheres, iris, waveguides, coupling slots, bolt holes
body = body.cut(sph(r1, x1)).cut(sph(r2, x2))
body = body.cut(cq.Workplane("YZ").circle(d["iris_dia"].value / 2).extrude(ti + 2).translate((-ti / 2 - 1, 0, 0)))
for xc, r in ((x1, r1), (x2, r2)):
    body = body.cut(cq.Workplane("XY").workplane(offset=r + t).center(xc, 0).rect(a, b).extrude(Lw + 1))
    body = body.cut(cq.Workplane("XY").workplane(offset=r - 1).center(xc, 0).rect(d["port_iris_w"].value, b * 0.6)
                    .extrude(t + 2))
    hp = d["flange"].value / 2 - 4.5
    body = body.cut(cq.Workplane("XY").workplane(offset=r + t + Lw - d["flange_t"].value - 1).center(xc, 0)
                    .pushPoints([(hp, hp), (-hp, hp), (hp, -hp), (-hp, -hp)]).circle(d["flange_hole"].value / 2)
                    .extrude(d["flange_t"].value + 2))
# mode-coupling bumps on each sphere's inner wall at 45 deg in the y-z plane
for xc, r in ((x1, r1), (x2, r2)):
    for s in (1, -1):
        ang = math.radians(45 if s > 0 else 225)
        body = body.union(cq.Workplane("XY").add(cq.Solid.makeSphere(d["bump_r"].value * 1.6,
                                                                     cq.Vector(xc, r * math.cos(ang) * 1.02,
                                                                               r * math.sin(ang) * 1.02),
                                                                     cq.Vector(0, 0, 1), -90, 90, 360)))

f_tm101 = 2.7437 * C0 / (2 * math.pi * r1)
part = Part(
    slug="birmingham-esa-invar-spherical-dual-mode-omux-filter",
    name="University of Birmingham 4th-order spherical dual-mode Invar OMUX channel filter, 11.48 GHz (LPBF, silver plated)",
    catalog_id="birmingham-esa-invar-spherical-dual-mode-omux-filter",
    material="Invar 36",
    process="LPBF",
    grade="C",
    grade_reason="the two cavity radii and the center frequency are stated (S1, B-level for the resonators); the shell, "
                 "irises, waveguide ports and flanges are estimates because the paper's figures were not reachable.",
    sources=S,
    dims=d,
    plausible=["mode-coupling bumps at 45 deg", "input/output on top of each sphere through WR-75 stubs",
               "the inter-cavity circular iris size", "flange size and holes"],
    pins_down=[f"two spherical dual-mode cavities of radius {r1} and {r2} mm (S1); the sphere's TM101 mode alone falls at "
               f"{f_tm101:.2f} GHz for r = {r1} mm, close to the stated 11.483 GHz once coupling and perturbations load it",
               "4th order from two dual-mode cavities; Ku band, so WR-75 waveguide interfaces (est.)",
               "Invar printed on a Concept Laser M2, EDM-removed, ground, vibration-polished and silver plated (S1)"],
    still_guessed=["iris shapes and sizes, the coupling elements and how the I/O is arranged", "wall thickness and outer "
                   "shape (likely a block with mounting feet rather than bare spheres)", "flanges"],
    min_wall=t,
    min_hole=d["flange_hole"].value,
    section_axis="y",
    view=(1.0, -1.1, 0.7),
    role="Narrowband channel filter for a satellite output multiplexer (OMUX), where each high-power channel is filtered "
         "before the channels are combined on a manifold to the antenna; Invar's near-zero expansion keeps the passband "
         "from drifting as the filter heats (tempco < 2 ppm/K over 20-160 C), removing the need for compensation "
         "hardware (S1).",
    method="""
1. Cavity radii (10.954 and 11.025 mm) and the 11.483 GHz center frequency from S1; check: the sphere's TM101 mode
   (ka = 2.744) for r = 10.954 mm is at 11.95 GHz unloaded, so the stated passband sits about 4 % lower, as the
   coupling irises and perturbations would put it.
2. WR-75 waveguide (19.05 x 9.525 mm) from the band; 2 mm shell, 7 mm iris and 9 mm port slots are estimates.
3. The real filter's outer form (the paper's figures) was not reachable; spheres with stubs and flanges are drawn.
""",
    section_suggestion="the inter-cavity iris region (a 30 mm disc of shell with the 7 mm iris, 6 mm thick) full size "
                       "on the D40 plate",
    print_note="""
The filter is about 62 x 38 x 41 mm: it fits the T3 plate's footprint but not its 11 mm height, so the whole part
prints at about 0.27x on T3 or 0.39x on D40, which detunes it completely (RF parts only work full size). Useful
FT-1 prints are full-size details: the inter-cavity iris plate, or a quarter-sphere shell segment (r 11 mm,
2 mm wall) to measure the as-printed radius against the 10.954 mm target and the surface roughness that sets Q.
""",
)

if __name__ == "__main__":
    print(f"TM101 unloaded {f_tm101:.3f} GHz")
    finish(part, body, HERE, tol=0.02, angtol=0.15)
