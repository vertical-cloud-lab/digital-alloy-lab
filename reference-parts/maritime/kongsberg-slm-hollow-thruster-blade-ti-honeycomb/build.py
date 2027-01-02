"""Hollow thruster blade with a titanium internal honeycomb, laser powder bed fusion, Kongsberg Maritime (DNV article on
additive manufacturing in the maritime mainstream, 2022). Grade D: the source says only that the blade is hollow, lighter,
has an internal honeycomb structure in titanium and is made by selective laser melting; no dimensions or image of the
blade are published. The blade is a Ka-type thruster blade on a bolted palm (as of a controllable-pitch thruster
propeller), with a 5 mm LPBF skin and a hexagonal honeycomb core, labeled plausible. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish, volume_mm3  # noqa: E402

# ---- hollow blade helpers (local to this part) ----
from marine_shapes import _section_wire, _interp, B_SERIES_CHORD, KA_TYPE_CHORD, blade_loft  # noqa: E402


def cavity_loft(D, Z, r0, r1, wall_fn, edge_fn, pitch_ratio, bar, skew_deg, t_root, t_tip, chord="b-series", rake_deg=0.0, r_hub=0.0):
    """Internal cavity of a blade made by blade_loft(D, Z, ...): same stations, sections inset by wall_fn(s) on the face
    and back and by edge_fn(s) at the leading and trailing edges; planar caps at r0 and r1 (radii, mm)."""
    R = D / 2.0
    P = pitch_ratio * D
    table = KA_TYPE_CHORD if chord == "ka" else B_SERIES_CHORD
    stations = [r0 / R] + [x for x in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95) if r0 / R + 0.04 < x < r1 / R - 0.04] + [r1 / R]
    wires = []
    for i, s in enumerate(stations):
        r = s * R
        k = _interp(table, max(s, 0.2))
        c = max(k * D * bar / Z, 0.22 * 2.187 * D * bar / Z)
        frac = (max(s, 0.2) - 0.2) / 0.8
        t = t_root + (t_tip - t_root) * frac
        phi = math.atan2(P, 2 * math.pi * r)
        skew = math.radians(skew_deg) * frac ** 2
        y_shift = r * skew
        x_shift = -math.tan(math.radians(rake_deg)) * (r - r_hub)
        w, e = wall_fn(s), edge_fn(s)
        t2 = max(t - 2 * w, 0.1 * t)
        w = (t - t2) / 2
        c2 = c - 2 * e
        xs = x_shift + w * math.cos(phi)
        ys = y_shift - w * math.sin(phi)
        planar = i in (0, len(stations) - 1)
        wires.append(_section_wire(r, c2, t2, phi, ys, xs, wrap=not planar, z_plane=None))
    return cq.Solid.makeLoft(wires, False)

S = [
    Source("S1", "Additive manufacturing enters the maritime mainstream", "DNV", "2022-03-24",
           "https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/", "copyrighted, cited only",
           "Kongsberg Maritime: a hollow thruster blade with an internal titanium honeycomb made by selective laser melting, lighter than a solid one; no dimensions"),
]
d = {
    "D": Dim(1400.0, "est.: propeller of a mid-size azimuth thruster (S1 gives no size)", "+-40 %"),
    "blades": Dim(4, "est.: four-blade thruster propeller", "+-1", unit="count"),
    "hub_d": Dim(280.0, "est.: hub of a CPP thruster, 0.2 of the diameter", "+-20 %"),
    "palm_d": Dim(200.0, "est.: blade palm diameter", "+-25 %"),
    "palm_t": Dim(30.0, "est.: palm thickness", "+-10 mm"),
    "bolts": Dim(6, "est.: bolts on the palm", "+-2", unit="count"),
    "bolt_d": Dim(22.0, "est.: M20 clearance", "+-2 mm"),
    "pitch_ratio": Dim(1.1, "est.: thruster propeller P/D", "+-0.2"),
    "bar": Dim(0.6, "est.: expanded area ratio of a Ka-type thruster blade", "+-0.15"),
    "skew": Dim(0.0, "est.: unskewed thruster blade", "+-10", unit="deg"),
    "skin": Dim(5.0, "est.: LPBF skin thickness on each face (plausible: a few millimeters for a printed Ti shell)", "+-2 mm"),
    "cell": Dim(22.0, "est.: honeycomb cell, flat to flat", "+-6 mm"),
    "cell_wall": Dim(1.2, "est.: honeycomb wall thickness, about the LPBF minimum", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
D, Z = v("D"), int(d["blades"].value)
R = D / 2
rh = v("hub_d") / 2
palm_t = v("palm_t")
r_root = rh + palm_t * 0.5
t_root, t_tip = 0.045 * D, 0.006 * D
palm = cq.Workplane("XY").workplane(offset=rh).circle(v("palm_d") / 2).extrude(palm_t)
nb = int(d["bolts"].value)
bcirc = v("palm_d") * 0.8
pts = [(bcirc / 2 * math.cos(2 * math.pi * (i + 0.5) / nb), bcirc / 2 * math.sin(2 * math.pi * (i + 0.5) / nb)) for i in range(nb)]
palm = palm.cut(cq.Workplane("XY").workplane(offset=rh - 1).pushPoints(pts).circle(v("bolt_d") / 2).extrude(palm_t + 2))
blade = cq.Workplane("XY").add(blade_loft(D, Z, r_root, v("pitch_ratio"), v("bar"), v("skew"), 0.0, t_root, t_tip, chord="ka", r_hub=rh))
skin = v("skin")
cav = cavity_loft(D, Z, rh + palm_t + 0.12 * R, 0.9 * R, lambda s: skin, lambda s: 2.2 * skin + 0.02 * D,
                  v("pitch_ratio"), v("bar"), v("skew"), t_root, t_tip, chord="ka", r_hub=rh)
cavw = cq.Workplane("XY").add(cav)
# plausible honeycomb: hexagonal cells running along the span, cell walls 1.2 mm, clipped to the cavity
cb = cav.BoundingBox()
cell, cw = v("cell"), v("cell_wall")
dia = (cell + cw) * 2 / math.sqrt(3)  # circumscribed diameter of the pocket hexagon (flat to flat = cell)
dx, dy = cell + cw, (cell + cw) * math.sqrt(3) / 2
pockets = []
j = 0
y = cb.ymin - dy
while y < cb.ymax + dy:
    x = cb.xmin - dx + (dx / 2 if j % 2 else 0.0)
    while x < cb.xmax + dx:
        pockets.append((x, y))
        x += dx
    y += dy
    j += 1
slab = cq.Workplane("XY").workplane(offset=cb.zmin - 1).center((cb.xmin + cb.xmax) / 2, (cb.ymin + cb.ymax) / 2).rect(cb.xlen + 4 * dx, cb.ylen + 4 * dy).extrude(cb.zlen + 2)
hexp = cq.Workplane("XY").workplane(offset=cb.zmin - 2).pushPoints(pockets).polygon(6, (cell) * 2 / math.sqrt(3) - 0.0).extrude(cb.zlen + 4)
honey = slab.cut(hexp).intersect(cavw)
shell = blade.cut(cavw)
body = shell.union(honey).union(palm)
SHAPE = cq.Workplane("XY").add(body.val())
V_cav = volume_mm3(cav) / 1e3
V_honey = volume_mm3(honey) / 1e3

part = Part(
    slug="kongsberg-slm-hollow-thruster-blade-ti-honeycomb", sources=S, dims=d,
    name="Hollow thruster blade with an internal titanium honeycomb, laser powder bed fusion (Kongsberg Maritime)",
    catalog_id="kongsberg-slm-hollow-thruster-blade-ti-honeycomb",
    material="Ti-6Al-4V",
    process="LPBF (selective laser melting), titanium",
    grade="D",
    grade_reason="S1 says a hollow thruster blade with an internal titanium honeycomb made by selective laser melting, lighter than solid; "
                 "it gives no dimensions or image, so the blade (a Ka-type form on a bolted palm), the skin and the honeycomb are plausible.",
    plausible=["blade outline, size, pitch, palm and bolt circle", "5 mm skin, 22 mm hex cells with 1.2 mm walls running along the span",
               "Ti-6Al-4V as the alloy (S1: titanium)"],
    pins_down=["a hollow thruster blade (S1)", "an internal honeycomb structure in titanium (S1)", "made by selective laser melting, lighter than a solid blade (S1)"],
    still_guessed=["everything about size and shape", "honeycomb cell type, size and orientation", "skin thickness and the powder-removal openings"],
    min_wall=1.2, min_hole=15.0,
    section_axis="x", section_at=None, view=(1.0, -1.0, 0.6),
    role="Blade of a thruster propeller; the hollow honeycomb core cuts the mass of a titanium blade while keeping its stiffness (S1).",
    method=f"blade_loft (Ka-type chord) from the shared library for the outer surface on a bolted palm; an internal cavity lofted through the same sections, inset by the 5 mm "
           f"skin on each face and about 11 mm plus 2 percent of D at the edges, filled with a plausible hexagonal honeycomb (22 mm cells, 1.2 mm walls, spanwise). Cavity volume {V_cav:.0f} cm3, honeycomb solid {V_honey:.0f} cm3.",
    section_suggestion="a full-size 11 mm slice across the blade (a 5 mm skin, honeycomb of 22 mm cells; about 100 x 40 mm) fits T3 and tests the 1.2 mm honeycomb walls",
    print_note="The blade is about 540 mm long; it does not fit FT-1. A full-size 11 mm-thick slice of the skin and honeycomb at mid-span fits T3 and tests whether 1.2 mm hex walls "
               "and a 5 mm skin print in Ti-6Al-4V on the lab's machine. Powder removal needs openings (not drawn).",
    notes="All geometry is an assumption of the stated features; the source says only that the blade is hollow with an internal titanium honeycomb. The cavity is drawn closed.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.25, angtol=0.3)
