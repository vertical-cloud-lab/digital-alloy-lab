"""Welded engine frame of one of the four Wärtsilä-Pielstick main engines of the ferry Stena Saga, whose 12 sealing
surfaces at the cylinder holes, worn about 6 mm under their original dimension, MarineShaft rebuilt in situ by robotic
laser cladding with Inconel 625 (0.8 mm a layer) and machined back to size during a planned docking at Öresund Dry Docks
(news item of March 2020). Grade D: the sources state the engine type (12PC2.5V, so a V12 with a 400 mm bore) but no size
of the frame or its holes, so a typical V12 frame of that bore is drawn. Issue 574. Run with the CadQuery env:
python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Using Robotic Laser Cladding to Repair Engine Sealing Surfaces", "The Maritime Executive (MarineShaft's release)",
           "2020-03-31", "https://maritime-executive.com/features/using-robotic-laser-cladding-to-repair-engine-sealing-surfaces",
           "copyrighted, cited only",
           "ferry Stena Saga, during a planned docking at Öresund Dry Docks, Sweden; one of four main engines, 'a Wärtsilä Pielstick "
           "engine'; wear at 'sealing surfaces at cylinder holes on welded frames'; 'about 6 mm under original dimension', too "
           "much for planing; filler material Inconel 625, 0.8 mm per layer; 'the 12 surfaces at the cylinder holes' machined back "
           "to the original dimensions in situ; the ship 'went out of dock as planned'; Stena Line to decide on the other three "
           "engines at later dockings. No class society is named"),
    Source("S2", "Laser cladding repair M/F Stena Saga", "Ship Technology (MarineShaft's press release)", "n.d.",
           "https://ship-technology.com/contractors/bearings/marineshaft/pressreleases/laser-cladding-repair-m-f-stena-saga",
           "copyrighted, cited only",
           "the same repair: M/F Stena Saga at Öresund Dry Docks in Landskrona; 'There was wear at sealing surfaces at cylinder holes "
           "on welded frames of a Wärtsilä Pielstick engine'; about 6 mm under the original dimension; Inconel 625; 'Each layer "
           "thickness is 0.8mm'; 12 surfaces re-machined"),
    Source("S3", "MS Stena Saga", "Wikipedia", "accessed 2026-12-18", "https://en.wikipedia.org/wiki/MS_Stena_Saga", "CC BY-SA 4.0",
           "installed power '4 × Wärtsilä-Pielstick 12PC2.5V', 22,948 kW combined; built 1981 as Silvia Regina; 166.10 m"),
    Source("S4", "SEMT Pielstick", "Wikipedia", "accessed 2026-12-18", "https://en.wikipedia.org/wiki/SEMT_Pielstick", "CC BY-SA 4.0",
           "the PC2 'kept the same 400 mm bore' as the PC1; the PC2.3, PC2.5 and PC2.6 are its later versions"),
]
d = {
    "n_cyl": Dim(12, "S1, S3: 12 surfaces at the cylinder holes; the engines are 12PC2.5V (a V12, so one surface per cylinder)",
                 "stated", unit="count"),
    "worn": Dim(6.0, "S1 stated: about 6 mm under original dimension, rebuilt with Inconel 625", "about"),
    "layer_t": Dim(0.8, "S1, S2 stated: 0.8 mm per layer", "stated"),
    "bore": Dim(400.0, "S4: the PC2 family's 400 mm bore (the liner's inside, not drawn)", "stated for the PC2 family"),
    "hole_d": Dim(540.0, "est.: the frame's cylinder hole for the liner, about 1.35 times the bore", "+-15 %"),
    "seat_d": Dim(600.0, "est.: the sealing surface (liner collar seat) around each hole", "+-15 %"),
    "seat_depth": Dim(30.0, "est.: depth of the collar seat below the deck", "+-50 %"),
    "pitch": Dim(640.0, "est.: cylinder pitch, about 1.6 times the bore", "+-15 %"),
    "end": Dim(350.0, "est.: frame beyond the end cylinders", "+-40 %"),
    "vee": Dim(45.0, "est.: angle between the two banks", "+-10 deg", unit="deg"),
    "bank_w": Dim(820.0, "est.: width of each bank's cylinder block across its axis", "+-20 %"),
    "deck_h": Dim(1600.0, "est.: crank axis to the top deck along a bank's axis", "+-20 %"),
    "case_w": Dim(1900.0, "est.: crankcase width", "+-20 %"),
    "case_top": Dim(750.0, "est.: crankcase top above the crank axis", "+-30 %"),
    "case_bot": Dim(900.0, "est.: sump flange below the crank axis", "+-30 %"),
    "crank_d": Dim(1300.0, "est.: crank space drawn as one cylinder around the crank axis", "+-20 %"),
}
v = lambda k: float(d[k].value)
L = 6 * v("pitch") + 2 * v("end")
half = math.radians(v("vee") / 2)


def bank(sign):
    """One bank's cylinder block, from the crank axis (local z 0) to its deck, tilted by sign*vee/2 about X."""
    blk = cq.Workplane("XY").box(L, v("bank_w"), v("deck_h"), centered=(False, True, False))
    holes = None
    for i in range(6):
        x = v("end") + v("pitch") * (i + 0.5)
        hole = cq.Workplane("XY").workplane(offset=-1.0).center(x, 0).circle(v("hole_d") / 2).extrude(v("deck_h") + 2.0)
        seat = (cq.Workplane("XY").workplane(offset=v("deck_h") - v("seat_depth")).center(x, 0).circle(v("seat_d") / 2)
                .extrude(v("seat_depth") + 1.0))
        h = hole.union(seat)
        holes = h if holes is None else holes.union(h)
    rot = -sign * math.degrees(half)
    return blk.rotate((0, 0, 0), (1, 0, 0), rot), holes.rotate((0, 0, 0), (1, 0, 0), rot)


case = (cq.Workplane("XY").box(L, v("case_w"), v("case_top") + v("case_bot"), centered=(False, True, False))
        .translate((0, 0, -v("case_bot"))))
b1, h1 = bank(1)
b2, h2 = bank(-1)
SHAPE = case.union(b1).union(b2)
crank = (cq.Workplane("YZ").workplane(offset=v("end") - 50.0).circle(v("crank_d") / 2).extrude(L - 2 * (v("end") - 50.0)))
SHAPE = SHAPE.cut(crank).cut(h1).cut(h2)

part = Part(
    slug="marineshaft-stena-saga-pielstick-engine-frame-liner-seats", sources=S, dims=d,
    name="Welded frame of a Wärtsilä-Pielstick 12PC2.5V main engine of the ferry Stena Saga, 12 cylinder-hole sealing surfaces "
         "rebuilt in situ by laser cladding with Inconel 625 (2020)",
    catalog_id="marineshaft-stena-saga-pielstick-engine-frame-liner-seats",
    material="Low-carbon steel",
    process="Robotic powder laser cladding (DED) in situ of Inconel 625, 0.8 mm a layer, on 12 worn sealing surfaces about 6 mm "
            "under size; machined back to the original dimensions in situ",
    grade="D",
    grade_reason="The sources name the engine (a 12PC2.5V, so 12 cylinders of 400 mm bore) and the worn depth but give no size of the "
                 "frame or its holes, so a typical V12 frame of that bore is drawn (a plausible shape).",
    plausible=["a 4.5 m frame: two banks of six 540 mm cylinder holes at 640 mm pitch, 45 degrees apart, over a 1.9 m crankcase "
               "(not stated)", "a 600 mm collar seat 30 mm deep around each hole, standing for the clad sealing surface",
               "the banks drawn without an offset along the crank axis", "the crank space as one 1.3 m cylinder",
               "the frame drawn solid between its bores; the real welded frame is a box of plates, so the model is much heavier "
               "than the frame (whose mass is not stated)", "welded steel drawn as low-carbon steel; not stated"],
    pins_down=["the welded frame of one of Stena Saga's four Wärtsilä-Pielstick main engines (S1, S2), 12PC2.5V (S3)",
               "12 sealing surfaces at the cylinder holes, worn about 6 mm under size (S1)",
               "rebuilt in situ by robotic laser cladding with Inconel 625, 0.8 mm a layer, and machined to the original dimension; "
               "the ship left dock as planned (S1, S2)", "the PC2 family's 400 mm bore (S4)"],
    still_guessed=["every size of the frame, its holes and its seats", "the V angle and the cylinder pitch",
                   "which face of each hole seals (drawn as the collar seat at the deck)", "the number of clad layers (about 8 for "
                   "6 mm at 0.8 mm a layer, if each surface was built up by the full depth)"],
    min_wall=None, min_hole=540.0,
    section_axis="x", section_at=v("end") + v("pitch") * 0.5, view=(1.0, -0.8, 0.7),
    role="The welded frame (crankcase and cylinder block) of a ferry's medium-speed main engine; each cylinder liner seats and seals "
         "on a surface at its hole in the frame (S1, S2).",
    method="A crankcase box with two tilted bank blocks, each with six cylinder holes and a collar seat at the deck, and the crank "
           "space cut as one cylinder; every size is an estimate scaled from the stated 400 mm bore. The clad surfaces were "
           "machined back to the original size, so they are the drawn seats and are not marked. The half section cuts across the "
           "first pair of cylinders.",
    section_suggestion="a full-size 11 mm slab through a seat's clad lip (Inconel 625 over the frame steel, about 100 x 40 x 11 mm) fits T3",
    print_note="Far above FT-1 at any scale. A full-size coupon of a clad seat (about 6 mm of Inconel 625 over steel, up to "
               "110 x 49 x 11 mm) fits T3; the part itself is an in-situ laser-cladding repair.",
    notes="S1 and S2 name no class society. The ship has since been renamed and laid up (S3). The other three engines' frames were "
          "left for later dockings (S1) and are not cataloged.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.0, angtol=0.4)
