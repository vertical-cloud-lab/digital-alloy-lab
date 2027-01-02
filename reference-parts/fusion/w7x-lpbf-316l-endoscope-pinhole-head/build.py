"""Wendelstein 7-X divertor-monitoring endoscope: the water-cooled pinhole head, printed by selective laser melting
(L-PBF) in stainless steel EN 1.4404 (316L) with six parallel cooling channels of 3.4-3.5 mm inside its 8 mm wall (S1).
IPP calls it the first water-cooled 3D-printed part used as a plasma-facing component in W7-X; its manufacturing,
installation, commissioning and operation are reported in S3, and the L-PBF process qualification for such parts in S2.
Grade C: the wall, the channels, the elliptical 10 x 28 mm pinhole and the 10 mm supply line are stated in S1's accepted
manuscript; the head's size is scaled from its figures against the DN250CF vacuum flange (305 mm across); the slanted
front and the channel path are estimates.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design of endoscopes for monitoring water-cooled divertor in W7-X (Fusion Eng. Des. 158, 111841)",
           "Max Planck Institute for Plasma Physics (IPP), with Fraunhofer IOF", "2020-09", "https://doi.org/10.1016/j.fusengdes.2020.111841",
           "copyrighted, cited only (accepted manuscript public in MPG PuRe)",
           "accepted manuscript (https://pure.mpg.de/rest/items/item_3246580_5/component/file_3256568/content), read in "
           "full: the head with the pinhole is a 3D-printed part of EN 1.4404 made by SLM (voxel about 50 um); six "
           "parallel channels of 3.4 to 3.5 mm within the 8 mm wall, whose summed cross section matches the 10 mm supply "
           "line; table 1 gives the pinhole as an ellipse, 10 x 28 mm; plug-in on a DN250CF vacuum flange (fig. 2-3); "
           "pressure loss at 0.2 l/s 1.1 bar in the head by hand estimate, 1.3 bar by CFD and 2 bar measured on a "
           "full-scale AlSi10Mg prototype (fig. 10), W7-X limit 6 bar; head mostly below 100 C with peaks of about 200 C "
           "in steady state, stresses below 120 MPa from water pressure and below 300 MPa with heating; 100 mm samples of "
           "printed 10 x 1 mm EN 1.4404 pipe qualified the material: 290 ppm cobalt, permeability below 1.01, good "
           "weldability, pressure test to the 1000 bar limit; pneumatic shutter closes the pinhole"),
    Source("S2", "Qualification of the laser powder bed fusion (L-PBF) manufacturing process for water-cooled protective "
           "components made from 316 L for plasma-exposed use in the Stellarator fusion device Wendelstein 7-X (Fusion "
           "Eng. Des. 196, 114018)", "Max Planck Institute for Plasma Physics (IPP)", "2023-11",
           "https://doi.org/10.1016/j.fusengdes.2023.114018", "CC BY-NC 4.0 (open access)",
           "abstract: multi-stage qualification of L-PBF for water-cooled 316L protective parts of W7-X diagnostics "
           "(mechanical properties, helium tightness, burst pressure, weldability, corrosion, thermal cycling, microwave "
           "durability, machinability, roughness, channel pressure loss, outgassing, magnetic permeability, cobalt "
           "content, internal defects, geometric accuracy); 13 L-PBF parts of four types with internal cooling channels "
           "then made and installed in the W7-X plasma vessel. Its 32 figures (publisher's CC BY-NC image files) show "
           "the printed parts, scans and CT; the captions were not readable here"),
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
    Source("S5", "Rosswag produces AM cooling heads for Wendelstein 7-X fusion reactor (Metal AM; also Additive "
           "Manufacturing Media, 'Experimental fusion reactor to use Rosswag AM cooling heads')", "Metal AM magazine",
           "2022 (est.)", "https://www.metal-am.com/rosswag-produces-am-cooling-heads-for-wendelstein-7-x-fusion-reactor/",
           "copyrighted, cited only",
           "both pages refused the runner (HTTP 403), so read through search summaries: Rosswag Engineering (Pfinztal, "
           "Germany) makes the plasma-exposed water-cooled heads that serve the thermal monitoring of W7-X's divertors "
           "and protect the mirrors inside, with printing, CNC machining and material analysis all in house; the heads "
           "had to meet corrosion, tolerance, magnetic, heat and radiation requirements"),
]
d = {
    "wall": Dim(8.0, "S1: six parallel cooling channels within the 8 mm wall thickness", "+-0"),
    "n_ch": Dim(6.0, "S1: six parallel cooling channels", "+-0", unit="count"),
    "ch_d": Dim(3.45, "S1: channels of 3.4 to 3.5 mm", "+-0.05"),
    "pin_a": Dim(28.0, "S1 table 1: pinhole an ellipse, 10 x 28 mm (long axis)", "+-0"),
    "pin_b": Dim(10.0, "S1 table 1: pinhole an ellipse, 10 x 28 mm (short axis)", "+-0"),
    "cone": Dim(120.0, "est.: included angle of the outward flare around the pinhole, set to the field of view of about "
                "120 degrees (S3)", "+-20", unit="deg"),
    "od": Dim(200.0, "est.: scaled from S1 figs. 2-3, where the support tube and head are about two thirds the width of "
                "the DN250CF flange (305 mm across)", "+-25"),
    "len": Dim(120.0, "est.: head length along the plug-in axis, scaled from S1 figs. 3 and 10", "+-30"),
    "tilt": Dim(20.0, "est.: the front plate is slanted to the plug-in axis (S1 figs. 2 and 10 show a slanted front)",
                "+-10", unit="deg"),
    "pitch": Dim(5.5, "est.: channel pitch, 3.45 mm channels with 2 mm webs", "+-1"),
    "bore": Dim(5.0, "est.: feed bores up the side wall from the 10 mm supply pipes (S1 gives the 10 mm supply "
                "line; a 10 mm bore would not fit the 8 mm wall)", "+-1.5"),
}
v = {k: x.value for k, x in d.items()}
R, L, t, tilt = v["od"] / 2, v["len"], v["wall"], math.radians(v["tilt"])
rc = v["ch_d"] / 2
ax = cq.Vector(0, math.sin(tilt), math.cos(tilt))      # plug-in axis; the front plate is the plane z = 0 .. t
big = 600.0


def tilted_cyl(r, s0, s1):
    return cq.Solid.makeCylinder(r, s1 - s0, ax * s0, ax)


def above(z):
    return cq.Solid.makeBox(2 * big, 2 * big, big, cq.Vector(-big, -big, z))


outer = tilted_cyl(R, -R, L).intersect(above(0.0))
cavity = tilted_cyl(R - t, -R, L + 10).intersect(above(t))
head = cq.Workplane("XY").add(outer.cut(cavity))

# elliptical pinhole, 10 x 28 mm at the inner face, flaring outward to the plasma side at the field-of-view angle
fl = t * math.tan(math.radians(v["cone"] / 2))
pin = (cq.Workplane("XY").ellipse(v["pin_a"] / 2 + fl, v["pin_b"] / 2 + fl)
       .workplane(offset=t).ellipse(v["pin_a"] / 2, v["pin_b"] / 2).loft(combine=True))
head = head.cut(pin)

# six parallel channels across the front plate at mid-thickness, three each side of the pinhole, between two manifolds;
# each manifold is fed by a short radial channel from a 5 mm bore that runs up the side wall to the back (est. path)
b0 = v["pin_b"] / 2 + fl + 4.5
ys = [s * (b0 + k * v["pitch"]) for k in range(3) for s in (-1, 1)]
xm, ymax = 60.0, max(abs(y) for y in ys)
tools = [cq.Solid.makeCylinder(rc, 2 * xm, cq.Vector(-xm, y, t / 2), cq.Vector(1, 0, 0)) for y in ys]
for sx in (-1, 1):
    tools.append(cq.Solid.makeCylinder(rc, 2 * ymax, cq.Vector(sx * xm, -ymax, t / 2), cq.Vector(0, 1, 0)))
    tools.append(cq.Solid.makeCylinder(rc, R - t / 2 - xm, cq.Vector(sx * xm, 0, t / 2), cq.Vector(sx, 0, 0)))
    tools.append(cq.Solid.makeCylinder(v["bore"] / 2, L + 20, cq.Vector(sx * (R - t / 2), 0, t / 2), ax))
tool = tools[0].fuse(*tools[1:]).clean()  # one tool: cutting with a compound of overlapping solids leaves them behind
head = head.cut(cq.Workplane("XY").add(tool))
assert len(head.val().Solids()) == 1 and head.val().isValid()

part = Part(
    slug="w7x-lpbf-316l-endoscope-pinhole-head",
    name="W7-X divertor-monitoring endoscope: L-PBF 316L (EN 1.4404) water-cooled pinhole head",
    catalog_id="w7x-lpbf-316l-endoscope-pinhole-head", material="316L", process="LPBF", grade="C",
    grade_reason="the 8 mm wall, six 3.4-3.5 mm channels, the 10 x 28 mm elliptical pinhole and the 10 mm supply line "
                 "are stated (S1); the head's diameter and length are scaled from S1's figures against the DN250CF "
                 "flange; the slanted front and the channel path are estimated.",
    sources=S, dims=d,
    plausible=["a 200 mm cup, 120 mm long, with its front plate slanted 20 degrees to the plug-in axis",
               "the six channels straight across the front plate at 5.5 mm pitch, three each side of the pinhole, "
               "between two manifolds", "an outward 120 degree flare around the pinhole (the field of view, S3)",
               "5 mm feed bores running up the side wall to the 10 mm supply pipes at the back"],
    pins_down=["printed in EN 1.4404 (316L) by SLM, voxel about 50 um (S1, S2); made by Rosswag Engineering (S5)",
               "six parallel 3.4-3.5 mm cooling channels in the 8 mm wall, summed cross section matching the 10 mm "
               "supply line (S1)", "elliptical pinhole 10 x 28 mm (S1 table 1)",
               "pressure loss at 0.2 l/s: 1.3 bar by CFD, 2 bar measured on a full-scale AlSi10Mg prototype (S1)",
               "installed and operated in W7-X; first water-cooled printed plasma-facing part there (S1, S3)",
               "field of view about 120 degrees (S3)"],
    still_guessed=["the head's exact diameter, length and front angle (scaled, +-25 mm and +-30 mm)",
                   "the channel path: S1's figs. 2 and 10 show the six channels running as a band around the side "
                   "wall and across the front, not the straight runs modeled here",
                   "the cutout in front of the pinhole and the shutter and mirror mounts inside"],
    min_wall=2.0, min_hole=v["ch_d"], section_axis="x", section_at=0.0,
    method="A 316L cup 200 mm across and 120 mm long, both scaled from S1's figures, with 8 mm walls; the front plate "
           "is slanted 20 degrees to the plug-in axis. The 10 x 28 mm elliptical pinhole flares outward at the 120 "
           "degree field of view. Six 3.45 mm channels cross the plate at mid-thickness, three each side of the "
           "pinhole at 5.5 mm pitch, between two manifolds; each manifold is fed through a short radial channel from "
           "a 5 mm bore up the side wall to the back, where the 10 mm supply pipes attach.",
    print_note="Does not fit FT-1 whole (200 mm across). Two full-size pieces of the 8 mm front plate are cut (print/): "
               "a 40 x 80 mm band with the elliptical pinhole and all six 3.45 mm channels, and a 30 x 22 mm piece "
               "with three channels; the channels are open at both ends.",
    section_suggestion="a 40 x 80 x 8 mm band of the front plate with the pinhole and all six channels",
    role="Plasma-facing front of a divertor-viewing endoscope: carries the pinhole, keeps the optics behind it cool.",
    view=(1, -1, -0.9),
)
finish(part, head, HERE)
