"""Chevron / Lincoln Electric: eight nickel-alloy replacement parts for a U.S. refinery's hydrogen furnace, printed by wire arc
additive manufacturing (WAAM) at Lincoln Electric with Stress Engineering Services in 30 days during a maintenance
shutdown (2022), each about 0.9 m long and over 226 kg. Reconstruction for issue 578 (grade D): the sources give the count,
the length and mass of each part, the wire family and the process, but not what the parts are. The model is one plausible
part of that size: a heavy-wall equal-outlet header tee with weld bevels, sized so it is about 0.9 m long and about 250 kg
in Alloy 617. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Chevron avoids refinery shutdown thanks to 3D printed replacement parts", "3DPrint.com", "2022",
           "https://3dprint.com/290876/chevron-avoids-refinery-shutdown-thanks-to-3d-printed-replacement-parts/", "copyrighted, cited only",
           "eight replacement parts printed from nickel alloy wire by WAAM at Lincoln Electric with Stress Engineering Services, together "
           "over 4,000 lb, in a month; the refinery restarted on schedule"),
    Source("S2", "Lincoln Electric works with Chevron to accelerate refinery maintenance using Lincoln Electric's 3D metal printing "
           "solution (news release)", "Lincoln Electric", "2022-04-26",
           "https://s203.q4cdn.com/573539267/files/doc_news/Lincoln-Electric-Works-With-Chevron-to-Accelerate-Refinery-Maintenance-Using-Lincoln-Electrics-3D-Metal-Printing-Solution-2022.pdf",
           "copyrighted, cited only", "eight nickel alloy parts averaging about 3 ft (0.9 m) long and over 500 lb (226 kg) each, in 30 days"),
    Source("S3", "Search summaries of Lincoln Electric's case study and an ORNL AMMT talk (May 2023)", "Lincoln Electric / ORNL", "2023",
           "https://ammt.ornl.gov/wp-content/uploads/2023/05/4_AMMT-Melfi-final-May-2023.pdf", "copyrighted, cited only",
           "via search summary, not read: hydrogen furnace; Techalloy 617 wire; originals in Alloy 800H with 617 weldments; procedure "
           "qualified under ASME Section IX via Code Case 3020 (gas metal arc AM)"),
]
d = {
    "length": Dim(900.0, "S2 (stated: parts average about 3 ft long)", "+-150"),
    "run_od": Dim(323.9, "est.: NPS 12 header (S1-S3 do not name the parts)", "+-80"),
    "run_wall": Dim(35.0, "est.: heavy wall for hot hydrogen service, chosen with the size so the mass is near S2's 226 kg", "+-10"),
    "branch_od": Dim(219.1, "est.: NPS 8 outlet", "+-60"),
    "branch_wall": Dim(28.0, "est.", "+-8"),
    "branch_h": Dim(330.0, "est.: run axis to the branch end", "+-80"),
    "bevel": Dim(37.5, "est.: standard butt-weld bevel angle (ASME B16.25)", "+-2.5", unit="deg"),
    "land": Dim(1.6, "est.: root face", "+-0.8"),
}
v = {k: float(x.value) for k, x in d.items()}
L, RO, T = v["length"], v["run_od"] / 2, v["run_wall"]
BO, BT, BH = v["branch_od"] / 2, v["branch_wall"], v["branch_h"]
import math  # noqa: E402
tb = math.tan(math.radians(v["bevel"]))
# run: revolved about x with weld bevels at both ends
bev = (T - v["land"]) * tb
run = cq.Workplane("XY").polyline([(-L / 2, RO - T), (-L / 2, RO - T + v["land"]), (-L / 2 + bev, RO), (L / 2 - bev, RO),
                                   (L / 2, RO - T + v["land"]), (L / 2, RO - T)]).close().revolve(360, (0, 0, 0), (1, 0, 0))
# branch: revolved about z with a bevel at its end
bbev = (BT - v["land"]) * tb
branch = cq.Workplane("XZ").polyline([(BO - BT, 0), (BO, 0), (BO, BH - bbev), (BO - BT + v["land"], BH), (BO - BT, BH)]).close() \
    .revolve(360, (0, 0, 0), (0, 1, 0))
tee = run.union(branch)
tee = tee.cut(cq.Workplane("XY").circle(BO - BT).extrude(BH + 5))  # open the branch into the run
tee = tee.cut(cq.Workplane("YZ").circle(RO - T).extrude(L + 10).translate((-L / 2 - 5, 0, 0)))
# a WAAM-style contoured crotch: fillet-like reinforcement saddle where the branch meets the run (plausible)
saddle = cq.Workplane("XY").workplane(offset=RO - 30).circle(BO + 30).extrude(30 + 25).intersect(
    cq.Workplane("YZ").circle(RO + 25).extrude(L).translate((-L / 2, 0, 0)))
tee = tee.union(saddle.cut(cq.Workplane("XY").circle(BO - BT).extrude(BH + 5)).cut(
    cq.Workplane("YZ").circle(RO - T).extrude(L + 10).translate((-L / 2 - 5, 0, 0))))

vol = tee.val().Volume()
print(f"model {vol / 1e6:.1f} L = {vol * 8.36e-6:.0f} kg in Alloy 617 (S2: over 226 kg each)")
d["model_mass"] = Dim(round(vol * 8.36e-6), "computed from the model at 8.36 g/cm3 (Alloy 617); S2: over 226 kg each", "", unit="kg")

part = Part(
    slug="chevron-lincoln-electric-hydrogen-furnace-pressure-components",
    name="Chevron / Lincoln Electric WAAM nickel-alloy hydrogen-furnace part (one of eight; drawn as a header tee)",
    catalog_id="chevron-lincoln-electric-hydrogen-furnace-pressure-components",
    material="Alloy 617",
    process="WAAM (gas metal arc AM, nickel alloy wire)",
    grade="D",
    grade_reason="S1 and S2 give the count, the length (about 0.9 m) and mass (over 226 kg) of each part and the process; S3 (search "
                 "summaries) gives the alloys and the ASME route. What the parts are is not public: the header tee is our assumption, "
                 "sized to the stated length and mass.",
    sources=S,
    dims=d,
    plausible=["the part type: an equal-outlet header tee", "NPS 12 run with a 35 mm wall, 900 mm long; NPS 8 branch with a 28 mm wall",
               "37.5 degree weld bevels and a WAAM reinforcement saddle at the crotch"],
    pins_down=["eight nickel-alloy parts for a refinery hydrogen furnace, printed by WAAM at Lincoln Electric with Stress Engineering "
               "Services in 30 days (S1-S3)", "each about 0.9 m long and over 226 kg (S2)", "via search summary: Techalloy 617 wire; "
               "originals in Alloy 800H; procedure qualified under ASME Section IX via Code Case 3020 (S3)"],
    still_guessed=["what the parts are", "every dimension apart from the length", "the wall thickness and design pressure"],
    min_wall=v["branch_wall"],
    min_hole=2 * (BO - BT),
    section_axis="y",
    section_at=0.5,
    view=(1.0, -1.3, 0.8),
    role="Pressure part of a refinery hydrogen furnace, printed by WAAM when the forged or cast replacements could not arrive in time "
         "for the restart after a maintenance shutdown; the refinery restarted on schedule (S1, S2).",
    method="""
1. S1 and S2 give eight nickel-alloy WAAM parts, each about 0.9 m long and over 226 kg; S3 (search summaries, not read) gives the 617 wire, the 800H originals and the ASME Code Case 3020 route. The part type is not public.
2. The model is one plausible part of that size and mass: a 900 mm NPS 12 header tee (35 mm wall) with an NPS 8 branch (28 mm wall), weld bevels and a reinforcement saddle, about 250 kg in Alloy 617 (`model_mass`).
""",
    section_suggestion="not an FT-1 part: a 0.04x scale model fits D40; a full-size 11 mm coupon of the 35 mm wall (bead structure) fits T3",
    print_note="""
At 900 mm and about 250 kg, this is a WAAM part far outside FT-1's scale; its role in this catalog is the qualification route
(ASME Section IX via Code Case 3020, per S3's search summary) and the alloy. A full-size coupon through its 35 mm wall printed on
FT-1 in a nickel alloy would only compare microstructures, not the WAAM bead structure.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(tee.val()), HERE, tol=0.2, angtol=0.2)
