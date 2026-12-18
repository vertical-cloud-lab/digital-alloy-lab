"""4WEB Medical SI Joint Truss System (SJTS) screw: the 3D printed truss shell of a fully threaded 12 x 50 mm screw
(Ti6Al4V; FDA 510(k) K252834, 2026-01-28).
Reconstruction for issue 579, grade D: no dimension is stated in a public source. The 12 mm diameter and 50 mm length
are read from the GUDID catalog number SJTS-S-1250-SP (numbers run 10/12/13 then 35-65), which the records do not
state as sizes; everything else is scaled from 4WEB's product rendering or estimated.
Plausible: a printed truss shell (triangulated windows between thread bands) around a bore for the separate titanium
core, thin thread fins along the shaft and a finer-pitch compression thread on the proximal head (the stated dual
pitch), a tapered self-harvesting tip with three flutes, and a slotted drive end. Only the printed shell is modeled.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "cannulated, fenestrated Ti6Al4V screws; fully threaded design with compression threads on the proximal head; three diameters",
    "S2": "3D printed shell with titanium core; dual pitch threads; truss fenestrations; self-harvesting; the rendering the proportions are scaled from",
    "S5": "catalog number SJTS-S-1250-SP (read as 12 x 50 mm, est.)",
})
d = {
    "major_d": Dim(12.0, "est.: read from GUDID catalog number SJTS-S-1250-SP (S5; the record states no size)", "+-1"),
    "length": Dim(50.0, "est.: read from GUDID catalog number SJTS-S-1250-SP (S5; the record states no size)", "+-5"),
    "shell_od": Dim(10.0, "est.: thread fins about 1 mm high on the shell (S2 rendering)", "+-1"),
    "bore_d": Dim(6.0, "est.: bore for the titanium core, about 0.6 of the shell OD in S2's rendering", "+-1"),
    "pitch": Dim(5.0, "est.: fin spacing in S2's rendering, about 0.4 of the diameter", "+-1.5"),
    "head_pitch": Dim(2.5, "est.: finer compression thread on the head (S1 and S2 state compression threads / dual pitch; value not stated)", "+-1"),
    "head_len": Dim(10.0, "est.: proximal head thread length", "+-3"),
    "tip_len": Dim(6.0, "est.: tapered self-harvesting tip", "+-2"),
    "fin_base": Dim(1.4, "est.: thread fin width at the root", "+-0.4"),
    "n_around": Dim(6, "est.: truss units around the circumference (S2 rendering shows about three per visible side)", "+-2", unit="count"),
    "window_scale": Dim(0.68, "est.: window size as a fraction of its truss triangle, leaving struts about 1 mm wide", "+-0.1", unit="ratio"),
    "slot_w": Dim(2.5, "est.: drive slot width", "+-1"),
    "slot_d": Dim(3.0, "est.: drive slot depth", "+-1"),
    "flute_w": Dim(1.5, "est.: self-harvesting flute width (S2 names the feature)", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R, ro, rb = D["major_d"] / 2.0, D["shell_od"] / 2.0, D["bore_d"] / 2.0
L, p, ph, hl, tl = D["length"], D["pitch"], D["head_pitch"], D["head_len"], D["tip_len"]

# ---- revolved profile (r, z): bore rb, shell ro, ring fins to R (stand-ins for the helical threads), tip taper at z = 0
fins = []
z = tl + p * 0.5
while z < L - hl - p * 0.4:
    fins.append((z, p))
    z += p
z = L - hl + ph * 0.5
while z < L - 0.8:
    fins.append((z, ph))
    z += ph
pts = [(rb, 0.0), (rb + 1.2, 0.0), (ro, tl)]
for zc, pp in fins:
    hw = min(D["fin_base"], 0.8 * pp) / 2
    pts += [(ro, zc - hw), (R, zc - 0.12), (R, zc + 0.12), (ro, zc + hw)]
pts += [(ro, L - 0.4), (ro - 0.4, L), (rb, L)]
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))

# ---- truss windows: in each bay between shaft fins, alternating up and down triangles around the circumference
U = 2 * math.pi * ro / D["n_around"]  # unit width on the shell's outer surface
k = D["window_scale"]
tools = []
shaft = [zc for zc, pp in fins if pp == p]
for a, b in zip(shaft[:-1], shaft[1:]):
    if a < tl + 2.0 or b > L - hl - 1.0:
        continue
    z0, z1 = a + 0.7, b - 0.7  # leave a solid band under each fin
    for j in range(int(D["n_around"])):
        for tri, phi in (([(-U / 2, z0), (U / 2, z0), (0.0, z1)], 360.0 * j / D["n_around"]),
                         ([(-U / 2, z1), (U / 2, z1), (0.0, z0)], 360.0 * (j + 0.5) / D["n_around"])):
            cx, cz = sum(q[0] for q in tri) / 3, sum(q[1] for q in tri) / 3
            sm = [(cx + k * (x - cx), cz + k * (zz - cz)) for x, zz in tri]
            # a radial frustum (two similar triangles lofted from inside the bore to outside the fins), so each window
            # keeps the same angular width through the wall; built on the -y side, then turned to azimuth phi
            wires = [cq.Wire.makePolygon([cq.Vector(rr / ro * x, -rr, zz) for x, zz in sm], close=True)
                     for rr in (rb - 0.3, R + 1.0)]
            tools.append(cq.Solid.makeLoft(wires, True).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), phi + 90.0))
body = body.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools)))

# ---- self-harvesting tip: three flutes through the tapered tip
for j in range(3):
    flute = (cq.Workplane("XY").box(D["flute_w"], R + 2, tl + 2, centered=(True, False, False))
             .translate((0, rb + 0.6, -1)).rotate((0, 0, 0), (0, 0, 1), 120.0 * j + 30.0))
    body = body.cut(flute)
# ---- slotted drive end
body = body.cut(cq.Workplane("XY").box(D["slot_w"], 2 * R + 2, D["slot_d"] + 1, centered=(True, True, False))
                .translate((0, 0, L - D["slot_d"])))

part = Part(
    slug=SLUG,
    name="4WEB SI Joint Truss System screw, printed truss shell, 12 x 50 mm (sizes read from catalog numbers; Ti6Al4V, K252834)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (AM; process not named)", grade="D",
    grade_reason="no size is stated in a public source; diameter and length are read from a GUDID catalog number (S5) and the rest is scaled from the maker's rendering (S2) or estimated",
    sources=S, dims=d,
    plausible=["a printed truss shell with triangulated windows between thread bands (S2 rendering)",
               "ring fins standing in for the helical shaft thread and a finer-pitch head thread (the stated dual pitch)",
               "a tapered tip with three self-harvesting flutes", "a slotted drive end",
               "the titanium core (S2) is a separate part and is not modeled; its bore is left open"],
    pins_down=["three diameters and a range of lengths exist (S1, S3)", "cannulated and fenestrated Ti6Al4V (S1)",
               "printed shell with titanium core, dual pitch threads, truss fenestrations (S2)"],
    still_guessed=["diameter and length (catalog-number reading)", "shell, bore and fin sizes", "truss window layout",
                   "thread pitches", "tip and drive geometry", "how the core is joined to the shell"],
    min_wall=0.8, min_hole=1.5, section_axis="x",
    method="A revolved profile (bore, shell, ring fins at two pitches, tapered tip) with triangular truss windows cut through the shell wall in each bay, three tip flutes and a drive slot.",
    print_note="{fit} A full-size piece of the truss section, laid on its side, shows whether the triangular windows and 1 mm struts print open; the thin fins are the other feature to check.",
    section_suggestion="a 30 mm long piece through the truss section (about 30 x 12 x 12 mm) lies on D40 at full size",
    role="Driven across the sacroiliac joint from the side or the back of the pelvis to compress and hold the joint while it fuses; bone grows through its truss windows, and its finer head thread pulls the ilium against the sacrum.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
