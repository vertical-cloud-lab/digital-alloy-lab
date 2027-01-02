"""Camber Spine SPIRA-C Open Matrix cervical interbody (AM Ti-6Al-4V per ASTM F3001; FDA 510(k) K234077).
Reconstruction for issue 579 (grade B): one listed SPIRA-C size, GUDID record SPC-1518-0709 (S5: 15mm x 18mm, 7 deg
lordotic, 9mm, with depth 15, width 18, height 9 and angle 7 in its structured size fields). The open arch matrix is
suggested by large arched openings through all four side walls (est. sizes), which leave a frame of corner posts and
arched bridges around the graft window. The porous matrix itself is represented by a periodic diamond cell solved to
the maker's claimed pore size and porosity (S3).
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import refpart  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "AM Ti-6Al-4V per ASTM F3001", "S2": "the SPIRA size list (brand search)",
                                                "S3": "open matrix with arched supports; about 500 um pores and 80 % porosity (maker claims)"}, extra=(
    refpart.Source("S5", "GUDID record SPC-1518-0709: SPIRA-C Open Matrix Cervical Interbody, 15mm x 18mm, 7° Lordotic, 9mm "
                   "(structured sizes: depth 15 mm, width 18 mm, height 9 mm, angle 7°)", "US FDA (GUDID, via openFDA)",
                   "2026-12", "https://api.fda.gov/device/udi.json?search=version_or_model_number:%22SPC-1518-0709%22",
                   "US-gov public record", "width, depth, height and lordosis of the modeled size"),))
d = {
    "L": Dim(18.0, "S5 GUDID SPC-1518-0709 (stated width)", "exact"),
    "W": Dim(15.0, "S5 GUDID SPC-1518-0709 (stated depth)", "exact"),
    "H": Dim(9.0, "S5 GUDID SPC-1518-0709 (stated height); taken as the tall (anterior) side, est.", "exact"),
    "lordosis": Dim(7.0, "S5 GUDID SPC-1518-0709 (stated angle)", "exact", unit="deg"),
    "window_l": Dim(round(18.0 * 0.5, 1), "est.: central graft window, about 50 % of the length", "+-3"),
    "window_w": Dim(round(15.0 * 0.5, 1), "est.: about 50 % of the width", "+-1"),
    "tooth_pitch": Dim(1.5, "est.: endplate teeth", "+-0.4"),
    "tooth_depth": Dim(0.6, "est.", "+-0.2"),
    "arch_h": Dim(3.6, "est.: height of the arched side openings, leaving about 1.5-2.5 mm rails top and bottom; S3 describes an open matrix with arched supports but gives no sizes", "+-1"),
    "arch_ap": Dim(6.0, "est.: length of each of the two arched openings in the anterior and posterior walls", "+-1.5"),
    "arch_ap_c": Dim(4.3, "est.: their centers, either side of the midline", "+-1"),
    "arch_lat": Dim(5.0, "est.: length of each of the two arched openings in each lateral wall", "+-1.5"),
    "arch_lat_c": Dim(3.5, "est.: their centers, either side of the midline", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
span = D["W"]
h_low = D["H"] - span * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    "rounded-rect", D["L"], D["W"], h_low, D["H"], lord_axis="y", r=3.0,
    windows=[(0.0, 0.0, D["window_l"], D["window_w"], 1.5)],
    # open arch matrix (est.): two round-ended openings through the anterior and posterior walls (normal to y) and two
    # through each lateral wall (normal to x); with the graft window they leave corner posts joined by arched bridges
    side_windows=[("y", s * D["arch_ap_c"], D["arch_h"], D["arch_ap"], D["arch_h"] / 2) for s in (-1, 1)]
                 + [("x", s * D["arch_lat_c"], D["arch_h"], D["arch_lat"], D["arch_h"] / 2) for s in (-1, 1)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice(
    "diamond",
    {"pore_um": (500, "S3 (maker claim)"), "porosity_pct": (80, "S3 (maker claim)")},
    "est.: the spiral open matrix with arched supports is not a standard cell; a diamond cell stands in for it",
)
part = Part(
    slug=SLUG, name="Camber SPIRA-C Open Matrix cervical cage SPC-1518-0709, 15 x 18 mm, 9 mm, 7 deg (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (additive manufacturing; process not named)", grade="B",
    grade_reason="width, depth, height and lordosis are one GUDID record's stated sizes (S5, structured fields); the arched openings that suggest the open matrix, the window and the teeth are estimates",
    sources=S, dims=d,
    plausible=["rounded rectangle", "central graft window", "two arched openings through each side wall, suggesting the open arch matrix", "teeth"],
    pins_down=["15 x 18 mm, 9 mm, 7 deg (S5, GUDID SPC-1518-0709)", "pore about 500 um and 80 % porosity are maker claims (S3)"],
    still_guessed=["the real spiral-arch structure (drawn as arched side openings)", "window", "whether 9 mm is the anterior height", "whether 80 % applies to the whole body"],
    min_wall=0.5, min_hole=1.0, section_axis="x",
    method="Rounded rectangle extruded and cut by a wedge; a graft window, round-ended openings through all four side walls and teeth. The lattice section is a separate coupon.",
    print_note="{fit} Print the whole cage lying on one endplate, and the lattice coupon (print/lattice-coupon.stl).",
    role="Placed from the front of the neck into the disc space (ACDF) to restore height and hold graft.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
