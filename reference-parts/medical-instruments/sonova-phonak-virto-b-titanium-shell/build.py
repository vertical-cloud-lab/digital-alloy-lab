"""Sonova Phonak Virto B-Titanium custom hearing-aid shell, LPBF titanium, 0.2 mm wall. Reconstruction for
digital-alloy-lab issue 580 (medical instruments). The shell is patient-specific (made from an ear impression); this is a
mean-size IIC/CIC-like shell drawn from the stated wall only, so grade D.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "What are the benefits of using titanium in hearing aids? (Ask the Experts)", "AudiologyOnline, answered "
           "by a Phonak educational trainer", "2017-09-19",
           "https://www.audiologyonline.com/ask-the-experts/what-benefits-using-titanium-in-21277",
           "copyrighted, cited only", "titanium shell wall 0.2 mm vs 0.4 mm for acrylic; 26 % smaller than the Virto "
           "V-Nano; 30 % more interior space; faceplate saves 1.2 mm of height"),
    Source("S2", "Phonak launches titanium additively manufactured hearing aid", "Metal AM magazine", "2017",
           "https://www.metal-am.com/phonak-launches-titanium-additively-manufactured-hearing-aid/",
           "copyrighted, cited only", "titanium shell produced by selective laser melting; read on 2026-12-18 in "
           "the Wayback copy of 2025-10-05 (the live page returns 403)"),
    Source("S3", "21 CFR 874.3300 Air-conduction hearing aid", "eCFR / US FDA", "2022",
           "https://www.ecfr.gov/current/title-21/section-874.3300", "US-gov public domain", "classification (Class I)"),
]
d = {
    "wall": Dim(0.2, "S1 (stated): the titanium shell is 0.2 mm thick (acrylic 0.4 mm)", "+-0.05 mm"),
    "length": Dim(18.0, "est.: faceplate to canal tip of an ITC/CIC-size shell, from typical custom hearing aids", "+-25 %"),
    "face_a": Dim(9.0, "est.: faceplate opening 9 mm wide (outer), about the width of a size-10 battery plus walls", "+-20 %"),
    "face_b": Dim(7.0, "est.: faceplate opening 7 mm tall (outer)", "+-20 %"),
    "mid_a": Dim(8.0, "est.: mid-canal section 8 x 6.4 mm (outer)", "+-20 %"),
    "mid_b": Dim(6.4, "est.: mid-canal section 8 x 6.4 mm (outer)", "+-20 %"),
    "tip_a": Dim(5.5, "est.: canal-tip section 5.5 x 4.6 mm (outer)", "+-20 %"),
    "tip_b": Dim(4.6, "est.: canal-tip section 5.5 x 4.6 mm (outer)", "+-20 %"),
    "bend": Dim(2.5, "est.: the canal axis bends 2.5 mm sideways over its length, as ear canals do", "+-100 %"),
}
v = lambda k: float(d[k].value)
t, Ln = v("wall"), v("length")
# (z, semi-axis a, semi-axis b, sideways shift of the section center)
secs = [(0.0, v("face_a") / 2, v("face_b") / 2, 0.0), (Ln * 0.33, v("mid_a") / 2, v("mid_b") / 2, v("bend") * 0.25),
        (Ln * 0.7, (v("mid_a") + v("tip_a")) / 4, (v("mid_b") + v("tip_b")) / 4, v("bend") * 0.7),
        (Ln, v("tip_a") / 2, v("tip_b") / 2, v("bend"))]


def make(sections):
    solids = None
    wires = []
    for z, a, b, sx in sections:
        e = cq.Workplane("XY").workplane(offset=z).center(sx, 0).ellipse(a, b)
        wires.append(e.val())
    return cq.Solid.makeLoft(wires, True)


outer = cq.Workplane("XY").newObject([make(secs)])
inner_secs = [(-1.0, secs[0][1] - t, secs[0][2] - t, secs[0][3])] + [(z, a - t, b - t, sx) for z, a, b, sx in secs[:-1]] \
    + [(Ln - t, secs[-1][1] - t, secs[-1][2] - t, secs[-1][3])]
inner = cq.Workplane("XY").newObject([make(inner_secs)])
body = outer.cut(inner)
part = Part(
    slug="sonova-phonak-virto-b-titanium-shell",
    name="Sonova Phonak Virto B-Titanium custom hearing-aid shell (LPBF titanium, 0.2 mm wall; mean-size IIC/CIC-like "
         "shell, patient-specific in reality)",
    catalog_id="sonova-phonak-virto-b-titanium-shell", material="Ti-6Al-4V ELI", process="SLM (LPBF)",
    grade="D",
    grade_reason="Only the 0.2 mm wall is stated (S1; acrylic 0.4 mm). The shell is made from each patient's ear "
                 "impression, so there is no single geometry. The outline (18 mm long, 9 x 7 mm at the faceplate, "
                 "tapering to 5.5 x 4.6 mm, with a 2.5 mm bend) is a typical-size estimate. The alloy is not stated "
                 "(S1 says medical-grade titanium); Ti-6Al-4V ELI is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the whole outer shape: lofted ellipses of typical size with a gentle bend, not a scanned canal",
               "the open faceplate end with no faceplate rim, vent, receiver port or microphone ports",
               "a closed, flat canal tip (real shells have an acoustic port)", "Ti-6Al-4V ELI as the alloy"],
    pins_down=["wall thickness 0.2 mm in titanium, made by selective laser melting; launched 2017 (S1, S2)"],
    still_guessed=["every outer dimension", "the faceplate, vents and ports", "the alloy"],
    min_wall=t, min_hole=v("face_b") - 2 * t, section_axis="y", view=(1, -1.15, 0.95),
    role="The patient-specific housing of an in-the-canal hearing aid: it holds the receiver, circuit and battery deep in "
         "the ear canal. The thin titanium wall frees interior space so the aid can be smaller than an acrylic one (S1).",
    method="""
1. S1 states only the wall: 0.2 mm titanium (acrylic: 0.4 mm).
2. A typical in-the-canal shell outline is lofted through four ellipses (faceplate 9 x 7 mm, mid-canal 8 x 6.4 mm, tip
   5.5 x 4.6 mm, 18 mm long, bent 2.5 mm sideways); the inside is the same loft inset by 0.2 mm, open at the faceplate.
""",
    section_suggestion="the whole shell at full size (18 x 9 x 7 mm, printed lying on its side on the D25 or D40 plate)",
    print_note="""
The shell is 18 x 9 x 7 mm and prints lying on its side on any FT-1 plate. Its 0.2 mm wall is right at FT-1's
'below resolution' line (0.20 mm, est.), so a print is a stress test; print a 0.4 mm wall version first (the acrylic
equivalent in S1). The cavity must be emptied of powder through the open faceplate end.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.01, angtol=0.2)
