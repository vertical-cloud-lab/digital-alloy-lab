"""Baker Hughes pressure-temperature buffer tube for a wireline formation-testing tool (printed in one metal, 7 parts
consolidated into 1, launched 2016). Reconstruction for issue 578 (grade D): S1 gives the function, the 7-to-1
consolidation, the enclosed fluid channels and the powder-removal step before heat treatment, but no dimensions. We
assume the "smaller-diameter formation testing tool" is Baker Hughes' FTeX (3.88 in OD, 30,000 psi, 350 F; S2), which
bounds the tube's size and duty. The shape is a plausible buffer coil: a round body with an enclosed helical channel
(the buffer volume between the tool's oil and the sampled formation fluid) and ported, O-ring-sealed ends. Run through
the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Formation-Testing Buffer Tube (case study)", "Baker Hughes", "n.d. (launched 2016)",
           "https://bakerhughes.com/case-study/formation-testing-buffer-tube", "copyrighted, cited only",
           "buffer volume between the tool's internal oil and the sampled formation fluid that keeps the sensor clean while "
           "keeping the hydraulic connection; a 7-part welded subassembly in dissimilar metals redesigned as one printed part in "
           "one metal, with fully enclosed fluid channels that must be free of powder before heat treatment; redesigned to fit a "
           "smaller-diameter formation testing tool; launched 2016, thousands of operating hours with zero quality alerts"),
    Source("S2", "FTeX advanced wireline formation pressure testing service (datasheet)", "Baker Hughes", "2020",
           "https://www.bakerhughes.com/sites/bakerhughes/files/2020-10/Ftex-advanced-wireline-formation-pressure-testing-service-slsh.pdf",
           "copyrighted, cited only",
           "tool OD 3.88 in (98.55 mm), 30,000 psi (207 MPa), 350 F (177 C), boreholes 4.75-16 in; that the buffer tube "
           "is in this tool is our assumption"),
]
d = {
    "tool_od": Dim(98.55, "S2 (FTeX tool OD; that the part is in the FTeX is our assumption)", "+-0"),
    "body_od": Dim(22.0, "est.: fits beside the flowline inside the 98.55 mm tool (S2)", "+-6"),
    "length": Dim(150.0, "est.", "+-50"),
    "end_od": Dim(19.0, "est.: sealing spigots at each end", "+-4"),
    "end_len": Dim(14.0, "est.", "+-4"),
    "oring_w": Dim(2.4, "est.: AS568-0xx gland width for a 1.78 mm cross-section O-ring", "+-0.4"),
    "oring_d": Dim(1.4, "est.: gland depth", "+-0.3"),
    "coil_r": Dim(6.5, "est.: helix centerline radius", "+-2"),
    "chan_d": Dim(2.0, "est.: buffer channel diameter", "+-0.8"),
    "pitch": Dim(6.0, "est.", "+-2"),
    "turns": Dim(19, "est.: sets the buffer volume (about 2.5 cm3 here)", "+-8", unit="count"),
    "port_d": Dim(4.0, "est.: end port counterbore", "+-1.5"),
    "port_depth": Dim(8.0, "est.", "+-3"),
    "flat_w": Dim(17.0, "est.: wrench flats across the middle", "+-3"),
}
v = {k: float(x.value) for k, x in d.items()}
L, R, RE, EL = v["length"], v["body_od"] / 2, v["end_od"] / 2, v["end_len"]
rc, rch, P, N = v["coil_r"], v["chan_d"] / 2, v["pitch"], int(v["turns"])

# body: spigots at both ends, wrench flats in the middle
body = cq.Workplane("XY").circle(R).extrude(L - 2 * EL).translate((0, 0, EL))
for z0 in (0.0, L - EL):
    body = body.union(cq.Workplane("XY").workplane(offset=z0).circle(RE).extrude(EL))
    # two O-ring glands per spigot
    for k in (0, 1):
        zg = z0 + 3.0 + k * 5.0
        body = body.cut(cq.Workplane("XY").workplane(offset=zg).circle(RE + 1).circle(RE - v["oring_d"]).extrude(v["oring_w"]))
flat_len = 30.0
for s in (-1, 1):
    body = body.cut(cq.Workplane("XY").box(10, 2 * R + 2, flat_len).translate((s * (v["flat_w"] / 2 + 5), 0, L / 2)))

# enclosed helical buffer channel between two axial feed drillings
H = N * P
z_start = (L - H) / 2
helix = cq.Wire.makeHelix(P, H, rc, center=cq.Vector(0, 0, z_start))
t0 = helix.tangentAt(0)
prof = cq.Workplane(cq.Plane(origin=(rc, 0, z_start), xDir=(1, 0, 0), normal=(t0.x, t0.y, t0.z))).circle(rch)
cutter = prof.sweep(cq.Workplane().add(helix), isFrenet=True)
# axial feed drillings (slightly larger than the channel, run 1.5 mm into the coil so no faces coincide)
for z0, z1 in ((-0.5, z_start + 1.5), (z_start + H - 1.5, L + 0.5)):
    cutter = cutter.union(cq.Workplane("XY").workplane(offset=z0).center(rc, 0).circle(rch + 0.1).extrude(z1 - z0))
# ported ends: counterbores for the fittings (sensor side and flowline side)
for z0 in (-0.5, L - v["port_depth"]):
    cutter = cutter.union(cq.Workplane("XY").workplane(offset=z0).center(rc, 0).circle(v["port_d"] / 2).extrude(v["port_depth"] + 0.5))
body = body.cut(cutter)
print("body valid", body.val().isValid(), "volume", round(body.val().Volume()))

vol_buf = math.pi * rch ** 2 * (N * math.hypot(2 * math.pi * rc, P)) / 1000.0
print(f"buffer channel volume about {vol_buf:.2f} cm3, path length {N * math.hypot(2 * math.pi * rc, P):.0f} mm")

part = Part(
    slug="baker-hughes-formation-testing-buffer-tube",
    name="Baker Hughes pressure-temperature buffer tube for a wireline formation tester (printed, one metal, 7 parts in 1)",
    catalog_id="baker-hughes-formation-testing-buffer-tube",
    material="Steel (grade not stated)",
    process="Metal AM (type not stated) plus heat treatment",
    grade="D",
    grade_reason="S1 gives the function, the 7-to-1 consolidation, the enclosed channels and the powder removal before heat "
                 "treatment, but no dimensions, alloy or drawing. The tool is assumed to be the FTeX (98.55 mm OD, 30,000 psi, "
                 "177 C; S2), which only bounds the size. The helical buffer channel, the body, the sealing spigots and the ports "
                 "are a plausible buffer coil.",
    sources=S,
    dims=d,
    plausible=["22 mm body, 150 mm long, with 19 mm O-ring-sealed spigots and wrench flats",
               "enclosed 2 mm helical channel, 19 turns on a 6.5 mm radius at 6 mm pitch (about 2.5 cm3 in a 784 mm path)",
               "axial feed drillings and 4 mm port counterbores at each end"],
    pins_down=["function: a buffer volume between the tool oil and the sampled fluid, keeping the hydraulic link (S1)",
               "one printed metal part with enclosed channels replacing a 7-part welded assembly of dissimilar metals; powder "
               "removed before heat treatment; launched 2016 (S1)",
               "if the tool is the FTeX: 98.55 mm tool OD, 30,000 psi, 177 C (S2)"],
    still_guessed=["the alloy", "the body size and length", "the channel's form (helix, serpentine or lattice), size and volume",
                   "the end connections"],
    min_wall=round(min(P - 2 * rch, R - rc - rch, rc - rch), 1),
    min_hole=v["chan_d"],
    section_axis="y",
    section_at=0.0,
    view=(0.6, -1.0, 0.8),
    role="Part of the fluid system of a wireline formation tester: it holds a buffer volume between the tool's internal oil and "
         "the formation fluid being sampled, so the pressure and temperature sensors stay clean while staying hydraulically "
         "connected to the flowline (S1).",
    method="""
1. S1 states the function, the 7-to-1 consolidation into one metal and the enclosed channels; it gives no dimension. We take the tool to be Baker Hughes' smaller-diameter FTeX (98.55 mm OD, 30,000 psi, 177 C; S2) and size the tube to fit beside the flowline inside it.
2. The body is a 22 mm cylinder with O-ring spigots and wrench flats; inside, a 2 mm helical channel (19 turns, 6.5 mm radius, 6 mm pitch) is fed by axial drillings from ports at both ends.
3. Everything inside is plausible: the real part may use a serpentine or a different volume; only the existence of enclosed channels is sourced.
""",
    section_suggestion="the 22 mm body cut lengthwise into a 104 x 22 mm half (11 mm thick) on T3, opening the helix; or a 15 mm "
                       "length of the coil standing up on D40",
    print_note="""
The tube is 150 mm long, too long for any FT-1 bed standing up, but a full-size 15 mm length of the coil fits D40 (the 22 mm
body is just too wide for D25's 20.8 mm circle) and a lengthwise half fits T3 lying down. The piece that matters is the enclosed 2 mm helical channel: S1 says the channels had
to be free of powder before heat treatment, so a printed coil that can be blown or flushed clean, then sectioned or CT'd,
is the test.
""",
)

if __name__ == "__main__":
    # lay the tube along x so the whole length fits the render
    finish(part, cq.Workplane("XY").add(body.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)), HERE, tol=0.03, angtol=0.15)
