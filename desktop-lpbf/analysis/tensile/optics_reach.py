"""Scan-field reach and lid-stack apertures for a 100 mm ASTM E8 sub-size bar (issue #338). Design study only.

The method is analysis/optics/beam_path.py's (section D): a Gaussian beam (M2 1.1, 1070 nm) on the chief ray of an f-theta
lens whose chief-ray angle at the plate is k times the optical scan angle, with k unknown and bounded by a thin-lens
estimate; a lid opening passes a field point when less than 0.1 % of the beam is clipped. The heights of the openings
are the model's as of PR #266's head (optics.md sections 1.4, 8.3 and 9.3), copied here so CadQuery isn't needed.

Questions answered:
  1. How far out must the beam reach for a bar laid flat (x +/-52 mm for a 104 x 13 mm blank), and for the edge of a
     Ø110 or Ø120 plate? What scan angle is that, against the galvo's +/-0.35 rad and the lens's field?
  2. What clear diameter does each opening in the lid stack need to pass it, against what is drawn?
  3. The same for FT-1 (PR 294): f = 254 mm and a hurrySCAN 25, with FT-1's window height.

Writes analysis/out/tensile/optics_reach.json and .md.
Run: /tmp/venv/bin/python desktop-lpbf/analysis/tensile/optics_reach.py
"""
from __future__ import annotations

import json
import math
import pathlib

from scipy.special import erfc

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[0] / "out" / "tensile"
LAM, M2 = 1.070e-3, 1.10


def spot_d(D, f):
    return 4 * M2 * LAM * f / (math.pi * D)


def beam_w(D, f, z):
    """1/e2 radius of the converging beam z mm above its focus."""
    d = spot_d(D, f)
    w0 = d / 2
    z_r = math.pi * w0 ** 2 / (M2 * LAM)
    return w0 * math.sqrt(1 + (z / z_r) ** 2)


def chief_r(r, k, z, f):
    return r - z * math.tan(k * r / f)


def need_d(r, k, ap, D, f):
    """Clear diameter an opening (z0, z1) needs to pass field radius r with < 0.1 % clipped (0.5 erfc(1.55 sqrt 2) = 0.1 %)."""
    z0, z1 = ap
    worst = 0.0
    for i in range(6):
        z = z0 + (z1 - z0) * i / 5
        worst = max(worst, abs(chief_r(r, k, z, f)) + 1.55 * beam_w(D, f, z) / math.cos(k * r / f))
    return 2 * worst


def reach(dia, k, ap, D, f):
    """Largest field radius an opening of this diameter passes with < 0.1 % clipped."""
    lo, hi = 0.0, 120.0
    for _ in range(60):
        mid = (lo + hi) / 2
        z0, z1 = ap
        worst = 0.0
        for i in range(6):
            z = z0 + (z1 - z0) * i / 5
            s = dia / 2 - abs(chief_r(mid, k, z, f))
            worst = max(worst, 0.5 * erfc(math.sqrt(2) * s / (beam_w(D, f, z) / math.cos(k * mid / f))))
        lo, hi = (mid, hi) if worst < 1e-3 else (lo, mid)
    return lo


# --- the full machine (PR #266), as drawn ------------------------------------------------------------------------------
FULL = dict(
    name="full machine (PR #266): FTH160-1064, basiCube 20, IPG 2.5 mm collimator",
    f=160.0, D=2.5, galvo_rad=0.35, lens_field_half=110.6 / 2, lens_max_deg=28.0,
    k=(0.33, 0.48, 0.62),          # optics.md section 8.3: thin-lens bounds as drawn and their middle
    aps=[  # (name, z0, z1, drawn clear diameter), heights from optics.md sections 1.4 and 9.3
        ("lid bore", 120.0, 125.0, 56.0),
        ("drawer opening", 125.3, 127.0, 46.0),
        ("cover slide clear aperture (Edmund 36-299)", 127.0, 129.0, 42.5),
        ("field stop (S25, L75; M50 insert Ø41)", 131.0, 136.0, 36.0),
        ("window flange bore", 136.0, 146.47, 42.0),
        ("window clear aperture (Edmund 38-990)", 146.47, 156.0, 45.72),
        ("window retaining ring", 156.75, 163.0, 44.0),
    ],
)

# Field points: a sub-size flat bar laid along x. The machined blank is 104 x 13 mm (tensile-bars.md 1.3, plates.py), so its
# far corner is at (52, 6.5); a bar printed to net shape needs (50, 5). Plate edges for options A (Ø110, Ø120).
TARGETS = {
    "bar to net shape (100 x 10), corner": math.hypot(50.0, 5.0),
    "bar blank (104 x 13), corner": math.hypot(52.0, 6.5),
    "Ø110 plate edge": 55.0,
    "Ø120 plate edge": 60.0,
    "L75 plate edge (today's largest)": 38.1,
}


def run(m):
    f, D = m["f"], m["D"]
    res = dict(machine=m["name"], f=f, D_mm=D, spot_um=1000 * spot_d(D, f), targets={})
    for tname, r in TARGETS.items():
        th = r / f
        rec = dict(r_mm=r, optical_scan_rad=th, optical_scan_deg=math.degrees(th),
                   within_galvo=th <= m["galvo_rad"], within_lens_field_axis=r <= m["lens_field_half"],
                   within_lens_angle=math.degrees(th) <= m["lens_max_deg"], per_k={})
        for k in m["k"]:
            u = k * th
            per = {}
            for name, z0, z1, dia in m["aps"]:
                nd = need_d(r, k, (z0, z1), D, f)
                per[name] = dict(drawn_d=dia, needed_d=nd, passes=nd <= dia)
            rec["per_k"][f"{k:.2f}"] = dict(aoi_deg=math.degrees(u), elongation_pct=100 * (1 / math.cos(u) - 1), apertures=per,
                                           largest_needed_d=max(v["needed_d"] for v in per.values()))
        res["targets"][tname] = rec
    # reach of each opening as drawn
    res["reach_as_drawn"] = {f"{k:.2f}": {name: reach(dia, k, (z0, z1), D, f) for name, z0, z1, dia in m["aps"]} for k in m["k"]}
    return res


def table(res, target):
    t = res["targets"][target]
    ks = list(t["per_k"])
    L = [f"**{target}** (r = {t['r_mm']:.1f} mm; optical scan angle {t['optical_scan_deg']:.1f}° = {t['optical_scan_rad']:.3f} rad; "
         f"inside the galvo's range: {'yes' if t['within_galvo'] else 'NO'}; inside the lens's field along an axis: "
         f"{'yes' if t['within_lens_field_axis'] else 'NO'})", "",
         "| Opening | Drawn Ø | " + " | ".join(f"Needed Ø, k {k}" for k in ks) + " |",
         "|---|---|" + "---|" * len(ks)]
    for name in t["per_k"][ks[0]]["apertures"]:
        row = [name, f"{t['per_k'][ks[0]]['apertures'][name]['drawn_d']:g}"]
        for k in ks:
            a = t["per_k"][k]["apertures"][name]
            row.append(f"{a['needed_d']:.1f}" + ("" if a["passes"] else " ✗"))
        L.append("| " + " | ".join(row) + " |")
    L.append("| angle of incidence at the plate (spot elongation) | | " + " | ".join(
        f"{t['per_k'][k]['aoi_deg']:.1f}° ({t['per_k'][k]['elongation_pct']:.1f} %)" for k in ks) + " |")
    return L


# --- FT-1 (PR 294): off-axis plate under an f = 254 mm lens --------------------------------------------------------------
# PR 294 process/README.md R3.1: LINOS 4401-288-000-20 (EFL 254.4, field +/-0.309 rad), hurrySCAN 25 (galvo 1 scans x,
# +/-0.26 rad; galvo 2 scans y, +/-0.40 rad), IPG 5 mm collimator (76 um), k 0.58-0.86, the lens axis 30 mm toward -y of
# the plate center, the window stack centered at (0, -11) in the box: cover-slide holder Ø44 at z 130-131, the window's
# Ø45.72 clear aperture at z 152.0-161.6. The LINOS is flat-field corrected over +/-78.5 mm (process/README.md 1.2).
FT1 = dict(f=254.4, D=5.0, k=(0.58, 0.72, 0.86), gx=0.26, gy=0.40, field_half=78.5,
           # (name, z0, z1, drawn Ø, center offset from the window stack's center); the beam tube's heights are estimates
           aps=[("cover-slide holder", 130.0, 131.0, 44.0, (0.0, 0.0)), ("window clear aperture", 152.0, 161.6, 45.72, (0.0, 0.0)),
                ("beam tube center section (z est.)", 175.0, 285.0, 54.0, (0.0, -6.0))])


def _outline_circle(r, n=181):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _outline_rects(rects, n=53):
    pts = []
    for x0, x1, y0, y1 in rects:
        for i in range(n):
            x = x0 + (x1 - x0) * i / (n - 1)
            pts += [(x, y0), (x, y1)]
        for i in range(9):
            y = y0 + (y1 - y0) * i / 8
            pts += [(x0, y), (x1, y)]
    return pts


# FT-1's cases: (field points on the plate, lens axis, window-stack center). Plate coordinates in mm, the plate center at
# the origin, x the recoat direction, the cross-flow nozzle at -y. Bar blanks are 104 x 13 mm (plates.py).
FT1_CASES = {
    "FT-1 today: Ø40 plate": (_outline_circle(20.0), (0.0, -30.0), (0.0, -11.0)),
    "FT-1 today: Ø30 build area": (_outline_circle(15.0), (0.0, -30.0), (0.0, -11.0)),
    "FT-1 B: two 104 x 13 blanks on a 112 x 34 plate (axis 30 mm in front)":
        (_outline_rects([(-52, 52, -14, -1), (-52, 52, 1, 14)]), (0.0, -30.0), (0.0, -11.0)),
    "FT-1 B: the whole 112 x 34 plate (axis 30 mm in front)": (_outline_rects([(-56, 56, -17, 17)]), (0.0, -30.0), (0.0, -11.0)),
    "FT-1 A: two 104 x 13 blanks at y +/-22.5 on a Ø126 plate (axis on the center)":
        (_outline_rects([(-52, 52, 16, 29), (-52, 52, -29, -16)]), (0.0, 0.0), (0.0, 0.0)),
    # the plate's center is added so that the nearest point to the lens axis (which is on the plate) comes out as 0
    "FT-1 A: the whole Ø126 plate (axis on the center)": (_outline_circle(63.0) + [(0.0, 0.0)], (0.0, 0.0), (0.0, 0.0)),
}


def ft1_apertures(pts, axis, center, margin_w=2.0):
    """PR 294's model (process/README.md 1.3): the chief ray runs from an exit pupil on the lens axis, f/k above the focus, to
    the field point; the beam is counted to margin_w times its 1/e2 radius. Returns the per-axis scan angles, the nearest
    approach to the lens axis (back-reflection), and for each opening the radius it needs about the stack's center (its
    margin against what is drawn) and the diameter it would need if it were centered on the beam's own footprint."""
    m = FT1
    ax, ay = axis
    cx, cy = center
    rel = [(x - ax, y - ay) for x, y in pts]
    out = dict(axis=axis, stack_center=center)
    out["scan_x_rad"] = max(abs(u) for u, _ in rel) / m["f"]
    out["scan_y_rad"] = max(abs(v) for _, v in rel) / m["f"]
    out["scan_r_max_mm"] = max(math.hypot(u, v) for u, v in rel)
    out["nearest_to_axis_mm"] = min(math.hypot(u, v) for u, v in rel)
    out["within_galvos"] = out["scan_x_rad"] <= m["gx"] and out["scan_y_rad"] <= m["gy"]
    out["within_lens_field"] = max(abs(u) for u, _ in rel) <= m["field_half"] and max(abs(v) for _, v in rel) <= m["field_half"]
    per = {}
    for name, z0, z1, dia, (ox, oy) in m["aps"]:
        rec = {}
        acx, acy = (cx + ox, cy + oy) if center != axis else (cx, cy)
        for k in m["k"]:
            need_c, foot = 0.0, []
            for i in range(6):
                z = z0 + (z1 - z0) * i / 5
                w = beam_w(m["D"], m["f"], z)
                s = 1 - z * k / m["f"]
                for u, v in rel:
                    px, py = ax + u * s, ay + v * s
                    need_c = max(need_c, math.hypot(px - acx, py - acy) + margin_w * w)
                    foot.append((px, py, w))
            bx = 0.5 * (min(p[0] for p in foot) + max(p[0] for p in foot))
            by = 0.5 * (min(p[1] for p in foot) + max(p[1] for p in foot))
            need_own = max(math.hypot(px - bx, py - by) + margin_w * w for px, py, w in foot)
            span_x = max(p[0] + margin_w * p[2] for p in foot) - min(p[0] - margin_w * p[2] for p in foot)
            span_y = max(p[1] + margin_w * p[2] for p in foot) - min(p[1] - margin_w * p[2] for p in foot)
            rec[f"{k:.2f}"] = dict(needed_r_about_stack=need_c, margin_mm=dia / 2 - need_c, needed_d_own_center=2 * need_own,
                                   own_center=(round(bx, 2), round(by, 2)), footprint_x_by_y=(span_x, span_y))
        worst = max(rec.values(), key=lambda r: r["needed_r_about_stack"])
        per[name] = dict(drawn_d=dia, z=(z0, z1), per_k=rec, worst_margin_mm=worst["margin_mm"],
                         worst_needed_d_own=max(r["needed_d_own_center"] for r in rec.values()),
                         worst_footprint=tuple(max(r["footprint_x_by_y"][i] for r in rec.values()) for i in (0, 1)))
    out["apertures"] = per
    return out


# Full machine, options A and B: the beam's footprint (x and y extents, < 0.1 % clipped) at each opening of the lid stack
# for the bar blanks as laid out by plates.py, so a slot-shaped stop or a rectangular slide can be sized.
FULL_LAYOUTS = {
    "B: two 104 x 13 blanks on 112 x 34": [(-52, 52, -14, -1), (-52, 52, 1, 14)],
    "A: three 104 x 13 blanks on Ø120": [(-52, 52, -21.5, -8.5), (-52, 52, -6.5, 6.5), (-52, 52, 8.5, 21.5)],
}


def full_footprints(rects):
    m = FULL
    pts = _outline_rects(rects)
    out = {}
    for name, z0, z1, dia in m["aps"]:
        rec = {}
        for k in m["k"]:
            hx = hy = rmax = 0.0
            for i in range(6):
                z = z0 + (z1 - z0) * i / 5
                for x, y in pts:
                    r = math.hypot(x, y)
                    th = r / m["f"]
                    s = chief_r(r, k, z, m["f"]) / r if r > 0 else 1.0
                    e = 1.55 * beam_w(m["D"], m["f"], z) / math.cos(k * th)
                    hx, hy = max(hx, abs(x * s) + e), max(hy, abs(y * s) + e)
                    rmax = max(rmax, abs(r * s) + e)
            rec[f"{k:.2f}"] = dict(x_by_y=(2 * hx, 2 * hy), round_d=2 * rmax)
        out[name] = dict(drawn_d=dia, per_k=rec, worst_x_by_y=(max(v["x_by_y"][0] for v in rec.values()), max(v["x_by_y"][1] for v in rec.values())),
                         worst_round_d=max(v["round_d"] for v in rec.values()))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = run(FULL)
    res["full_footprints"] = {n: full_footprints(r) for n, r in FULL_LAYOUTS.items()}
    ft1 = {name: ft1_apertures(*case) for name, case in FT1_CASES.items()}
    res["ft1"] = ft1
    (OUT / "optics_reach.json").write_text(json.dumps(res, indent=1))
    L = ["# Scan reach and lid-stack openings for a 100 mm sub-size bar (full machine)", "",
         f"Written by `analysis/tensile/optics_reach.py` (issue #338). Machine: {res['machine']}; spot {res['spot_um']:.0f} µm. "
         "Method as `analysis/optics/beam_path.py` section D: Gaussian beam on the chief ray, k = chief-ray angle at the plate / "
         "optical scan angle, < 0.1 % clipped. ✗ = the drawn opening clips it.", ""]
    for tgt in ("bar blank (104 x 13), corner", "bar to net shape (100 x 10), corner", "Ø120 plate edge"):
        L += table(res, tgt) + [""]
    L += ["Reach of each opening as drawn (largest field radius passed, mm):", "",
          "| Opening | " + " | ".join(f"k {k}" for k in res["reach_as_drawn"]) + " |", "|---|" + "---|" * len(res["reach_as_drawn"])]
    for name, *_ in FULL["aps"]:
        L.append(f"| {name} | " + " | ".join(f"{res['reach_as_drawn'][k][name]:.1f}" for k in res["reach_as_drawn"]) + " |")
    L += ["", "## Options A and B: the beam's footprint at each opening (mm)", "",
          "x × y extent of the beam over the bar blanks, < 0.1 % clipped, the largest over k 0.33–0.62, and the round opening "
          "that would pass it (centered on the lens axis).", "",
          "| Opening | Drawn Ø | " + " | ".join(f"{n}: x × y; round Ø" for n in FULL_LAYOUTS) + " |", "|---|---|" + "---|" * len(FULL_LAYOUTS)]
    for name, *_ in FULL["aps"]:
        row = [name, f"{dict((a[0], a[3]) for a in FULL['aps'])[name]:g}"]
        for n in FULL_LAYOUTS:
            f_ = res["full_footprints"][n][name]
            row.append(f"{f_['worst_x_by_y'][0]:.0f} × {f_['worst_x_by_y'][1]:.0f}; {f_['worst_round_d']:.0f}")
        L.append("| " + " | ".join(row) + " |")
    L += ["", "# FT-1 (PR 294): scan angles and the window stack", "",
          "f = 254.4 mm (LINOS F-Theta-Ronar, flat field ±78.5 mm), hurrySCAN 25 (galvo 1 on x ±0.26 rad, galvo 2 on y ±0.40 rad), "
          "5 mm beam. PR 294's model: the chief ray from an exit pupil on the lens axis f/k above the focus, k 0.58–0.86, the beam "
          "counted to 2w. Checked against PR 294 at the Ø40 plate's edge: the cover-slide holder 3.3 mm to spare here, 2.8 mm in "
          "its CAD distance; the window's clear aperture 5.2 mm here, 5.4 mm in its analytic check.", "",
          "| Case | Scan x / y (rad) | Farthest / nearest point from the lens axis (mm) | Cover-slide holder Ø44: margin (mm); Ø needed if centered on the beam | Window CA Ø45.72: margin; Ø needed | Beam tube Ø54: margin; Ø needed | Beam footprint at the window, x × y (mm) |",
          "|---|---|---|---|---|---|---|"]
    for name, r in ft1.items():
        a = r["apertures"]
        cells = [f"{v['worst_margin_mm']:+.1f}; {v['worst_needed_d_own']:.0f}" for v in a.values()]
        fp = a["window clear aperture"]["worst_footprint"]
        L.append(f"| {name} | {r['scan_x_rad']:.3f} / {r['scan_y_rad']:.3f} | {r['scan_r_max_mm']:.0f} / {r['nearest_to_axis_mm']:.0f} | "
                 + " | ".join(cells) + f" | {fp[0]:.0f} × {fp[1]:.0f} |")
    L += ["", "Negative margin: the drawn opening clips the beam. For the Ø126 plate the lens axis is on the plate center, so the "
          "whole plate's nearest point is 0 mm; the bars are kept 16 mm or more off it (PR 294's back-reflection rule, "
          "process/README.md R3.1)."]
    (OUT / "optics_reach.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
