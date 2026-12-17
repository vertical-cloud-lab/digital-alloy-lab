"""Hinge arm (the arm of a two-piece hinge: arm plus bracket), printed by wire arc DED (WAAM) and machined by BAE
Systems Hagglunds as a spare for its Microfactory, the container-based print-and-machine cell delivered to the Swedish
Defence Materiel Administration in 2026. Reconstruction for issue 575 from EDR Magazine's photo of a part-machined and a
finished arm, sized to the stated 3.5 kg finished mass. Run with the CadQuery env: python build.py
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
           "'a hinge, made of an arm and a bracket. The arm required 14 hours print time, of which 5 hours active ... "
           "and 4 hours machining time, of which 2 hours active. After printing the mass was 8.75 kg, machining "
           "bringing it to a 3.5 kg finish mass.'; uncaptioned photo BSH_AM_05 beside that paragraph: a part-machined "
           "arm (as-deposited WAAM side faces, machined top strip, machined eye, two counterbored holes on a foot pad) "
           "and a finished olive-green arm marked 'WAAM 10' with its eye in a bushed clevis block"),
    Source("S2", "BAE Systems Hagglunds and Saab: Additive Manufacturing, the future of spare parts", "EDR Magazine",
           "2024-11-07",
           "https://www.edrmagazine.eu/bae-systems-hagglunds-and-saab-additive-manufacturing-the-future-of-spare-parts",
           "copyrighted, cited only", "program context: generic AM capability for spares, lead time from about 30 "
           "weeks to four weeks"),
    Source("S3", "3D printing: Sweden wants to produce spare parts close to the front line", "Militaer Aktuell",
           "2026-02-21", "https://militaeraktuell.at/en/3d-printing-sweden-wants-to-produce-spare-parts-close-to-the-front-line/",
           "copyrighted, cited only", "program context: the FMV microfactory (four joined containers, a six-axis metal "
           "printer for objects up to 1 m and 300 kg), an FMV test and trial project handed to the Swedish Armed "
           "Forces in 2026; no photo of this part"),
]
K = 0.905  # overall scale, set so the finished arm in steel weighs the stated 3.5 kg (see L)
d = {
    "L": Dim(390.0 * K, "sized so the finished arm in steel (7.85 g/cm3) weighs the stated 3.5 kg (S1); no scale "
                        "object in S1's photo", "+-20 %",
             note="sets the scale; every other length is a ratio of S1 photo BSH_AM_05 times the same factor"),
    "foot_h": Dim(95.0 * K, "S1 photo, the foot end is about 0.24 of the arm's length deep", "+-20 %"),
    "beam_h": Dim(55.0 * K, "S1, the beam toward the eye is about 0.14 of the length deep", "+-20 %"),
    "keel_h": Dim(18.0 * K, "S1, a lower step along the middle third (the weld-bead ridge in the part-machined arm)",
                  "+-30 %"),
    "t": Dim(21.0 * K, "S1, the machined top strip is about 0.22 of the foot depth wide", "+-25 %"),
    "eye_od": Dim(66.0 * K, "S1, the eye ring is about 0.17 of the length across", "+-20 %"),
    "eye_bore": Dim(36.0 * K, "S1, the bore (bushing seat) is about 0.55 of the eye's outside diameter", "+-20 %"),
    "bolt_d": Dim(13.0, "S1, two counterbored holes on the foot pad (M12 clearance, est.)", "+-3 mm"),
    "cbore_d": Dim(21.0, "S1, the holes are counterbored (est. 1.6x the hole)", "+-4 mm"),
    "pad_w": Dim(26.0 * K, "S1, the foot pad stands out from the side face by about the plate thickness (est.)",
                 "+-30 %"),
}
v = lambda k: float(d[k].value)
L, fh, bh, kh, t = v("L"), v("foot_h"), v("beam_h"), v("keel_h"), v("t")
ro, rb = v("eye_od") / 2, v("eye_bore") / 2
xe = L - ro  # eye center
ze = fh - bh / 2 - 2 * K
zb = fh - bh  # underside of the beam
xf = 100 * K  # length of the foot region
# side profile in the XZ plane (x along the arm from the foot end, z up from the foot pad's underside)
pts = [(0, 0), (xf, 0), (xf + 18 * K, zb - kh), (285 * K, zb - kh), (310 * K, zb), (xe, zb), (xe, fh),
       (45 * K, fh), (0, fh - 45 * K)]
arm = cq.Workplane("XZ").polyline(pts).close().extrude(t / 2, both=True)
eye = cq.Workplane("XZ").center(xe, ze).circle(ro).extrude(t / 2, both=True)
arm = arm.union(eye)
pad_h = 14 * K
pad = cq.Workplane("XY").box(xf - 5 * K, v("pad_w"), pad_h, centered=(False, False, False)).translate(
    (5 * K, -t / 2 - v("pad_w") + 0.01, 0))
arm = arm.union(pad)
arm = arm.cut(cq.Workplane("XZ").center(xe, ze).circle(rb).extrude(t, both=True))
yh = -t / 2 - v("pad_w") / 2
for xh in (28 * K, 78 * K):
    arm = arm.cut(cq.Workplane("XY").center(xh, yh).circle(v("bolt_d") / 2).extrude(pad_h + 2).translate((0, 0, -1)))
    arm = arm.cut(cq.Workplane("XY").workplane(offset=pad_h - 5).center(xh, yh).circle(v("cbore_d") / 2).extrude(6))
try:  # round the profile's corners; keep the unfilleted solid if the fillet fails or gives an invalid shape
    _f = arm.edges("|Y").fillet(3.0)
    if _f.val().isValid():
        arm = _f
except Exception:
    pass

part = Part(
    slug="bae-hagglunds-microfactory-waam-hinge-arm",
    name="Hinge arm, WAAM printed and machined by BAE Systems Hagglunds (Microfactory spare)",
    catalog_id="bae-hagglunds-microfactory-waam-hinge-arm", material="HSLA steel",
    process="Wire arc DED (WAAM, six-axis robot and two-axis turntable), five-axis machined, painted",
    grade="D",
    grade_reason="outline and features read from EDR Magazine's uncaptioned photo of a part-machined and a finished "
                 "arm (S1); the photo has no scale object, so the size is set by the stated 3.5 kg finished mass "
                 "(+-20 %). The alloy is not published: a WAAM structural steel (HSLA) is assumed.",
    sources=S, dims=d,
    plausible=["the exact side profile (the foot's corner chamfer, the lower step and its sloped end)",
               "the foot pad standing out to one side, and the counterbore depth",
               "the plate thickness (only the top strip shows it)"],
    pins_down=["the topology: a deep, flat arm with a pivot eye at one end and a foot with two counterbored bolt "
               "holes at the other (S1)", "8.75 kg printed and 3.5 kg finished; 14 h printing (5 h active) and 4 h "
               "machining (2 h active) (S1)"],
    still_guessed=["absolute size (from the mass)", "the eye bore and the bushing", "the alloy",
                   "which vehicle and which hatch or door the hinge carries"],
    min_wall=t, min_hole=v("bolt_d"), section_axis="x", view=(1.0, -1.4, 0.8),
    role="Arm of a two-piece hinge (arm plus bracket) on a BAE Systems Hagglunds vehicle (the vehicle is not "
         "named). The arm bolts to the hinged hatch or door through the two holes in its foot and swings about a pin "
         "in the bracket through its bushed eye. It is one of the first spares BAE Systems Hagglunds developed as a "
         "'technical data pack' (a qualified recipe for printing and machining) for the Microfactory it supplies to "
         "the Swedish Defence Materiel Administration (S1).",
    method="""
1. S1's photo shows two arms: one part-machined (as-deposited WAAM side faces, machined top strip, eye and foot pad)
   and one finished. Their outline gives the ratios to the length: foot depth 0.24, beam depth 0.14, eye 0.17 across
   with a bore of 0.55 of that, plate thickness about 0.22 of the foot depth.
2. With no scale object, the length (about 355 mm) is set so the finished arm in steel weighs 3.5 kg (S1); the
   printed blank was 8.75 kg, so about 60 % of the deposit is machined away.
3. The foot pad with two counterbored holes stands out to one side at the foot's underside, as in S1.
""",
    section_suggestion="the eye end: an 11 mm slice through the eye and the beam, about 100 x 50 mm, flat on T3",
    print_note="""
At about 355 x 43 x 86 mm the arm needs about 0.3x to fit the T3 plate whole (11 mm build height). A full-size
11 mm slice of the eye end (about 100 x 50 mm) fits T3 and shows the eye and bushing seat. The real arm is WAAM steel;
any LPBF steel (17-4PH, 316L) is a stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(arm.val()), HERE, tol=0.05, angtol=0.2)
