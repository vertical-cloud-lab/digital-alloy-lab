"""ESA / TNO redesign of a Tropomi (Sentinel-5P) spectrometer mirror for selective laser melting in Ti-6Al-4V: hollow
body with lattice-filled elliptical windows and three mounting lugs, NiP-coated optical face. Reconstruction for
issue 430 (grade D: no dimension published; scaled from the stated masses and photo proportions). Every number is a
Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Mirror, mirror: testing 3D printing for space", "ESA", "2014-10-07",
           "https://www.esa.int/articles/mirror-mirror-testing-3d-printing-for-space", "copyrighted, cited only",
           "text: ESA with TNO redesigned a Tropomi mirror for SLM in titanium; original aluminum 284.6 g with NiP "
           "coating; printed 127.7 g, 54 % lighter, no loss of optical performance; images 'Tropomi mirror test "
           "redesign using AM' and 'Reworking Tropomi mirror' (Al 6061 original 284.6 g, CAD 129.7 g, SLM Ti6Al4V "
           "127.7 g, first eigenfrequency about 2100 Hz for both)"),
]
d = {
    "mass_original": Dim(284.6, "S1 (stated, Al 6061)", "+-0", unit="g"),
    "mass_am": Dim(127.7, "S1 (stated, SLM Ti-6Al-4V)", "+-0", unit="g"),
    "length": Dim(126.0, "est.: original Al block about 3 x 0.55 x 1 of its width (S1 image) at about 85 % fill holds "
                         "284.6 g / 2.70 g/cm3 = 105 cm3, giving a width of 42 mm", "+-15 %"),
    "width": Dim(42.0, "est.: as above", "+-15 %"),
    "height": Dim(23.0, "est.: as above", "+-15 %"),
    "corner_r": Dim(12.0, "S1 photos: well-rounded plan corners (scaled)", "+-5"),
    "wall": Dim(1.5, "est.: shell wall that brings the model near the stated 127.7 g", "+-0.4"),
    "face_t": Dim(3.5, "est.: thicker optical facesheet under the NiP coating (1.4 mm left at the center of the concave face)", "+-1"),
    "face_radius": Dim(1000.0, "plausible: S1 calls the mirrors 'precisely distorted'; drawn as a concave cylinder",
                       "unknown"),
    "windows_per_side": Dim(4, "S1 photos: four elliptical lattice windows on each long side", "+-0", unit="count"),
    "window_a": Dim(24.0, "S1 photos: window length about 0.19 of the body length (scaled)", "+-5"),
    "window_b": Dim(11.0, "S1 photos: window height about half the side height (scaled)", "+-3"),
    "strut": Dim(1.0, "S1 photos: lattice struts (scaled; drawn as a few bars per window)", "+-0.4"),
    "lug_w": Dim(12.0, "S1 photos: three lugs, one at each end and one on a long side (scaled)", "+-4"),
    "lug_t": Dim(4.0, "S1 photos (scaled)", "+-2"),
    "lug_hole": Dim(4.5, "est.: M4 clearance", "+-1"),
}
L, W, H = d["length"].value, d["width"].value, d["height"].value
rc, t, tf = d["corner_r"].value, d["wall"].value, d["face_t"].value
Rf = d["face_radius"].value

outer = cq.Workplane("XY").rect(L, W).extrude(H).edges("|Z").fillet(rc)
inner = cq.Workplane("XY").workplane(offset=t).rect(L - 2 * t, W - 2 * t).extrude(H - t - tf).edges("|Z").fillet(rc - t)
body = outer.cut(inner)
# concave cylindrical optical face on top (axis along y, sag over the length)
sag = Rf - math.sqrt(Rf**2 - (L / 2) ** 2)
face_cut = cq.Workplane("XZ").center(0, H + Rf - (sag + 0.1)).circle(Rf).extrude(W, both=True)
body = body.cut(face_cut)
# elliptical lattice windows on both long sides
na = int(d["windows_per_side"].value)
xs = [-L / 2 + L * (i + 0.5) / na for i in range(na)]
a_, b_ = d["window_a"].value, d["window_b"].value
zc = (t + H - tf) / 2
through = (cq.Workplane("XZ").pushPoints([(x, zc) for x in xs]).ellipse(a_ / 2, b_ / 2)
           .extrude(W / 2 + 5, both=True))  # elliptical prisms through both long walls
body = body.cut(through)
for sy in (-1, 1):
    for x in xs:
        clip = cq.Workplane("XZ").center(x, zc).ellipse(a_ / 2, b_ / 2).extrude(W / 2 + 5, both=True)
        for ang in (30, -30, 0):
            bar = (cq.Workplane("XY").box(a_, d["strut"].value, d["strut"].value)
                   .rotate((0, 0, 0), (0, 1, 0), ang).translate((x, sy * (W / 2 - t / 2), zc)))
            body = body.union(bar.intersect(clip))
# three lugs: two at the ends on the centerline, one on the -y side at mid-length
lw, lt, lh = d["lug_w"].value, d["lug_t"].value, d["lug_hole"].value
for (x, y, ang) in ((L / 2, 0, 0), (-L / 2, 0, 180), (0, -W / 2, -90)):
    lug = (cq.Workplane("XY").box(lw * 1.4, lw, lt).translate((lw * 0.5, 0, lt / 2))
           .union(cq.Workplane("XY").circle(lw / 2).extrude(lt).translate((lw * 1.2, 0, 0)))
           .cut(cq.Workplane("XY").circle(lh / 2).extrude(lt + 2).translate((lw * 1.2, 0, -1))))
    body = body.union(lug.rotate((0, 0, 0), (0, 0, 1), ang).translate((x - (rc * 0.3 if ang == 0 else -rc * 0.3 if ang == 180 else 0), y + (t * 0 if ang != -90 else 0.5), 0)))

part = Part(
    slug="esa-tropomi-mirror-titanium-redesign",
    name="ESA / TNO Tropomi mirror redesigned for SLM in Ti-6Al-4V (hollow, lattice windows, three lugs)",
    catalog_id="esa-tropomi-mirror-titanium-redesign",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="no dimension is published; the envelope is scaled from the stated mass of the solid aluminum original "
                 "(S1) and the proportions in S1's images, and the wall chosen so the model weighs near the stated "
                 "127.7 g; the layout (hollow body, four lattice windows per side, three lugs) follows the photos.",
    sources=S,
    dims=d,
    plausible=["concave cylindrical face R 1000 mm (the real figure is a precise freeform)", "lattice drawn as three bars "
               "per window", "lug shape"],
    pins_down=["masses: original Al 6061 284.6 g, CAD redesign 129.7 g, SLM Ti-6Al-4V 127.7 g (54 % lighter); first "
               "eigenfrequency about 2100 Hz for both; NiP coating; same optical performance (S1)",
               "hollow body with four lattice-filled elliptical windows on each long side and three mounting lugs (S1 "
               "images)"],
    still_guessed=["all dimensions (scaled from mass, +-15 %)", "optical surface shape", "internal ribs, if any"],
    min_wall=d["strut"].value,
    min_hole=d["lug_hole"].value,
    section_axis="x",
    view=(1.0, -1.4, 0.8),
    role="One of a pair of 'precisely distorted' mirrors forming the optical cavity that focuses light onto the slit of "
         "the Tropospheric Monitoring Instrument (Tropomi) spectrometer on ESA's Sentinel-5P; ESA and TNO redesigned it "
         "for SLM in titanium as a trial (the flight mirror stayed aluminum), cutting mass 54 % at the same stiffness "
         "(S1).",
    method="""
1. Masses from S1: the Al 6061 original is 284.6 g (105 cm3), the SLM titanium part 127.7 g (28.8 cm3).
2. The original reads as a near-solid block about 3 x 0.55 x 1 its width in S1's comparison image; at about 85 %
   fill that gives 126 x 42 x 23 mm, used as the redesign's envelope (+-15 %).
3. Layout from S1's photo of the printed part: hollow body, four elliptical lattice windows on each long side, three
   lugs; a 1.5 mm wall and 3.5 mm facesheet make the model weigh close to 127.7 g.
""",
    section_suggestion="a 40 mm long slice of the mirror (one lattice window each side, 42 x 23 mm section) standing "
                       "on end on the D40 plate, cut to 15 mm",
    print_note="""
The mirror is about 150 x 52 x 23 mm with lugs: it fits the T3 plate's footprint lying flat only if cut to 11 mm,
or about 0.45x whole. A good FT-1 test is a full-size 40 mm slice with one lattice window per side (1 mm struts, 1.5
mm walls) on the D40 plate, which checks the thin shell and the lattice; Ti-6Al-4V or AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.03, angtol=0.15)
