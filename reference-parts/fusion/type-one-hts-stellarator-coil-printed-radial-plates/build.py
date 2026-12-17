"""Type One Energy: 3D-printed stainless-steel radial plates for a demonstration non-planar HTS stellarator coil (S1, S2).
No geometry is published: this is a grade D stand-in, a racetrack radial plate with concentric grooves for the HTS
stack. The non-planar shape is not published and is not modeled. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Stellarator magnets using high temperature superconductors and advanced manufacturing (APS DPP 2022, JM09.10)",
           "Type One Energy and partners", "2022", "https://meetings-archive.aps.org/dpp/2022/jm09/10/",
           "copyrighted, cited only (read via search summary)", "printed non-planar stainless radial plates for a "
           "demonstration HTS coil"),
    Source("S2", "High temperature superconductor and 3D additive manufacturing for non-planar stellarator coils (APS DPP "
           "2020, CO08.10)", "Type One Energy and partners", "2020", "https://meetings-archive.aps.org/dpp/2020/co08/10/",
           "copyrighted, cited only (read via search summary)", "approach"),
]
d = {
    "len": Dim(240.0, "est.: racetrack length", "+-100"),
    "wid": Dim(140.0, "est.: racetrack width", "+-60"),
    "thk": Dim(12.0, "est.: plate thickness", "+-6"),
    "bore_len": Dim(150.0, "est.: inner opening length", "+-60"),
    "bore_wid": Dim(50.0, "est.: inner opening width", "+-30"),
    "n_groove": Dim(4, "est.: grooves (turns) for the HTS stack", "+-2", unit="count"),
    "groove_w": Dim(4.5, "est.: groove width for a 4 mm tape stack", "+-1.5"),
    "groove_d": Dim(6.0, "est.: groove depth", "+-2"),
}
L, W, T = d["len"].value, d["wid"].value, d["thk"].value
bl, bw = d["bore_len"].value, d["bore_wid"].value
ng, gw, gd = int(d["n_groove"].value), d["groove_w"].value, d["groove_d"].value
plate = cq.Workplane("XY").slot2D(L, W).extrude(T).cut(cq.Workplane("XY").slot2D(bl, bw).extrude(T))
pitch = ((W - bw) / 2 - 2 * 6) / ng
for i in range(ng):
    o = 6 + i * pitch + pitch / 2
    ring = (cq.Workplane("XY").workplane(offset=T - gd).slot2D(bl + 2 * (o + gw / 2), bw + 2 * (o + gw / 2)).extrude(gd)
            .cut(cq.Workplane("XY").workplane(offset=T - gd).slot2D(bl + 2 * (o - gw / 2), bw + 2 * (o - gw / 2)).extrude(gd)))
    plate = plate.cut(ring)
part = Part(
    slug="type-one-hts-stellarator-coil-printed-radial-plates",
    name="Type One Energy printed stainless radial plate for a non-planar HTS stellarator coil (grade D stand-in)",
    catalog_id="type-one-hts-stellarator-coil-printed-radial-plates", material="316L", process="Metal AM (LPBF assumed)",
    grade="D", grade_reason="the role, material class and process are stated in conference abstracts (S1, S2); no geometry is "
                            "published, so this is a placeholder of plausible size.",
    sources=S, dims=d,
    plausible=["the racetrack outline", "four concentric grooves", "every dimension"],
    pins_down=["printed stainless-steel radial plates carrying the HTS winding of a non-planar demonstration coil (S1)"],
    still_guessed=["the whole geometry, including the non-planar shape, which is not modeled"],
    min_wall=pitch - gw, min_hole=gw, section_axis="y", section_at=0.0,
    method="A flat racetrack plate with concentric grooves for the HTS stack, as in no-insulation radial-plate coils. The "
           "real plates follow a non-planar coil path; that shape is not published and is not modeled.",
    print_note="240 x 140 x 12 mm, far larger than FT-1. A full-size 40 x 40 x 11 mm corner with three grooves tests "
               "groove width and the land between grooves.",
    section_suggestion="a 40 x 40 x 11 mm corner with three grooves, full size",
    role="Structural plate that holds and positions the superconducting tape of a stellarator coil.",
    view=(1, -1.3, 1.0),
)
finish(part, plate, HERE)
