"""Chevron / Lincoln Electric: WAAM Alloy 617 header tee for a U.S. refinery's hydrogen furnace, one of four tees among
eight nickel-alloy replacement parts printed at Lincoln Electric in under four weeks during a 2022 turnaround.
Reconstruction for issue 578 (grade C): Chevron's slides (S3) state that the parts were four tees on a hydrogen furnace
header and that the redesigned tee weighs about 840 lb, and their half-section of the redesigned tee gives its shape and
proportions. The section is scaled so the model weighs 840 lb in Alloy 617. Run through the build wrapper only.
"""
import math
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
    Source("S3", "Use case: 617 Ni-alloy, high temperature, pressure retaining (Lincoln Electric's talk at ORNL's AMMT workshop, "
           "May 2023, with Chevron's ICAM 2022 slides on the refinery job)", "Lincoln Electric and Chevron, ORNL AMMT workshop; "
           "Internet Archive copy", "2023-05",
           "https://web.archive.org/web/20240526190232/https://ammt.ornl.gov/wp-content/uploads/2023/05/4_AMMT-Melfi-final-May-2023.pdf",
           "public workshop slides (Chevron and ASTM International copyright), cited only (figures measured, not copied)",
           "Chevron's slides, read in full: a hydrogen furnace header needed four tees (Alloy 800H originals with Alloy 617 "
           "weldments, about 1,100-1,200 lb each) for a 2022 turnaround; service 1,500 F and 300 psi with a 20-year design life; "
           "redesigned overnight by FEA to about 840 lb because there was not enough wire for the original; Alloy 617; design per "
           "API 530 with API 20S and ASME Code Case 3020 (also ASME PTB-13-2021, ASTM B564 for tensile requirements); each piece "
           "dimensionally checked, 100% dye penetrant and phased-array UT; first article pressure tested at 6,000 psi, with local "
           "RT, elevated-temperature tensile and creep tests from a sacrificial part; API 20S AMSL 3 and Code Case 3020 "
           "qualification; delivered in just under four weeks. Slide 9's half-section of the redesigned tee is measured here; "
           "slide 20 (specimen map on the sacrificial article) shows the run with a row of four bosses. Slide numbers are "
           "Chevron's: slide 9 is PDF page 13, slide 15 page 19 and slide 20 page 24"),
]

# Chevron's half-section (S3 slide 9, redesigned tee) measured in its own pixels: run circle bore 142 px and outer 184 px
# across, branch open end 402 px across at 437 px from the run axis, neck 257 px outside and 193 px bore, outer cone 18.9 deg
# and inner cone 19.3 deg (half angles), cone wall about 30 px normal to the wall. The scale s (mm per pixel) is solved so the
# model weighs the stated 840 lb at 8.36 g/cm3 (Alloy 617).
PX = dict(run_ro=92.0, run_ri=71.0, hub_r0=95.0, neck_ro=128.5, neck_ri=96.5, hub_z1=117.0, neck_z1=169.0, cone_slope=0.342,
          land_ro=201.0, end_z=437.0, in_slope=0.35, in_r_at_end=189.6, bore_z_conv0=72.0, bore_z_conv1=40.0)
RUN_LEN_D = 2.6     # run length in run outside diameters (slide 20 and the hydrotest photo give about 2.2-3.3)
ROW_PITCH_D = 0.7   # pitch of the four bosses along the run, in run outside diameters (slide 20)
BOSS_R, BOSS_BORE = 13.0, 6.0  # boss outside and bore radius, px (slide 9)
TARGET_G = 840 * 453.59237     # S3: the redesigned tee weighs about 840 lb


def tee(s):
    p = {k: (v if k in ("cone_slope", "in_slope") else v * s) for k, v in PX.items()}
    ro, ri = p["run_ro"], p["run_ri"]
    L = RUN_LEN_D * 2 * ro
    run = cq.Workplane("YZ").circle(ro).extrude(L).translate((-L / 2, 0, 0))
    z_land = p["neck_z1"] + (p["land_ro"] - p["neck_ro"]) / p["cone_slope"]
    outer = [(0, 0), (p["hub_r0"], 0), (p["neck_ro"], p["hub_z1"]), (p["neck_ro"], p["neck_z1"]), (p["land_ro"], z_land),
             (p["land_ro"], p["end_z"]), (0, p["end_z"])]
    body = run.union(cq.Workplane("XZ").polyline(outer).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    # branch bore: the inner cone, the neck bore, then a short reducer down to the run bore; then the run bore
    z_neck_in = p["end_z"] - (p["in_r_at_end"] - p["neck_ri"]) / p["in_slope"]
    inner = [(0, -1), (ri, -1), (ri, p["bore_z_conv1"]), (p["neck_ri"], p["bore_z_conv0"]), (p["neck_ri"], z_neck_in),
             (p["in_r_at_end"], p["end_z"]), (p["in_r_at_end"] + 2, p["end_z"] + 2), (0, p["end_z"] + 2)]
    body = body.cut(cq.Workplane("XZ").polyline(inner).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    body = body.cut(cq.Workplane("YZ").circle(ri).extrude(L + 10).translate((-L / 2 - 5, 0, 0)))
    # bosses (instrument or drain connections), each with a through bore into the main bore
    br, bb = BOSS_R * s, BOSS_BORE * s

    def boss(x0, d, r0, r1):
        n = cq.Vector(0, d[0], d[1])
        cyl = cq.Solid.makeCylinder(br, r1 - r0, cq.Vector(x0, 0, 0) + n * r0, n)
        hole = cq.Solid.makeCylinder(bb, r1 - r0 + 80 * s, cq.Vector(x0, 0, 0) + n * (r0 - 40 * s), n)
        return cyl, hole
    far = (-32.0 / 117.4, -113.0 / 117.4)    # slide 9: boss on the far side of the run, 16 deg off the branch axis line
    near = (-126.75 / 130.7, 31.75 / 130.7)  # slide 9: boss on the hub, about 76 deg from the branch axis
    pitch = ROW_PITCH_D * 2 * ro
    items = [boss(x, far, (PX["run_ri"] + 8) * s, 116.0 * s) for x in (-1.5 * pitch, -0.5 * pitch, 0.5 * pitch, 1.5 * pitch)]
    items.append(boss(0.0, near, 85.0 * s, 130.7 * s))
    for cyl, _ in items:
        body = body.union(cq.Workplane("XY").add(cyl))
    for _, hole in items:
        body = body.cut(cq.Workplane("XY").add(hole))
    return body, L


s = 1.476
for _ in range(2):  # solve the scale so the model weighs 840 lb in Alloy 617
    tee_body, run_len = tee(s)
    vol = tee_body.val().Volume()
    s *= (TARGET_G / 8.36e-3 / vol) ** (1 / 3)
tee_body, run_len = tee(s)
vol = tee_body.val().Volume()
print(f"scale {s:.4f} mm/px; model {vol / 1e6:.1f} L = {vol * 8.36e-6:.0f} kg in Alloy 617 (S3: about 840 lb = 381 kg)")

z_land = PX["neck_z1"] + (PX["land_ro"] - PX["neck_ro"]) / PX["cone_slope"]
sec = "S3 slide 9 (half-section of the redesigned tee), scaled to the stated 840 lb"
d = {
    "model_mass": Dim(round(vol * 8.36e-6), "computed from the model at 8.36 g/cm3 (Alloy 617); S3: about 840 lb (381 kg)", "", unit="kg"),
    "scale": Dim(round(s, 3), "solved so the model's mass matches S3's 840 lb", "+-0.08", unit="mm/px"),
    "run_od": Dim(round(2 * PX["run_ro"] * s, 1), sec + " (close to NPS 10's 273.1 mm OD, which the sources do not name)", "+-15"),
    "run_bore": Dim(round(2 * PX["run_ri"] * s, 1), sec, "+-12"),
    "run_length": Dim(round(run_len, 1), "est.: 2.6 run diameters, between the hydrotest photo (S3 slide 15, about 2.2) and the "
                      "CAD view of slide 20 (about 3.3)", "+-150"),
    "branch_end_od": Dim(round(2 * PX["land_ro"] * s, 1), sec, "+-30"),
    "branch_end_bore": Dim(round(2 * PX["in_r_at_end"] * s, 1), sec + "; the wall tapers to the end face for a butt weld", "+-30"),
    "run_axis_to_branch_end": Dim(round(PX["end_z"] * s, 1), sec, "+-30"),
    "end_land_length": Dim(round((PX["end_z"] - z_land) * s, 1), sec, "+-15"),
    "outer_cone_half_angle": Dim(round(math.degrees(math.atan(PX["cone_slope"])), 1), "S3 slide 9 (angles need no scale)", "+-1.5", unit="deg"),
    "inner_cone_half_angle": Dim(round(math.degrees(math.atan(PX["in_slope"])), 1), "S3 slide 9", "+-1.5", unit="deg"),
    "cone_wall": Dim(round(30.3 * s, 1), sec + " (normal to the wall)", "+-6"),
    "neck_od": Dim(round(2 * PX["neck_ro"] * s, 1), sec, "+-15"),
    "neck_bore": Dim(round(2 * PX["neck_ri"] * s, 1), sec, "+-15"),
    "neck_length": Dim(round((PX["neck_z1"] - PX["hub_z1"]) * s, 1), sec, "+-15"),
    "hub_od_at_run_axis": Dim(round(2 * PX["hub_r0"] * s, 1), sec + " (outer lines tangent to the run)", "+-15"),
    "boss_od": Dim(round(2 * BOSS_R * s, 1), sec, "+-6"),
    "boss_bore": Dim(round(2 * BOSS_BORE * s, 1), "est.: an instrument or drain connection", "+-6"),
    "boss_count": Dim(5, "S3: four in a row along the run (slide 20) and one on the hub (slide 9)", "", unit="count"),
    "boss_pitch": Dim(round(ROW_PITCH_D * 2 * PX["run_ro"] * s, 1), "est. from the foreshortened view of slide 20", "+-60"),
}

part = Part(
    slug="chevron-lincoln-electric-hydrogen-furnace-pressure-components",
    name="Chevron / Lincoln Electric WAAM Alloy 617 hydrogen-furnace header tee (one of four tees among eight parts)",
    catalog_id="chevron-lincoln-electric-hydrogen-furnace-pressure-components",
    material="Alloy 617",
    process="WAAM (gas metal arc AM, Alloy 617 wire), weld bevels machined",
    grade="C",
    grade_reason="Chevron's slides (S3, read in full) state that the parts were four tees on a hydrogen furnace header and that the "
                 "redesigned tee weighs about 840 lb, and their half-section of the redesigned tee (slide 9) gives its shape and "
                 "proportions: run, neck, cone, open end and two bosses. The section is scaled from the stated mass rather than a "
                 "stated length, so lengths carry about +-5%; the run OD it gives (about 269 mm) is close to NPS 10. The run length "
                 "and the positions of the row of bosses are from oblique views and plausible.",
    sources=S,
    dims=d,
    plausible=["the run length (2.6 run diameters) and the plain run ends", "the pitch and angle of the row of four bosses along the run",
               "the short reducer from the neck bore down to the run bore inside the hub", "the boss bores"],
    pins_down=["the part type: a tee on a hydrogen furnace header, one of four (S3)", "the redesigned tee's mass, about 840 lb, against "
               "1,100-1,200 lb for the 800H original (S3)", "the shape and proportions: run, hub, neck, conical branch with a weld "
               "taper at its open end, two bosses (S3 slide 9) and a row of four bosses along the run (S3 slide 20)",
               "Alloy 617 by WAAM, 1,500 F and 300 psi, 20-year design life; API 530 with API 20S and ASME Code Case 3020; first "
               "article pressure tested at 6,000 psi (S3)", "eight parts averaging about 3 ft and over 500 lb (S1, S2)"],
    still_guessed=["the absolute scale (from the mass, about +-5%)", "the run length and the bosses' positions along it",
                   "the as-printed surface and machining allowance (S3 says surfaces were not fully machined)",
                   "the other four of the eight parts"],
    min_wall=round((BOSS_R - BOSS_BORE) * s, 1),
    min_hole=round(2 * BOSS_BORE * s, 1),
    section_axis="x",
    section_at=0.0,
    view=(1.0, -1.3, 0.8),
    role="Header tee on a refinery hydrogen furnace (1,500 F, 300 psi): the damaged 800H tees could not be replaced in time for "
         "the restart after a 2022 turnaround, so four Alloy 617 tees were printed by WAAM, redesigned to about 840 lb, "
         "qualified to API 20S AMSL 3 and ASME Code Case 3020, and installed; the refinery restarted on schedule (S1-S3).",
    method="""
1. Chevron's slides (S3, Internet Archive copy, read in full) name the parts: four tees on a hydrogen furnace header, originally Alloy 800H at about 1,100-1,200 lb each, printed in Alloy 617 and redesigned overnight by FEA to about 840 lb.
2. Slide 9 shows a half-section of the redesigned tee, cut through the branch axis and across the run. Measured in its pixels: the run (outer 184 px, bore 142 px), a hub whose outer lines are tangent to the run, a neck (257 px outside, 193 px bore), a conical branch (outer half-angle 18.9 deg, inner 19.3 deg, wall about 30 px) opening to a 402 px land 437 px from the run axis, the wall tapering to the end face for a butt weld, and two bosses (one on the far side of the run, one on the hub).
3. The scale (`scale`, mm per pixel) is solved so the model weighs 840 lb at 8.36 g/cm3. That gives a run of about 269 mm OD with a 31 mm wall and a branch about 588 mm across at its open end; the run OD lands near NPS 10 (273.1 mm), a check the sources do not state.
4. Slide 20 (the specimen map on the sacrificial article) shows the run with a row of four bosses; the run length (2.6 run diameters) and the row's pitch are read from that foreshortened view and the hydrotest photo (slide 15), so they are plausible.
5. The other four of the eight parts are not described in the sources.
""",
    section_suggestion="not an FT-1 part: about 0.8 m and 380 kg; print/cone-wall-slab-11mm, a full-size 63 x 11 x 47 mm "
                       "slab through the 44 mm cone wall, fits T3 lying on its side",
    print_note="""
At about 0.8 m and 380 kg, this tee is a WAAM part far outside FT-1's scale. Its value in this catalog is the qualification
route (API 530 with API 20S AMSL 3 and ASME Code Case 3020, a 6,000 psi first-article test and creep tests from a sacrificial
part, per S3) and the alloy. A full-size slab through its 44 mm cone wall printed on FT-1 in a nickel alloy would compare
microstructures only, not the WAAM bead structure.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(tee_body.val()), HERE, tol=0.2, angtol=0.2)
