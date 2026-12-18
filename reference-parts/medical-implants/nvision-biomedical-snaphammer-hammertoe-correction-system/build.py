"""Nvision Biomedical SnapHammer Hammertoe Correction System: an additively manufactured titanium fixation device for
lesser-toe interphalangeal fusion, threaded in on a snap-off post that then snaps off (FDA 510(k) K231453,
2024-02-16; K250613, 2025-04-02, added steam sterilization).
Reconstruction for issue 579 (grade B). S1 states the implants as 3.0 and 3.5 mm in diameter and 12 to 15 mm long;
this is the 3.5 mm x 15 mm size, cannulated (S1 says cannulated implants can be used with K-wires). No GUDID record
was found under the SnapHammer name, so the shape is estimated: a threaded half for the proximal phalanx (ring teeth
stand in for the helical thread) and a bladed half with four barbed fins for the middle phalanx, joined at a short
collar. The snap-off post is not modeled (it is removed in surgery). Solid metal: no lattice is described.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "AM titanium implant threaded in on a snap-off post; 3.0 and 3.5 mm diameters, 12-15 mm long; cannulated versions",
    "S2": "the same implants (steam sterilization added)",
})
d = {
    "D": Dim(3.5, "S1 (stated): the larger of the two diameters, 3.0 and 3.5 mm", "exact"),
    "L": Dim(15.0, "S1 (stated): the longest of the 12-15 mm lengths", "exact"),
    "thread_len": Dim(7.0, "est.: threaded half for the proximal phalanx", "+-2"),
    "pitch": Dim(0.9, "est.: thread pitch (ring teeth stand in for the helix)", "+-0.3"),
    "thread_depth": Dim(0.4, "est.", "+-0.15"),
    "collar_len": Dim(1.0, "est.: collar at the fusion site", "+-0.5"),
    "fin_t": Dim(0.9, "est.: thickness of each of the four fins on the distal half", "+-0.3"),
    "barb_pitch": Dim(1.5, "est.: barb spacing on the fins", "+-0.5"),
    "barb_h": Dim(0.35, "est.: barb height", "+-0.15"),
    "cannula_d": Dim(1.3, "est.: cannula for a K-wire of about 1.1 mm", "+-0.2"),
}
D = {k: float(v.value) for k, v in d.items()}
R, L, tl, p, td = D["D"] / 2, D["L"], D["thread_len"], D["pitch"], D["thread_depth"]
r = R - td
# threaded half along z from 0 (tip into the proximal phalanx) to tl, then the collar, as one revolved profile
tip = 1.2
pts = [(0.0, 0.0), (r * 0.7, 0.0), (r, tip)]
z = tip
while z + p < tl - 0.2:
    pts += [(r, z + 0.2 * p), (R, z + 0.35 * p), (R, z + 0.65 * p), (r, z + 0.8 * p)]
    z += p
c1 = tl + D["collar_len"]
pts += [(r, tl), (R, tl), (R, c1), (0.0, c1)]
threaded = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
# bladed half: four fins (a cross) with barbs facing the collar, inside the 3.5 mm envelope, tapered tip
blade_len = L - c1
bh, bp = D["barb_h"], D["barb_pitch"]
prof = [(0.0, 0.0), (R - bh, 0.0)]
zz = 0.3
while zz + bp < blade_len - 1.8:
    prof += [(R - bh, zz), (R, zz + 0.05), (R - bh, zz + bp)]
    zz += bp
prof += [(R - bh, blade_len - 1.5), (0.6, blade_len), (0.0, blade_len)]
outline = [(x, y) for (x, y) in prof] + [(-x, y) for (x, y) in reversed(prof)]
clean = []
for q in outline:
    if not clean or abs(q[0] - clean[-1][0]) > 1e-9 or abs(q[1] - clean[-1][1]) > 1e-9:
        clean.append(q)
if abs(clean[0][0] - clean[-1][0]) < 1e-9 and abs(clean[0][1] - clean[-1][1]) < 1e-9:
    clean.pop()
fin = cq.Workplane("XZ").polyline(clean).close().extrude(D["fin_t"] / 2, both=True)
cross = fin.union(fin.rotate((0, 0, 0), (0, 0, 1), 90))
core = cq.Workplane("XY").circle(0.9).extrude(blade_len - 1.0)
blades = cross.union(core).translate((0, 0, c1 - 0.01))
body = threaded.union(blades)
body = body.cut(cq.Workplane("XY").circle(D["cannula_d"] / 2).extrude(L + 2).translate((0, 0, -1)))

part = Part(
    slug=SLUG,
    name="Nvision SnapHammer hammertoe implant, 3.5 x 15 mm cannulated (AM titanium)",
    catalog_id=SLUG, material="titanium (Ti-6Al-4V ELI per the ASTM F3001 testing in S1)",
    process="additive manufacturing (S1; laser or electron beam not named)",
    grade="B",
    grade_reason="the diameter and length are S1's stated sizes (3.5 mm, the 15 mm end of the 12-15 mm range); the thread, fins, barbs and cannula are estimated",
    sources=S, dims=d,
    plausible=["threaded proximal half with ring teeth", "four barbed fins on the distal half", "1 mm collar",
               "1.3 mm cannula"],
    pins_down=["3.5 mm diameter, 15 mm long (S1)", "AM titanium, threaded in on a snap-off post, cannulated versions (S1)"],
    still_guessed=["thread form and pitch", "distal fixation features (fins, barbs)", "whether a size is cannulated",
                   "the snap-off post (not modeled)"],
    min_wall=0.4, min_hole=1.3, section_axis="y",
    method="A sawtooth profile revolved for the threaded half and collar; a barbed fin outline extruded and crossed with a copy turned 90 degrees, on a thin core, for the distal half; cannula cut (plain CadQuery).",
    print_note="{fit} Print the whole implant lying on its side, several at once; the thread teeth and barbs are near the smallest feature FT-1 can resolve, so check them under a loupe.",
    section_suggestion="The whole implant, lying on its side.",
    role="Fuses the proximal interphalangeal joint of a lesser toe after hammertoe correction: the threaded half is screwed into the proximal phalanx on the snap-off post, the post is snapped off, and the middle phalanx is pressed onto the bladed half, which holds the two bones together while they fuse.",
    view=(1, -1.6, 0.9),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
