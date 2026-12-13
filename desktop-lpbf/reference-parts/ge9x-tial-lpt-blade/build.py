"""GE9X titanium-aluminide low-pressure-turbine blade (Avio Aero, EBM), about 40 cm long. C/D-grade: stated length, plausible airfoil sections. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "Avio produces jet engine titanium turbine blades using high power EBM", "Metal AM magazine", "2018",
           "https://www.metal-am.com/avio-produces-jet-engine-titanium-turbine-blades-using-high-power-electron-beam-melting-system/",
           "copyrighted, cited only", "TiAl blades by EBM for the GE9X LPT"),
    Source("S2", "This electron gun builds jet engines", "GE Reports", "2018",
           "https://www.ge.com/news/reports/this-electron-gun-builds-jet-engines", "copyrighted, cited only",
           "TiAl LPT blades by EBM (text only)"),
    Source("S3", "Secondary press reports of blade length", "press (per catalog)", "2018", "see catalog row", "copyrighted, cited only",
           "blades about 40 cm long"),
]
d = {
    "length": Dim(400.0, "S3 (about 40 cm, secondary press), taken as root platform to tip", "+-50 mm"),
    "root_chord": Dim(55.0, "est.: scaled for a late-stage LPT blade of that length", "+-15 mm"),
    "tip_chord": Dim(80.0, EST, "+-20 mm", note="late-stage LPT blades widen with radius"),
    "root_t_ratio": Dim(0.14, "est.: thickness to chord, typical LPT section", "+-0.03", unit="-"),
    "tip_t_ratio": Dim(0.07, EST, "+-0.02", unit="-"),
    "camber": Dim(0.07, "est.: NACA 4-digit style maximum camber as a fraction of chord, standing in for a turbine section", "+-0.03", unit="-"),
    "twist_root": Dim(20.0, EST, "+-10 deg", unit="deg"),
    "twist_tip": Dim(48.0, EST, "+-10 deg", unit="deg", note="stagger relative to the axial direction, root to tip"),
    "platform_l": Dim(60.0, EST, "unknown"), "platform_w": Dim(50.0, EST, "unknown"), "platform_t": Dim(3.0, EST, "unknown"),
    "root_h": Dim(35.0, EST, "unknown"), "root_w": Dim(28.0, EST, "unknown"), "root_l": Dim(50.0, EST, "unknown"),
    "shroud_l": Dim(40.0, EST, "unknown"), "shroud_t": Dim(3.5, EST, "unknown"),
    "sections": Dim(6, "plausible loft sections", "-", unit="count"),
}
L = d["length"].value
ph, rh = d["platform_t"].value, d["root_h"].value
span = L - rh - ph - d["shroud_t"].value


def section(c, tr, cam, stag):
    """Closed cambered-airfoil polygon (NACA 4-digit style thickness, parabolic camber), chord c, rotated by stagger."""
    xs = [0.5 * (1 - math.cos(math.pi * i / 12)) for i in range(13)]
    up, lo = [], []
    for x in xs:
        yt = 5 * tr * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x**2 + 0.2843 * x**3 - 0.1036 * x**4)
        yc = 4 * cam * x * (1 - x)
        up.append((x, yc + yt))
        lo.append((x, yc - yt))
    pts = up + lo[::-1][1:-1]
    a = math.radians(stag)
    out = []
    for x, y in pts:
        x, y = (x - 0.45) * c, y * c
        out.append((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
    return out


n = int(d["sections"].value)
wires = []
for i in range(n):
    f = i / (n - 1)
    c = d["root_chord"].value + f * (d["tip_chord"].value - d["root_chord"].value)
    tr = d["root_t_ratio"].value + f * (d["tip_t_ratio"].value - d["root_t_ratio"].value)
    st = d["twist_root"].value + f * (d["twist_tip"].value - d["twist_root"].value)
    z = rh + ph + f * span
    wp = cq.Workplane("XY").workplane(offset=z).polyline(section(c, tr, d["camber"].value, st)).close()
    wires.append(wp.val())
solids = cq.Solid.makeLoft([w for w in wires], True)
airfoil = cq.Workplane("XY").add(solids)
platform = cq.Workplane("XY").workplane(offset=rh).rect(d["platform_l"].value, d["platform_w"].value).extrude(ph).edges("|Z").fillet(4)
root = (cq.Workplane("XY").rect(d["root_w"].value, d["root_l"].value).extrude(rh + 0.5))
# fir-tree-like serrations: three notch pairs cut from the sides
for k in range(3):
    z = 8 + k * 9
    for sgn in (1, -1):
        root = root.cut(cq.Workplane("XY").workplane(offset=z).center(sgn * d["root_w"].value / 2, 0).rect(3.0, d["root_l"].value + 2).extrude(3.0))
shroud = (cq.Workplane("XY").workplane(offset=L - d["shroud_t"].value).rect(d["shroud_l"].value, 28).extrude(d["shroud_t"].value)
          .edges("|Z").fillet(5))
shape = airfoil.union(platform).union(root).union(shroud)
part = Part(
    slug="ge9x-tial-lpt-blade", name="GE9X titanium-aluminide LPT blade (stated length, plausible airfoil)",
    catalog_id="ge9x-tial-lpt-blade", material="TiAl (Ti-48Al-2Cr-2Nb)", process="EBM", grade="D",
    grade_reason="only the length (about 40 cm, secondary) and the process and material are public; airfoil sections, twist, "
                 "root and shroud are plausible (C for the length, D for the rest).",
    sources=S, dims=d,
    plausible=["six lofted cambered sections with chord 55 to 80 mm, thickness ratio 14 to 7 %, stagger 20 to 48 deg",
               "fir-tree root, platform and tip shroud (sizes and the 3 serrations)", "the blade is solid (real LPT blades may be hollow)"],
    pins_down=["about 40 cm overall length", "TiAl by EBM, GE9X low-pressure turbine"],
    still_guessed=["airfoil family, chord, twist and stagger", "root form", "tip shroud and seals", "which of the LPT stages this is"],
    min_wall=1.0, min_hole=None, section_axis="y", view=(1, -1, 0.5),
    role="Low-pressure turbine blade of the GE9X: printed in TiAl by electron-beam melting at Avio Aero, lighter than the "
         "nickel alloy it replaces (S1, S2).",
    method="Length from the secondary 40 cm figure (S3). The airfoil is lofted through six cambered sections made from a "
           "NACA 4-digit thickness distribution (an airfoil family chosen only for shape; real LPT sections differ) with "
           "chord, thickness and stagger varying root to tip. Root, platform and shroud are stand-in blocks. No drawings "
           "or scaled photos are public.",
    section_suggestion="a 10 mm-tall mid-span slice of the airfoil (about 70 x 10 mm) at full size on the T3 plate",
    print_note="At 400 mm the blade is far beyond FT-1; the best whole-part scale is about 0.19x, lying on the T3 plate. Print a 10 mm slice of the airfoil at "
               "mid-span, at full size, standing on the T3 plate (about 70 mm chord) to measure thin-edge fidelity, or the "
               "root block with its serrations. TiAl is not an FT-1 alloy: use Ti-6Al-4V or 316L as a stand-in.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.1, angtol=0.3)
