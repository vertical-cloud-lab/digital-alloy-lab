"""Patient-specific porous SLM Ti-6Al-4V mandibular endoprosthesis (Massey University / RAM / Axia NZ series, Bray et
al. 2017), drawn on a mean large-dog mandible. Reconstruction for digital-alloy-lab issue 580. The papers and press
state the process, material and that porous zones and screw fixation are used; no dimensions were found, so every
size is estimated (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Clinical outcomes of patient-specific porous titanium endoprostheses in dogs with tumors of the "
           "mandible, radius, or tibia: 12 cases (2013-2016)", "Bray JP et al., J Am Vet Med Assoc 251(5):566-579",
           "2017", "https://doi.org/10.2460/javma.251.5.566", "copyrighted, cited only",
           "abstract only: selective laser melting in Ti-6Al-4V; 6 mandibular cases; screws of appropriate size and "
           "length into the remaining mandible; thermoplastic cutting jig"),
    Source("S2", "Custom titanium implants a Kiwi first", "Newshub", "2016-04-09",
           "https://web.archive.org/web/20241006163842/https://www.newshub.co.nz/home/new-zealand/2016/04/custom-titanium-implants-a-kiwi-first.html",
           "copyrighted, cited only", "archived copy (2024-10-06; Newshub closed in 2024) read in full: a Doberman's jaw "
           "section replaced by a 3D-printed titanium implant made in New Zealand (no dimensions); quotes: one of only "
           "eight animals (six dogs, two cats) / selective laser melting instrument"),
]
d = {
    "gap": Dim(60.0, "est.: segmental mandibulectomy length in a large dog (catalog row: 60 mm, not stated)",
               "+-50 %"),
    "body_h": Dim(26.0, "est.: dorso-ventral height of a large-dog (Doberman) mandibular body, mean of typical "
                  "values", "+-20 %"),
    "body_w": Dim(13.0, "est.: medio-lateral width of the mandibular body", "+-20 %"),
    "collar": Dim(6.0, "est.: solid collar at each end of the porous segment, where it meets cut bone", "+-2 mm"),
    "flange_len": Dim(22.0, "est.: plate flange length along the remaining mandible, three screws", "+-5 mm"),
    "flange_t": Dim(2.0, "est.: flange thickness, a 2.7 mm-class plate", "+-0.5 mm"),
    "flange_w": Dim(9.0, "est.: flange width", "+-2 mm"),
    "screw_hole": Dim(2.9, "est.: 2.7 mm cortical screw clearance (S1 states only 'screws of appropriate size')",
                      "+-0.3 mm"),
    "screw_pitch": Dim(7.0, "est.: hole pitch on the flange", "+-1 mm"),
    "cell": Dim(2.4, "est.: representative lattice pitch (the real honeycomb cell size is not published)",
                "+-1 mm"),
    "pore": Dim(1.4, "est.: pore width of the representative lattice", "+-0.5 mm"),
    "skin": Dim(1.0, "est.: dense outer skin over the porous core", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
L, H, Wd, c = v("gap"), v("body_h"), v("body_w"), v("collar")
# x along the jaw (the gap), y medio-lateral (lateral face at +y), z dorso-ventral
prof = cq.Workplane("YZ").rect(Wd, H).extrude(L).translate((-L / 2, 0, 0)).edges("|X").fillet(3.5)
inner = cq.Workplane("YZ").rect(Wd - 2 * v("skin"), H - 2 * v("skin")).extrude(L - 2 * c).translate((-L / 2 + c, 0, 0)) \
    .edges("|X").fillet(2.5)
shell = prof.cut(inner)
p, g = v("cell"), v("pore")


def cs(n):
    return [(i - (n - 1) / 2) * p for i in range(n)]


core = inner
xs, ys, zs = cs(int((L - 2 * c) // p)), cs(int((Wd - 2 * v("skin")) // p)), cs(int((H - 2 * v("skin")) // p))
Lc = L - 2 * c


def cut_all(b, boxes):
    return b.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(boxes)))


core = cut_all(core, [cq.Solid.makeBox(Lc + 2, g, g, cq.Vector(-Lc / 2 - 1, y - g / 2, z - g / 2)) for y in ys for z in zs])
core = cut_all(core, [cq.Solid.makeBox(g, Wd + 2, g, cq.Vector(x - g / 2, -Wd / 2 - 1, z - g / 2)) for x in xs for z in zs])
core = cut_all(core, [cq.Solid.makeBox(g, g, H + 2, cq.Vector(x - g / 2, y - g / 2, -H / 2 - 1)) for x in xs for y in ys])
body = shell.union(core)
# lateral plate flanges at both ends, three screws each, with a plain stepped transition
fl, ft, fw = v("flange_len"), v("flange_t"), v("flange_w")
for sx in (-1, 1):
    x0 = sx * (L / 2 + fl / 2 - c)  # flange overlaps the collar by one collar width
    pl = cq.Workplane("XY").box(fl + c, ft, fw).translate((x0 - sx * c / 2 + sx * 0, Wd / 2 + ft / 2 - 0.2, 0)) \
        .edges("|Y").fillet(1.5)
    for k in (-1, 0, 1):
        xh = sx * (L / 2 + fl / 2 - c + (-1 if False else 0)) + k * v("screw_pitch")
        pl = pl.cut(cq.Workplane("XZ").center(xh, 0).circle(v("screw_hole") / 2).extrude(-(ft + 2)).translate((0, Wd / 2 - 1, 0)))
    body = body.union(pl)
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="massey-ram-canine-mandibular-porous-titanium-endoprosthesis",
    name="Patient-specific porous Ti-6Al-4V mandibular endoprosthesis (Massey University / RAM, canine, mean "
         "large-dog mandible)",
    catalog_id="massey-ram-canine-mandibular-porous-titanium-endoprosthesis", material="Ti-6Al-4V",
    process="SLM (LPBF)", grade="D",
    grade_reason="stated (S1): Ti-6Al-4V by selective laser melting, porous zones, screws into the remaining "
                 "mandible. No dimension of any implant was found (the full text is paywalled), so the gap length, "
                 "mandible section, flanges, screws and lattice are all estimated on a mean large-dog mandible.",
    sources=S, dims=d,
    plausible=["a straight segment; real implants follow each dog's own curved mandible from CT",
               "a representative cubic channel lattice (2.4 mm pitch, 1.4 mm pores) in a 1 mm dense skin, standing "
               "in for the honeycomb zones",
               "one lateral flange with three screw holes at each end"],
    pins_down=["material, process, porous zones and screw fixation to the remaining mandible (S1)"],
    still_guessed=["every dimension: gap length, mandible size, flange and screw size, lattice cell"],
    min_wall=v("skin"), min_hole=v("pore"), section_axis="y", view=(1, -1.3, 0.8),
    role="Restores the continuity of a dog's lower jaw after the tumor-bearing segment is removed: a porous titanium "
         "segment that bone can grow into, screwed to the two remaining jaw ends. Part of Massey University's 12-dog "
         "series; six cases were mandibular (S1).",
    method="""
1. S1 gives the process and material; nothing in S1 or S2 gives a dimension. The segment length (60 mm) is the
   catalog's estimate for a segmental mandibulectomy in a large dog; the 26 x 13 mm section is a mean large-dog
   mandibular body.
2. The segment is a rounded-rectangle bar with a 1 mm dense skin, solid 6 mm collars at the cuts, and a porous core
   made by three orthogonal channel arrays (2.4 mm pitch, 1.4 mm pores) in single compound cuts.
3. A 2 mm lateral flange with three 2.9 mm holes (for 2.7 mm screws) continues each end onto the remaining jaw.
""",
    section_suggestion="a 30 mm length of the porous segment with one flange, at full size",
    print_note="""
The whole implant is about 92 x 15 x 26 mm: it does not fit the 11 mm-tall T3 plate at full size (print it at
0.74x, or print the central 30 mm of the porous segment and one flange on the D40 plate). The 1.0 mm skin is well above the 0.40 mm
line; the 1.4 mm pores are open to depowdering. Ti-6Al-4V is the real material.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
