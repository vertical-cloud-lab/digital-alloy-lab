"""Exhaust valve cage of a Deutz TBD645 marine engine, whose worn valve seat DES Marine Engineering rebuilt by robotic laser
powder cladding with Inconel 625 on the cage's spheroidal graphite cast iron (GGG40) and machined back to its nominal
109 mm; 20 of the 96 cage overhauls in the case study used laser cladding, under a procedure qualified to DIN EN ISO
15614-7 (Scientific Journals of the Maritime University of Szczecin, 2026). Grade D: the paper (S1) states the seat's
nominal diameter and its replacement limit, and its photos show the cage's form at low resolution, so a typical cage of
that seat is drawn. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Impact of laser cladding technology on the reduction of marine engine component repair cost (Pusty, Kojro and "
           "Kosiuczenko)", "Scientific Journals of the Maritime University of Szczecin 85 (157), 16-23", "2026-03-31",
           "https://doi.org/10.17402/677", "open access; cited only",
           "case study of refurbishing exhaust valve cages for the Deutz TBD645 engine: the cages 'integrate the valve guide, the "
           "sealing seat of the exhaust valve face, and cooling channels'; 'DES Marine Engineering carried out 96 overhauls, 20 of "
           "which applied laser cladding (using Inconel 625 powder)'; procedure qualified to DIN EN ISO 15614-7 for laser powder "
           "cladding on a spheroidal graphite cast iron (GGG40) substrate; 2 kW YAG and mobile IPG fiber lasers, KUKA KR6 and KR5 "
           "robots; seat 'restored to the nominal dimensions (ϕ = 109 (+0.1/−0.2) mm)'; dye penetrant crack inspection, hydraulic "
           "pressure test, blue-ink contact check; the cage is replaced when the seat exceeds ϕ 111.5 mm; unit repair cost 70-80 % "
           "lower and total overhaul cost 40-60 % lower; Figures 1-8 photograph the cages"),
]
d = {
    "seat_d": Dim(109.0, "S1 stated: seat restored to nominal ϕ 109 (+0.1/−0.2) mm", "+0.1/-0.2 mm"),
    "seat_limit": Dim(111.5, "S1 stated: cage replaced when the seat exceeds ϕ 111.5 mm (not drawn)", "stated"),
    "od": Dim(160.0, "est.: cage body, from S1's photos (no scale given)", "+-20 %"),
    "H": Dim(330.0, "est.: cage length, about twice its diameter in S1's photos", "+-25 %"),
    "throat_d": Dim(95.0, "est.: gas passage above the seat", "+-15 %"),
    "seat_h": Dim(8.0, "est.: axial height of the conical seat face", "+-50 %"),
    "port_d": Dim(100.0, "est.: side exhaust outlet; drawn 5 mm larger than the throat so the two bores do not meet as equal cylinders",
                  "+-20 %"),
    "port_z": Dim(150.0, "est.: outlet center above the seat face", "+-25 %"),
    "guide_d": Dim(22.0, "est.: valve guide bore", "+-25 %"),
    "flange_w": Dim(240.0, "est.: top lug plate across its two bolt holes, from S1's photo of the assembled cage", "+-25 %"),
    "flange_b": Dim(100.0, "est.: lug plate width", "+-25 %"),
    "flange_t": Dim(30.0, "est.: lug plate thickness", "+-40 %"),
    "bolt_d": Dim(22.0, "est.: lug bolt holes", "+-25 %"),
    "bolt_pitch": Dim(180.0, "est.: bolt hole spacing", "+-20 %"),
}
v = lambda k: float(d[k].value)
H = v("H")
body = cq.Workplane("XY").circle(v("od") / 2).extrude(H - v("flange_t"))
lug = (cq.Workplane("XY").workplane(offset=H - v("flange_t") - 1.0).rect(v("flange_w"), v("flange_b"))
       .extrude(v("flange_t") + 1.0).edges("|Z").fillet(v("flange_b") / 2 - 0.5))
SHAPE = body.union(lug)
# seat cone (seat_d at the face, throat_d at seat_h) and the throat up to the outlet, as one revolved cut
prof = [(0.0, -1.0), (v("seat_d") / 2, -1.0), (v("seat_d") / 2, 0.0), (v("throat_d") / 2, v("seat_h")),
        (v("throat_d") / 2, v("port_z") + v("port_d") * 0.2), (0.0, v("port_z") + v("port_d") * 0.2)]
gas = cq.Workplane("XZ").polyline(prof).close().revolve(360.0, (0, 0, 0), (0, 1, 0))
port = (cq.Workplane("YZ").workplane(offset=0.0).center(0, v("port_z")).circle(v("port_d") / 2).extrude(v("od")))
guide = cq.Workplane("XY").workplane(offset=v("port_z")).circle(v("guide_d") / 2).extrude(H - v("port_z") + 1.0)
bolts = (cq.Workplane("XY").workplane(offset=H - v("flange_t") - 2.0).pushPoints([(-v("bolt_pitch") / 2, 0), (v("bolt_pitch") / 2, 0)])
         .circle(v("bolt_d") / 2).extrude(v("flange_t") + 3.0))
SHAPE = SHAPE.cut(gas).cut(port).cut(guide).cut(bolts)

part = Part(
    slug="des-marine-deutz-tbd645-exhaust-valve-cage-in625-seat", sources=S, dims=d,
    name="Exhaust valve cage of a Deutz TBD645 marine engine, seat rebuilt by robotic laser cladding with Inconel 625 on GGG40 cast "
         "iron (DES Marine Engineering, 20 of 96 overhauls)",
    catalog_id="des-marine-deutz-tbd645-exhaust-valve-cage-in625-seat",
    material="Low-carbon steel",
    process="Robotic laser powder cladding (DED) of Inconel 625 on the valve seat; machined to the nominal 109 mm",
    grade="D",
    grade_reason="S1 states the seat's nominal diameter (109 mm) and its replacement limit, but no other size, and its photos are "
                 "about 275 px wide with no scale, so a typical cage of that seat is drawn (a stated feature and a plausible shape).",
    plausible=["a 160 mm cage body 330 mm long with a side exhaust outlet, a 95 mm gas passage and a 22 mm valve guide bore (not stated)",
               "a two-bolt lug plate on top, as in S1's photo of the assembled cage", "cooling channels not drawn",
               "GGG40 cast iron drawn at steel density (7.85 g/cm3; GGG40 is about 7.1)"],
    pins_down=["exhaust valve cages of the Deutz TBD645 engine, with integral guide, seat and cooling channels (S1)",
               "the seat rebuilt with Inconel 625 by robotic laser powder cladding on GGG40 cast iron and machined to ϕ 109 "
               "(+0.1/−0.2) mm; replaced beyond ϕ 111.5 mm (S1)",
               "20 of 96 overhauls by DES Marine Engineering used laser cladding; procedure qualified to DIN EN ISO 15614-7; dye "
               "penetrant, pressure and blue-ink checks (S1)"],
    still_guessed=["every size but the seat", "the seat angle", "the clad thickness", "which vessels' engines the cages came from"],
    min_wall=None, min_hole=22.0,
    section_axis="x", section_at=0.0, view=(1.0, -1.0, 0.7),
    role="Exhaust valve cage of a medium-speed marine diesel engine: a removable insert in the cylinder head that carries the exhaust "
         "valve's guide and seat and leads the exhaust gas out sideways (S1).",
    method="A cylindrical cage body with a two-bolt lug plate on top, the seat cone and gas passage revolved and cut from below, a side "
           "outlet, and the valve guide bore. Only the 109 mm seat is a stated size; the rest is drawn at proportions read from S1's "
           "small photos. The Inconel 625 cladding was machined to the nominal seat, so it is the drawn seat face.",
    section_suggestion="a full-size 11 mm slab through the clad seat lip (Inconel 625 on cast iron, about 30 x 25 x 11 mm) fits T3",
    print_note="The cage (about 240 x 160 x 330 mm) is far above FT-1 at full size. A full-size slab through the seat lip, with the "
               "clad seat face, fits T3 easily.",
    notes="S1 names no vessel. Its cost figures: process cost EUR 250-383 per kg of deposit, and EUR 125,000-200,000 a year saved by "
          "a fleet refurbishing 50 to 80 valves (S1's estimate).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
