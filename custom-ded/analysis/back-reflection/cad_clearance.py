#!/usr/bin/env python3
"""Where the light that escapes the nozzle goes, against the coaxial-head CAD child's parts (issue 514 -> PR 531).

The tracer stops at the nozzle: light that leaves the nozzle region is booked as `chamber`. This script follows that
light a little further, through the parts the CAD child draws around the head (custom-ded/cad/coaxial_head.py on PR
531's branch, DIM read 2026-12-17 at commit 96bf6a80): the head's own body above the nozzle, the silicone boot and
its collar, and the level seal plate (the bellows' top flange). It reports, for the cases that matter, how much of
the escaping light lands on each, and the directions and irradiance of the rest, which goes on to the chamber's
walls and roof.

The parts are simplified (estimate): solids of revolution about the head axis, with the window block and the
focusing module as cylinders of their half-width (their corners are ignored), the boot as a cone from its collar to
the plate's hole, and the plate as a level annulus, centered over the pool, from the hole to its rim. Head C (the
CAD child's head, with its nozzle) by default.

    python cad_clearance.py            # 1 min; writes out/cad_clearance.json and out/cad_clearance.md
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402
import materials as M  # noqa: E402
import surfaces as S  # noqa: E402
from run_bead import SHAPES  # noqa: E402

WHICH = H.head_arg() if any(a.startswith("--head") for a in sys.argv) else "C"
N = 100_000
CAD = "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/96bf6a80/custom-ded/cad/coaxial_head.py"

# The CAD child's parts, head frame: s = height above the nozzle tip along the head axis, r = radius (mm)
BODY = [  # (s from, s to, radius): the head above the nozzle's flange, as drawn
    (48.5, 71.0, 22.0),     # nozzle neck, D44
    (71.0, 119.2, 26.0),    # nozzle holder, D52
    (119.2, 133.4, 37.0),   # centering ring, D74
    (133.4, 160.2, 38.0),   # window block, 76 x 69 (half the width)
    (160.2, 165.2, 38.0),   # transition, 76
    (165.2, 295.5, 41.5),   # focusing module, 83 x 81
    (295.5, 619.0, 58.0),   # splitter cube and above (wider; only reached outside the plate)
]
COLLAR = (200.0, 212.0, 64.0)           # boot collar on the focusing module
BOOT = (212.0, 66.0, 262.0, 82.0)       # silicone boot: r 66 at the collar to r 82 at the plate's hole
PLATE_S, PLATE_R = 262.0, 155.0         # seal plate: level, its lower face 262 above the tip when vertical, OD 310
STEP, T_MAX = 1.0, 900.0


def r_body(s):
    r = np.zeros_like(s)
    for s0, s1, rr in BODY:
        r = np.where((s >= s0) & (s < s1), rr, r)
    return r


def classify(esc, work, h):
    """First CAD part each escaping ray meets: 'head body', 'boot collar', 'boot', 'seal plate' or 'clear'.
    Returns the labels and, for every ray, its direction in the machine frame."""
    d_s = work.to_s(esc.d)
    lab = np.full(len(esc), "clear", dtype=object)
    at_plate = np.full((len(esc), 2), np.nan)                           # where a ray meets the plate (machine x, y)
    plate_z = h.standoff + PLATE_S        # the plate stays level: its height above the pool doesn't change with tilt
    ts = np.arange(0.5, T_MAX, STEP)
    for i0 in range(0, len(esc), 2000):
        p, d = esc.p[i0:i0 + 2000], esc.d[i0:i0 + 2000]
        q = p[:, None, :] + ts[None, :, None] * d[:, None, :]          # head frame samples
        s = q[..., 2] - h.standoff
        r = np.hypot(q[..., 0], q[..., 1])
        qm = q @ work.Rm                                                 # machine frame (to_s)
        zm, rm = qm[..., 2], np.hypot(qm[..., 0], qm[..., 1])
        hit = {"head body": (s >= BODY[0][0]) & (r < r_body(s)),
               "boot collar": (s >= COLLAR[0]) & (s <= COLLAR[1]) & (r < COLLAR[2]),
               "boot": (s >= BOOT[0]) & (s <= BOOT[2]) & (r < BOOT[1] + (BOOT[3] - BOOT[1]) * (s - BOOT[0]) /
                                                          (BOOT[2] - BOOT[0])),
               "seal plate": (zm >= plate_z) & (rm <= PLATE_R)}
        past = zm >= plate_z                                             # above the plate's level: done
        first = {k: np.where(v.any(axis=1), v.argmax(axis=1), 10 ** 9) for k, v in hit.items()}
        stop = np.where(past.any(axis=1), past.argmax(axis=1), 10 ** 9)
        best = np.full(len(p), 10 ** 9)
        for k, idx in first.items():
            take = (idx < best) & (idx <= stop)
            lab[i0:i0 + 2000][take] = k
            best = np.where(take, idx, best)
        on_plate = lab[i0:i0 + 2000] == "seal plate"
        j = np.nonzero(on_plate)[0]
        at_plate[i0 + j] = qm[j, best[j], :2]
    return lab, d_s, at_plate


def wpct(x, w, ps):
    o = np.argsort(x)
    c = np.cumsum(w[o]) / w.sum()
    return [float(x[o][min(np.searchsorted(c, p), len(o) - 1)]) for p in ps]


def main():
    cu, st = M.states("Cu"), M.steel_states()
    h = H.trim_focus(H.make(WHICH, defocus=19.0))

    def bead(tilt, az):
        return S.Bead(mat_pool=cu["liquid_hi"], mat_solid=cu["hot"], mat_sub=cu["oxidized"], mode="plate",
                      hatch=1.2, tilt_deg=tilt, azim_deg=az, **SHAPES["low"])

    cases = [("depositing, pushing (the beam points along the travel)", 10, bead(10, 270)),
             ("depositing, pushing, 15°", 15, bead(15, 270)),
             ("depositing, head leaning across the track", 10, bead(10, 0)),
             ("depositing, dragging (the wrong way)", 10, bead(10, 90)),
             ("depositing with a level head", 0, bead(0, 270)),
             ("start pad: grit-blasted 316", 10, S.Plane(st["oxidized"], sigma=0.4, tilt_deg=10, azim_deg=270)),
             ("bare polished Cu plate (no start pad)", 10, S.Plane(cu["polished"], tilt_deg=10, azim_deg=270))]
    rows = []
    for i, (label, tilt, work) in enumerate(cases):
        tal, ex = H.run(h, work, n=N, seed=700 + i, record=True)
        esc = ex["escape"]
        lab, d_s, at_plate = classify(esc, work, h)
        up = d_s[:, 2] > 0
        beam = work.to_s(np.array([[0.0, 0.0, -1.0]]))[0]
        phi_b = math.atan2(beam[1], beam[0]) if tilt else 0.0
        parts = {k: round(float(esc.w[(lab == k) & up].sum()), 1)
                 for k in ("head body", "boot collar", "boot", "seal plate", "clear")}
        # directions of the clear light: polar from straight up, azimuth from the way the beam points
        m = (lab == "clear") & up
        row = dict(case=label, tilt=tilt, escaping_W=round(float(esc.w[up].sum()), 1), parts_W=parts,
                   chamber_in_tracer_W=round(tal.get("chamber", 0.0), 1), fiber_end_W=round(
                       sum(tal.get(k, 0.0) for k in ("core", "cladding", "fiber_unguided", "ferrule", "qbh_face")), 1))
        if esc.w[up].sum() > 1.0:                      # all the escaping light, before any CAD part
            pol_a = np.degrees(np.arccos(np.clip(d_s[up][:, 2], -1, 1)))
            az_a = (np.degrees(np.arctan2(d_s[up][:, 1], d_s[up][:, 0]) - phi_b) + 180.0) % 360.0 - 180.0
            row["escaping_polar_deg_p1_p50_p99"] = [round(x, 1) for x in wpct(pol_a, esc.w[up], (0.01, 0.5, 0.99))]
            row["escaping_azimuth_deg_p1_p50_p99"] = [round(x, 1) for x in wpct(az_a, esc.w[up], (0.01, 0.5, 0.99))]
        mp = (lab == "seal plate") & up
        if esc.w[mp].sum() > 1.0:                      # where on the plate's underside it lands
            xy = at_plate[mp]
            rr = np.hypot(xy[:, 0], xy[:, 1])
            aa = (np.degrees(np.arctan2(xy[:, 1], xy[:, 0]) - phi_b) + 180.0) % 360.0 - 180.0
            row["plate_hit_r_mm_p1_p50_p99"] = [round(x, 0) for x in wpct(rr, esc.w[mp], (0.01, 0.5, 0.99))]
            row["plate_hit_azimuth_deg_p1_p50_p99"] = [round(x, 0) for x in wpct(aa, esc.w[mp], (0.01, 0.5, 0.99))]
        if esc.w[m].sum() > 1.0:
            w, d = esc.w[m], d_s[m]
            pol = np.degrees(np.arccos(np.clip(d[:, 2], -1, 1)))
            az = (np.degrees(np.arctan2(d[:, 1], d[:, 0]) - phi_b) + 180.0) % 360.0 - 180.0
            row["clear_polar_deg_p1_p50_p99"] = [round(x, 1) for x in wpct(pol, w, (0.01, 0.5, 0.99))]
            row["clear_azimuth_deg_p1_p50_p99"] = [round(x, 1) for x in wpct(az, w, (0.01, 0.5, 0.99))]
            # peak irradiance 300 mm from the pool: 2° x 2° direction bins (each 10.5 x 10.5 mm there)
            hb, _, _ = np.histogram2d(pol, az, bins=[np.arange(0, 92, 2), np.arange(-180, 182, 2)], weights=w)
            area_cm2 = (300 * math.radians(2)) ** 2 / 100 * np.sin(np.radians(np.arange(1, 91, 2)))[:, None]
            row["peak_W_per_cm2_at_300mm"] = round(float((hb / np.maximum(area_cm2, 1e-9)).max()), 1)
        rows.append(row)
        print(f"{label:58s} escaping {row['escaping_W']:6.1f} W -> {parts}; clear polar "
              f"{row.get('clear_polar_deg_p1_p50_p99')}, azimuth {row.get('clear_azimuth_deg_p1_p50_p99')}, "
              f"peak {row.get('peak_W_per_cm2_at_300mm')} W/cm2", flush=True)
    out = dict(head=WHICH, n_rays=N, cad_source=CAD, parts=dict(body=BODY, collar=COLLAR, boot=BOOT,
                                                                 plate=dict(s=PLATE_S, r=PLATE_R)), rows=rows)
    (HERE / "out" / H.out_name("cad_clearance", WHICH)).write_text(json.dumps(out, indent=1))
    L = ["# Escaping light against the CAD child's parts (generated by cad_clearance.py)\n",
         f"Head {WHICH}, 1 kW, focus 19 mm above the work. 'Escaping' = what leaves the nozzle region going up (the "
         "tracer's `chamber`); it is then followed through the CAD child's head body, boot collar, silicone boot "
         f"and seal plate ([coaxial_head.py at 96bf6a80]({CAD}); simplified, estimate). Polar: degrees from "
         "straight up; azimuth: degrees from the way the beam points (0 = the push direction, the travel when "
         "pushing; with the CAD's positive tilt, world -X). W, and W/cm2 300 mm from the pool.\n",
         "| Case | Tilt | Fiber end | Escaping | Head body | Boot collar | Boot | Seal plate | Clear | Clear: polar "
         "p1 / p50 / p99 | azimuth p1 / p50 / p99 | Peak at 300 mm | On the plate: radius, mm | azimuth |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---|---|"]
    for r in rows:
        p = r["parts_W"]
        pol = r.get("clear_polar_deg_p1_p50_p99")
        az = r.get("clear_azimuth_deg_p1_p50_p99")
        L.append(f"| {r['case']} | {r['tilt']}° | {r['fiber_end_W']:.0f} | {r['escaping_W']:.0f} | "
                 f"{p['head body']:.0f} | {p['boot collar']:.0f} | {p['boot']:.0f} | {p['seal plate']:.0f} | "
                 f"{p['clear']:.0f} | " + (" / ".join(f"{x:.0f}" for x in pol) if pol else "-") + " | "
                 + (" / ".join(f"{x:.0f}" for x in az) if az else "-") + " | "
                 + (f"{r['peak_W_per_cm2_at_300mm']:.0f}" if "peak_W_per_cm2_at_300mm" in r else "-") + " | "
                 + (" / ".join(f"{x:.0f}" for x in r["plate_hit_r_mm_p1_p50_p99"]) if "plate_hit_r_mm_p1_p50_p99" in r
                    else "-") + " | "
                 + (" / ".join(f"{x:.0f}" for x in r["plate_hit_azimuth_deg_p1_p50_p99"])
                    if "plate_hit_azimuth_deg_p1_p50_p99" in r else "-") + " |")
    (HERE / "out" / H.out_name("cad_clearance", WHICH, ext=".md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
