"""Vallourec WAAM riser lifting plug, VAM TTR HW connection, 100 t, two printed in Singapore for Weatherford's Timor Sea
workover (2021-22): 175 kg each, a tailor-made 50 cm diameter. Reconstruction for issue 578 (grade C): the outer profile
(flange and threaded pin) is measured from the photo of the finished plug in Vallourec's success story (S3) and scaled to
its stated 50 cm diameter; the bore is not visible and is set so the model's mass in steel is the stated 175 kg. Threads
are drawn as annular saw-teeth (the VAM TTR thread form is proprietary). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Vallourec delivers 3D-printed plugs for offshore Australia intervention", "Offshore Magazine", "2022-01-07",
           "https://www.offshore-mag.com/regional-reports/australia-new-zealand/article/14223264/vallourec-delivers-3dprinted-plugs-for-offshore-australia-intervention",
           "copyrighted, cited only",
           "VAM TTR HW riser lifting plugs, 100 metric ton lift capacity; WAAM (welding source on a robot arm) in Singapore, then machined, "
           "tested and VAM threaded; special non-standard diameters (15% higher) to fit Weatherford's existing equipment; delivered in under "
           "two months instead of three to four; Timor Sea workover"),
    Source("S2", "Vallourec 3D prints WAAM downhole part to American Petroleum Institute standards", "3DPrint.com", "2024",
           "https://3dprint.com/313061/vallourec-3d-prints-waam-downhole-part-to-american-petroleum-institute-standards/",
           "copyrighted, cited only", "the 100 t lifting plug among Vallourec's WAAM parts, made in one-third the time of a forged part; "
           "carbon steel in general (catalog row)"),
    Source("S3", "Vallourec 3D-printed lifting plug deployed in Timor Sea (success story)", "Vallourec", "2021-11",
           "https://www.vallourec.com/app/uploads/sites/2/2023/11/Weatherford-Vallourec-AM-success_story.pdf",
           "copyrighted, cited only",
           "two VAM TTR HW riser lifting plugs made by WAAM on Vallourec's robot in Singapore for Weatherford, 175 kg each, a tailor-made "
           "diameter of 50 cm, about 100 t load; OD increased by 15% at the customer's request to fit existing equipment, redesigned to avoid "
           "a weight increase; under 2 months instead of 3 to 4; lifting plugs join the rig elevator and the pipe and are usually made from "
           "forged thick-wall bar. Photo on p. 2 (323 x 245 px) of the machined plug standing on its flange, read here for its proportions"),
]
PX = 500.0 / 229.0  # mm per px in S3's photo: the flange, 229 px across, is the stated 50 cm diameter
d = {
    "flange_od": Dim(500.0, "S3 (stated: a tailor-made diameter of 50 cm, taken as the flange, the plug's largest diameter; 229 px in the photo)", "+-2"),
    "flange_h": Dim(round(70 * PX, 0), "S3 photo: 69 to 72 px at the flange's silhouette edges", "+-8 %"),
    "pin_od": Dim(round(181 * PX, 0), "S3 photo: 181 px (thread crests)", "+-5 %"),
    "pin_h": Dim(round(103 * PX, 0), "S3 photo: 103 px at the pin's silhouette edges, flange top to pin top", "+-8 %"),
    "thread_len": Dim(round(82 * PX, 0), "S3 photo: threaded zone 82 px from the pin top; the rest down to the flange is a plain band", "+-10 %"),
    "thread_pitch": Dim(round(3.6 * PX, 1), "S3 photo: crests every 3.6 px along eight columns, near the photo's resolution limit", "+-1.5"),
    "thread_depth": Dim(2.0, "plausible: VAM TTR thread form is proprietary", "+-0.7"),
    "hole_dia": Dim(round(12 * PX, 0), "S3 photo: one radial hole on the flange's side at mid-height, about 12 px", "+-6"),
    "hole_count": Dim(2, "plausible: one is visible; a second opposite is assumed", "+-1", unit="count"),
    "mass_kg": Dim(175.0, "S3 (stated: 175 kg each)", "+-2", unit="kg"),
    "bore": Dim(343.0, "est.: not visible; a through bore set so the model's mass in steel (7.85 g/cm3) is the stated 175 kg", "+-15"),
}
v = {k: float(x.value) for k, x in d.items()}
RF, RP, RBo = v["flange_od"] / 2, v["pin_od"] / 2, v["bore"] / 2
HF, HP, LT = v["flange_h"], v["pin_h"], v["thread_len"]
P, TD = v["thread_pitch"], v["thread_depth"]
H = HF + HP
c = 5.0  # edge chamfers
outer = [(RF - c, 0.0), (RF, c), (RF, HF - c), (RF - c, HF), (RP, HF)]
z_thr = H - LT  # start of the threaded zone (plain band below it)
outer += [(RP, z_thr)]
n = int((LT - 6) / P)
for i in range(n):
    z = z_thr + i * P
    outer += [(RP - TD, z + 0.15 * P), (RP - TD, z + 0.5 * P), (RP, z + 0.85 * P)]
outer += [(RP, H - c), (RP - c, H)]
inner = [(RBo + 3, H), (RBo, H - 3), (RBo, 3), (RBo + 3, 0.0)]
plug = cq.Workplane("XZ").polyline(outer + inner).close().revolve(360, (0, 0, 0), (0, 1, 0))
# radial holes through the flange wall at mid-height
nh = int(v["hole_count"])
for k in range(nh):
    a = 2 * math.pi * k / nh
    plug = plug.cut(cq.Workplane().add(cq.Solid.makeCylinder(v["hole_dia"] / 2, RF - RBo + 10, cq.Vector((RBo - 5) * math.cos(a), (RBo - 5) * math.sin(a), HF / 2),
                                                              cq.Vector(math.cos(a), math.sin(a), 0))))

part = Part(
    slug="vallourec-weatherford-viv-ttr-hw-lifting-plug",
    name="Vallourec WAAM riser lifting plug, VAM TTR HW connection, 100 t, 175 kg, 50 cm (Timor Sea workover, 2021-22)",
    catalog_id="vallourec-weatherford-viv-ttr-hw-lifting-plug",
    material="Steel (grade not stated)",
    process="WAAM, then machining, testing and VAM threading",
    grade="C",
    grade_reason="The outer profile, a 500 mm flange and a threaded pin, is measured from the photo of the finished plug in Vallourec's "
                 "success story (S3) and scaled to its stated 50 cm diameter, taken as the flange. The bore is not visible: a through bore "
                 "of 343 mm puts the model's mass in steel at the stated 175 kg. The VAM TTR thread form is proprietary and drawn as "
                 "annular saw-teeth at the photo's pitch.",
    sources=S,
    dims=d,
    plausible=["a plain 343 mm through bore, set so the mass is the stated 175 kg (the real plug may be hollowed differently)",
               "annular saw-teeth 2 mm deep for the VAM TTR thread (not helical, no seal or taper)",
               "two radial holes in the flange (one is visible)", "5 mm chamfers"],
    pins_down=["VAM TTR HW riser connection, about 100 t lift (S1, S3)",
               "two plugs, 175 kg each, a tailor-made 50 cm diameter, the OD 15% larger than standard at the customer's request (S3)",
               "the shape: a 500 mm flange about 153 mm tall under a 395 mm pin about 225 mm tall, threaded over its top 180 mm (S3 photo)",
               "WAAM in Singapore, then machined, tested and VAM threaded; under two months instead of three to four (S1, S3)"],
    still_guessed=["the bore and any internal pockets", "the thread form, taper and seal", "the riser size (not stated)", "the steel grade"],
    min_wall=round(RP - TD - RBo, 1),
    min_hole=v["hole_dia"],
    section_axis="y",
    section_at=0.0,
    view=(0.6, -1.0, 0.7),
    role="Handling tool for a workover riser string: lifting plugs join the rig elevator and the pipe so long tubulars can be lifted "
         "and moved (S3); this one screws into a VAM TTR HW riser box and carries about 100 t. Printed by WAAM so a non-standard, 15% "
         "larger size could be delivered in under two months (S1, S3).",
    method="""
1. S3's photo shows the finished plug standing on its flange: a wide flange with one radial hole on its side, and a pin
   above it, threaded over its top part with a plain band below. Widths and heights were read in pixels at the
   silhouette edges and scaled so the flange is the stated 50 cm (2.18 mm per px).
2. The revolved profile: a 500 mm flange 153 mm tall and a 395 mm pin 225 mm tall, threaded over its top 179 mm at the
   photo's crest spacing (7.9 mm), with 5 mm chamfers and two 26 mm radial holes at the flange's mid-height.
3. The bore is not visible: a 343 mm through bore puts the model's mass in steel at about the stated 175 kg.
""",
    section_suggestion="not a resolution piece: print/pin-wall-slab-11mm, a full-size 26 x 11 x 108 mm slab through the pin "
                       "wall and threads (26 mm wall, 2 mm teeth) on T3, or a 0.04x scale model on D40",
    print_note="""
The plug is 500 mm across and 378 mm tall, a WAAM part. On FT-1 it is only useful as a scale model (0.04x fits the D40
bed) or a full-size slab through the threaded pin wall; its point is the WAAM near-net shape plus machining route,
which FT-1's LPBF does not test.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(plug.val()), HERE, tol=0.1, angtol=0.2)
