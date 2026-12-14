"""Conflux AlSi10Mg heat exchanger concepts (EOS case study). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible, no published value"
S = [
    Source('S1', 'Helping Pioneer Zero-Emission Aviation with 3D Printed Thermal Management', 'EOS', '', 'https://www.eos.info/industries/customer-success-stories/aviation/helping-pioneer-zero-emission-aviation-with-3d', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'core_x': Dim(60, 'est.: plausible, no published value', '+-40 %'),
    'core_y': Dim(50, 'est.: plausible, no published value', '+-40 %'),
    'core_z': Dim(24, 'est.: plausible, no published value', '+-40 %'),
    'chan_w': Dim(1.4, 'est.: plausible, no published value; hot-side channel width', '+-40 %'),
    'chan_h': Dim(1.4, 'est.: plausible, no published value', '+-40 %'),
    'wall': Dim(0.5, 'est.: plausible, no published value; thin AM wall near FT-1 limit', '+-40 %'),
}
v = lambda k: float(d[k].value)


def strut(p, q, r):
    """Cylinder of radius r between points p and q (mm)."""
    p = cq.Vector(*p); q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


def fuse(items):
    out = items[0]
    for i in items[1:]:
        out = out.union(i)
    return out


cx, cy, cz = v("core_x"), v("core_y"), v("core_z")
cw, ch, wl = v("chan_w"), v("chan_h"), v("wall")
pitch_z = ch + wl
core = cq.Workplane("XY").box(cx, cy, cz, centered=(True, True, False))
n_layers = int((cz - wl) // pitch_z)
cutters_x, cutters_y = [], []
for k in range(n_layers):
    z = wl + k * pitch_z
    horiz = (k % 2 == 0)
    nlane = int((cy if horiz else cx) // (cw + wl))
    for j in range(nlane):
        if horiz:
            y = -cy / 2 + wl + (j + 0.5) * (cw + wl) - wl / 2
            if abs(y) < cy / 2 - cw / 2 - 2:
                cutters_x.append(cq.Workplane("XY").box(cx + 2, cw, ch, centered=(True, True, False)).translate((0, y, z)))
        else:
            x = -cx / 2 + (j + 0.5) * (cw + wl)
            if abs(x) < cx / 2 - cw / 2 - 2:
                cutters_y.append(cq.Workplane("XY").box(cw, cy + 2, ch, centered=(True, True, False)).translate((x, 0, z)))
# use a compound of cutters: cut in one boolean per layer type for speed
core = core.cut(cq.Workplane("XY").add(cq.Compound.makeCompound([c.val() for c in cutters_x])))
core = core.cut(cq.Workplane("XY").add(cq.Compound.makeCompound([c.val() for c in cutters_y])))
assy = core

part = Part(
    slug="conflux-eos-alsi10mg-heat-exchangers",
    name='Conflux AlSi10Mg heat exchanger (cross-flow microchannel core block, concept)',
    catalog_id="conflux-eos-alsi10mg-heat-exchangers",
    material='AlSi10Mg',
    process='LPBF',
    grade="D",
    grade_reason='S1 is a customer-story page with no geometry; the size and channel pattern are those of a typical LPBF cross-flow core, with fins and channels near AM limits.',
    sources=S,
    dims=d,
    plausible=['core size, 1.4 mm channels, 0.5 mm walls, layer stack of alternating flow directions, headers: all drawn for the concept type'],
    pins_down=['EOS/Conflux describe AlSi10Mg LPBF heat exchangers for zero-emission aviation thermal management; the page gives no geometry (S1)'],
    still_guessed=["all geometry; Conflux's real cores use fine wavy or gyroid channels"],
    min_wall=0.5,
    min_hole=1.4,
    section_axis='y',
    section_at=None,
    view=(1, -1, 0.8),
    role='Compact AM heat exchangers for hydrogen-electric aircraft thermal management, printed by Conflux in AlSi10Mg on EOS machines.',
    method="A 60 x 50 x 24 mm cross-flow core (kept small so the STEP stays a few MB; a real core is larger) of alternating 1.4 mm channel layers (0.5 mm walls), is used (channels open on the faces; headers not drawn). The channels are the FT-1-relevant feature: a 1.4 mm channel and a 0.5 mm wall are close to FT-1's resolution.",
    section_suggestion='a 40 x 40 mm, 11 mm tall block of four channel layers at full size on T3, to test powder clearing and wall thickness',
    print_note='The modeled core is 60 x 50 x 24 mm and is too tall for T3 (11 mm) at full size, so the whole block goes at about 0.46 scale on D40 (channels 0.6 mm, walls 0.2 mm: at the limit). The useful FT-1 print is a full-size core block of 4 channel layers (40 x 40 x 11 mm) in AlSi10Mg, which tests the actual 1.4 mm channels and 0.5 mm walls.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
