"""Gear set for the boiler fuel supply pump of the tanker Polar Endeavour (ConocoPhillips Polar Tankers, ABS,
Sembcorp Marine; printed by 3D Metalforge), ABS-approved after six months in service (2021). Grade D: ABS's photo
shows the two printed gear-shafts of an external gear pump (tooth count, face width, shaft and stub proportions),
but nothing in it has a known size; the 60 mm gear is a typical boiler fuel pump size. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "ABS Approves 3D Printed Spare Parts After Successful Testing on an Oil Tanker", "ABS (American Bureau of Shipping)",
           "2021-11-24", "https://pressreleases.eagle.org/news/abs-approves-3d-printed-spare-parts-after-successful-testing-on-an-oil-tanker",
           "copyrighted, cited only", "the gear set and gear shaft for the boiler fuel supply pump; six months in service, crew "
           "inspection, remote ABS survey"),
    Source("S2", "3D printed marine parts validated after successful tests on board Endeavour oil tanker", "3D Printing Industry",
           "2021-11-28", "https://3dprintingindustry.com/news/3d-printed-marine-parts-validated-after-successful-tests-on-board-endeavour-oil-tanker-200328/",
           "copyrighted, cited only", "3D Metalforge and Sembcorp Marine; validated in good working condition"),
    Source("S3", "3D Printed Parts Installed on Oil Tanker", "MarineLink", "2021-02-16",
           "https://www.marinelink.com/news/3d-printed-parts-installed-on-oil-tanker-485345", "copyrighted, cited only",
           "ABS image of the four printed parts; panel 'Gear Set with Shaft for Centrifugal Pump': two spur gear-shafts, one "
           "with a short shaft and one with a long shaft (all proportions here)"),
    Source("S4", "Polar Tankers trials 3D-printed pump parts on tanker", "The Maritime Executive", "2021-02-16",
           "https://maritime-executive.com/article/polar-tankers-trials-3d-printed-pump-parts-on-tanker", "copyrighted, cited only",
           "same ABS image (gear set and ejector nozzle); the shop's print materials: stainless steel, maraging steel, bronze, Inconel"),
]
d = {
    "da": Dim(60.0, "est.: tip diameter of a boiler fuel-oil gear pump's gears (a few m3/h); nothing in S3's photo has a known size", "+-30 %"),
    "z": Dim(12, "S3 photo: about seven tooth ridges across the visible half of each gear", "+-2", unit="teeth"),
    "m": Dim(4.0, "est.: module that gives the 60 mm tip with 12 teeth and +0.5 profile shift (long-addendum pump gear)", "+-1 mm"),
    "x": Dim(0.5, "est.: profile shift, usual for low-tooth-count pump gears", "+-0.2", unit=""),
    "b": Dim(55.0, "S3 photo: face width about 0.91 of the tip diameter (105 px against 115 px)", "+-15 %"),
    "ds": Dim(24.0, "S3 photo: shaft about 0.39 of the tip diameter (45 px against 115 px)", "+-15 %"),
    "L_idler": Dim(126.0, "S3 photo: short gear-shaft about 2.1 tip diameters long (242 px), stubs about 67-70 px each", "+-15 %"),
    "L_drive": Dim(240.0, "S3 photo: long gear-shaft about 4.0 tip diameters long (560 px at 1.22x nearer the camera)", "+-15 %"),
    "stub": Dim(35.0, "S3 photo: shaft stubs beside the gears about 0.6 tip diameters", "+-8 mm"),
    "d_end": Dim(22.0, "S3 photo: a shoulder on the long shaft about one tip diameter from the gear; est. 2 mm smaller beyond it", "+-2 mm"),
    "key_w": Dim(8.0, "standard: DIN 6885 key for a 22 mm shaft (8 x 7, shaft groove 4 mm)", "+-1 mm"),
}
v = lambda k: float(d[k].value)
m, z, x, alpha = v("m"), int(v("z")), v("x"), math.radians(20.0)


def inv(a):
    return math.tan(a) - a


def gear_profile(m, z, x, alpha, n=7):
    """Involute spur-gear outline (list of (y, z) points) with profile shift x and a radial flank below the base circle."""
    rp = m * z / 2
    rb, ra, rf = rp * math.cos(alpha), rp + m * (1 + x), rp - m * (1.25 - x)
    s = m * (math.pi / 2 + 2 * x * math.tan(alpha))
    psi = lambda r: s / (2 * rp) + inv(alpha) - inv(math.acos(min(rb / r, 1.0)))
    r0 = max(rb, rf)
    rs = [r0 + (ra - r0) * i / (n - 1) for i in range(n)]
    pts = []
    for k in range(z):
        c = 2 * math.pi * k / z
        flank = ([(rf, c - psi(r0))] if rf < rb else []) + [(r, c - psi(r)) for r in rs]
        other = [(r, c + psi(r)) for r in reversed(rs)] + ([(rf, c + psi(r0))] if rf < rb else [])
        pts += flank + other
    return [(r * math.cos(a), r * math.sin(a)) for r, a in pts]


def gear_shaft(L, stub_left, ds, b, d_end=None, shoulder=None, key=None):
    """Gear-shaft on the X axis: shaft from x = 0 to L, gear of face b starting at stub_left."""
    prof = gear_profile(m, z, x, alpha)
    g = cq.Workplane("YZ").workplane(offset=stub_left).polyline(prof).close().extrude(b)
    sh = cq.Workplane("YZ").circle(ds / 2).extrude(L if not shoulder else shoulder)
    out = g.union(sh)
    if shoulder:
        out = out.union(cq.Workplane("YZ").workplane(offset=shoulder).circle(d_end / 2).extrude(L - shoulder))
        if key:
            kl, kw, kt = key
            out = out.cut(cq.Workplane("XY").box(kl, kw, 2 * kt).translate((L - 6 - kl / 2, 0, d_end / 2)))
    return out


rp = m * z / 2
# working pressure angle and center distance for two equal gears with profile shift x each
inv_w = 2 * math.tan(alpha) * (2 * x) / (2 * z) + inv(alpha)
lo, hi = alpha, math.radians(45)
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if inv(mid) < inv_w else (lo, mid)
a_center = 2 * rp * math.cos(alpha) / math.cos(lo)
drive = gear_shaft(v("L_drive"), v("stub"), v("ds"), v("b"), d_end=v("d_end"), shoulder=v("stub") + v("b") + 60.0,
                   key=(40.0, v("key_w"), 4.0))
idler = (gear_shaft(v("L_idler"), v("stub"), v("ds"), v("b")).rotate((0, 0, 0), (1, 0, 0), 180.0 / z)
         .translate((0, 0, a_center)))
SHAPE = cq.Workplane("XY").add(cq.Compound.makeCompound([drive.val(), idler.val()]))

part = Part(
    slug="abs-polar-endeavour-boiler-fuel-pump-gear-set", sources=S, dims=d,
    name="Printed gear set (drive and idler gear-shafts) for the boiler fuel supply pump of the tanker Polar Endeavour (3D Metalforge, Sembcorp Marine, ABS)",
    catalog_id="abs-polar-endeavour-boiler-fuel-pump-gear-set",
    material="17-4PH",
    process="metal AM (process not stated; 3D Metalforge runs LPBF and DED), machined",
    grade="D",
    grade_reason="S3's photo fixes the layout and proportions (two 12-tooth spur gear-shafts, face width, shafts, stubs), but no "
                 "dimension is published and nothing in the photo has a known size; the 60 mm gear is an estimate.",
    plausible=["17-4PH as the alloy (not disclosed; S4 lists stainless steel, maraging steel, bronze and Inconel)",
               "tip diameter 60 mm (scales every length)", "module 4 with +0.5 profile shift, 20 deg involute teeth",
               "keyway on the drive end"],
    pins_down=["an external gear pump's pair: a drive gear on a long shaft and an idler gear on a short shaft, about 12 teeth each, "
               "face width about 0.9 of the tip diameter (S3 photo)", "ABS approval after six months in service on Polar Endeavour, 2021 (S1)"],
    still_guessed=["absolute size, module and tooth form", "shaft ends, keyway and shoulder details", "alloy and process"],
    min_wall=1.1, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.8, -1.0, 0.6),
    role="The meshing gear pair of the boiler fuel oil supply pump on a Suezmax tanker; one of the three spares printed for ABS's "
         "shipboard trial (S1).",
    method="Each gear is an involute spur-gear outline (12 teeth, module 4, 20 deg pressure angle, +0.5 profile shift) extruded "
           "over the face width, with integral shafts. The two gear-shafts are placed at the working center distance for the shifted "
           "pair (51.4 mm) and turned half a tooth so they mesh, as two solids. Proportions are from S3's photo of the parts: on the "
           "short gear-shaft the tip diameter is about 115 px, the face width about 105 px, the shaft about 45 px and the length "
           "about 242 px; the long gear-shaft, about 1.22x nearer the camera, is about 560 px long with a shoulder about one tip "
           "diameter beyond the gear. The photo has no known size, so the 60 mm tip diameter is a typical boiler fuel pump gear.",
    section_suggestion="a full-size 11 mm slice across one gear (60 mm tip circle, teeth and shaft) fits the T3 plate; the whole gear "
                       "set at 0.2x fits T3",
    print_note="The pair is about 240 mm long, so FT-1 prints it whole only at about 0.2x. A full-size 11 mm slice across one gear fits "
               "T3 and tests involute teeth with a 1 mm tip land in the chosen steel.",
    notes="The catalog has a separate row for the gear shaft (`abs-polar-endeavour-boiler-fuel-pump-gear-shaft`): it is the long drive "
          "gear-shaft of this pair, built alone with the same dimensions. Some sources call the pump centrifugal (S3, S4); the photo "
          "shows gear-pump gears.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
