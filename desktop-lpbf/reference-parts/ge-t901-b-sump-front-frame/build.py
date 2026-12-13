"""GE T901 front frame and B-sump, LPBF (DMLM). D-grade reconstruction drawn to the two US Army photos (S1 Figures 6
and 3). Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"
F6 = "S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax"
F3 = "S1 Fig. 3 (B-sump photo), proportion read from the photo (about 25 deg downward view allowed for), scaled from bs_w"


def rev(pts_start, spline_pts, pts_end):
    """Closed (r, z) profile revolved about Z: straight lines to the spline start, a spline, straight lines back."""
    w = cq.Workplane("XZ").moveTo(*pts_start[0])
    for p in pts_start[1:]:
        w = w.lineTo(*p)
    w = w.spline(spline_pts, includeCurrent=True)
    for p in pts_end:
        w = w.lineTo(*p)
    s = w.close().revolve(360, (0, 0, 0), (0, 1, 0))
    zmax = max(p[1] for p in list(pts_start) + list(spline_pts) + list(pts_end))
    if s.val().BoundingBox().zmax < 0.5 * zmax:  # guard against the XZ plane's local y pointing down
        s = s.mirror("XY")
    return s


def inset(pts, t):
    """Offset an (r, z) polyline by t along its inward normal (the material side of an outer profile)."""
    out = []
    for i in range(len(pts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dr, dz = b[0] - a[0], b[1] - a[1]
        m = math.hypot(dr, dz)
        out.append((pts[i][0] - t * dz / m, pts[i][1] + t * dr / m))
    return out


def ring(r_out, r_in, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).circle(r_out).circle(r_in).extrude(h)


def cyl(r, h, p, d):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d)))


def polar(r, n, z, phase=0.0):
    return [(r * math.cos(math.radians(phase + 360.0 * i / n)), r * math.sin(math.radians(phase + 360.0 * i / n)), z)
            for i in range(n)]


def compound(ws):
    return cq.Workplane("XY").add(cq.Compound.makeCompound([w.val() for w in ws]))


S = [
    Source("S1", "Additive manufacturing and the U.S. Army's Improved Turbine Engine", "U.S. Army", "2021-07-16",
           "https://www.army.mil/article/248519/additive_manufacturing_and_the_u_s_armys_improved_turbine_engine",
           "US-gov public domain",
           "the B-sump (Figure 3, one printed part replacing more than 50 T700 parts, 20% lighter) and the front frame "
           "(Figure 6, the T901's largest additive part, built in two pieces because it exceeds the qualified printer's "
           "z height); both photos are committed here; no dimensions"),
    Source("S3", "General Electric T901 (General characteristics)", "Wikipedia", "2025-12-19",
           "https://web.archive.org/web/20251219144728/https://en.wikipedia.org/wiki/General_Electric_T901",
           "CC BY-SA 4.0 (text, cited only)",
           "engine length 48.2 in (1,220 mm) and diameter 25-26 in (640-660 mm), marked as estimates: the bound on the "
           "front frame's size"),
]
d = {
    # front frame (Fig. 6), axis Z, bottom ring at z = 0
    "ff_dmax": Dim(500.0, "est.: largest width over the side pad; bounded by the engine's stated 640-660 mm diameter (S3, "
                          "itself an estimate), which must contain the frame", "+-80 mm"),
    "ff_len": Dim(310.0, F6 + ": bottom ring to stud deck about 0.62 of the largest width", "+-60 mm"),
    "ff_barrel_d": Dim(460.0, F6 + ": barrel (scroll) about 0.92 of the largest width", "+-80 mm"),
    "ff_ring_od": Dim(300.0, F6 + ": bottom ring about 0.60 of the largest width", "+-60 mm"),
    "ff_ring_t": Dim(12.0, EST, "+-4 mm"),
    "ff_deck_od": Dim(370.0, F6 + ": stud deck about 0.74 of the largest width", "+-60 mm"),
    "ff_hub_od": Dim(80.0, F6 + ": central hub about 0.16 of the largest width", "+-25 mm"),
    "ff_hub_rise": Dim(35.0, F6 + ": hub stands about 0.07 of the largest width above the deck", "+-15 mm"),
    "ff_pad": Dim(85.0, F6 + ": flat side pad about 0.17 of the largest width, square, five holes", "+-25 mm"),
    "ff_studs": Dim(16, "S1 Fig. 6: about 16 studs on the deck in uneven groups; drawn equally spaced", "+-4", unit="count"),
    "ff_stud_d": Dim(8.0, EST, "+-2 mm"), "ff_stud_len": Dim(28.0, F6, "+-10 mm"),
    "ff_wall": Dim(4.0, EST, "+-1.5 mm"),
    "ff_ring_holes": Dim(36, "S1 Fig. 6 shows a close row of small holes in the bottom ring; count est.", "+-12", unit="count"),
    "ff_struts": Dim(8, EST + " (the struts are not visible in Fig. 6)", "+-3", unit="count"),
    "ff_drains": Dim(3, "S1 Fig. 6: three downward bosses under the side pad", "-", unit="count"),
    # B-sump (Fig. 3), axis Z, base flange at z = 0
    "bs_w": Dim(260.0, "est.: scaled from the tube fittings in S1 Fig. 3 taken as 1/4 in (6.35 mm) tubes; an assumed "
                       "fitting size, so grade D", "+-40 %"),
    "bs_h": Dim(182.0, F3 + ": height about 0.70 of the base width", "+-40 %"),
    "bs_neck_d": Dim(135.0, F3 + ": neck about 0.52 of the base width", "+-40 %"),
    "bs_flange_d": Dim(159.0, F3 + ": scalloped top flange about 0.61 of the base width", "+-40 %"),
    "bs_lobes": Dim(12, "S1 Fig. 3: twelve lobes on the top flange (counted)", "-", unit="count"),
    "bs_ribs": Dim(12, "S1 Fig. 3: ribs from the neck down to the base flange, about 12", "+-2", unit="count"),
    "bs_tubes": Dim(6, "S1 Fig. 3: six tube stubs with fittings visible (some may be hidden)", "+-2", unit="count"),
    "bs_lugs": Dim(8, "S1 Fig. 3: about five clamped lugs visible on the near side; 8 drawn equally spaced", "+-2",
                   unit="count"),
    "bs_wall": Dim(3.0, EST, "+-1 mm"),
    "bs_jet_holes": Dim(36, "S1 Fig. 3 shows a band of about 50-60 small holes inside the neck; 36 drawn", "unknown",
                        unit="count"),
    "bs_jet_d": Dim(3.0, EST, "+-1 mm"),
    "layout_gap": Dim(60.0, "layout only: the B-sump is drawn 60 mm beside the frame (not its place in the engine)", "-"),
}
v = {k: float(x.value) for k, x in d.items()}

# ---------------------------------------------------------------- front frame
Dm, L, t = v["ff_dmax"], v["ff_len"], v["ff_wall"]
Rb = v["ff_barrel_d"] / 2
Rr, tr = v["ff_ring_od"] / 2, v["ff_ring_t"]
Rd = v["ff_deck_od"] / 2
Ri = 0.25 * Dm  # inner bowl wall and bottom-ring bore (Fig. 6 proportion)
prof = [(0.36 * Dm, 0.08 * L), (0.44 * Dm, 0.22 * L), (Rb, 0.45 * L), (Rb - 0.005 * Dm, 0.70 * L), (0.42 * Dm, 0.88 * L),
        (Rd, L - 10)]
body = rev([(0, tr), (Rr, tr)], prof, [(0, L - 10)])
cav = rev([(0, -1), (Ri - 2.5, -1), (Ri - 2.5, tr + 4)], inset([(Rr, tr)] + prof, t)[1:],
          [(Ri - 2.5, L - 10 - t), (Ri - 2.5, L + 1), (0, L + 1)])
ff = body.cut(cav)
ff = ff.union(ring(Rr, Ri, 0, tr + 1))  # bottom ring
ff = ff.union(ring(Rd, Ri, L - 12, 12))  # stud deck
ff = ff.union(ring(Ri + 2, Ri - 2, 0.35 * L, 0.65 * L - 10))  # inner bowl wall
rh, rhb = v["ff_hub_od"] / 2, 0.05 * Dm
ff = ff.union(ring(rh, rhb, 0.30 * L, 0.70 * L + v["ff_hub_rise"]))  # hub
span = Rb - t - rh + 4
strut = (cq.Workplane("YZ").workplane(offset=rh - 2).center(0, 0.45 * L).ellipse(7.0, 35.0).extrude(span))
for i in range(int(v["ff_struts"])):
    ff = ff.union(strut.rotate((0, 0, 0), (0, 0, 1), 22.5 + 360.0 * i / v["ff_struts"]))
studs = compound([cyl(v["ff_stud_d"] / 2, v["ff_stud_len"] + 2, p, (0, 0, 1))
                  for p in polar(0.33 * Dm, int(v["ff_studs"]), L - 2, phase=11.25)])
ff = ff.union(studs)
a = v["ff_pad"]
pad = cq.Workplane("XY").box(a, Dm / 2 - 0.43 * Dm, a).translate((0, -(0.43 * Dm + Dm / 2) / 2, 0.50 * L))
ff = ff.union(pad)
holes = [(-0.3 * a, 0.3 * a), (0.3 * a, 0.3 * a), (0, 0), (-0.3 * a, -0.3 * a), (0.3 * a, -0.3 * a)]
ff = ff.cut(compound([cyl(5.0, 30, (x, -Dm / 2 - 1, 0.50 * L + z), (0, 1, 0)) for x, z in holes]))
drains = [cyl(8.0, 0.24 * L, (x, -0.43 * Dm, 0.06 * L), (0, 0, 1)) for x in (-40.0, 0.0, 40.0)]
ff = ff.union(compound(drains))
side = []
for ang in (200.0, 215.0, 340.0):  # short radial bosses at the upper barrel (Fig. 6 left and right)
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    side.append(cyl(7.0, 0.07 * Dm + 10, (0.42 * Dm * c, 0.42 * Dm * s_, 0.70 * L), (c, s_, 0)))
for ang in (20.0, 30.0, 160.0):  # upright bosses at the deck edge (Fig. 6)
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    side.append(cyl(7.0, 0.12 * L + 20, (0.40 * Dm * c, 0.40 * Dm * s_, 0.88 * L), (0, 0, 1)))
ff = ff.union(compound(side))
ff = ff.cut(compound([cyl(3.3, tr + 4, p, (0, 0, 1)) for p in polar(0.275 * Dm, int(v["ff_ring_holes"]), -1)]))

# ---------------------------------------------------------------- B-sump
W, H, tb = v["bs_w"], v["bs_h"], v["bs_wall"]
rn = v["bs_neck_d"] / 2
cone = [(0.36 * W, 0.12 * H), (0.30 * W, 0.25 * H), (rn + 0.01 * W, 0.40 * H), (rn, 0.55 * H)]
bs = rev([(0, 8), (0.42 * W, 8)], cone, [(rn, H - 14), (0, H - 14)])
rib = (cq.Workplane("XZ").polyline([(rn - 4, 8), (0.44 * W, 8), (0.44 * W, 12)] + [(r + 9, z) for r, z in cone]
                                   + [(rn + 6, 0.80 * H), (rn - 4, 0.80 * H)]).close().extrude(2.5, both=True))
if rib.val().BoundingBox().zmax < 0.5 * H:
    rib = rib.mirror("XY")
for i in range(int(v["bs_ribs"])):
    bs = bs.union(rib.rotate((0, 0, 0), (0, 0, 1), 15.0 + 360.0 * i / v["bs_ribs"]))
bs = bs.union(ring(0.44 * W, 0.36 * W, 0, 9))  # base flange
rbore = 0.22 * W
bcav = rev([(0, -1), (0.355 * W, -1), (0.355 * W, 10)], inset([(0.42 * W, 8)] + cone, tb)[1:],
           [(rn - tb, H - 16), (rbore, H - 16), (rbore, H + 1), (0, H + 1)])
bs = bs.cut(bcav)
nl = int(v["bs_lobes"])
fl = cq.Workplane("XY").workplane(offset=H - 14).circle(rn + 2).extrude(14)
fl = fl.union(compound([cyl(11.0, 14, p, (0, 0, 1)) for p in polar(v["bs_flange_d"] / 2 - 11, nl, H - 14)]))
fl = fl.cut(compound([cyl(3.3, 16, p, (0, 0, 1)) for p in polar(v["bs_flange_d"] / 2 - 11, nl, H - 15)]))
fl = fl.cut(cq.Workplane("XY").workplane(offset=H - 15).circle(rbore).extrude(16))
bs = bs.union(fl)
lugs = compound([cq.Workplane("XY").box(0.10 * W, 26, 9, centered=(False, True, False)).translate((0.40 * W, 0, 0))
                 .rotate((0, 0, 0), (0, 0, 1), 360.0 * i / v["bs_lugs"]) for i in range(int(v["bs_lugs"]))])
bs = bs.union(lugs)
bs = bs.cut(compound([cyl(4.0, 11, p, (0, 0, 1)) for p in polar(0.465 * W, int(v["bs_lugs"]), -1)]))
sleeve = ring(0.21 * W, 0.19 * W, H - 45, 39).union(ring(rn - tb + 1, 0.19 * W, H - 45, 3))
sleeve = sleeve.cut(compound([cyl(v["bs_jet_d"] / 2, 0.03 * W + 4, (x * (0.19 * W - 2) / (0.20 * W),
                                                                    y * (0.19 * W - 2) / (0.20 * W), z),
                                  (x, y, 0)) for x, y, z in polar(0.20 * W, int(v["bs_jet_holes"]), H - 20)]))
bs = bs.union(sleeve)
tubes = []
for i in range(int(v["bs_tubes"])):
    ang = math.radians(35.0 + 360.0 * i / v["bs_tubes"])
    el = math.radians(35.0)
    dvec = (math.cos(el) * math.cos(ang), math.cos(el) * math.sin(ang), math.sin(el))
    p0 = (0.27 * W * math.cos(ang), 0.27 * W * math.sin(ang), 0.36 * H)
    tube = cyl(3.175, 60, p0, dvec).cut(cyl(2.29, 62, tuple(p0[k] - dvec[k] for k in range(3)), dvec))
    pe = tuple(p0[k] + 46 * dvec[k] for k in range(3))
    fit = cyl(5.5, 16, pe, dvec).cut(cyl(2.29, 18, tuple(pe[k] - dvec[k] for k in range(3)), dvec))
    tubes += [tube, fit]
bs = bs.union(compound(tubes))
bs = bs.translate((Dm / 2 + v["layout_gap"] + 0.5 * W, 0, 0))

shape = cq.Workplane("XY").add(cq.Compound.makeCompound([ff.val(), bs.val()]))
part = Part(
    slug="ge-t901-b-sump-front-frame", name="GE T901 front frame and B-sump (drawn to the Army photos)",
    catalog_id="ge-t901-b-sump-front-frame", material="not named", process="LPBF (DMLM)", grade="D",
    grade_reason="the shapes follow the two US Army photos (S1 Figures 6 and 3), but neither photo has an object of "
                 "stated size. The front frame's size is an estimate bounded by the engine's 640-660 mm diameter "
                 "(S3, itself an estimate) and its proportions are read from Fig. 6; the B-sump is scaled from tube "
                 "fittings assumed to be 1/4 in, so both stay grade D. Walls, holes, struts and internal layout are "
                 "estimates.",
    sources=S, dims=d,
    plausible=["internal struts and hub of the front frame (not visible in Fig. 6)",
               "the scroll bulges and raised veins of the frame's barrel drawn as a smooth revolved barrel",
               "stud, hole, rib, lug and tube counts where the photo shows only part of the ring",
               "B-sump wall thickness, the inner sleeve and its jet holes (Fig. 3 shows a band of small holes)",
               "the two-piece split of the front frame (S1) is not drawn: neither the joint nor its height is public"],
    pins_down=["front frame: squat barrel with a bottom ring, a stud deck, a central hub standing above the deck, a "
               "square side pad with five holes and three downward bosses below it (S1 Fig. 6)",
               "B-sump: trumpet-shaped cone with about 12 ribs, a neck with a 12-lobe top flange, a band of small "
               "holes inside the neck, a lugged base flange and tube stubs with fittings (S1 Fig. 3)",
               "the front frame is the T901's largest additive part and is built in two pieces because it exceeds the "
               "qualified printer's z height; the B-sump replaces more than 50 T700 parts and is 20% lighter (S1)"],
    still_guessed=["every absolute size (no stated dimension or object of known size in either photo)",
                   "the alloy (not named in S1)", "wall thicknesses, internal passages and the split plane",
                   "where the B-sump sits in the engine (drawn beside the frame for layout only)"],
    min_wall=v["bs_wall"], min_hole=v["bs_jet_d"], section_axis="y", section_at=0.0, view=(1, -1, 0.8),
    images=[("ref-army-2021-07-16-t901-front-frame.jpg", "S1", "US Army photo, public domain (army.mil, 2021-07-16)",
             "S1 Figure 6: the printed T901 front frame, axis vertical, stud deck up"),
            ("ref-army-2021-07-16-t901-b-sump.jpg", "S1", "US Army photo, public domain (army.mil, 2021-07-16)",
             "S1 Figure 3: the printed T901 B-sump on a fixture plate")],
    role="Two printed parts of the T901, GE's turboshaft for the Army's Black Hawk and Apache upgrade (Improved Turbine "
         "Engine Program): the front frame, the engine's largest additive part, a structural casing with a stud deck, "
         "a central hub and mount pads, built in two pieces because it is taller than the qualified printer's z "
         "height; and the lubrication-system B-sump, a ribbed conical bearing-sump housing with oil tubes that "
         "replaces more than 50 T700 parts and is 20% lighter (S1).",
    method="1. Shapes: the front frame follows S1 Fig. 6 (barrel, bottom ring, stud deck, hub, side pad with five "
           "holes, three downward bosses, side and upright bosses); the B-sump follows S1 Fig. 3 (cone with ribs, "
           "neck, 12-lobe flange, inner band of holes, lugged base flange, six tube stubs).\n"
           "2. Front frame scale: neither photo has an object of stated size. The engine's diameter is given as "
           "640-660 mm (S3, an estimate), so the frame's largest width (over the side pad) is set at 500 mm, and the "
           "other sizes are proportions of that width read from Fig. 6 (the camera is only a few degrees above the "
           "deck, so heights are barely foreshortened).\n"
           "3. B-sump scale: the tube stubs are taken as 1/4 in (6.35 mm) tubes, which makes the base about 260 mm "
           "across; heights are corrected for the roughly 25 deg downward view (the base ellipse is about 0.43 as "
           "tall as it is wide). An assumed fitting size keeps grade D.\n"
           "4. Walls (4 mm frame, 3 mm sump), hole counts, struts and internal passages are estimates. The two "
           "parts are drawn side by side, 60 mm apart, for layout only.",
    section_suggestion="a 60 mm sector of the B-sump's base flange, rib and cone wall at full size on T3",
    print_note="The front frame (about 500 mm across) is about 13x the D40 plate (whole-part scale about 0.07) and "
               "the B-sump (about 260 mm across) about 6.5x (scale about 0.14). At full size, print a sector of the "
               "B-sump's cone with two ribs and a lug stub (3 mm wall) or a frame deck segment with two studs on T3.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.3, angtol=0.3)
