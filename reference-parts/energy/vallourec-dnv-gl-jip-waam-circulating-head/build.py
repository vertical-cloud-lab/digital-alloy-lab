"""Vallourec WAAM circulating head: a full-scale oil-and-gas component made by wire-arc AM during the DNV GL joint
industry project that wrote the AM guideline (later DNVGL-ST-B203), about 1.2 m long and pressure tested to 9,000 psi
internal. Reconstruction for issue 578 (grade C): the outer profile is measured from the one photo of the part (S1,
Fig. 11), scaled to the stated length; the bores and the threaded ends under the two thread protectors are plausible.
Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Evaluation of high strength low alloy carbon steel produced with wire arc additive manufacturing technology and its possible application in the oil and gas sector",
           "Vallourec Research Centers (France and Brazil) and Vallourec Tubes France, I Brazilian Conference on Additive Manufacturing (I CBMAdi)",
           "2020", "https://www.vallourec.com/app/uploads/sites/2/2023/11/CBMADi_Vallourec_article.pdf", "copyrighted, cited only",
           "Sec. 5 and Fig. 11: a circulating head produced by WAAM during the development of the DNV GL guideline (ref. [2], "
           "DNVGL-ST-B203, May 2020), manufacturing and tests led by Vallourec, 'length about 1.2 meters', successfully tested up "
           "to 9,000 psi internal pressure, made to raise WAAM's technology readiness level; the photo (1386 x 363 px) shows the "
           "whole part side on, painted, with thread protectors on both ends, and is read here for its proportions. Sec. 2.4: the "
           "study's WAAM components were tubular, 4 to 14 in OD, walls 15 to 80 mm; Table 4: typical O&G accessory requirements "
           "(yield 125 to 140 ksi); the paper studies high-strength low-alloy carbon steel (forged SAE 4140-like parts are the "
           "conventional route)"),
]
PX = 1200.0 / 1255.0  # mm per px: the stated ~1.2 m taken over the 1,255 px from the small-end protector to the large-end protector
d = {
    "length_seen": Dim(1200.0, "S1 (stated: about 1.2 m); taken over the whole photographed length, both protectors included (1,255 px), since the thread ends under them are hidden", "+-5 %"),
    "top_cap_len": Dim(round(93 * PX, 1), "S1 Fig. 11: small-end protector, 93 px (its rounded, notched end and rim are visible)", "+-3"),
    "collar_od": Dim(round(112 * PX, 1), "S1 Fig. 11: 112 px", "+-5 %"),
    "collar_len": Dim(round(100 * PX, 1), "S1 Fig. 11: 100 px from the protector rim to the start of the shoulder", "+-5 %"),
    "shoulder_len": Dim(round(40 * PX, 1), "S1 Fig. 11: 40 px, a lit conical shoulder from the collar down to the slender body", "+-10 %"),
    "neck_od": Dim(round(87 * PX, 1), "S1 Fig. 11: 86 to 88 px along the slender body", "+-5 %"),
    "neck_len": Dim(round(566 * PX, 1), "S1 Fig. 11: 566 px", "+-5 %"),
    "cone_len": Dim(round(66 * PX, 1), "S1 Fig. 11: 66 px (a steep cone, about 40 deg half angle)", "+-10 %"),
    "body_od": Dim(round(199 * PX, 1), "S1 Fig. 11: 199 px; close to 7 5/8 in casing (193.7 mm), a check, not used for the scale", "+-5 %"),
    "body_len": Dim(round(156 * PX, 1), "S1 Fig. 11: 156 px, from the cone to the large-end protector", "+-5 %"),
    "bottom_cap_od": Dim(round(222 * PX, 1), "S1 Fig. 11: 222 px (protector, not modeled)", "+-5 %"),
    "bottom_cap_len": Dim(round(234 * PX, 1), "S1 Fig. 11: 234 px (protector, not modeled)", "+-5 %"),
    "pin_len": Dim(150.0, "plausible: threaded pin under the large-end protector (casing-size thread, not visible)", "+-40"),
    "pin_od_nose": Dim(180.0, "plausible: pin taper from the body OD at the thread run-out", "+-8"),
    "top_pin_len": Dim(60.0, "plausible: threaded end under the small-end protector (not visible)", "+-20"),
    "top_pin_od": Dim(98.0, "plausible: under the 115 mm protector", "+-8"),
    "bore_small": Dim(50.0, "plausible: through bore of the small end and the slender body (not visible)", "+-15"),
    "bore_large": Dim(150.0, "plausible: bore of the large body and pin, about a 20 mm wall (not visible)", "+-20"),
    "thread_pitch": Dim(5.08, "plausible: 5 threads per inch, drawn as annular saw-teeth", "+-1"),
    "thread_depth": Dim(1.6, "plausible", "+-0.5"),
}
v = {k: float(x.value) for k, x in d.items()}
# stations along the axis (z, mm), small end at z = 0 where its protector's end is
z_rim = v["top_cap_len"]                    # protector rim = start of the collar
z_pin0 = z_rim - v["top_pin_len"]           # nose of the small-end thread (under the protector)
z_col1 = z_rim + v["collar_len"]
z_sh1 = z_col1 + v["shoulder_len"]
z_nk1 = z_sh1 + v["neck_len"]
z_cn1 = z_nk1 + v["cone_len"]
z_bd1 = z_cn1 + v["body_len"]               # thread run-out under the large-end protector
z_end = z_bd1 + v["pin_len"]                # pin nose
RC, RN, RB = v["collar_od"] / 2, v["neck_od"] / 2, v["body_od"] / 2
RT, RP = v["top_pin_od"] / 2, v["pin_od_nose"] / 2
bS, bL = v["bore_small"] / 2, v["bore_large"] / 2
P, TD = v["thread_pitch"], v["thread_depth"]

outer = [(RT - 3, z_pin0), (RT, z_pin0 + 3)]
# small-end thread: annular saw-teeth on a straight pin (threads not helical)
n_top = int((z_rim - 6 - (z_pin0 + 3)) / P)
for i in range(n_top):
    z = z_pin0 + 3 + i * P
    outer += [(RT, z + 0.1 * P), (RT, z + 0.45 * P), (RT - TD, z + 0.9 * P)]
outer += [(RT, z_rim - 6), (RC - 4, z_rim), (RC, z_rim + 4), (RC, z_col1), (RN, z_sh1), (RN, z_nk1), (RB, z_cn1), (RB, z_bd1)]
# large-end pin: annular saw-teeth on a taper from the body OD down to the nose OD
n_pin = int((v["pin_len"] - 8) / P)
for i in range(n_pin):
    z = z_bd1 + i * P
    r = RB - TD - (RB - TD - RP) * (i + 0.5) / n_pin
    outer += [(r, z + 0.1 * P), (r + TD, z + 0.45 * P), (r, z + 0.9 * P)]
outer += [(RP, z_end - 5), (RP - 5, z_end)]
inner = [(bL + 3, z_end), (bL, z_end - 3), (bL, z_cn1 - 10), (bS, z_cn1 - 10 - (bL - bS)), (bS, z_pin0 + 3), (bS + 3, z_pin0)]
prof = outer + inner
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
length = z_end - z_pin0

part = Part(
    slug="vallourec-dnv-gl-jip-waam-circulating-head",
    name="Vallourec WAAM circulating head, DNV GL AM JIP demonstrator (about 1.2 m, tested to 9,000 psi)",
    catalog_id="vallourec-dnv-gl-jip-waam-circulating-head",
    material="Steel (grade not stated)",
    process="WAAM (wire-arc DED), machined",
    grade="C",
    grade_reason="The outer profile (collar, shoulder, slender body, cone and large body) is measured from the paper's one photo of the whole part, side on (S1, Fig. 11), and scaled to the stated length of about 1.2 m, taken over the photographed length with both thread protectors on. The threaded ends under the protectors and the bores are not visible and are plausible; the alloy is the paper's high-strength low-alloy steel only by inference.",
    sources=S,
    dims=d,
    plausible=["the threaded ends under both protectors: a 98 mm, 60 mm small end and a 150 mm casing-size pin tapering to 180 mm, drawn as annular saw-teeth",
               "the through bore: 50 mm in the small end and slender body, 150 mm in the large body and pin, with a 45 deg step inside the cone",
               "the scale: the stated 'about 1.2 m' applied to the photographed length with the protectors on",
               "no WAAM surface texture or machining stock (the photo shows a painted, machined part)"],
    pins_down=["a full-scale circulating head made by WAAM during the DNV GL guideline JIP, manufacturing and tests led by Vallourec (S1)",
               "about 1.2 m long, tested to 9,000 psi internal pressure (S1)",
               "the outer profile from the photo: a 107 mm collar, a conical shoulder, an 83 mm slender body 541 mm long, a steep cone and a 190 mm large body (S1, Fig. 11)"],
    still_guessed=["the connections under the protectors (type, size and length)", "every bore and wall", "the alloy and heat treatment of this part", "the overall length to within about 5%"],
    min_wall=round(min(RN - bS, RB - TD - bL, RT - TD - bS, RP - bL), 1),
    min_hole=round(2 * bS, 1),
    section_axis="y",
    section_at=0.0,
    view=(1.0, -1.3, 0.5),
    role="Rig-floor circulating head: a surface well-construction tool that screws into the top of a casing string so that drilling fluid can be pumped through it while the casing is run (tool type; S1 names the part only). Made as a full-scale WAAM demonstrator for the DNV GL joint industry project that wrote the AM guideline (S1).",
    method="""
1. S1's Fig. 11 shows the whole part side on, painted, with a thread protector on each end. Its outline was read in
   pixels along the axis, and the stated length of about 1.2 m was set over the photographed length (1,255 px, both
   protectors included), 0.956 mm per px.
2. The revolved profile: a 107 mm collar 96 mm long at the small end, a 38 mm conical shoulder, an 83 mm slender body
   541 mm long, a 63 mm cone (about 40 deg half angle) and a 190 mm large body 149 mm long.
3. The ends under the protectors are not visible: a 98 mm threaded small end 60 mm long and a 150 mm threaded pin that
   tapers from 190 to 180 mm stand in for them, with annular saw-teeth for threads. A 50 mm bore runs through the small
   end and slender body and opens to 150 mm in the large body and pin.
""",
    section_suggestion="print/cone-wall-slab-11mm, an axial slab 11 mm thick across the cone and large-body wall (the step "
                       "from the 83 mm neck to the 190 mm body), 105 x 11 x 46 mm, full size on T3",
    print_note="""
The head is about 1.1 m long without its protectors and 190 mm across the large body, so FT-1 can only take a coupon: an
axial slab 11 mm thick through the wall at the cone, which shows the steep neck-to-body step. It is a WAAM part with no
fine features, so the use of a printed coupon is to compare LPBF steel with wire-arc properties.
""",
)
if __name__ == "__main__":
    print(f"length (thread nose to pin nose) {length:.1f} mm; stations: rim {z_rim:.1f}, collar end {z_col1:.1f}, "
          f"shoulder end {z_sh1:.1f}, neck end {z_nk1:.1f}, cone end {z_cn1:.1f}, body end {z_bd1:.1f}, pin nose {z_end:.1f}")
    # lay the head along x so its whole length fits the render
    finish(part, cq.Workplane("XY").add(body.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)), HERE, tol=0.5, angtol=0.3)
