"""Hinge bracket (the fixed half of a two-piece hinge: arm plus bracket), printed by wire arc DED (WAAM) and
machined by BAE Systems Hagglunds as a spare for its Microfactory. Reconstruction for issue 575: a plausible clevis
bracket sized to the stated 1.5 kg finished mass; no photo is identified as the bracket.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "BAE Systems Hagglunds Microfactory: a new way to fully support customers on the battlefield",
           "EDR Magazine", "2026-05-04",
           "https://www.edrmagazine.eu/bae-systems-hagglunds-microfactory-a-new-way-to-fully-support-customers-on-the-battlefield",
           "copyrighted, cited only (photos kept out of the repo)",
           "'a hinge, made of an arm and a bracket ... The bracket took 8 hours for printing, 2.25 hours active, 2 "
           "hours machining, and mass was 3.7 kg after printing and 1.5 kg finished.'; in the uncaptioned hinge photo "
           "(BSH_AM_05) the finished arm's eye sits in a green block with a pressed-in bushing and a two-hole foot, "
           "which we read as the bracket"),
    Source("S2", "BAE Systems Hagglunds and Saab: Additive Manufacturing, the future of spare parts", "EDR Magazine",
           "2024-11-07",
           "https://www.edrmagazine.eu/bae-systems-hagglunds-and-saab-additive-manufacturing-the-future-of-spare-parts",
           "copyrighted, cited only", "program context only"),
    Source("S3", "3D printing: Sweden wants to produce spare parts close to the front line", "Militaer Aktuell",
           "2026-02-21", "https://militaeraktuell.at/en/3d-printing-sweden-wants-to-produce-spare-parts-close-to-the-front-line/",
           "copyrighted, cited only", "program context: the FMV microfactory (four joined containers, a six-axis metal "
           "printer for objects up to 1 m and 300 kg), an FMV test and trial project handed to the Swedish Armed "
           "Forces in 2026; no photo of this part"),
]
d = {
    "base_l": Dim(108.0, "est.: a base long enough for two M12 bolts either side of the clevis; with the other "
                         "sizes it gives the stated 1.5 kg finished mass in steel (S1)", "+-25 %",
                  note="sets the scale (mass-matched)"),
    "base_w": Dim(68.0, "est.: about the clevis width plus a margin", "+-25 %"),
    "base_t": Dim(16.0, "est.", "+-30 %"),
    "gap": Dim(21.0, "est.: the arm's plate thickness (about 19 mm in the arm reconstruction) plus 2 mm clearance",
               "+-25 %"),
    "cheek_t": Dim(16.0, "est.", "+-30 %"),
    "cheek_w": Dim(62.0, "est.: about the arm's eye diameter (60 mm in the arm reconstruction)", "+-25 %"),
    "pin_h": Dim(48.0, "est.: pin axis height above the base underside", "+-30 %"),
    "pin_bore": Dim(33.0, "est.: the arm reconstruction's eye bore, which takes the bushing", "+-25 %"),
    "bolt_d": Dim(13.0, "est.: M12 clearance, as on the arm's foot", "+-3 mm"),
}
v = lambda k: float(d[k].value)
bl, bw, bt = v("base_l"), v("base_w"), v("base_t")
gap, ct, cw, ph = v("gap"), v("cheek_t"), v("cheek_w"), v("pin_h")
body = cq.Workplane("XY").box(bl, bw, bt, centered=(True, True, False))
for sy in (-1, 1):  # two cheeks either side of the arm's eye; the pin runs along y
    yc = sy * (gap / 2 + ct / 2)
    cheek = (cq.Workplane("XZ").moveTo(-cw / 2, bt - 1).lineTo(cw / 2, bt - 1).lineTo(cw / 2, ph)
             .threePointArc((0, ph + cw / 2), (-cw / 2, ph)).close().extrude(ct / 2, both=True)
             .translate((0, yc, 0)))
    body = body.union(cheek)
body = body.cut(cq.Workplane("XZ").center(0, ph).circle(v("pin_bore") / 2).extrude(bw, both=True))
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").center(sx * (bl / 2 - 13), 0).circle(v("bolt_d") / 2).extrude(bt + 2)
                    .translate((0, 0, -1)))
try:
    _f = body.edges("|Z").fillet(4.0)
    if _f.val().isValid():
        body = _f
except Exception:
    pass

part = Part(
    slug="bae-hagglunds-microfactory-waam-hinge-bracket",
    name="Hinge bracket, WAAM printed and machined by BAE Systems Hagglunds (Microfactory spare)",
    catalog_id="bae-hagglunds-microfactory-waam-hinge-bracket", material="HSLA steel",
    process="Wire arc DED (WAAM, six-axis robot and two-axis turntable), five-axis machined, painted",
    grade="D",
    grade_reason="a plausible clevis bracket for the arm (S1 gives only the masses and times; no photo is "
                 "identified as the bracket), sized so the finished part in steel weighs the stated 1.5 kg. The "
                 "alloy is not published: a WAAM structural steel (HSLA) is assumed.",
    sources=S, dims=d,
    plausible=["the whole shape: a base with two bolt holes and a two-cheek clevis around the arm's eye",
               "the bolt hole direction (S1's photo suggests a foot with two holes)"],
    pins_down=["it is the fixed half of a two-piece hinge with the printed arm (S1)", "3.7 kg printed and 1.5 kg "
               "finished; 8 h printing (2.25 h active) and 2 h machining (S1)"],
    still_guessed=["every dimension", "single lug or clevis", "the alloy", "the vehicle"],
    min_wall=ct, min_hole=v("bolt_d"), section_axis="y", view=(1.2, -1.0, 0.8),
    role="Fixed half of a two-piece hinge (arm plus bracket) on a BAE Systems Hagglunds vehicle (not named): it "
         "bolts to the hull and holds the pin the arm swings on. Like the arm, it is a Microfactory spare with an "
         "OEM technical data pack (S1); 60 % of the printed blank is machined away.",
    method="""
1. S1 gives the bracket's masses (3.7 kg printed, 1.5 kg finished) and times, and no dimension. Its hinge photo
   shows the finished arm's eye in a green block with a bushing and a two-hole foot, read here as the bracket.
2. A clevis on a two-bolt base is drawn to take the arm reconstruction's eye (gap 21 mm, bore 33 mm), with the base
   length chosen so the steel part weighs 1.5 kg.
""",
    section_suggestion="the whole bracket at about 0.22x on D40, or a full-size 11 mm slice through one cheek and the pin bore",
    print_note="""
At about 108 x 68 x 79 mm the bracket needs about 0.22x to fit FT-1 whole (D40 plate, 15 mm build height); a
full-size 11 mm slice through a cheek and the pin bore (about 62 x 80 mm) fits the T3 plate's length
but not its width, so cut it to 47 mm. The real part is WAAM steel.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.2)
