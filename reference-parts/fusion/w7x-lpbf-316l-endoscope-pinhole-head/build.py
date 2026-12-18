"""Wendelstein 7-X divertor-monitoring endoscope: the water-cooled pinhole head, printed by laser powder bed fusion in
stainless steel EN 1.4404 (316L) with six parallel cooling channels inside its 8 mm wall (S1). IPP calls it the first
water-cooled 3D-printed part used as a plasma-facing component in W7-X; its manufacturing, installation, commissioning
and operation are reported in S3, and the L-PBF process qualification for such parts in S2.
Grade D: only the material, the 8 mm wall with six channels and the pinhole are known from open sources (S1 abstract,
S4); the head's size and shape here are a plausible stand-in.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design of endoscopes for monitoring water-cooled divertor in W7-X (Fusion Eng. Des. 158, 111841)",
           "Max Planck Institute for Plasma Physics (IPP), with Fraunhofer IOF", "2020-09", "https://doi.org/10.1016/j.fusengdes.2020.111841",
           "copyrighted, cited only",
           "abstract and highlights (read through search summaries; the full text was behind a bot check): the "
           "water-cooled head with the pinhole is a 3D-printed part of stainless steel EN 1.4404, with six parallel "
           "cooling channels within the 8 mm wall; pneumatic shutter closes the pinhole; front mirrors designed for "
           "350 C cleaning; first water-cooled 3D-printed part used as a plasma-facing component in W7-X"),
    Source("S2", "Qualification of the laser powder bed fusion (L-PBF) manufacturing process for water-cooled protective "
           "components made from 316 L for plasma-exposed use in the Stellarator fusion device Wendelstein 7-X (Fusion "
           "Eng. Des. 196, 114018)", "Max Planck Institute for Plasma Physics (IPP)", "2023-11",
           "https://doi.org/10.1016/j.fusengdes.2023.114018", "CC BY-NC 4.0 (open access)",
           "abstract: multi-stage qualification of L-PBF for water-cooled 316L protective parts of W7-X diagnostics "
           "(mechanical properties, helium tightness, burst pressure, weldability, corrosion, thermal cycling, microwave "
           "durability, machinability, roughness, channel pressure loss, outgassing, magnetic permeability, cobalt "
           "content, internal defects, geometric accuracy); 13 L-PBF parts of four types with internal cooling channels "
           "then made and installed in the W7-X plasma vessel"),
    Source("S3", "Manufacturing, installation, commissioning and operation of endoscopes for monitoring water-cooled "
           "divertor in Wendelstein 7-X (Fusion Eng. Des. 203, 114413)", "Max Planck Institute for Plasma Physics (IPP)",
           "2024-06", "https://doi.org/10.1016/j.fusengdes.2024.114413", "CC BY 4.0 (open access)",
           "abstract: IR and visible light leave through a pinhole in a water-cooled plasma-facing head; field of view "
           "about 120 degrees across the whole target; the first two endoscopes (AEA ports) operated in OP2.1 (2022); "
           "the AEF-port endoscopes to be installed in 2025"),
    Source("S4", "Infrared imaging systems for wall protection in the W7-X stellarator (invited), Rev. Sci. Instrum. "
           "(LANL accepted manuscript LA-UR-18-20296)", "IPP, LANL and partners", "2018",
           "https://www.osti.gov/pages/servlets/purl/1481978", "accepted manuscript, cited only",
           "sec. III: endoscopes for the water-cooled divertor view it through a pinhole; the plasma-facing front of the "
           "immersion tube is water cooled to keep the front head and cold aperture below 150 C; prototype pinhole 10 mm, "
           "the OP2 design uses a larger pinhole; optics thermally and mechanically isolated from the water-cooled head; "
           "shutter closes the pinhole after discharges and during conditioning; fig. 10 OP2 endoscope CAD"),
]
d = {
    "wall": Dim(8.0, "S1 (abstract): six parallel cooling channels within the 8 mm wall thickness", "+-0"),
    "n_ch": Dim(6.0, "S1 (abstract): six parallel cooling channels", "+-0", unit="count"),
    "ch_d": Dim(4.0, "est.: channel diameter that fits the 8 mm wall with 2 mm of steel each side", "+-1"),
    "pinhole": Dim(14.0, "est.: S4 gives 10 mm for the prototype and 'a larger pinhole' for the OP2 design", "+-4"),
    "od": Dim(110.0, "est.: head diameter, sized to the immersion tube in a W7-X port", "+-30"),
    "len": Dim(60.0, "est.: head length", "+-20"),
    "cone": Dim(120.0, "est.: included angle of the outer cone around the pinhole, set to the field of view of about "
                "120 degrees (S3)", "+-20", unit="deg"),
    "port_d": Dim(6.0, "est.: water inlet and outlet bores at the back", "+-2"),
}
v = {k: x.value for k, x in d.items()}
R, Lh, t = v["od"] / 2, v["len"], v["wall"]
rc = v["ch_d"] / 2

# cup: front plate (z = 0 .. t, plasma side at z = 0) and side wall up to z = Lh
head = cq.Workplane("XY").circle(R).extrude(Lh)
head = head.cut(cq.Workplane("XY").workplane(offset=t).circle(R - t).extrude(Lh))
# pinhole with an outward cone in the front plate
import math  # noqa: E402
cone_r = v["pinhole"] / 2 + t * math.tan(math.radians(v["cone"] / 2))
cone = cq.Solid.makeCone(cone_r, v["pinhole"] / 2, t, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
head = head.cut(cq.Workplane("XY").add(cone))
# six parallel channels across the front plate at mid-thickness, clear of the pinhole cone, ending in a manifold at
# each side; each manifold is fed through a short radial channel from a bore up the side wall
ys = [s * y for y in (cone_r + 4.5, cone_r + 12.5, cone_r + 20.5) for s in (-1, 1)]
xm, ymax = 28.0, max(abs(y) for y in ys)
chans = [cq.Solid.makeCylinder(rc, 2 * xm, cq.Vector(-xm, y, t / 2), cq.Vector(1, 0, 0)) for y in ys]
for sx in (-1, 1):
    # manifold ends on the outer channels' axes (ending it tangent to them makes the solid invalid)
    chans.append(cq.Solid.makeCylinder(rc, 2 * ymax, cq.Vector(sx * xm, -ymax, t / 2), cq.Vector(0, 1, 0)))
    chans.append(cq.Solid.makeCylinder(rc, R - t / 2 - xm, cq.Vector(sx * xm, 0, t / 2), cq.Vector(sx, 0, 0)))
    chans.append(cq.Solid.makeCylinder(v["port_d"] / 2, Lh - t / 2 + 1, cq.Vector(sx * (R - t / 2), 0, t / 2),
                                       cq.Vector(0, 0, 1)))
tool = chans[0].fuse(*chans[1:]).clean()  # one tool: cutting with a compound of overlapping solids leaves them behind
head = head.cut(cq.Workplane("XY").add(tool))
assert len(head.val().Solids()) == 1 and head.val().isValid()

part = Part(
    slug="w7x-lpbf-316l-endoscope-pinhole-head",
    name="W7-X divertor-monitoring endoscope: L-PBF 316L (EN 1.4404) water-cooled pinhole head (stand-in shape)",
    catalog_id="w7x-lpbf-316l-endoscope-pinhole-head", material="316L", process="LPBF", grade="D",
    grade_reason="material, the 8 mm wall with six parallel cooling channels and the pinhole are known (S1 abstract, "
                 "S4); the head's size, shape, channel layout and ports are a stand-in.",
    sources=S, dims=d,
    plausible=["a 110 mm cup, 60 mm long", "the six channels straight across the front plate at 8 mm pitch, ending in two manifolds",
               "a 14 mm pinhole in a 120 degree outer cone (the field of view, S3)", "water bores up the side wall"],
    pins_down=["printed in EN 1.4404 (316L) by L-PBF (S1, S2)", "six parallel cooling channels in the 8 mm wall (S1)",
               "installed and operated in W7-X; first water-cooled printed plasma-facing part there (S1, S3)",
               "field of view about 120 degrees (S3)",
               "front head kept below 150 C (S4)"],
    still_guessed=["everything about the head's outside shape and size", "channel diameter and path",
                   "whether the six channels cross the front plate (as here) or run along the side wall"],
    min_wall=2.0, min_hole=v["ch_d"], section_axis="x", section_at=0.0,
    method="Stand-in: a 316L cup 110 mm across and 60 mm long with an 8 mm front plate and side wall. A 14 mm pinhole "
           "with a 120 degree outer cone pierces the front plate; six 4 mm channels run straight across the plate at "
           "mid-thickness, three each side of the pinhole at 8 mm pitch, ending in a manifold at each side that is fed "
           "through a short radial channel from a 6 mm bore up the side wall.",
    print_note="Does not fit FT-1 whole (110 mm across). A full-size 30 x 32 x 8 mm piece of the front plate "
               "beside the pinhole is cut (print/), with three of the 4 mm channels inside the 8 mm plate, open at both "
               "ends: it tests closed channels printed parallel to the plate in 316L like the original.",
    section_suggestion="a 30 x 32 x 8 mm piece of the front plate with three of the channels",
    role="Plasma-facing front of a divertor-viewing endoscope: carries the pinhole, keeps the optics behind it cool.",
    view=(1, -1, -0.9),
)
finish(part, head, HERE)
