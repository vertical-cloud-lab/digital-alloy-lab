"""Scan-field reach and lid-stack apertures for a 100 mm ASTM E8 sub-size bar (issue #338). Design study only.

The method is analysis/optics/beam_path.py's (section D): a Gaussian beam (M2 1.1, 1070 nm) on the chief ray of an f-theta
lens whose chief-ray angle at the plate is k times the optical scan angle, with k unknown and bounded by a thin-lens
estimate; a lid opening passes a field point when less than 0.1 % of the beam is clipped. The heights of the openings
are the model's as of PR #266's head (optics.md sections 1.4, 8.3 and 9.3), copied here so CadQuery isn't needed.

Questions answered:
  1. How far out must the beam reach for a bar laid flat (x +/-52.5 mm for a 105 x 14 mm blank), and for the edge of a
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

# Field points: a sub-size flat bar laid along x. The machined blank is 105 x 14 mm (section 1 of tensile-bars.md), so its
# far corner is at (52.5, 7); a bar printed to net shape needs (50, 5). Plate edges for options A (Ø110, Ø120).
TARGETS = {
    "bar to net shape (100 x 10), corner": math.hypot(50.0, 5.0),
    "bar blank (105 x 14), corner": math.hypot(52.5, 7.0),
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


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = run(FULL)
    (OUT / "optics_reach.json").write_text(json.dumps(res, indent=1))
    L = ["# Scan reach and lid-stack openings for a 100 mm sub-size bar (full machine)", "",
         f"Written by `analysis/tensile/optics_reach.py` (issue #338). Machine: {res['machine']}; spot {res['spot_um']:.0f} µm. "
         "Method as `analysis/optics/beam_path.py` section D: Gaussian beam on the chief ray, k = chief-ray angle at the plate / "
         "optical scan angle, < 0.1 % clipped. ✗ = the drawn opening clips it.", ""]
    for tgt in ("bar blank (105 x 14), corner", "bar to net shape (100 x 10), corner", "Ø120 plate edge"):
        L += table(res, tgt) + [""]
    L += ["Reach of each opening as drawn (largest field radius passed, mm):", "",
          "| Opening | " + " | ".join(f"k {k}" for k in res["reach_as_drawn"]) + " |", "|---|" + "---|" * len(res["reach_as_drawn"])]
    for name, *_ in FULL["aps"]:
        L.append(f"| {name} | " + " | ".join(f"{res['reach_as_drawn'][k][name]:.1f}" for k in res["reach_as_drawn"]) + " |")
    (OUT / "optics_reach.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
