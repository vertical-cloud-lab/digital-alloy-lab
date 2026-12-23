"""Row-1 turbine vane of a 501F-class (SGT6-5000F) engine, the part PSM's GTOP7 upgrade prints in its own
(proprietary) nickel superalloy.

Grade C rebuild for issue 637 (E2-cooled-vane), replacing the energy catalog's grade D estimate (PR 618). The flow
path and the vane count are stated in EPRI's public report 1011622 (W501FC first-stage nozzle, 2005); the mean
section is digitized from its Fig. 2-5 CFD mesh (``digitize_section.py``) and scaled two independent ways that agree
within 3 %; the shrouds are scaled from its Fig. 1-1 and 1-2 photos by the stated span. PSM's own airfoil and
cooling are not published: its vane replaces this one in the same flow path, so the envelope is the 501FC's and the
in-wall cooling is drawn as plausible. PSM's alloy is not published either (S3 calls it proprietary; S2 names
ABD-900AM only as a candidate alloy for such parts), so the mass is an estimate at a typical density.

Run with the aerospace reference-parts repo's tools (cloned read only; ``AERO_PARTS``, default ``/tmp/aero``):

    REFPART_PYTHON=/tmp/cqenv/bin/python python3 $AERO_PARTS/_lib/runbuild.py <this folder>
    # or directly: DISPLAY=:97 /tmp/cqenv/bin/python build.py

The engine axis is X (flow +X), the vane points along +Z (radial) and Y is tangential. The solid is written with
the engine axis at Z = -R_mean (the part sits around the origin), so a scene adds R_mean back.
"""
import csv
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(os.environ.get("AERO_PARTS", "/tmp/aero")) / "_lib"))
import cadquery as cq  # noqa: E402
import refpart  # noqa: E402
import yaml  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

MATERIAL = "nickel superalloy (PSM; not public)"
DENSITY = 8.2   # g/cm3, est.: a typical gamma-prime nickel superalloy; PSM's alloy and its density are not public
refpart.DENSITY.setdefault(MATERIAL, DENSITY)

IN = 25.4
S = [
    Source("S1", "Siemens-Westinghouse W501FC First Stage Nozzle Analysis (report 1011622)", "EPRI", "2005",
           "https://restservice.epri.com/publicdownload/000000000001011622/0/Product",
           "free public download, copyrighted, cited only",
           "sec. 1: 32 single-vane segments, removable, each on an inner casing; three impingement inserts (core plugs) "
           "in three cavities, showerhead and pressure- and suction-side film cooling, trailing-edge pin fins; "
           "Table 1-1: 767 cooling holes (138 showerhead, 242 suction side, 267 pressure side, 30 trailing-edge pin-fin "
           "slots, 52 outer and 38 inner shroud); Table 2-1: stage-1 nozzle hub and tip diameters 66.61 and 79.70 in "
           "at inlet and exit; sec. 2: firing temperature 2,400 F (1,316 C), 180 MW; Fig. 1-1 and 1-2: photos of the "
           "nozzle, its shrouds, the three cavities and inserts; Fig. 2-5: CFD mesh at the mean section (digitized); "
           "Fig. 2-7: film coefficient against distance along the airfoil, -9.8 in (pressure side) to +11.8 in "
           "(suction side); sec. 1: inner fillet crack over 11.0 in (279 mm) on a part with about 150 starts"),
    Source("S2", "Options for improving performance of additively manufactured nickel-base superalloys for gas "
           "turbine applications", "EPRI, Alloyed and ORNL, ASME Turbo Expo GT2023-102648", "2023",
           "https://doi.org/10.1115/gt2023-102648", "copyrighted, cited only",
           "PSM GTOP7 row-1 AM guide vanes in two SGT6-5000F units: more than 25,000 h, planned life about 32,000 h "
           "(as cited in the energy field thread, PR 618). It does not say what the vanes are made of; it calls "
           "ABD-900AM \"a potential candidate material to further expand AM opportunities\" (accepted manuscript, "
           "OSTI 1999065)"),
    Source("S3", "Special Closed Sessions: PSM", "Combined Cycle Journal", "n.d.",
           "https://www.ccj-online.com/ccj-65/special-closed-sessions-psm/", "copyrighted, cited only",
           "PSM redesigned the first-stage vane assembly with AM cooling; validated in a commercial engine in 2018; "
           "GTOP7 includes the AM first-stage vane (as cited in PR 618); \"a proprietary nickel-based superalloy and "
           "improved coating contribute to longer life\" of the vane, and PSM \"developed its own proprietary powder "
           "alloy\""),
    Source("S4", "Energy field thread's grade D reconstruction of this part (psm-gtop7-abd900-am-row1-vane)",
           "digital-alloy-lab PR 618", "2026-12-18",
           "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/618", "MIT (this lab)",
           "the part's identity and role; its sizes (140 mm span, 115 mm chord, 16 vanes at 520 mm) are replaced here"),
]

SEC = [tuple(map(float, r)) for r in csv.reader(open(HERE / "section_mean.csv")) if r and not r[0].startswith("x")]
xs_ = [p[0] for p in SEC]
ys_ = [p[1] for p in SEC]
CH = math.hypot(*max(SEC, key=lambda p: math.hypot(*p)))

d = {
    "hub_d": Dim(66.61 * IN, "S1 Table 2-1 (stated: stage-1 nozzle hub diameter 66.61 in, inlet and exit)", "+-0.01 in"),
    "tip_d": Dim(79.70 * IN, "S1 Table 2-1 (stated: tip diameter 79.70 in, inlet and exit)", "+-0.01 in"),
    "span": Dim((79.70 - 66.61) / 2 * IN, "derived from S1 Table 2-1: (79.70 - 66.61) / 2 in", "+-0.01 in"),
    "vane_count": Dim(32, "S1 sec. 1 (stated: 32 single-vane segments)", "exact", unit="count"),
    "pitch_mean": Dim(math.pi * (66.61 + 79.70) / 2 / 32 * IN, "derived: pi x mean diameter / 32", "+-0.1 mm"),
    "chord": Dim(round(CH, 1), "S1 Fig. 2-5 mean section, scaled by the pitch and by Fig. 2-7's surface lengths "
                 "(the two scales agree within 2.7 %; digitize_section.py)", "+-4 %"),
    "axial_chord": Dim(round(max(xs_) - min(xs_), 1), "S1 Fig. 2-5, scaled as above", "+-4 %"),
    "tangential_extent": Dim(round(max(ys_) - min(ys_), 1), "S1 Fig. 2-5, scaled as above", "+-4 %"),
    "perimeter": Dim(21.6 * IN, "S1 Fig. 2-7 (read off the axis: -9.8 to +11.8 in along the airfoil)", "+-0.4 in"),
    "figure_px": Dim(3.03, "S1 Fig. 2-5 is 584 x 263 px; one pixel is about 3 mm at this scale, so outline details "
                     "smaller than that (leading-edge radius, trailing-edge thickness) are uncertain", "+-1.5",
                     note="resolution of the digitized outline"),
    "wall": Dim(3.0, "est.: airfoil wall outside the cavities (S1 Fig. 1-2 cavity photo shows walls a few mm thick)",
                "+-1"),
    "rib1_x": Dim(0.30, "S1 Fig. 1-2 (cavity 1 ends about 30 % of the axial chord, read off the photo)", "+-0.05",
                  unit="x/axial chord"),
    "rib2_x": Dim(0.58, "S1 Fig. 1-2 (cavity 2 ends about 58 % of the axial chord)", "+-0.05", unit="x/axial chord"),
    "cav3_end": Dim(0.86, "S1 Fig. 1-2 (cavity 3 tapers out about 86 % of the axial chord; pin fins aft)", "+-0.05",
                    unit="x/axial chord"),
    "rib_t": Dim(3.0, "est.: rib thickness, S1 Fig. 1-2", "+-1"),
    "platform_t": Dim(10.0, "S1 Fig. 1-1, about 0.06 of the span (scaled by the stated span)", "+-3"),
    "platform_fwd": Dim(22.0, "S1 Fig. 1-1, outer shroud overhang ahead of the leading edge (scaled by the span)", "+-8"),
    "platform_aft": Dim(12.0, "S1 Fig. 1-1, shroud overhang behind the trailing edge (scaled by the span)", "+-6"),
    "rail_h": Dim(18.0, "S1 Fig. 1-1: outer-shroud rails (hooks) about 0.11 of the span tall", "+-6"),
    "rail_w": Dim(10.0, "S1 Fig. 1-1, rail width (est. from the photo)", "+-4"),
    "foot_h": Dim(22.0, "S1 Fig. 1-1 and 1-2: inner-shroud feet about 0.13 of the span", "+-8"),
    "te_slots": Dim(30, "S1 Table 1-1 (stated: 30 pin-fin slots at the trailing edge)", "exact", unit="count"),
    "te_slot_w": Dim(1.2, "est.: slot width", "+-0.4"),
    "te_slot_h": Dim(2.6, "est.: slot height (30 slots over the span)", "+-1"),
    "channel_count": Dim(48, "plausible: AM in-wall channels replacing the impingement inserts (PSM's layout is not "
                         "published)", "unknown", unit="count"),
    "channel_dia": Dim(1.0, "plausible", "unknown"),
    "channel_depth": Dim(1.5, "plausible: channel centerline under the hot surface", "unknown"),
}

R_HUB, R_TIP = d["hub_d"].value / 2, d["tip_d"].value / 2
R_MEAN = (R_HUB + R_TIP) / 2
N = 32


def section_wire(pts):
    return cq.Workplane("XY").spline([cq.Vector(x, y, 0) for x, y in pts], periodic=True).close()


def annulus(r_in, r_out, x0=-200.0, x1=400.0):
    """Ring about the engine axis (X), r_in..r_out, axial x0..x1, as a solid."""
    outer = cq.Workplane("YZ").workplane(offset=x0).circle(r_out).extrude(x1 - x0)
    inner = cq.Workplane("YZ").workplane(offset=x0 - 1).circle(r_in).extrude(x1 - x0 + 2)
    return outer.cut(inner)


def _platform_slope(margin=8.0):
    """Least slant of the shroud sides (dy/dx) that keeps the airfoil inside one hub pitch with ``margin`` mm each
    side: real shrouds tile the ring with sides angled across the stagger; straight axial sides would cut the airfoil
    (its tangential extent, 211 mm, is more than the 166 mm hub pitch)."""
    te = max(SEC, key=lambda p: math.hypot(*p))
    pitch = 2 * math.pi * R_HUB / N
    best = None
    for i in range(121):
        m = te[1] / te[0] * i / 120
        yv = [y - m * x for x, y in SEC]
        spread = max(yv) - min(yv)
        if best is None or spread < best[1]:
            best = (m, spread)
        if spread <= pitch - 2 * margin:
            return m
    return best[0]


PLATFORM_SLOPE = _platform_slope()


def platform_prism(r, z0, z1):
    """Parallelogram outline in X-Y (sides along the stagger line, one pitch apart at radius r), extruded along Z."""
    pitch = 2 * math.pi * r / N
    x0 = min(xs_) - d["platform_fwd"].value
    x1 = max(xs_) + d["platform_aft"].value
    slope = PLATFORM_SLOPE
    yv = [y - slope * x for x, y in SEC]
    yc = 0.5 * (max(yv) + min(yv))      # the airfoil sits in the middle of the band
    pts = [(x0, yc + slope * x0 - pitch / 2), (x1, yc + slope * x1 - pitch / 2),
           (x1, yc + slope * x1 + pitch / 2), (x0, yc + slope * x0 + pitch / 2)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def build():
    tp = d["platform_t"].value
    zr0, zr1 = R_HUB - tp - 40, R_TIP + tp + 40
    # airfoil: the mean section stacked radially (prismatic, as S1 Fig. 1-1 shows), trimmed to the flow path
    foil = section_wire(SEC).extrude(zr1 - zr0).translate((0, 0, zr0))
    foil = foil.intersect(annulus(R_HUB - 2, R_TIP + 2))
    inner = platform_prism(R_HUB, zr0, zr1).intersect(annulus(R_HUB - tp, R_HUB))
    outer = platform_prism(R_TIP, zr0, zr1).intersect(annulus(R_TIP, R_TIP + tp))
    vane = foil.union(inner).union(outer)
    # outer-shroud rails (hooks) fore and aft, inner-shroud foot, all ring sectors under the platforms
    x0, x1 = min(xs_), max(xs_)
    rh, rw = d["rail_h"].value, d["rail_w"].value
    for xa in (x0 - d["platform_fwd"].value + 2, x1 + d["platform_aft"].value - 2 - rw):
        rail = platform_prism(R_TIP, zr0, zr1).intersect(annulus(R_TIP + tp - 1, R_TIP + tp + rh, xa, xa + rw))
        vane = vane.union(rail)
    xm = x0 + 0.45 * (x1 - x0)
    foot = platform_prism(R_HUB, zr0, zr1).intersect(annulus(R_HUB - tp - d["foot_h"].value, R_HUB - tp + 1,
                                                              xm - 6, xm + 6))
    vane = vane.union(foot)
    # three cavities (S1 Fig. 1-2): the section offset inward by the wall, split by two ribs, open at the outer
    # shroud (where the cast part takes its inserts), closed by a floor at the inner shroud
    w = d["wall"].value
    cav_sec = section_wire(SEC).offset2D(-w, "intersection")
    ax = x1 - x0
    bounds = [(x0 - 5, x0 + d["rib1_x"].value * ax - d["rib_t"].value / 2),
              (x0 + d["rib1_x"].value * ax + d["rib_t"].value / 2, x0 + d["rib2_x"].value * ax - d["rib_t"].value / 2),
              (x0 + d["rib2_x"].value * ax + d["rib_t"].value / 2, x0 + d["cav3_end"].value * ax)]
    zc0, zc1 = R_HUB - tp + 3, R_TIP + tp + 30
    cav_all = cav_sec.extrude(zc1 - zc0).translate((0, 0, zc0))
    for a, b in bounds:
        slab = cq.Workplane("XY").box(b - a, 600, zc1 - zc0, centered=(False, True, False)).translate((a, 0, zc0))
        vane = vane.cut(cav_all.intersect(slab))
    # 48 radial in-wall channels at 1.5 mm depth, round the profile ahead of the trailing-edge region (plausible)
    depth, dia, nch = d["channel_depth"].value, d["channel_dia"].value, int(d["channel_count"].value)
    ring = section_wire(SEC).offset2D(-depth, "intersection").val()
    xcut = x0 + 0.80 * ax
    cand = [ring.positionAt(t / 2000) for t in range(2000)]
    cand = [p for p in cand if p.x <= xcut]
    chans = None
    for i in range(nch):
        p = cand[int((i + 0.5) * len(cand) / nch)]
        c = cq.Workplane("XY").workplane(offset=R_HUB - tp + 4).center(p.x, p.y).circle(dia / 2).extrude(
            R_TIP - R_HUB + 2 * tp - 8)
        chans = c if chans is None else chans.union(c)
    if chans is not None:
        vane = vane.cut(chans)
    # 30 trailing-edge pin-fin slots (S1 Table 1-1), along the exit direction from cavity 3 through the edge
    te = max(SEC, key=lambda p: math.hypot(*p))
    tail = [p for p in SEC if p[0] > x0 + 0.86 * ax]
    ang = math.atan2(te[1] - sum(p[1] for p in tail) / len(tail), te[0] - sum(p[0] for p in tail) / len(tail))
    sx = x0 + 0.84 * ax
    sy = sum(p[1] for p in tail) / len(tail) - math.tan(ang) * (sum(p[0] for p in tail) / len(tail) - sx)
    span = R_TIP - R_HUB
    ns = int(d["te_slots"].value)
    slen = math.hypot(te[0] - sx, te[1] - sy) + 15
    for i in range(ns):
        z = R_HUB + span * (i + 1) / (ns + 1)
        slot = (cq.Workplane("XY").box(slen, d["te_slot_w"].value, d["te_slot_h"].value, centered=(False, True, True))
                .rotate((0, 0, 0), (0, 0, 1), math.degrees(ang)).translate((sx, sy, z)))
        vane = vane.cut(slot)
    return vane.translate((0, 0, -R_MEAN))


part = Part(
    slug="psm-gtop7-row1-vane",
    name="Row-1 turbine vane, 501F class (SGT6-5000F), the part PSM's GTOP7 prints in its own (proprietary) nickel "
         "superalloy",
    catalog_id="psm-gtop7-row1-vane",
    material=MATERIAL,
    process="Powder bed fusion (PSM's route not stated; LPBF assumed, as in S2's study)",
    grade="C",
    grade_reason=("the flow path (hub and tip diameters 66.61 and 79.70 in) and the count (32 single-vane segments) "
                  "are stated in EPRI 1011622 (S1); the mean section is digitized from its Fig. 2-5 and scaled two "
                  "independent ways (the pitch, and Fig. 2-7's surface lengths), which agree within 2.7 %; shrouds, "
                  "rails and cavities are scaled from its Fig. 1-1 and 1-2 photos by the stated span. This is the "
                  "501FC row-1 vane that PSM's AM vane replaces in the same flow path; PSM's own airfoil, segmentation "
                  "and in-wall cooling are not published, so the cooling is drawn as plausible."),
    sources=S,
    dims=d,
    plausible=["48 radial in-wall channels of 1.0 mm at 1.5 mm depth in place of the cast part's impingement inserts "
               "(PSM's layout is not published)",
               "the 767 film-cooling and showerhead holes are not drawn",
               "a prismatic airfoil: the mean section stacked radially with no lean or bow",
               "parallelogram shrouds with sides along the stagger line (the real ones follow the neighbors' "
               "mate faces), rails and a foot as plain ring sectors",
               "a single-vane segment, as the OEM's 501FC (PSM's modular assembly may differ)"],
    pins_down=["32 vanes on a 66.61 in hub and 79.70 in tip diameter, cylindrical at both ends of the row (S1)",
               "a 166.2 mm span and a 182.4 mm pitch at the mean diameter (derived from S1)",
               f"a {CH:.0f} mm chord and 142 mm axial chord at the mean section (S1 Fig. 2-5 and 2-7)",
               "three internal cavities, 30 trailing-edge pin-fin slots, 767 cooling holes in the cast design (S1)",
               "PSM's GTOP7 row-1 vane is printed in PSM's own proprietary nickel superalloy (S3) and has run more "
               "than 25,000 h in SGT6-5000F units (S2)"],
    still_guessed=["PSM's airfoil (taken as the OEM's), its segmentation and its cooling",
                   "the hub and tip sections (the mean section is used for both)",
                   "wall, rib, shroud and rail thicknesses (scaled from photos, +-30 %)",
                   f"the alloy: PSM's is proprietary (S3), so the mass is estimated at {DENSITY} g/cm3, a typical "
                   "gamma-prime superalloy; S2 names ABD-900AM only as a candidate alloy for such parts"],
    min_wall=1.0,
    min_hole=1.0,
    section_axis="z",
    method="""
1. EPRI 1011622 (S1), a free public report on the W501FC's stage-1 nozzle, states the flow path (Table 2-1: hub and
   tip diameters 66.61 and 79.70 in at inlet and exit) and the count (32 single-vane segments). The span is
   166.2 mm, the mean diameter 1,858 mm and the pitch there 182.4 mm.
2. The mean section is the hole in Fig. 2-5's C-grid (`../digitize_section.py`). Its scale comes from the grid's
   periodic width at the inlet (one pitch: 8.49 px/in) and from Fig. 2-7's surface lengths (9.8 in pressure side,
   11.8 in suction side: 8.27 px/in). The two agree within 2.7 %; the mean of the two is used. The chord is
   247 mm, the axial chord 142 mm and the stagger 57 degrees.
3. The section is stacked radially between the hub and tip cylinders. Shrouds, rails, the foot, three cavities and
   two ribs are scaled from S1's Fig. 1-1 and 1-2 photos by the stated span. 30 trailing-edge slots (S1 Table 1-1)
   run from cavity 3 through the edge. 48 radial in-wall channels stand in for PSM's unpublished AM cooling.
4. The energy field thread's grade D model (S4) had 16 vanes at 520 mm, a 140 mm span and a 115 mm chord; the
   stated flow path makes the vane larger: twice the count, a 929 mm mean radius, a 166 mm span and a 247 mm chord.
""",
    print_note="""
At 247 mm chord the vane no longer fits FT-1 even as a full-size slice (the T3 plate's usable length is 108 mm).
Print a full-size trailing-edge coupon instead: the aft 100 mm of the section, 11 mm of span, with the slots and
the last cavity, on the T3 plate, slots vertical so they can be cleared of powder. FT-1's powders are AlSi10Mg and
316L, so it prints the coupon's geometry in 316L as a check; the superalloy coupons come from a partner's machine,
as thread 3 plans (issue 638).
""",
    section_suggestion="the aft 100 mm of the section (cavity 3, the pin-fin slots, the trailing edge), 11 mm of span, "
                       "full size on the T3 plate, in 316L as a geometry check",
    role=("First-stage turbine vane (nozzle) of a 501F-class heavy-duty gas turbine: 32 of them turn the 1,316 C gas "
          "leaving the combustor's transition ducts onto the first rotor. PSM's GTOP7 upgrade replaces them with "
          "vanes printed in its own (proprietary) nickel superalloy (S2, S3)."),
    view=(1, -1, 0.7),
)


def mass_estimate(rec):
    """PSM's alloy is not public: state the mass as an estimate at a typical density, not a handbook value."""
    g = rec["model"]["mass_g_in_original_material"]
    est = f"about {g / 1000:.1f} kg at {DENSITY} g/cm3, a typical gamma-prime superalloy (est.)"
    md = HERE / "RECONSTRUCTION.md"
    old = f"{g} g in {MATERIAL} by handbook density"
    text = md.read_text()
    assert old in text, old
    md.write_text(text.replace(old, est))
    rec["model"]["mass_note"] = est
    (HERE / "part.yaml").write_text(yaml.safe_dump(rec, sort_keys=False, allow_unicode=True, width=110))


if __name__ == "__main__":
    mass_estimate(finish(part, build(), HERE))
