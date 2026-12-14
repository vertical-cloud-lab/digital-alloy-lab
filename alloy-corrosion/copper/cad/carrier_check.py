"""The electrode carrier (P02), v1 against v2: fits, stiffness, the liquid level and the figure.

Ben on #264 (2026-12-07): the printer has trouble with P02's legs, the "prongs the platinum wire winds around".
v1's legs were 0.5 x 0.8 mm posts standing 7.5 mm clear of everything but the flange. v2 (cad_cu_cell.electrode_carrier)
widens each to a 50 deg arc, thickens it to 0.9 mm above the coil, merges its top 3.2 mm into the reference's sleeve,
and gives the coil's top turn a 45 deg seat. This script checks that v2 still fits and does v1's job, and says by how
much it is stiffer:

- overlap (mm3) and nearest gap (mm) to the cap, the bent-reference cap, the v2 lid, the coil and the reference;
- each zone's section, and the tip deflection of one leg under a side load, cantilevered from the flange;
- the liquid's top with the cap seated on a 150 uL well (protocol step 1), and the PETG the legs put in the liquid;
- the print, turned over as the plates print it: the thinnest wall and how far it stands, and no new overhang.

    python carrier_check.py        # about 20 s; writes carrier_check.json and carrier-v2.png
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq
import matplotlib
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient

import cad_cu_cell as cc

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

HERE = Path(__file__).resolve().parent
BOM_CAD = HERE.parents[1] / "bom" / "cad"
P = cc.P
E_PETG = 2000.0      # N/mm2, PETG at room temperature (Bambu PETG Basic's TDS: 1.9-2.1 GPa)
RHO_PETG = 1.27e-3   # g/mm3
F_SIDE = 0.1         # N, a light side load at a leg's tip, for comparing the two


def to_w(shape):
    """C frame (cap seated) to W frame."""
    return shape.translate(cq.Vector(0, 0, P["lid_top"]))


def overlap(a, b):
    return round(a.intersect(b).Volume(), 4)


# ------------------------------------------------------------------ sections and stiffness
def sector_poly(r0, r1, a0, a1, n=64):
    out = [(r1 * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r1 * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    inn = [(r0 * math.cos(math.radians(a1 - (a1 - a0) * k / n)), r0 * math.sin(math.radians(a1 - (a1 - a0) * k / n))) for k in range(n + 1)]
    return Polygon(out + inn)


def ring_poly(r0, r1):
    return Point(0, 0).buffer(r1, 256).difference(Point(0, 0).buffer(r0, 256))


def second_moments(poly):
    """Area, centroid and centroidal second moments (Ixx about the x axis, Iyy about the y axis) of a polygon."""
    poly = orient(poly, 1.0)
    A = Cx = Cy = Ixx = Iyy = 0.0
    for ring, sgn in [(poly.exterior, 1.0)] + [(r, 1.0) for r in poly.interiors]:
        xy = np.asarray(ring.coords)
        x0, y0, x1, y1 = xy[:-1, 0], xy[:-1, 1], xy[1:, 0], xy[1:, 1]
        c = x0 * y1 - x1 * y0
        A += sgn * c.sum() / 2
        Cx += sgn * ((x0 + x1) * c).sum() / 6
        Cy += sgn * ((y0 + y1) * c).sum() / 6
        Ixx += sgn * ((y0 ** 2 + y0 * y1 + y1 ** 2) * c).sum() / 12
        Iyy += sgn * ((x0 ** 2 + x0 * x1 + x1 ** 2) * c).sum() / 12
    Cx, Cy = Cx / A, Cy / A
    return A, (Cx, Cy), Ixx - A * Cy ** 2, Iyy - A * Cx ** 2


def leg_sections():
    """Each zone of one leg, turned so the leg points along +x: radial bending is about y (Iyy), tangential about x.
    Zones are listed from the tip up, as (name, length mm, polygon)."""
    h = P["leg_half"]
    r_root, r_mid, r_tip = P["leg_ri"]
    ro = P["leg_ro"]
    z_fl0 = P["ceiling_z"] - 0.6
    prof = cc.carrier_leg_profile()
    z_bot, z_seat0, z_seat1 = prof[0][1], prof[-1][1], prof[-2][1]
    star = ring_poly((P["ref_d"] + 0.05) / 2, 2.0)
    for a in (0.0, 120.0, 240.0):  # the leg under load points along +x; the other two at 120 and 240
        star = star.union(sector_poly(r_root, ro, a - h, a + h))
    v2 = [("along the coil", z_seat0 - z_bot, sector_poly(r_tip, ro, -h, h)),
          ("the seat (taken at its thin end)", z_seat1 - z_seat0, sector_poly(r_tip, ro, -h, h)),
          ("above the coil", 0.5 - z_seat1, sector_poly(r_mid, ro, -h, h)),
          ("merged into the sleeve (the whole section)", z_fl0 - 0.5, star)]
    v1 = [("whole leg", z_fl0 - (P["leg_bottom_w"] - P["lid_top"]), Polygon([(2.75, -0.4), (3.25, -0.4), (3.25, 0.4), (2.75, 0.4)]))]
    return {"v1": v1, "v2": v2}


def tip_deflection(zones, which):
    """Unit-load method for a cantilever loaded at its tip: delta = F/E * sum((x1^3 - x0^3) / (3 I)), x from the tip."""
    x0, d = 0.0, 0.0
    for _, L, poly in zones:
        _, _, Ixx, Iyy = second_moments(poly)
        I = Iyy if which == "radial" else Ixx
        x1 = x0 + L
        d += (x1 ** 3 - x0 ** 3) / (3 * I)
        x0 = x1
    return F_SIDE / E_PETG * d


# ------------------------------------------------------------------ the liquid
def volume_below_ledge():
    """uL of liquid under W z 2.0 in a v2 -006 lid: inside the squeezed O-ring (sim_well_hf.py's shape), the 2.9 mm
    throat (z 1.40-1.60) and the 4.0 mm neck (z 1.60-2.00)."""
    cs, sq = 1.78, P["cbore_h"]
    rho = sq / 2
    r_ring = P["face_oring_id"] / 2 + cs / 2
    w_flat = (math.pi / 4 * cs ** 2 - math.pi * rho ** 2) / sq
    r_contact = r_ring - w_flat / 2
    z = np.linspace(0, sq, 2001)
    rin = r_contact - np.sqrt(np.clip(rho ** 2 - (z - rho) ** 2, 0, None))
    v_ring = np.trapezoid(math.pi * rin ** 2, z)
    return v_ring + math.pi * (P["throat_d"] / 2) ** 2 * (P["throat_top"] - P["cbore_h"]) + math.pi * 2.0 ** 2 * (2.0 - P["throat_top"])


def liquid_top(solids_w, v_ul=150.0, z_ledge=2.0):
    """W z of the liquid's top with the given solids in the 8 mm bore, by bisection."""
    v0 = volume_below_ledge()
    r = P["bore_d"] / 2

    def vliq(hh):
        col = cc.cyl(P["bore_d"], z_ledge, hh)
        return v0 + math.pi * r ** 2 * (hh - z_ledge) - sum(col.intersect(s).Volume() for s in solids_w)

    lo, hi = 3.0, 9.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if vliq(mid) < v_ul else (lo, mid)
    return (lo + hi) / 2


# ------------------------------------------------------------------ the print, turned over
def print_zones(carrier):
    """Per height of the turned-over print (plug on the bed): the legs' thinnest wall and section, from slices of the
    part. Returns rows of (height above the bed, thinnest leg wall, legs' area)."""
    flip = carrier.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    bb = flip.BoundingBox()
    flip = flip.translate(cq.Vector(0, 0, -bb.zmin))
    rows = []
    mesh = trimesh.Trimesh(**dict(zip(("vertices", "faces"), _tess(flip))))
    for zz in np.arange(0.05, mesh.bounds[1][2], 0.1):
        sec = mesh.section(plane_origin=[0, 0, zz], plane_normal=[0, 0, 1])
        if sec is None:
            continue
        to2d = np.eye(4)
        to2d[2, 3] = -zz
        pl, _ = sec.to_2D(to_2D=to2d)
        polys = [p for p in pl.polygons_full]
        legs = [p for p in polys if p.centroid.distance(Point(0, 0)) > 1.5]  # the free legs; the plug, flange and star are centred
        if legs:
            thin = min(_thickness(p) for p in legs)
            rows.append((round(float(zz), 2), round(thin, 3), round(sum(p.area for p in legs), 3), len(legs)))
    return rows


def _tess(shape, tol=0.005):
    v, f = shape.tessellate(tol, 0.1)
    return np.array([(p.x, p.y, p.z) for p in v]), np.array(f)


def _thickness(poly, step=0.005):
    """Twice the largest inscribed radius, by shrinking until the polygon vanishes."""
    lo, hi = 0.0, 2.0
    while hi - lo > step:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if not poly.buffer(-mid).is_empty else (lo, mid)
    return 2 * lo


def overhangs(carrier, limit_deg=45.0):
    """Area (mm2) of down-facing faces steeper than limit_deg from vertical in the turned-over print, not on the bed."""
    flip = carrier.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    flip = flip.translate(cq.Vector(0, 0, -flip.BoundingBox().zmin))
    v, f = _tess(flip, 0.01)
    m = trimesh.Trimesh(v, f)
    n = m.face_normals
    down = n[:, 2] < -math.cos(math.radians(90 - limit_deg))
    above_bed = m.triangles_center[:, 2] > 0.05
    sel = down & above_bed
    zs = m.triangles_center[sel, 2]
    return round(float(m.area_faces[sel].sum()), 2), sorted(set(np.round(zs, 1).tolist()))


# ------------------------------------------------------------------ figure
def axial_section(shape, ang):
    """The part cut by the half-plane through the z axis at polar angle ang: shapely polygons in (r, z)."""
    v, f = _tess(shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -ang), 0.005)
    m = trimesh.Trimesh(v, f)
    sec = m.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=float)
    pl, _ = sec.to_2D(to_2D=np.linalg.inv(T))
    half = Polygon([(0, -50), (50, -50), (50, 50), (0, 50)])
    out = []
    for poly in pl.polygons_full:
        g = poly.intersection(half)
        out += list(getattr(g, "geoms", [g]))
    return [g for g in out if g.area > 1e-4 and g.geom_type == "Polygon"]


def shade(tris, light=(0.4, -0.6, 0.7), base=(0.85, 0.83, 0.79)):
    nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    lv = np.asarray(light) / np.linalg.norm(light)
    k = 0.35 + 0.65 * np.clip(nrm @ lv, 0, 1)
    return np.clip(np.outer(k, base), 0, 1)


def draw3d(ax, shapes, title, lim=4.6, zr=(-4.4, 7.6)):
    for shape, col in shapes:
        v, f = _tess(shape, 0.01)
        tris = v[f]
        pc = Poly3DCollection(tris, facecolors=shade(tris, base=col), edgecolors="none", linewidths=0)
        ax.add_collection3d(pc)
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(*zr)
    ax.set_box_aspect((2 * lim, 2 * lim, zr[1] - zr[0]))
    ax.view_init(elev=-14, azim=-58)
    ax.set_axis_off()
    ax.set_title(title, fontsize=9)


def figure(v1, v2, coil, ref, out, res):
    fig = plt.figure(figsize=(12.5, 6.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[0.8, 0.8, 1.9])
    grey, pt = (0.80, 0.79, 0.76), (0.86, 0.80, 0.55)
    ax = fig.add_subplot(gs[0, 0], projection="3d")
    draw3d(ax, [(v1, grey)], "v1, printed 1 and 3 Dec:\nthree 0.5 x 0.8 mm legs, 7.5 mm long", lim=4.0, zr=(-4.0, 7.4))
    ax = fig.add_subplot(gs[0, 1], projection="3d")
    draw3d(ax, [(v2, grey), (coil, pt)], "v2, with the Pt coil in place:\nthree 50° legs, merged at the top", lim=4.0, zr=(-4.0, 7.4))

    # r-z cut through a leg: v1 (at 30 deg) on the left, v2 (at 60 deg) on the right, in W (mm above the metal)
    ax = fig.add_subplot(gs[0, 2])
    zw, lidc, capc = P["lid_top"], "#e9a47c", "#e7e2da"
    cs, sq = 1.78, P["cbore_h"]
    w_flat = (math.pi / 4 * cs ** 2 - math.pi * (sq / 2) ** 2) / sq
    rc = P["face_oring_id"] / 2 + cs / 2
    t = np.linspace(-math.pi / 2, math.pi / 2, 30)
    ring_r = np.r_[rc + w_flat / 2 + sq / 2 * np.cos(t), rc - w_flat / 2 - sq / 2 * np.cos(t[::-1])]
    ring_z = np.r_[sq / 2 + sq / 2 * np.sin(t), sq / 2 + sq / 2 * np.sin(t[::-1])]
    for s_ in (-1, 1):
        for xs, zs in (([3.65, 4.9, 4.9, 3.65], [0, 0, 1.4, 1.4]), ([1.45, 4.9, 4.9, 1.45], [1.4, 1.4, 1.6, 1.6]),
                       ([2.0, 4.9, 4.9, 2.0], [1.6, 1.6, 2.0, 2.0]), ([4.0, 4.9, 4.9, 4.0], [2.0, 2.0, 10.0, 10.0])):
            ax.fill([s_ * x for x in xs], zs, color=lidc, lw=0)
        ax.fill(s_ * ring_r, ring_z, color="#2b2b2b", lw=0)
        ax.fill([s_ * 3.0, s_ * 4.9, s_ * 4.9, s_ * 3.0], [zw + 4.3, zw + 4.3, zw + 6.4, zw + 6.4], color=capc, lw=0)
        ax.fill([s_ * 1.025, s_ * 3.0, s_ * 3.0, s_ * 1.025], [zw + 7.3, zw + 7.3, zw + 6.4, zw + 6.4][::-1], color=capc, lw=0)
    ax.fill([-4.9, 4.9, 4.9, -4.9], [-0.7, -0.7, 0.0, 0.0], color="#b9998a", lw=0)
    ax.text(0, -0.38, "coupon face", ha="center", va="center", fontsize=7, color="white")
    for shape, ang, s_, col in ((v1, 30.0, -1, "#a3a29e"), (v2, 60.0, 1, "#6f6e6a")):
        for poly in axial_section(to_w(shape), ang):
            xs, zs = poly.exterior.xy
            ax.fill([s_ * x for x in xs], list(zs), color=col, lw=0)
    for s_ in (-1, 1):
        for z in P["coil_z_w"]:
            ax.add_patch(plt.Circle((s_ * P["coil_r"], z), P["coil_wire"] / 2, color="#c9a227", lw=0))
        ax.fill([0, s_ * 1.0, s_ * 1.0, 0], [P["ref_tip_w"], P["ref_tip_w"], zw + 6.4, zw + 6.4], color="#efeadf", lw=0)
    for name, s_ in (("v1", -1), ("v2", 1)):
        h = res["liquid_top_w"][name]
        ax.plot([s_ * 1.0, s_ * 4.0], [h, h], color="#3b7dd8", lw=1.1, ls="--")
    k = dict(fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6, color="#333333"), va="center")
    lt = res["liquid_top_w"]
    ax.annotate(f"liquid's top, 150 uL:\nW z {lt['v2']:.2f}", xy=(3.9, lt["v2"]), xytext=(5.3, lt["v2"] + 0.5), color="#3b7dd8", **k)
    ax.annotate(f"liquid's top, 150 uL:\nW z {lt['v1']:.2f}", xy=(-3.9, lt["v1"]), xytext=(-7.6, lt["v1"] + 0.5), color="#3b7dd8", **k)
    ax.annotate("45° seat: the coil's\ntop turn at its drawn\nheight, and centred", xy=(2.7, 4.12), xytext=(5.3, 3.6), **k)
    ax.annotate("0.5 mm thick along\nthe coil (1.8 mm)", xy=(3.1, 2.9), xytext=(5.3, 2.4), **k)
    ax.annotate("0.9 mm thick\nabove it (2.1 mm)", xy=(3.0, 5.6), xytext=(5.3, 6.6), **k)
    ax.annotate("merged into\nthe sleeve (3.2 mm)", xy=(2.7, 8.3), xytext=(5.3, 8.6), **k)
    ax.annotate("0.5 mm thick,\n7.5 mm free of\nthe sleeve", xy=(-3.0, 6.0), xytext=(-7.6, 7.4), **k)
    ax.annotate("0.7 mm to the bore\n(v1: 0.75)", xy=(3.6, 2.6), xytext=(5.3, 1.2), **k)
    ax.annotate("v2 lid's ledge,\n0.2 mm under both", xy=(-3.3, 2.0), xytext=(-7.6, 1.2), **k)
    for x, txt in ((-0.5, "reference"), (4.45, "lid")):
        ax.text(x, 9.0 if txt == "lid" else 7.6, txt, rotation=90, ha="center", va="center", fontsize=7,
                color="#9a5a35" if txt == "lid" else "#77736a")
    ax.text(-3.95, zw + 5.5, "cap", ha="center", va="center", fontsize=7, color="#77736a")
    ax.axvline(0, color="k", lw=0.4, ls=":")
    ax.set_xlim(-7.7, 7.7); ax.set_ylim(-0.7, 12.4)
    ax.set_aspect("equal")
    ax.set_xlabel("r, mm", fontsize=8)
    ax.set_ylabel("height above the metal, mm (cap seated on a v2 lid)", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.set_title("Cut through one leg: v1 on the left (its leg at 30°), v2 on the right (at 60°)", fontsize=9)
    st = res["stiffness"]
    fig.suptitle(f"P02, the electrode carrier: v2's legs bend {st['v2_stiffer_by']['radial']:.0f} times less than v1's under the same side load",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ main
def main():
    v1, v2 = cc.electrode_carrier_v1(), cc.electrode_carrier()
    cap, _, _ = cc.cap_body("clearance")
    disc, ref, coil, pins, steel = cc.electrodes()
    lid = cq.importers.importStep(str(BOM_CAD / "well_lid_v2_006.step")).val()
    bent = cq.importers.importStep(str(HERE / "electrode_cap_bent90.step")).val()
    res = {"what": "P02 v1 (as printed 2026-12-01 and -03) against v2 (2026-12-07); C frame unless W is said",
           "parameters_v2": {k: P[k] for k in ("leg_angles", "leg_half", "leg_ro", "leg_ri", "leg_bottom_w")}}

    # fits
    fits = {}
    for name, car in (("v1", v1), ("v2", v2)):
        fits[name] = {
            "overlap_mm3": {"cap": overlap(car, cap), "bent_reference_cap": overlap(car, bent), "lid_v2_006": overlap(to_w(car), lid),
                            "coil": overlap(car, coil), "reference": overlap(car, ref)},
            "gap_mm": {"lid_v2_006": round(to_w(car).distance(lid), 3), "coil": round(car.distance(coil), 3),
                       "reference": round(car.distance(ref), 3)},
        }
    prof = cc.carrier_leg_profile()
    fits["v2"]["gap_mm"]["bore_wall"] = round(P["bore_d"] / 2 - P["leg_ro"], 3)
    fits["v1"]["gap_mm"]["bore_wall"] = round(P["bore_d"] / 2 - 3.25, 3)
    fits["v2"]["gap_mm"]["ledge"] = round(P["leg_bottom_w"] - 2.0, 3)
    fits["v1"]["gap_mm"]["ledge"] = round(P["leg_bottom_w"] - 2.0, 3)
    fits["v2"]["coil_clearance_along_the_legs_mm"] = round(P["leg_ri"][2] - (P["coil_r"] + P["coil_wire"] / 2), 3)
    fits["v2"]["seat_W_z"] = [round(prof[-1][1] + P["lid_top"], 3), round(prof[-2][1] + P["lid_top"], 3)]
    lead_half = math.degrees(math.asin(0.3 / P["coil_r"]))  # the 0.6 mm lead hole, seen from the axis
    edge = min(min(abs(((a + sgn * P["leg_half"]) + 180) % 360 - 180) for sgn in (-1, 1)) for a in P["leg_angles"])
    fits["v2"]["lead"] = {"nearest_leg_edge_deg": round(edge, 1), "clear_deg_past_the_hole": round(edge - lead_half, 1),
                          "clear_mm_at_r_2.625": round(math.radians(edge - lead_half) * P["coil_r"], 2)}
    res["fits"] = fits

    # stiffness
    secs = leg_sections()
    st = {}
    for name in ("v1", "v2"):
        zones = []
        for zn, L, poly in secs[name]:
            A, _, Ixx, Iyy = second_moments(poly)
            zones.append({"zone": zn, "length_mm": round(L, 3), "area_mm2": round(A, 3), "I_radial_mm4": round(Iyy, 4), "I_tangential_mm4": round(Ixx, 4)})
        st[name] = {"zones_tip_up": zones, "free_length_mm": round(sum(z["length_mm"] for z in zones if "sleeve" not in z["zone"]), 2),
                    "tip_deflection_mm_at_0.1N": {"radial": round(tip_deflection(secs[name], "radial"), 4),
                                                  "tangential": round(tip_deflection(secs[name], "tangential"), 4)}}
    st["v2_stiffer_by"] = {k: round(st["v1"]["tip_deflection_mm_at_0.1N"][k] / st["v2"]["tip_deflection_mm_at_0.1N"][k], 1) for k in ("radial", "tangential")}
    st["model"] = (f"one leg as a cantilever from the flange, a {F_SIDE} N side load at its tip, E {E_PETG / 1000:g} GPa; v2's top 3.2 mm "
                   "takes the whole merged section (sleeve and three legs), and its seat is taken at the thin end")
    res["stiffness"] = st

    # liquid
    lt, wet = {}, {}
    for name, car in (("v1", v1), ("v2", v2)):
        sol = [to_w(car), to_w(coil), to_w(ref)]
        lt[name] = round(liquid_top(sol), 3)
        col = cc.cyl(P["bore_d"], 2.0, lt[name])
        wet[name] = round(col.intersect(to_w(car)).Volume(), 2)
    res["liquid_top_w"] = lt
    res["liquid"] = {"fill_ul": 150.0, "below_the_ledge_ul": round(volume_below_ledge(), 2),
                     "carrier_volume_in_the_liquid_mm3": wet,
                     "note": "v2 lid (-006), cap seated; the coil, the reference and the carrier displace liquid"}
    # mass
    res["mass_g"] = {"v1": round(v1.Volume() * RHO_PETG, 3), "v2": round(v2.Volume() * RHO_PETG, 3)}

    # print
    pr = {}
    for name, car in (("v1", v1), ("v2", v2)):
        rows = print_zones(car)
        thin = min(r[1] for r in rows)
        pr[name] = {"legs_from_to_mm_above_bed": [rows[0][0], rows[-1][0]], "thinnest_leg_wall_mm": thin,
                    "legs_area_mm2_at": {f"{r[0]:.1f}": r[2] for r in rows[:: max(1, len(rows) // 8)]},
                    "free_legs_at_heights": {"from": next((r[0] for r in rows if r[3] == 3), None)},
                    "overhang_mm2_steeper_than_45deg_and_heights": overhangs(car)}
    res["print_turned_over"] = pr

    out = HERE / "carrier_check.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    figure(v1, v2, coil, ref, HERE / "carrier-v2.png", res)
    print(json.dumps({k: res[k] for k in ("fits", "stiffness", "liquid_top_w", "mass_g")}, indent=1))
    print(json.dumps(res["print_turned_over"], indent=1))


if __name__ == "__main__":
    main()
