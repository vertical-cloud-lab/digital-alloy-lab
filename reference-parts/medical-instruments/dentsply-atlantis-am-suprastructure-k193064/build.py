"""Atlantis suprastructure made by additive manufacturing (Dentsply Sirona; FDA 510(k) K193064): a typical four-implant
mandibular Hybrid framework drawn within the AM design limits the 510(k) summary states (40 mm max span between
implants, 15 mm max cantilever, 4.0 x 3.0 mm min section). Reconstruction for digital-alloy-lab issue 580 (medical
instruments, dental and other devices). No specific patient framework is published, so this is a typical part of the
class, built to the stated rules.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "K193064 Atlantis suprastructures: 510(k) clearance letter and summary", "US FDA (Dentsply Sirona "
           "submission)", "2020-03-03", "https://www.accessdata.fda.gov/cdrh_docs/pdf19/K193064.pdf",
           "US-gov public domain",
           "AM variants are Bridge and Hybrid, from Ti alloy or CoCr powder (ISO 22674); Table 5.2 AM design limits: "
           "max span between implants 40 mm, max cantilever 15 mm, min connection section 4.0 mm high x 3.0 mm wide; "
           "Ti-6Al-4V ELI fixation screws; optional pin or cell retention for veneering; internal or external "
           "connections to many implant systems. No figure of a part"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ (Elsevier)", "2015", "https://www.elsevier.com/books/T/A/9780323263238",
           "copyrighted, cited only",
           "mean mandibular crown widths (via dental.MAND_TEETH), used to check the arch length to the first molars"),
]
d = {
    "arch_width": Dim(46.0, "est.: mandibular ridge-crest width at the distal of the first molars (a typical adult "
                            "edentulous arch)", "+-5 mm"),
    "arch_depth": Dim(30.0, "est.: midline to the line through the framework's distal ends; with the 46 mm width and "
                            "p = 2.6 the half arch is 40.8 mm long, close to the 42.5 mm of mean crown widths from "
                            "the central incisor to the first molar (S2)", "+-4 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent (rounded anterior arch)", "+-0.4", unit="-"),
    "s_anterior": Dim(9.0, "est.: anterior implants about 9 mm from the midline along the arch (lateral incisor to "
                           "canine region), as in common four-implant full-arch layouts", "+-3 mm"),
    "cantilever": Dim(12.0, "est.: distal extension past the posterior implants to the first molar, inside S1's "
                            "15 mm AM limit", "+-3 mm"),
    "max_cantilever": Dim(15.0, "S1 Table 5.2 (stated): max cantilever, AM Bridge and Hybrid", "limit",
                          note="checked, not drawn"),
    "max_span": Dim(40.0, "S1 Table 5.2 (stated): max span between implants, AM Bridge and Hybrid", "limit",
                    note="checked, not drawn: the model's longest span is about 20 mm"),
    "bar_h": Dim(4.0, "S1 Table 5.2 (stated): min connection section height for AM, used as the bar height all round",
                 "limit (min)"),
    "bar_w": Dim(3.0, "S1 Table 5.2 (stated): min connection section width for AM, used as the bar width all round",
                 "limit (min)"),
    "bar_edge_r": Dim(0.8, "est.: rounded top edges of the bar section", "+-0.4 mm"),
    "cyl_od": Dim(5.0, "est.: framework cylinder over a 4.8 mm multi-unit abutment platform", "+-0.5 mm"),
    "cyl_h": Dim(6.0, "est.: cylinder height above the abutment platform, carrying the screw channel up through the "
                      "acrylic", "+-1.5 mm"),
    "access_dia": Dim(2.5, "est.: screw access for a multi-unit prosthetic screw head", "+-0.3 mm"),
    "shank_dia": Dim(1.6, "est.: clearance for an M1.4 prosthetic screw", "+-0.2 mm"),
    "seat_z": Dim(1.5, "est.: screw-head seat above the abutment platform", "+-0.5 mm"),
    "pin_dia": Dim(0.8, "est.: retention pins for the acrylic (S1 names pin retention as an option; size not "
                        "stated)", "+-0.3 mm"),
    "pin_h": Dim(1.0, "est.: retention pin height above the bar", "+-0.5 mm"),
    "pin_pitch": Dim(3.5, "est.: spacing of the retention pins along the bar", "+-1.5 mm"),
}
v = lambda k: float(d[k].value)
W, Dp, P = v("arch_width"), v("arch_depth"), v("arch_p")

# arc-length table of the framework centerline (z = 0 is the abutment platform plane)
ts = np.linspace(-1, 1, 8001)
xy = np.array([dental.arch_point(t, W, Dp, P) for t in ts])
s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
s -= s[len(s) // 2]  # arc length measured from the midline
half_len = float(s[-1])


def at_s(sv):
    return float(np.interp(sv, s, xy[:, 0])), float(np.interp(sv, s, xy[:, 1]))


s_post = half_len - v("cantilever")
implants = [-s_post, -v("s_anterior"), v("s_anterior"), s_post]
centers = [at_s(sv) for sv in implants]
spans = [math.dist(centers[i], centers[i + 1]) for i in range(3)]
assert max(spans) <= v("max_span") and v("cantilever") <= v("max_cantilever")

# bar: rounded-top section swept along the arch, underside on the platform plane
w, h, rr = v("bar_w"), v("bar_h"), v("bar_edge_r")
prof = [(-w / 2, 0.0), (w / 2, 0.0)]
for i in range(7):  # right top corner
    a = math.pi / 2 * i / 6
    prof.append((w / 2 - rr + rr * math.cos(a), h - rr + rr * math.sin(a)))
for i in range(7):  # left top corner
    a = math.pi / 2 + math.pi / 2 * i / 6
    prof.append((-w / 2 + rr + rr * math.cos(a), h - rr + rr * math.sin(a)))
path = dental.arch_points(W, Dp, n=61, p=P)
body = dental.sweep_profile_along(path, prof, 0.0)

# cylinders over the four abutments
for (x, y) in centers:
    body = body.union(cq.Workplane("XY").center(x, y).circle(v("cyl_od") / 2).extrude(v("cyl_h")))

# retention pins on the bar top, kept clear of the cylinders
pins = []
sv = -half_len + 2.0
while sv < half_len - 1.5:
    if min(abs(sv - si) for si in implants) > v("cyl_od") / 2 + 1.5:
        pins.append(at_s(sv))
    sv += v("pin_pitch")
for (x, y) in pins:
    body = body.union(cq.Workplane("XY").workplane(offset=h - 0.3).center(x, y)
                      .circle(v("pin_dia") / 2).extrude(v("pin_h") + 0.3))

# screw channels
for (x, y) in centers:
    body = body.cut(cq.Workplane("XY").workplane(offset=v("seat_z")).center(x, y)
                    .circle(v("access_dia") / 2).extrude(v("cyl_h")))
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y)
                    .circle(v("shank_dia") / 2).extrude(v("seat_z") + 1.01))

part = Part(
    slug="dentsply-atlantis-am-suprastructure-k193064",
    name="Atlantis AM suprastructure (Dentsply Sirona, K193064): typical four-implant mandibular Hybrid framework "
         "drawn to the 510(k)'s AM design limits",
    catalog_id="dentsply-atlantis-am-suprastructure-k193064", material="Ti-6Al-4V", process="LPBF (AM, per K193064)",
    grade="D",
    grade_reason="S1 gives design limits, not a part: max span 40 mm, max cantilever 15 mm and the 4.0 x 3.0 mm "
                 "minimum section, which the model uses as its bar section all round. The arch form and size, the "
                 "four implant positions, the 12 mm cantilevers, the cylinders, screw channels and retention pins "
                 "are a typical full-arch layout (estimated), so this is a typical part of its class within the "
                 "stated rules.",
    sources=S, dims=d,
    plausible=["the mandibular arch (46 mm wide, 30 mm deep, p = 2.6) and the four-implant layout",
               "parallel abutments with their platforms in one plane (real tilted posterior implants put the "
               "platforms at different heights and angles)",
               "the cylinders, screw channels and flat seats on multi-unit abutments (no engaging feature drawn)",
               "a row of 0.8 mm retention pins along the bar (S1 names pin retention, without sizes)"],
    pins_down=["the AM variant's limits: spans between implants up to 40 mm, cantilevers up to 15 mm, sections no "
               "smaller than 4.0 mm high x 3.0 mm wide (S1 Table 5.2); the model sits inside all three",
               "Ti alloy or CoCr powder to ISO 22674, Ti-6Al-4V ELI fixation screws (S1)"],
    still_guessed=["every patient framework differs: arch, implant count and positions come from the clinician's "
                   "case (S1 states none)",
                   "the bar's real section (likely larger than the minimum in most cases)",
                   "the AM process and machine (S1 says only that the AM variants start from powder)"],
    min_wall=round((v("cyl_od") - v("access_dia")) / 2, 2), min_hole=v("shank_dia"),
    section_axis="x", section_at=round(centers[2][0], 3), view=(0.9, -1.0, 1.2),
    role="A patient-specific, screw-retained framework that splints several implants and carries an acrylic (Hybrid) "
         "or veneered (Bridge) full-arch prosthesis. Dentsply Sirona designs it from the clinician's scan and makes "
         "the AM variants from Ti alloy or CoCr powder; K193064 is the clearest US clearance of an additively made "
         "implant suprastructure.",
    method="""
1. S1's Table 5.2 sets the AM design rules: at most 40 mm between implants, at most 15 mm of cantilever and a
   section of at least 4.0 mm high by 3.0 mm wide. The bar is drawn at exactly that minimum section (with 0.8 mm
   rounded top edges), swept along a mandibular arch.
2. The arch (46 mm wide, 30 mm deep, p = 2.6, estimated) is 81.5 mm long along its centerline, about the sum of the
   mean crown widths from first molar to first molar (S2).
3. Four implants: two anterior ones 9 mm either side of the midline and two posterior ones 12 mm short of the
   framework's ends, so the cantilevers are 12 mm (within 15 mm) and the longest span is about 20 mm (within 40 mm).
   The script asserts both limits.
4. Each implant position gets a 5.0 mm cylinder, 6.0 mm tall above the abutment platform, bored with a 2.5 mm screw
   access down to a seat 1.5 mm above the platform and a 1.6 mm shank hole; retention pins 0.8 mm across stand on the
   bar between the cylinders.
""",
    section_suggestion="one anterior cylinder with 10 mm of bar either side (about 22 x 6 x 6 mm), or the whole "
                       "framework at full size on the T3 plate",
    print_note="""
At about 49 x 32 x 6 mm the whole framework fits FT-1's T3 plate at full size, lying on its platform face (the bar's
flat underside and the cylinder bases down), well within 11 mm of height. It is too wide for the D40 plate at full
size. Printed flat, the screw-head seats are the only downward overhangs (flat ledges inside the channels); dental
labs tilt full-arch frameworks and support them under the cylinders. The thinnest wall is the cylinder around the
screw access (1.25 mm) and the 0.8 mm retention pins; both are above FT-1's limits. Ti-6Al-4V is a real Atlantis AM
alloy (CoCr is the other).
""",
)
if __name__ == "__main__":
    print("spans", [round(x, 1) for x in spans], "half length", round(half_len, 1), "pins", len(pins))
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
