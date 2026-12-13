"""GE/CFM LEAP additive fuel nozzle tip (swirler, fuel passages, one LPBF piece). D-grade reconstruction, issue 430.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "The transformation: the 3D walnut-sized part that changed how GE builds jet engines", "GE Aerospace",
           "2018", "https://www.ge.com/news/reports/transformation-3d-walnut-sized-part-changed-way-ge-aviation-builds-jet-engines",
           "copyrighted, cited only", "walnut size; one piece replacing about 20 brazed and welded parts"),
    Source("S2", "US8806871B2 Fuel nozzle (unitary swirler and distributor made by rapid manufacturing)", "patent, Google Patents",
           "2014", "https://patents.google.com/patent/US8806871B2/en", "US patent (public domain drawings)",
           "general layout of a laser-sintered nozzle with swirler and distributor passages; not confirmed as the LEAP tip"),
]
d = {
    "body_dia": Dim(26.0, "S1 photos: walnut-sized (about 30-35 mm); body set to 26 mm", "+-5 mm"),
    "body_len": Dim(34.0, "S1 photos, scaled against a walnut", "+-6 mm"),
    "stem_dia": Dim(14.0, EST, "unknown"),
    "stem_len": Dim(12.0, EST, "unknown"),
    "air_bore": Dim(9.0, EST, "unknown"),
    "swirl_outer": Dim(15.0, EST, "unknown"),
    "vane_count": Dim(10, EST, "+-4", unit="count"),
    "vane_t": Dim(0.8, EST, "unknown"),
    "vane_len": Dim(7.0, EST, "unknown"),
    "gallery_r_in": Dim(8.0, EST, "unknown"),
    "gallery_r_out": Dim(10.0, EST, "unknown"),
    "orifice_dia": Dim(0.9, EST, "unknown"),
    "orifice_count": Dim(12, EST, "+-6", unit="count"),
}
R, L = d["body_dia"].value / 2, d["body_len"].value
body = cq.Workplane("XY").circle(R).extrude(L)
stem = cq.Workplane("XY").workplane(offset=-d["stem_len"].value).circle(d["stem_dia"].value / 2).extrude(d["stem_len"].value + 1)
shape = body.union(stem)
shape = shape.cut(cq.Workplane("XY").workplane(offset=-d["stem_len"].value - 1).circle(d["air_bore"].value / 2)
                  .extrude(L + d["stem_len"].value + 2))
# annular fuel gallery, blind from the stem side, closed 5 mm short of the front face
gal = (cq.Workplane("XY").workplane(offset=-d["stem_len"].value + 4).circle(d["gallery_r_out"].value)
       .circle(d["gallery_r_in"].value).extrude(L + d["stem_len"].value - 9))
shape = shape.cut(gal)
# fuel orifices through the front lip into the gallery
orf = (cq.Workplane("XY").workplane(offset=L - 6).polarArray((d["gallery_r_in"].value + d["gallery_r_out"].value) / 2, 0, 360,
       int(d["orifice_count"].value)).circle(d["orifice_dia"].value / 2).extrude(7))
shape = shape.cut(orf)
# swirler: twisted vanes in the air bore near the front face
n = int(d["vane_count"].value)
ri, ro = d["air_bore"].value / 2 - 0.5, d["air_bore"].value / 2 + 0.3
vane = (cq.Workplane("XY").workplane(offset=L - d["vane_len"].value - 2).center((ri + ro) / 2 + 1.5, 0)
        .rect(ro - ri + 3, d["vane_t"].value).twistExtrude(d["vane_len"].value, 35))
for i in range(n):
    shape = shape.union(vane.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / n))
# hub of the swirler
hub = cq.Workplane("XY").workplane(offset=L - d["vane_len"].value - 2).circle(1.6).extrude(d["vane_len"].value)
shape = shape.union(hub)

part = Part(
    slug="ge-leap-fuel-nozzle-tip", name="GE/CFM LEAP additive fuel nozzle tip (D-grade reconstruction)",
    catalog_id="ge-leap-fuel-nozzle-tip", material="cobalt-chrome (GE9X's near-identical tip is CoCr)", process="LPBF",
    grade="D", grade_reason="only 'walnut-sized' and 'one piece replacing about 20 welded parts' are public; the envelope is "
                            "scaled from a walnut and every internal feature is a plausible type-shape.",
    sources=S, dims=d,
    plausible=["central air bore, swirler vane count and twist, annular fuel gallery, orifice pattern and sizes",
               "stem (mount) end"],
    pins_down=["envelope of about 26 x 46 mm (walnut-sized)", "one monolithic piece (no joints)"],
    still_guessed=["every internal passage and orifice size", "the real swirler and the pilot/main fuel circuits",
                   "material (CoCr from the GE9X listing, not named for LEAP)"],
    min_wall=0.8, min_hole=0.9, section_axis="y", view=(1, -1, 0.8),
    role="Tip of the LEAP engine's fuel nozzle: fuel passages and an air swirler make the fuel spray that burns in the "
         "combustor; GE prints it as one piece, from about 20 brazed and welded parts.",
    method="Envelope from the 'walnut-sized' description (S1 photos, copyrighted, not committed). Internals follow the "
           "general layout of S2 (a unitary swirler and a unitary distributor with passages, made by laser sintering): a "
           "central air bore with twisted swirl vanes, and an annular fuel gallery that ends in small orifices at the "
           "front lip. No LEAP drawing or CAD is public, so all internals are D-grade.",
    section_suggestion="the front 14 mm (lip, swirler and orifices) at full size on the D40 plate",
    print_note="At 46 mm long the tip is taller than any FT-1 build (11 or 15 mm), so the whole part needs 0.3x or less. "
               "A full-size print of the front 14 mm (swirler vanes and the 0.9 mm fuel orifices, cut off at the "
               "gallery) on the D40 plate tests the fine features; the real orifices are probably smaller than FT-1 allows.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
