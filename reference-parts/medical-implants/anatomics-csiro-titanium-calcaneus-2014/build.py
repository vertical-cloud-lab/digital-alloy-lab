"""Anatomics / CSIRO titanium calcaneus (2014, EBM Ti-6Al-4V on an Arcam A1, custom-made device in Australia).
Reconstruction for issue 579 (grade D): a one-off patient-specific heel bone with no published dimensions; a generic adult
calcaneus (est. 80 x 42 x 44 mm from published adult anatomy ranges) is drawn: a rounded posterior tuberosity (where the
Achilles tendon inserts), a gently curved underside that rises from the heel to the anterior tubercle, the convex
posterior talar facet on top, the sustentaculum tali shelf on the medial side, a concave seat for the talar head over the
middle and anterior facets, the sulcus calcanei between them, and the anterior process ending in a concave face for the
cuboid. The porous regions, suture holes and internal structure the case report describes are not modeled.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={"S1": "case report: Ti-6Al-4V powder, EBM on an Arcam A1, custom calcaneus",
                                                "S2": "supporting"})
d = {
    "L": Dim(80.0, "est.: adult calcaneus length 70-85 mm in published adult anatomy (not in the sources; patient "
                   "specific)", "+-8"),
    "W": Dim(42.0, "est.: width across the sustentaculum tali, about 38-45 mm in adults", "+-5"),
    "H": Dim(44.0, "est.: height from the plantar tuberosity to the top of the posterior facet, about 40-48 mm",
             "+-5"),
    "tub_h": Dim(30.0, "est.: height of the posterior tuberosity in the raw model, before scaling to H; its top sits "
                       "below the posterior facet", "+-5"),
    "sust_out": Dim(10.0, "est.: medial overhang of the sustentaculum tali beyond the body (raw model; adult "
                          "shelf about 10-12 mm)", "+-3"),
    "boehler": Dim(30.0, "est.: Boehler's angle of the upper outline (normal adult range 20-40 deg)", "+-8",
                   unit="deg"),
    "cuboid_r": Dim(30.0, "est.: radius of the concave cuboid face", "+-10"),
}
D = {k: float(v.value) for k, v in d.items()}


def ellipsoid(c, r, rz_deg=0.0):
    """Tri-axial ellipsoid with semi-axes r, turned about z, centered at c."""
    s = cq.Workplane("XY").sphere(1.0).val().transformGeometry(
        cq.Matrix([[r[0], 0, 0, 0], [0, r[1], 0, 0], [0, 0, r[2], 0]]))
    w = cq.Workplane("XY").add(s)
    if rz_deg:
        w = w.rotate((0, 0, 0), (0, 0, 1), rz_deg)
    return w.translate(c)


def tight_size(shape):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, b, False, False)
    x0, y0, z0, x1, y1, z1 = b.Get()
    return (x1 - x0, y1 - y0, z1 - z0)


def calcaneus(tub_h, sust_out, cuboid_r):
    """Generic right calcaneus, raw about 80 x 40 x 40 mm: x from the heel (0) forward, y medial (+y), z up. The main
    mass is a smooth loft of elliptical sections from the tuberosity to the anterior process, closed by ellipsoid caps
    (so neither end is flat); the facets and the sustentaculum are added or cut on it."""
    # (x, half-width, half-height, z center, y center): the plantar outline rises from the heel to the front
    # the section at x = 38 is the tallest: its top is the convex posterior talar facet, the high point of the bone
    secs = [(8, 13.5, tub_h / 2, -6, 0), (20, 15, 16, -4, 0), (38, 14.5, 18.5, 1.5, -1), (50, 13.5, 13.5, 0.5, -1),
            (60, 12.5, 11.5, 2, -2), (72, 11, 10.5, 3, -2)]
    w = None
    for i, (x, ry, rz, zc, yc) in enumerate(secs):
        if w is None:
            w = cq.Workplane("YZ").workplane(offset=x).center(yc, zc).ellipse(ry, rz)
        else:
            px, _, _, pzc, pyc = secs[i - 1]
            w = w.workplane(offset=x - px).center(yc - pyc, zc - pzc).ellipse(ry, rz)
    c = w.loft(combine=True)
    x0, ry0, rz0, zc0, yc0 = secs[0]
    x1, ry1, rz1, zc1, yc1 = secs[-1]
    # caps 3 % larger than the end sections and set 2 mm inside them, so no face of the loft's ends is left flat
    c = c.union(ellipsoid((x0 + 2, yc0, zc0), (10, ry0 * 1.03, rz0 * 1.03)))  # rounded posterior tuberosity (heel)
    c = c.union(ellipsoid((x1 - 2, yc1, zc1), (10, ry1 * 1.03, rz1 * 1.03)))  # anterior process, closed in front
    c = c.union(ellipsoid((50, 13.5 + sust_out - 9.5, 6.5), (9, 9.5, 5)))  # sustentaculum tali, medial shelf
    # concave face for the cuboid at the front
    c = c.cut(cq.Workplane("XY").sphere(cuboid_r).translate((77 + cuboid_r, yc1, zc1)))
    # concave seat for the talar head over the anterior and middle facets
    # (the low ground between this seat and the posterior facet is the sulcus calcanei, the floor of the sinus tarsi)
    c = c.cut(cq.Workplane("XY").sphere(12).translate((60, 4, 11 + 12)))
    return c


raw = calcaneus(D["tub_h"], D["sust_out"], D["cuboid_r"])
lx, ly, lz = tight_size(raw.val())
s = raw.val().transformGeometry(cq.Matrix([[D["L"] / lx, 0, 0, 0], [0, D["W"] / ly, 0, 0], [0, 0, D["H"] / lz, 0]]))
shape = cq.Workplane("XY").add(s)
part = Part(
    slug=SLUG, name="Anatomics / CSIRO titanium calcaneus, 2014 (generic adult heel-bone shape, EBM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="EBM (Arcam A1)", grade="D",
    grade_reason="the sources give no dimensions (patient specific); the envelope is a typical adult calcaneus and the "
                 "shape a plausible one",
    sources=S, dims=d,
    plausible=["generic calcaneus shape: rounded posterior tuberosity, curved underside rising forward, convex "
               "posterior facet, sustentaculum tali shelf, concave seat over the middle and anterior facets, sulcus, "
               "concave cuboid face"],
    pins_down=["Ti-6Al-4V powder, electron beam melting on an Arcam A1 (S1)"],
    still_guessed=["all dimensions and the shape; the porous regions, suture holes and internal structure are not "
                   "modeled"],
    min_wall=3.0, min_hole=None, section_axis="y",
    method="A smooth loft of six elliptical sections from the tuberosity to the anterior process (the tallest one "
           "carries the convex posterior facet), closed by ellipsoid caps at the heel and the front; an ellipsoid for "
           "the sustentaculum tali; sphere cuts for the concave cuboid face and the seat of the talar head (anterior "
           "and middle facets), with the sulcus calcanei as the low ground between seat and facet; then scaled to "
           "80 x 42 x 44 mm.",
    print_note="About 80 x 42 x 44 mm, too tall for FT-1 at full size in every orientation (its smallest extent, "
               "42 mm, is far over the 11 and 15 mm build heights). Print the whole bone at 0.35x on D40, or the lower "
               "11 mm slab (heel to front) at full size flat on T3 (print/lower-slab-11mm.stl).",
    section_suggestion="An 11 mm thick horizontal slab of the lower body (heel to front), printed flat.",
    role="Replaces the heel bone of a patient after a tumor or severe destruction: the Achilles tendon attaches at the "
         "back, the talus sits on its upper facets, and the cuboid meets its front face.",
    view=(0.35, 1.4, 0.8),  # from the medial side: the profile, the rounded heel and the sustentaculum shelf
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
