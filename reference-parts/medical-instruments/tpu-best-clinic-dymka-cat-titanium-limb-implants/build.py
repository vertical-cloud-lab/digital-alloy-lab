"""Intraosseous transcutaneous titanium limb implant with a calcium-phosphate coated stem, for the cat Dymka (Tomsk
Polytechnic University with BEST Veterinary Clinic, Novosibirsk). Reconstruction for digital-alloy-lab issue 580 of one
hind-limb implant: a ribbed stem in the tibial canal, a perforated skin flange and an external post for the paw. Only the
concept (titanium, CT-based, coated, four limbs) is stated; every dimension is estimated (grade D).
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
    Source("S1", "Cat with 4 frostbitten paws gets new feet made of titanium", "Live Science (relaying Tomsk Polytechnic University)", "2020-01-31", "https://www.livescience.com/cat-titanium-prosthetic-paws.html", "copyrighted", "read in full on 2026-12-18; quotes: 3D-printed prosthetics made from titanium / a coating made of calcium phosphate to help mount the titanium implants that were inserted and fused into her leg bones"),
    Source("S2", "Frostbitten cat gets new lease on life thanks to titanium paws", "Fox News", "2020-02-03", "https://www.foxnews.com/science/frostbitten-cat-gets-new-lease-on-life-thanks-to-titanium-feet", "copyrighted",
           "read on 2026-12-18 in the Wayback copy of 2024-04-14: paws printed in titanium, calcium phosphate coating by micro-arc oxidation"),
]
d = {
    "stem_d": Dim(5.0, "est.: stem diameter, a little under the canal of a cat tibia or radius (about 6-7 mm)", "+-1.5 mm"),
    "stem_len": Dim(45.0, "est.: intraosseous stem length", "+-15 mm"),
    "rib_pitch": Dim(5.0, "est.: pitch of the anchoring ribs", "+-1.5 mm"),
    "rib_h": Dim(0.8, "est.: rib height on each side", "+-0.3 mm"),
    "flange_d": Dim(16.0, "est.: skin-bone flange diameter", "+-4 mm"),
    "flange_t": Dim(2.0, "est.: flange thickness", "+-0.5 mm"),
    "n_flange_holes": Dim(8, "est.: tissue-ingrowth holes in the flange", "+-3", unit="count"),
    "flange_hole": Dim(1.5, "est.: flange hole diameter", "+-0.5 mm"),
    "post_d": Dim(8.0, "est.: external post diameter", "+-2 mm"),
    "post_len": Dim(22.0, "est.: external post length carrying the paw", "+-8 mm"),
    "pin_hole": Dim(2.5, "est.: cross-hole for pinning the printed paw to the post", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
sd, sl, rp, rh = v("stem_d"), v("stem_len"), v("rib_pitch"), v("rib_h")
fd, ft, pd_, pl = v("flange_d"), v("flange_t"), v("post_d"), v("post_len")
# z along the limb axis; stem points proximal (-z), the post points distal (+z); the flange sits at z = 0..ft
pts = [(0, -sl), (sd / 2 - 0.5, -sl), (sd / 2, -sl + 1.0)]
nrib = int((sl - 6) // rp)
for i in range(nrib):
    z0 = -sl + 4 + i * rp
    pts += [(sd / 2, z0), (sd / 2 + rh, z0 + 0.6), (sd / 2 + rh, z0 + 1.8), (sd / 2, z0 + 2.4)]
pts += [(sd / 2, 0), (fd / 2, 0), (fd / 2, ft), (pd_ / 2, ft), (pd_ / 2, ft + pl - 1.0), (pd_ / 2 - 1.0, ft + pl), (0, ft + pl)]
prof = cq.Workplane("XZ").polyline(pts).close()
body = prof.revolve(360, (0, 0, 0), (0, 1, 0))
n = int(v("n_flange_holes"))
for i in range(n):
    a = 2 * math.pi * i / n
    r = (fd / 2 + pd_ / 2) / 2
    body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("flange_hole") / 2, ft + 2,
                    cq.Vector(r * math.cos(a), r * math.sin(a), -1), cq.Vector(0, 0, 1))))
body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("pin_hole") / 2, pd_ + 2,
                cq.Vector(-pd_ / 2 - 1, 0, ft + pl * 0.6), cq.Vector(1, 0, 0))))
shape = cq.Workplane("XY").add(body.val())

part = Part(
    slug="tpu-best-clinic-dymka-cat-titanium-limb-implants",
    name="Titanium intraosseous transcutaneous limb implant (Tomsk Polytechnic / BEST clinic, cat; one limb, mean size)",
    catalog_id="tpu-best-clinic-dymka-cat-titanium-limb-implants", material="titanium (drawn as Ti-6Al-4V)",
    process="metal 3D printing (process not named)", grade="D",
    grade_reason="stated: CT-based titanium implants fused to the bones with a calcium-phosphate coating, carrying an "
                 "external paw (S1). No dimension was found; stem, flange and post are estimated for a cat.",
    sources=S, dims=d,
    plausible=["a round ribbed stem (the real stems follow each cat's canal from CT)", "an 16 mm flange with eight "
               "1.5 mm holes at the skin line", "a plain post with one cross-pin hole for the printed paw",
               "the micro-arc oxidation coating is a surface treatment and is not modeled"],
    pins_down=["titanium, CT-based, calcium-phosphate coating, stem in the bone with an external paw (S1)"],
    still_guessed=["every dimension"],
    min_wall=(pd_ - v("pin_hole")) / 2, min_hole=v("flange_hole"), section_axis="y", view=(1.2, -1.2, 0.8),
    role="Replaces a cat's paw lost to frostbite: the stem is fixed in the leg bone and carries a transcutaneous post "
         "for an external paw, so the cat walks on the implant (S1).",
    method="""
1. S1 only gives the concept, so a typical osseointegrated limb implant for a cat is drawn: a 5 mm stem 45 mm long with
   8 shallow ribs, a 16 x 2 mm skin flange with eight 1.5 mm holes, and an 8 x 22 mm post with a 2.5 mm cross-hole.
2. The solid is one revolved profile; the coating is not modeled.
""",
    section_suggestion="the whole implant at full size",
    print_note="""
About 16 x 16 x 69 mm; it does not fit FT-1 at full size, so print it at 0.69x on the T3 plate, or print the 35 mm post-and-flange end at full size. The 1.5 mm holes are above the 0.8 mm
line. Ti-6Al-4V is the real material class.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
