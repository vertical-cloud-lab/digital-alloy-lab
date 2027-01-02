"""EU-DEMO divertor: SLM Ti-6Al-4V ELI mock-up of the cassette 'wishbone' attachment (S1). A block with two vertical pin
bores on top and a hooked arm below carrying a third bore, with an open slot between them. Sizes are scaled from S1 fig. 6,
a photo of the SLM and milled mock-ups beside a 15 cm rule (+-20 %): grade C. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Experiences of additive manufacturing for nuclear fusion applications: the case of the wishbone of the "
            "divertor of DEMO project (JCM 2022, Springer)", "University of Trieste, University of Udine, Consorzio CREATE, IPP",
            "2023", "https://doi.org/10.1007/978-3-031-15928-2_90", "publisher copyright, cited only",
            "Concept Laser M2 Cusing; Ti-6Al-4V ELI; 840 C / 2 h stress relief; fig. 2b design, fig. 6 photo with a 15 cm rule")]
d = {
    "len": Dim(115.0, "S1 fig. 6: stadium-shaped top about 115 mm long (scaled from the 15 cm rule)", "+-20 %"),
    "wid": Dim(65.0, "S1 fig. 6: about 65 mm deep (scaled, foreshortened)", "+-25 %"),
    "height": Dim(120.0, "S1 fig. 6: about 120 mm tall (scaled, foreshortened)", "+-25 %"),
    "top_h": Dim(45.0, "S1 fig. 6: upper block with the two pin bores", "+-25 %"),
    "bore": Dim(30.0, "S1 fig. 6: two pin bores about 30 mm across", "+-20 %"),
    "bore_pitch": Dim(56.0, "S1 fig. 6: bore spacing", "+-20 %"),
    "slot_h": Dim(18.0, "S1 fig. 6: slot between the upper block and the hooked arm", "+-30 %"),
    "arm_h": Dim(26.0, "S1 fig. 6: hooked arm thickness", "+-30 %"),
    "lug_bore": Dim(17.0, "S1 fig. 6: lug bore about 17 mm", "+-25 %"),
    "column_w": Dim(42.0, "S1 fig. 6: solid right-hand column joining the top and the base", "+-30 %"),
}
L, W, H, th = (d[k].value for k in ("len", "wid", "height", "top_h"))
sh, ah, cw = d["slot_h"].value, d["arm_h"].value, d["column_w"].value
z_top0 = H - th
z_arm1 = z_top0 - sh
z_arm0 = z_arm1 - ah
# side profile (x along the length, z up), extruded through the depth
prof = (cq.Workplane("XZ")
        .moveTo(-L / 2, H).lineTo(L / 2, H).lineTo(L / 2, 0).lineTo(L / 2 - cw - 18, 0)        # right column and base
        .lineTo(L / 2 - cw - 18, z_arm0 - 10).threePointArc((-L / 2 + 30, z_arm0 - 14), (-L / 2 + 4, z_arm0 + ah / 2))
        .lineTo(-L / 2 + 4, z_arm1).lineTo(L / 2 - cw, z_arm1)                                  # arm top, slot floor
        .lineTo(L / 2 - cw, z_top0).lineTo(-L / 2, z_top0).close())
body = prof.extrude(W / 2, both=True)
# stadium plan shape
plan = cq.Workplane("XY").slot2D(L, W).extrude(H + 2).translate((0, 0, -1))
body = body.intersect(plan)
bp, bd = d["bore_pitch"].value, d["bore"].value
for x in (-bp / 2, bp / 2):
    body = body.cut(cq.Workplane("XY").workplane(offset=z_top0 - 1).center(x, 0).circle(bd / 2).extrude(th + 2))
lx = -L / 2 + 24
body = body.cut(cq.Workplane("XY").workplane(offset=z_arm0 - 20).center(lx, 0).circle(d["lug_bore"].value / 2).extrude(ah + 22))
part = Part(
    slug="demo-divertor-wishbone-slm-ti6al4v-mockup",
    name="EU-DEMO divertor cassette 'wishbone' attachment: SLM Ti-6Al-4V ELI mock-up",
    catalog_id="demo-divertor-wishbone-slm-ti6al4v-mockup", material="Ti-6Al-4V", process="LPBF", grade="C",
    grade_reason="the shape is read from S1's photo of the printed and milled mock-ups and scaled from the 15 cm rule in the "
                 "same photo (+-20 % or more, since the parts sit behind the rule); no drawing dimensions are published.",
    sources=S, dims=d,
    plausible=["the arc of the hooked arm", "the column width", "bores drawn straight through"],
    pins_down=["SLM Ti-6Al-4V ELI on a Concept Laser M2 Cusing, stress-relieved at 840 C for 2 h (S1)",
               "two pin bores in a stadium-shaped head and a hooked arm with a third bore (S1 fig. 6)",
               "a milled twin from forged Ti-6Al-4V ELI for comparison (S1)"],
    still_guessed=["every size to +-20 % or more", "the arm's exact curve"],
    min_wall=None, min_hole=d["lug_bore"].value, section_axis="y", section_at=0.0,
    method="Side profile (the head, the slot and the hooked arm, a solid column on the far side) extruded through the "
           "depth, trimmed to the stadium-shaped plan seen in the photo, with the two pin bores and the lug bore drilled. "
           "Sizes come from the 15 cm rule in S1 fig. 6.",
    print_note="About 115 x 65 x 120 mm, so the whole part fits FT-1 only at about 0.2x. Better: a full-size 11 mm slice "
               "of the head with both 30 mm bores, trimmed to the middle 47 mm of its depth so it fits T3 (about 108 x 47 x "
               "11 mm), in Ti-6Al-4V's place AlSi10Mg or 316L.",
    section_suggestion="the head's middle 47 mm, 11 mm tall, with both bores, full size",
    role="Titanium spring-like fixture that holds a divertor cassette to the vacuum vessel while letting it expand.",
    view=(1, -1.5, 0.7),
)
finish(part, body, HERE)
