"""DIII-D high-power helicon antenna: the in-vessel RF striplines feed the 476 MHz traveling-wave antenna, and
"sections of the stripline inner conductor" were printed in Inconel and copper plated (S1). The antenna and its
striplines were installed in February 2020 and have coupled over 0.6 MW to plasmas (S2, S4). No dimension of the printed
sections is published, so this is a typical part of its class: a flat inner-conductor section at a power split, with
one quarter-wave shorted support stub (157 mm at 476 MHz).
Grade D: stated function and topology only (25 ohm input, four outputs, quarter-wave stubs); every dimension is
estimated. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The high-power helicon program at DIII-D: gearing up for first experiments (Nucl. Fusion 61, 116034)",
           "General Atomics and partners", "2021", "https://doi.org/10.1088/1741-4326/ac25c0",
           "copyrighted, cited only (DOE accepted manuscript on OSTI)",
           "sec. 2.2: in-vessel striplines, 25 ohm input, four equal outputs (0-pi-0-pi), quarter-wave shorted stubs carry "
           "the inner conductor; sections of the inner conductor printed in Inconel and copper plated; fig. 8 photo"),
    Source("S2", "The High-Power Helicon Program at DIII-D: Gearing Up for First Experiments (28th IAEA FEC)",
           "General Atomics and partners", "2021", "https://conferences.iaea.org/event/214/contributions/17147/",
           "copyrighted, cited only", "antenna installed February 2020 with striplines at both ends; Inconel and steel"),
    Source("S3", "High-power helicon system commissioning and conditioning progress on DIII-D (AIP Conf. Proc.)",
           "General Atomics and partners", "2023", "https://doi.org/10.1063/5.0162682", "copyrighted, cited only",
           "2021 conditioning; multipactor heated feedthroughs and striplines; over 0.3 MW coupled"),
    Source("S4", "First high-power helicon results from DIII-D (Nucl. Fusion)", "General Atomics and partners", "2024",
           "https://doi.org/10.1088/1741-4326/ad78e8", "see publisher", "over 0.6 MW coupled, core electron heating"),
]
d = {
    "strip_w": Dim(25.0, "est.: flat inner conductor of a low-impedance stripline", "+-10"),
    "strip_t": Dim(4.0, "est.", "+-2"),
    "in_len": Dim(90.0, "est.: input leg before the split", "+-40"),
    "branch_len": Dim(80.0, "est.: each branch after the split", "+-40"),
    "branch_sep": Dim(70.0, "est.: branch spacing", "+-30"),
    "stub_len": Dim(157.0, "calc.: quarter wavelength at 476 MHz in vacuum (c / 4f); S1: the stubs are a quarter "
                           "wavelength long", "+-10"),
    "stub_w": Dim(20.0, "est.", "+-8"),
    "foot": Dim(30.0, "est.: shorted end of the stub, bolted to the ground plane", "+-10"),
    "hole": Dim(6.5, "est.: M6 clearance", "+-1"),
}
v = {k: x.value for k, x in d.items()}
w, t = v["strip_w"], v["strip_t"]
pts = [(-v["in_len"], 0.0), (0.0, 0.0), (v["branch_len"], v["branch_sep"] / 2)]
pts2 = [(0.0, 0.0), (v["branch_len"], -v["branch_sep"] / 2)]


def strip(a, b):
    import math
    (x0, y0), (x1, y1) = a, b
    ln = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    return (cq.Workplane("XY").box(ln + w, w, t, centered=(False, True, False)).translate((-w / 2, 0, 0))
            .rotate((0, 0, 0), (0, 0, 1), ang).translate((x0, y0, 0)))


body = strip(pts[0], pts[1]).union(strip(pts[1], pts[2])).union(strip(pts2[0], pts2[1]))
# quarter-wave shorted support stub hanging from the split toward the ground plane, with a bolted foot
stub = cq.Workplane("XY").box(v["stub_w"], t, v["stub_len"], centered=(True, True, False)).translate((0, 0, -v["stub_len"] + t))
foot = cq.Workplane("XY").box(v["foot"], v["foot"], t, centered=(True, True, False)).translate((0, 0, -v["stub_len"]))
body = body.union(stub).union(foot)
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").workplane(offset=-v["stub_len"] - 1).center(sx * 9.0, 0).circle(v["hole"] / 2)
                    .extrude(t + 2))
for (x, y) in ((-v["in_len"], 0.0), (v["branch_len"], v["branch_sep"] / 2), (v["branch_len"], -v["branch_sep"] / 2)):
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y).circle(v["hole"] / 2).extrude(t + 2))

part = Part(
    slug="diii-d-helicon-am-inconel-stripline-inner-conductor",
    name="DIII-D helicon antenna: printed Inconel stripline inner-conductor section (copper plated), typical-part stand-in",
    catalog_id="diii-d-helicon-am-inconel-stripline-inner-conductor", material="IN718", process="metal AM (process not "
    "stated)", grade="D",
    grade_reason="no dimension of the printed sections is published; the stand-in follows S1's stated topology (a flat "
                 "inner conductor that splits, carried by quarter-wave shorted stubs, 157 mm at 476 MHz); every other "
                 "number is estimated.",
    sources=S, dims=d,
    plausible=["a Y split of a 25 x 4 mm flat conductor", "one stub at the split with a bolted foot",
               "bolt holes at the ends", "Inconel 718 (S1 says Inconel; grade not stated)"],
    pins_down=["sections of the in-vessel stripline inner conductor printed in Inconel and copper plated (S1)",
               "25 ohm input, four equal outputs, quarter-wave shorted stubs (S1)",
               "installed February 2020; over 0.6 MW coupled by 2024 (S2, S4)"],
    still_guessed=["which sections were printed", "all dimensions and the 3D routing along the vessel wall"],
    min_wall=t, min_hole=v["hole"], section_axis="y", section_at=0.0,
    method="A 25 x 4 mm flat conductor runs 90 mm to a Y split into two 80 mm branches 70 mm apart; a 157 mm "
           "quarter-wave stub drops from the split to a bolted foot. Stand-in geometry only.",
    print_note="Print a full-size piece of the split (about 100 x 45 mm, 4 mm thick) flat on T3; it checks thin flat "
               "conductors and the branch fillets, nothing specific to the real part.",
    section_suggestion="the split region, flat",
    role="RF feed conductor of DIII-D's 476 MHz helicon antenna, printed in Inconel and copper plated.",
    view=(1.0, -1.2, 0.9),
)
finish(part, body, HERE)
