"""EBM titanium complete-arch framework on four implants (Revilla-Leon et al. 2018, J Prosthet Dent 120(6):942-947):
six frameworks for one edentulous mandibular cast with four implant analogs, built by electron beam melting (Arcam)
and by selective laser melting (3D Systems), then compared for 3D discrepancy. Reconstruction for digital-alloy-lab
issue 580. Only the abstract was read, which gives no dimensions, so this is a typical four-implant mandibular bar
framework (grade D). Run with the CadQuery env: python build.py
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
    Source("S1", "Discrepancy of complete-arch titanium frameworks manufactured using selective laser melting and "
           "electron beam melting additive manufacturing technologies (J Prosthet Dent 120(6):942-947)",
           "Revilla-Leon M, Ceballos L, Martinez-Klemm I, Ozcan M", "2018",
           "https://doi.org/10.1016/j.prosdent.2018.02.010", "copyrighted, cited only (abstract read on PubMed, "
           "https://pubmed.ncbi.nlm.nih.gov/30006219/)",
           "abstract: a completely edentulous mandibular definitive cast with 4 implant analogs and a replica of a "
           "screw-retained interim restoration; six titanium frameworks made by SLM (3D Systems) or EBM (Arcam); 3D "
           "discrepancies between 60 +- 18 um and 69 +- 30 um, not significantly different. No dimensions"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ (Elsevier)", "2015", "https://www.elsevier.com/books/T/A/9780323263238",
           "copyrighted, cited only",
           "mean mandibular crown widths (via dental.MAND_TEETH), used to check the arch length to the first molars"),
]
d = {
    "arch_width": Dim(46.0, "est.: mandibular ridge-crest width at the distal of the first molars (a typical adult "
                            "edentulous arch)", "+-5 mm"),
    "arch_depth": Dim(30.0, "est.: midline to the line through the framework's distal ends; with the 46 mm width and "
                            "p = 2.6 the half arch is about 41 mm long, close to the 42.5 mm of mean crown widths from "
                            "the central incisor to the first molar (S2)", "+-4 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent (rounded anterior arch)", "+-0.4", unit="-"),
    "s_anterior": Dim(10.0, "est.: anterior implants about 10 mm from the midline along the arch (lateral incisor to "
                            "canine region), as in common four-implant layouts between the mental foramina",
                      "+-3 mm"),
    "cantilever": Dim(10.0, "est.: distal extension past the posterior implants (a usual limit is 10-15 mm)",
                      "+-3 mm"),
    "bar_h": Dim(5.0, "est.: framework bar height (substructure of a screw-retained complete-arch prosthesis)",
                 "+-1.5 mm"),
    "bar_w": Dim(4.0, "est.: framework bar width", "+-1.5 mm"),
    "bar_edge_r": Dim(1.0, "est.: rounded top edges of the bar section", "+-0.5 mm"),
    "cyl_od": Dim(5.5, "est.: framework cylinder over a 4.8 mm multi-unit abutment platform", "+-0.5 mm"),
    "cyl_h": Dim(6.5, "est.: cylinder height above the platform, carrying the screw channel up through the "
                      "veneer", "+-1.5 mm"),
    "access_dia": Dim(2.5, "est.: screw access for a multi-unit prosthetic screw head", "+-0.3 mm"),
    "shank_dia": Dim(1.6, "est.: clearance for an M1.4 prosthetic screw", "+-0.2 mm"),
    "seat_z": Dim(1.5, "est.: screw-head seat above the abutment platform", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
W, Dp, P = v("arch_width"), v("arch_depth"), v("arch_p")

# arc-length table of the framework centerline (z = 0 is the abutment platform plane)
ts = np.linspace(-1, 1, 8001)
xy = np.array([dental.arch_point(t, W, Dp, P) for t in ts])
s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
s -= s[len(s) // 2]
half_len = float(s[-1])


def at_s(sv):
    return float(np.interp(sv, s, xy[:, 0])), float(np.interp(sv, s, xy[:, 1]))


s_post = half_len - v("cantilever")
implants = [-s_post, -v("s_anterior"), v("s_anterior"), s_post]
centers = [at_s(sv) for sv in implants]
spans = [math.dist(centers[i], centers[i + 1]) for i in range(3)]
distal_gap = math.dist(centers[0], centers[3])

w, h, rr = v("bar_w"), v("bar_h"), v("bar_edge_r")
prof = [(-w / 2, 0.0), (w / 2, 0.0)]
for i in range(7):
    a = math.pi / 2 * i / 6
    prof.append((w / 2 - rr + rr * math.cos(a), h - rr + rr * math.sin(a)))
for i in range(7):
    a = math.pi / 2 + math.pi / 2 * i / 6
    prof.append((-w / 2 + rr + rr * math.cos(a), h - rr + rr * math.sin(a)))
path = dental.arch_points(W, Dp, n=61, p=P)
body = dental.sweep_profile_along(path, prof, 0.0)
for (x, y) in centers:
    body = body.union(cq.Workplane("XY").center(x, y).circle(v("cyl_od") / 2).extrude(v("cyl_h")))
for (x, y) in centers:
    body = body.cut(cq.Workplane("XY").workplane(offset=v("seat_z")).center(x, y)
                    .circle(v("access_dia") / 2).extrude(v("cyl_h")))
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y)
                    .circle(v("shank_dia") / 2).extrude(v("seat_z") + 1.01))

part = Part(
    slug="revilla-leon-arcam-ebm-ti-complete-arch-four-implant-framework",
    name="EBM titanium complete-arch framework on four implants (Revilla-Leon et al. 2018; typical mandibular bar "
         "framework)",
    catalog_id="revilla-leon-arcam-ebm-ti-complete-arch-four-implant-framework", material="Ti-6Al-4V",
    process="EBM (Arcam); SLM twin (3D Systems)",
    grade="D",
    grade_reason="S1's abstract states the case (an edentulous mandible with four implant analogs and a screw-retained "
                 "interim restoration), the two processes and the measured discrepancy, but no framework "
                 "dimensions; the full text was not opened. The arch, implant layout, bar section, cylinders and "
                 "screw channels are a typical four-implant mandibular framework (estimated), so D.",
    sources=S, dims=d,
    plausible=["the mandibular arch (46 mm wide, 30 mm deep, p = 2.6) and the four-implant layout",
               "parallel abutments with their platforms in one plane",
               "a 5 x 4 mm bar of constant section (a framework cut back from the interim restoration's shape would "
               "vary along the arch)", "the cylinders and screw channels on multi-unit abutments"],
    pins_down=["a complete-arch titanium framework on four implants in an edentulous mandible, screw-retained (S1)",
               "built by EBM on an Arcam machine and by SLM on a 3D Systems machine; 3D discrepancy 60-69 um, the "
               "two processes not significantly different (S1)"],
    still_guessed=["every dimension", "the framework's real shape (likely cut back from the interim restoration)",
                   "the titanium grade (S1: titanium; Arcam's usual powder is Ti-6Al-4V)"],
    min_wall=round((v("cyl_od") - v("access_dia")) / 2, 2), min_hole=v("shank_dia"),
    section_axis="x", section_at=round(centers[2][0], 3), view=(0.9, -1.0, 1.2),
    role="The titanium substructure of a screw-retained complete-arch prosthesis that splints four implants in an "
         "edentulous lower jaw; the teeth and gums are added over it in acrylic or ceramic. S1 is the only study in "
         "the catalog to compare EBM and SLM for the same dental framework.",
    method=f"""
1. S1's abstract gives the case and the processes, no sizes. The framework is drawn as a typical four-implant
   mandibular bar.
2. The arch (46 mm wide, 30 mm deep, p = 2.6, estimated) is {2 * half_len:.1f} mm long along its centerline, about the
   sum of the mean crown widths from first molar to first molar (S2).
3. Two anterior implants sit 10 mm either side of the midline and two posterior ones 10 mm short of the framework's
   ends (10 mm cantilevers). The spans between implants are {", ".join(f"{x:.1f}" for x in spans)} mm, and the
   distal implants are {distal_gap:.1f} mm apart.
4. A 5.0 x 4.0 mm bar with 1.0 mm rounded top edges follows the arch. Each implant gets a 5.5 mm cylinder, 6.5 mm
   tall, bored with a 2.5 mm screw access down to a seat 1.5 mm above the platform and a 1.6 mm shank hole.
""",
    section_suggestion="one anterior cylinder with 10 mm of bar either side (about 22 x 6 x 6.5 mm), or the whole "
                       "framework at full size on the T3 plate",
    print_note="""
At about 50 x 33 x 6.5 mm the whole framework fits FT-1's T3 plate at full size, lying on its platform face, within
11 mm of height; it is too wide for the D40 plate. The screw-head seats are the only downward overhangs. The thinnest
wall is the cylinder around the screw access (1.5 mm). Ti-6Al-4V by EBM is the real route; 316L or 17-4PH are FT-1's
stand-ins, and an FT-1 framework scanned against the design repeats S1's discrepancy measurement.
""",
)
if __name__ == "__main__":
    print("spans", [round(x, 1) for x in spans], "distal gap", round(distal_gap, 1), "half length", round(half_len, 1))
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
