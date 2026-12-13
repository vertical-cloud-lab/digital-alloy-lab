"""Optisys Ka-band 4x4 monopulse tracking array: one-piece printed aluminum (Concept Laser) replacing a 100-part assembly,
palm-sized, 2017. Envelope reconstruction for issue 430 (grade D): 16 pyramidal horns over an internal waveguide
comparator layer, sized for Ka-band; no dimension is published.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The Incredible Shrinking Antenna", "3DPrint.com", "2017-06-21",
           "https://3dprint.com/178724/3d-printed-antenna-one-component/", "copyrighted, cited only",
           "Ka-band 4x4 monopulse array for aircraft; 100 parts to 1; Concept Laser; aluminum; palm-sized; 95 % lighter"),
    Source("S2", "3D metal AM allows 100-to-1 parts reduction for satellite maker OptiSys", "Laser Focus World", "2017",
           "https://laserfocusworld.com/lasers-sources/article/16569481/3d-metal-am-allows-100to1-parts-reduction-for-satellite-maker-optisys",
           "copyrighted, cited only", "100-to-1 part reduction"),
]
d = {
    "pitch": Dim(12.0, "est.: about 1.2 wavelengths at 30 GHz (10 mm), keeps grating lobes low for a tracking array", "+-3 mm"),
    "aperture": Dim(11.0, "est.: horn aperture, pitch minus a 1 mm wall", "+-3 mm"),
    "wg_a": Dim(7.112, "WR-28 waveguide broad wall (Ka-band standard; band from S1, waveguide est.)", "+-0.1 mm"),
    "wg_b": Dim(3.556, "WR-28 waveguide narrow wall (standard; est.)", "+-0.1 mm"),
    "horn_depth": Dim(15.0, "est.: flare length", "+-5 mm"),
    "body_h": Dim(36.0, "est.: horns plus a two-level waveguide comparator", "+-10 mm"),
    "margin": Dim(1.0, "est.: outer wall beyond the outer horns", "+-0.5 mm"),
    "port_hole": Dim(2.7, "est.: M2.5 clearance holes for four WR-28 flange screws per port", "+-0.3 mm"),
}
p, ap, a, b = d["pitch"].value, d["aperture"].value, d["wg_a"].value, d["wg_b"].value
hd, H, m = d["horn_depth"].value, d["body_h"].value, d["margin"].value
W = 4 * p + 2 * m
body = cq.Workplane("XY").box(W, W, H, centered=(True, True, False))
cuts = []
cs = [(-1.5 * p + i * p, -1.5 * p + j * p) for i in range(4) for j in range(4)]
for (x, y) in cs:
    horn = (cq.Workplane("XY").rect(a, b).workplane(offset=hd).rect(ap, ap).loft().translate((x, y, H - hd)))
    stub = cq.Workplane("XY").rect(a, b).extrude(8.0).translate((x, y, H - hd - 8.0 + 0.01))
    cuts += [horn, stub]
# level 1 (z about 18): H-plane tees join each 2x2 sub-array's four stubs into one channel (plausible)
z1 = H - hd - 8.0 - b
for sx in (-1, 1):
    for sy in (-1, 1):
        cx, cy = sx * p, sy * p
        cuts.append(cq.Workplane("XY").rect(p + a, a).extrude(b + 0.01).translate((cx, cy - p / 2, z1)))
        cuts.append(cq.Workplane("XY").rect(p + a, a).extrude(b + 0.01).translate((cx, cy + p / 2, z1)))
        cuts.append(cq.Workplane("XY").rect(a, p + a).extrude(b + 0.01).translate((cx, cy, z1 - b + 0.01)))
        # level 2: each sub-array drops to a comparator layer and out to a rear port (sum/difference network plausible)
        cuts.append(cq.Workplane("XY").rect(a, b).extrude(z1 - b + 0.02).translate((cx, cy, -0.01)))
tool = cuts[0]
for c in cuts[1:]:
    tool = tool.union(c)
body = body.cut(tool)
# flange screw holes around each rear port
holes = []
for sx in (-1, 1):
    for sy in (-1, 1):
        for (dx, dy) in ((-5.0, -4.0), (5.0, -4.0), (-5.0, 4.0), (5.0, 4.0)):
            holes.append((sx * p + dx, sy * p + dy))
body = body.cut(cq.Workplane("XY").pushPoints(holes).circle(d["port_hole"].value / 2).extrude(6.0).translate((0, 0, -0.01)))

part = Part(
    slug="optisys-ka-band-4x4-monopulse-array",
    name="Optisys Ka-band 4x4 monopulse tracking array (one-piece LPBF aluminum, replaces 100 parts, 2017)",
    catalog_id="optisys-ka-band-4x4-monopulse-array",
    material="AlSi10Mg",
    process="LPBF",
    grade="D",
    grade_reason="the sources give the band, the 4x4 monopulse layout, the material, the machine family and 'palm-sized', "
                 "but no dimension; horns and the internal network are drawn at plausible Ka-band sizes.",
    sources=S,
    dims=d,
    plausible=["every dimension (Ka-band at about 30 GHz, WR-28 waveguide)", "pyramidal horns (real elements may differ)",
               "the internal network: H-plane tees per 2x2 sub-array and four rear ports in place of the real monopulse "
               "comparator", "AlSi10Mg: the source says aluminum"],
    pins_down=["4x4 elements, Ka-band, monopulse, one aluminum piece replacing 100 parts, palm-sized (S1)"],
    still_guessed=["element type and pitch", "the comparator (sum and difference) waveguide routing", "mounting"],
    min_wall=1.0, min_hole=b,
    section_axis="y", section_at=p / 2 + 0.01, view=(1.0, -1.0, 0.9),
    role="A small directional tracking antenna for aircraft: 16 Ka-band elements whose signals a built-in monopulse "
         "network combines into sum and difference beams for pointing. Optisys printed it as one aluminum piece on a "
         "Concept Laser machine in place of a 100-part assembly, 95 % lighter, with lead time cut to about two months, "
         "and vibration-tested it (S1).",
    method="""
1. S1 gives the layout (4x4, Ka-band, monopulse), aluminum, the Concept Laser machine and 'fits in the palm of a hand'.
2. Elements are drawn as pyramidal horns at a 12 mm pitch (about 1.2 wavelengths at 30 GHz) with 11 mm apertures,
   flaring over 15 mm from WR-28 waveguide (7.11 x 3.56 mm), so the face is 50 mm square (est.).
3. Below, waveguide stubs feed H-plane tees that join each 2x2 sub-array, and four channels run to rear ports with
   M2.5 flange screw holes: a plausible stand-in for the real comparator. Overall 50 x 50 x 36 mm (est.).
""",
    section_suggestion="the horn face full size as an 11 mm slice (50 x 50 x 11 mm) on the T3 plate",
    print_note="""
This is one of the few parts in the set that is near FT-1's scale: the 50 mm square face fits the T3 plate at full
size if printed as an 11 mm slice (the horn layer). The 3.56 mm waveguide gaps and 1 mm horn walls are well within
FT-1's resolution; internal waveguides need a drain path for powder. The whole 36 mm body fits only at 0.3x.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.02, angtol=0.2)
