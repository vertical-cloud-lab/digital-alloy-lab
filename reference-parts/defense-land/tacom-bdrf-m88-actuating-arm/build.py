"""M88 recovery vehicle actuating arm, a Battle Damage Repair and Fabrication (BDRF) temporary-use part printed in
metal at Rock Island Arsenal JMTC, which TACOM's commander said outperformed the original part in key tests (April
2025). Reconstruction for issue 575: no photo, drawing, dimension, function or alloy of the arm is public, so it is
drawn as a generic forged-style two-boss actuating lever. Every number is an estimate (grade D).
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Maj. Gen. Lalor showcases advanced manufacturing, other key TACOM initiatives at AUSA Global Force",
           "TACOM (army.mil)", "2025-04-30", "https://www.army.mil/article/284278", "US-gov public domain",
           "some BDRF-produced parts, 'such as an M88 actuating arm', outperformed their original counterparts in "
           "key tests; 'more than 50 different lines of approved temporary use parts'; Rock Island Arsenal's printers "
           "make parts 'using titanium and steel'; no photo of the arm"),
    Source("S2", "Additive manufacturing advances support Army ground vehicle readiness, extend fight",
           "DEVCOM GVSC (army.mil)", "2025", "https://www.army.mil/article/283566", "US-gov public domain",
           "the BDRF process (3D scan, CAD model, AM machines; temporary replacements for hard-to-get or obsolete "
           "parts; some tested better than the originals); photos of unnamed BDRF parts made at RIA-JMTC"),
]
d = {
    "centers": Dim(200.0, "est.: boss-to-boss length of an actuating lever on a 56-70 t recovery vehicle", "+-40 %"),
    "hub_od": Dim(52.0, "est.: drive boss on its shaft", "+-30 %"),
    "hub_h": Dim(32.0, "est.: drive boss height", "+-30 %"),
    "shaft_d": Dim(25.4, "est.: 1 in shaft bore", "+-30 %"),
    "key_w": Dim(6.35, "est.: 1/4 in keyway", "+-2 mm"),
    "eye_od": Dim(38.0, "est.: eye boss for the clevis or rod end", "+-30 %"),
    "eye_h": Dim(24.0, "est.: eye boss height", "+-30 %"),
    "pin_d": Dim(16.0, "est.: clevis-pin hole", "+-30 %"),
    "arm_t": Dim(18.0, "est.: arm thickness at the rim", "+-30 %"),
    "web_t": Dim(8.0, "est.: web between the rims (forged I-section)", "+-30 %"),
    "arm_w_root": Dim(40.0, "est.: arm width at the drive boss", "+-30 %"),
    "arm_w_tip": Dim(28.0, "est.: arm width at the eye", "+-30 %"),
}
v = lambda k: float(d[k].value)
L, t, tw = v("centers"), v("arm_t"), v("web_t")
w0, w1 = v("arm_w_root"), v("arm_w_tip")

# drive boss on the z axis at the origin, eye at x = L; the arm is centered on z = 0
outline = cq.Workplane("XY").polyline([(0, w0 / 2), (L, w1 / 2), (L, -w1 / 2), (0, -w0 / 2)]).close()
body = outline.extrude(t / 2, both=True)
for sz in (-1, 1):  # pockets each side leave a rim and a central web
    pocket = (cq.Workplane("XY").polyline([(v("hub_od") / 2 + 4, w0 / 2 - 6), (L - v("eye_od") / 2 - 4, w1 / 2 - 5),
                                            (L - v("eye_od") / 2 - 4, -w1 / 2 + 5), (v("hub_od") / 2 + 4, -w0 / 2 + 6)])
              .close().extrude((t - tw) / 2).translate((0, 0, tw / 2 if sz > 0 else -t / 2)))
    body = body.cut(pocket)
body = body.union(cq.Workplane("XY").circle(v("hub_od") / 2).extrude(v("hub_h") / 2, both=True))
body = body.union(cq.Workplane("XY").center(L, 0).circle(v("eye_od") / 2).extrude(v("eye_h") / 2, both=True))
body = body.cut(cq.Workplane("XY").circle(v("shaft_d") / 2).extrude(v("hub_h"), both=True))
body = body.cut(cq.Workplane("XY").center(-v("shaft_d") / 2, 0).rect(7.0, v("key_w")).extrude(v("hub_h"), both=True))
body = body.cut(cq.Workplane("XY").center(L, 0).circle(v("pin_d") / 2).extrude(v("eye_h"), both=True))
try:
    body = body.faces(">Z or <Z").edges().chamfer(1.0)
except Exception:
    pass

part = Part(
    slug="tacom-bdrf-m88-actuating-arm",
    name="M88 recovery vehicle actuating arm, BDRF temporary-use part printed in metal at Rock Island Arsenal",
    catalog_id="tacom-bdrf-m88-actuating-arm", material="17-4PH",
    process="Metal AM at RIA-JMTC (process not stated; LPBF assumed), from a scan and CAD model",
    grade="D",
    grade_reason="nothing about the arm is public beyond its name and that it beat the original in key tests (S1): "
                 "no photo, dimension, function or alloy. It is drawn as a generic forged-style actuating lever (a "
                 "keyed drive boss and a clevis eye joined by an I-section arm). RIA-JMTC prints in steel and "
                 "titanium (S1); 17-4PH steel is assumed for the mass.",
    sources=S, dims=d,
    plausible=["the whole shape and size", "the keyed drive boss and the clevis eye", "the I-section arm"],
    pins_down=["an M88 part printed under TACOM's BDRF program at RIA-JMTC that outperformed the original in key "
               "tests (S1)", "BDRF parts are temporary-use replacements for hard-to-get or obsolete parts, made "
               "from scans and CAD models (S2)"],
    still_guessed=["which mechanism the arm actuates (brake, steering, spade or hoist linkage)", "geometry, size and "
                   "alloy", "the print process"],
    min_wall=v("web_t"), min_hole=v("key_w"), section_axis="y", view=(1.0, -1.4, 1.0),
    role="An actuating arm (lever) in one of the M88 Hercules recovery vehicle's mechanical linkages; which one is not "
         "published. TACOM's Battle Damage Repair and Fabrication program prints temporary-use replacements for "
         "hard-to-get or obsolete ground-vehicle parts at Rock Island Arsenal, and the printed M88 arm outperformed "
         "the original in key tests (S1, S2).",
    method="""
1. S1 names the part and its test result; nothing else about it is public.
2. Drawn as a generic actuating lever: a 52 mm drive boss, 32 mm tall, with a 1 in keyed bore; a 38 mm eye boss
   200 mm away with a 16 mm clevis-pin hole; an arm 40 to 28 mm wide and 18 mm thick, pocketed on both faces to an
   8 mm web.
""",
    section_suggestion="the drive boss with its keyed bore: about 52 x 52 mm, cut to an 11 mm slice, full size on T3",
    print_note="""
At about 245 x 52 x 32 mm the arm needs about 0.34x to fit FT-1 whole (the T3 plate's 11 mm build height). Full size, the drive boss with the keyway
(an 11 mm slice, about 60 x 47 mm with the arm root) fits the T3 plate. The real alloy and process are not
published.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.04, angtol=0.15)
