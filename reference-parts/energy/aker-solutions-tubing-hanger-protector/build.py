"""Aker Solutions / Aker BP printed subsea tubing hanger protector (2023 pilot): it shields the tubing hanger's hydraulic and
electric control components during tubing installation. Printed by Additech from steel powder that F3nice made from the
Tranby site's own scrap (over 80% recycled), using 13 kg of powder where the conventional stainless protector takes 227 kg
of steel; qualified to API level 1 with DNV-SE-0568 and DNV-ST-B203. Reconstruction for issue 578 (grade D): S1 and S2
give the function, the masses, the process and the standards, with a photo and no dimensions. The model is a plausible
annular protector cap for the top of a subsea tubing hanger, sized so it weighs about the printed powder budget. Run
through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The resource savings in a 3D printing partnership", "Aker Solutions", "2023-09-06",
           "https://www.akersolutions.com/news/news-archive/2023/the-resource-savings-in-a-3d-printing-partnership", "copyrighted, cited only",
           "tubing hanger protector shielding the tubing hanger's hydraulic and electric control components during tubing installation; "
           "13 kg of steel powder against 227 kg of steel for the conventional stainless protector; over 80% of the powder from the Tranby "
           "site's own scrap (F3nice), printed by Additech; API level 1, certified to DNV-SE-0568 and DNV-ST-B203; 34 kg CO2 against 237 kg"),
    Source("S2", "Norwegian oil leader 3D prints critical subsea part", "3DPrint.com", "2023",
           "https://3dprint.com/303280/norwegian-oil-leader-3d-prints-critical-subsea-part/", "copyrighted, cited only",
           "LPBF on a DMG Mori Lasertec machine (catalog row)"),
]
d = {
    "od": Dim(300.0, "est.: top of a subsea tubing hanger (S1 gives no size)", "+-60"),
    "id": Dim(160.0, "est.: clears the production bore and running-tool interface", "+-40"),
    "height": Dim(70.0, "est.", "+-20"),
    "top_t": Dim(9.0, "est.: chosen with the walls so the part weighs about 80% of the 13 kg powder budget (S1), leaving some for supports and machining", "+-2"),
    "wall_t": Dim(8.0, "est.", "+-2"),
    "n_ribs": Dim(8, "est.: radial stiffening ribs under the top plate", "+-4", unit="count"),
    "rib_t": Dim(5.0, "est.", "+-2"),
    "n_bolts": Dim(4, "est.: retaining screws", "+-2", unit="count"),
    "bolt_d": Dim(14.0, "est.: M12 clearance", "+-3"),
    "n_slots": Dim(4, "est.: lifting / handling slots in the outer skirt", "+-2", unit="count"),
}
v = {k: float(x.value) for k, x in d.items()}
RO, RI, H, TT, WT = v["od"] / 2, v["id"] / 2, v["height"], v["top_t"], v["wall_t"]
# inverted-U annular cap: top plate, outer skirt and inner skirt
prof = [(RI, 0), (RI + WT, 0), (RI + WT, H - TT), (RO - WT, H - TT), (RO - WT, 0), (RO, 0), (RO, H), (RI, H)]
cap = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
nr = int(v["n_ribs"])
for k in range(nr):
    rib = cq.Workplane("XY").box(RO - RI - 2 * WT + 2, v["rib_t"], H - TT - 8 + 1).translate(((RO + RI) / 2, 0, 8 + (H - TT - 8 + 1) / 2 - 0.5))
    cap = cap.union(rib.rotate((0, 0, 0), (0, 0, 1), 360.0 * (k + 0.5) / nr))
# retaining-screw bosses through the top plate between ribs, and handling slots in the outer skirt
rb = (RO + RI) / 2
for k in range(int(v["n_bolts"])):
    a = math.radians(360.0 * k / v["n_bolts"])
    x, y = rb * math.cos(a), rb * math.sin(a)
    cap = cap.union(cq.Workplane("XY").workplane(offset=H - TT - 10).center(x, y).circle(v["bolt_d"] / 2 + 5).extrude(10.5))
    cap = cap.cut(cq.Workplane("XY").workplane(offset=H - TT - 11).center(x, y).circle(v["bolt_d"] / 2).extrude(TT + 12))
for k in range(int(v["n_slots"])):
    a = 360.0 * (k + 0.5) / v["n_slots"]
    cap = cap.cut(cq.Workplane("XY").box(WT + 4, 40, 14).translate((RO - WT / 2, 0, 18)).rotate((0, 0, 0), (0, 0, 1), a))

vol = cap.val().Volume()
print(f"model {vol / 1e3:.0f} cm3 = {vol * 7.95e-6:.1f} kg in stainless steel (S1: 13 kg of powder used; 227 kg of steel conventionally)")
d["model_mass"] = Dim(round(vol * 7.95e-6, 1), "computed from the model at 7.95 g/cm3; S1: 13 kg of powder", "", unit="kg")

part = Part(
    slug="aker-solutions-tubing-hanger-protector",
    name="Aker Solutions / Aker BP printed subsea tubing hanger protector (recycled steel powder, DNV-ST-B203)",
    catalog_id="aker-solutions-tubing-hanger-protector",
    material="316L",
    process="LPBF (DMG Mori Lasertec), recycled steel powder",
    grade="D",
    grade_reason="S1 and S2 give the function, the powder and conventional masses, the process and the standards, with one photo and "
                 "no dimensions or alloy. The annular cap, its ribs, bosses and slots are plausible, sized so the model weighs about "
                 "the 13 kg powder budget.",
    sources=S,
    dims=d,
    plausible=["300 mm annular cap, 160 mm bore, 70 mm tall", "9 mm top plate, 8 mm inner and outer skirts, eight 5 mm ribs",
               "four retaining-screw bosses and four handling slots", "alloy drawn as 316L (S1 says steel; conventional ones are stainless)"],
    pins_down=["shields the tubing hanger's hydraulic and electric control components during tubing installation (S1)",
               "13 kg of powder against 227 kg of steel; over 80% of the powder from site scrap; 34 kg CO2 against 237 kg (S1)",
               "API level 1 with DNV-SE-0568 and DNV-ST-B203 (S1); LPBF on a DMG Mori Lasertec (S2)"],
    still_guessed=["every dimension", "the shape (cap, sleeve or cover)", "the steel grade"],
    min_wall=v["rib_t"],
    min_hole=v["bolt_d"],
    section_axis="y",
    section_at=0.5,
    view=(1.0, -1.1, 0.9),
    role="Temporary protective cap on a subsea tubing hanger: it covers the hanger's hydraulic and electric couplers while the tubing "
         "is run. Printing it from site scrap used 13 kg of powder instead of machining 227 kg of stainless steel (S1).",
    method="""
1. S1 and S2 give the function, the masses, the recycled powder, the process and the standards; no dimension is public.
2. The model is an inverted-U annular cap (300 mm across, 160 mm bore, 70 mm tall) with eight radial ribs, four retaining-screw bosses and four handling slots, sized so its mass (`model_mass`) is about 80% of the 13 kg of powder S1 states (the rest for supports and machining stock, our assumption).
""",
    section_suggestion="a full-size 11 mm slab across the cap's wall and one rib (70 x 70 mm) on T3; or a 0.16x scale model lying flat on T3",
    print_note="""
The protector is about 300 mm across, so on FT-1 it is a 0.16x model on T3 or a full-size slab of its cross-section on T3. Its
interest for the lab is the feedstock: powder atomized from site scrap and qualified to DNV-ST-B203, which is the route the
atomizer could take with the lab's own steel scrap.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(cap.val()), HERE, tol=0.05, angtol=0.2)
