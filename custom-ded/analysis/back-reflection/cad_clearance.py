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

The named cases use the low bead on a plate. A second pass ("the push sector") traces every push bead, the 27 of
run_bead.py (3 settings x 3 shapes x 3 directions within 45° of the push) at 10° and 15°, and pools their escaping
light: how much falls outside the keep-out cone this README first gave the CAD child (KEEP_OUT) and outside the zone
that replaced it (KEEP_OUT_ZONE, README §7), and the most any one bead puts on each part. The parts and the
directions cover the light that leaves going up. Light that leaves going down (below the horizontal: off a tall bead
on a thin wall, down past its flank) is counted, as 'down', but not followed (fix of 2026-12-18, from the README
review: the first version reported only the light going up).

    python cad_clearance.py [--head C|B]   # about 5 min; writes out/cad_clearance_headC.json and .md (Head C, default)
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
from run_bead import MODES, SHAPES  # noqa: E402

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
KEEP_OUT = dict(polar=(15.0, 45.0), azimuth=60.0)   # the keep-out cone first given (§7 now has a zone): from vertical, either side
                                                    # of the push direction
KEEP_OUT_ZONE = dict(polar=(15.0, 90.0), azimuth=110.0)   # the zone README §7 gives the CAD child now
N_SECTOR = 20_000                                   # rays for each bead of the push-sector pass
SECTOR_AZIMS = (240, 270, 300)                      # the push sector's directions in run_bead.py (270 = straight push)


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
                   down_W=round(float(esc.w[~up].sum()), 1),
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
    sector = push_sector(h, cu)
    out = dict(head=WHICH, n_rays=N, cad_source=CAD, parts=dict(body=BODY, collar=COLLAR, boot=BOOT,
                                                                 plate=dict(s=PLATE_S, r=PLATE_R)), rows=rows,
               keep_out=KEEP_OUT, push_sector=sector)
    (HERE / "out" / H.out_name("cad_clearance", WHICH)).write_text(json.dumps(out, indent=1))
    L = ["# Escaping light against the CAD child's parts (generated by cad_clearance.py)\n",
         f"Head {WHICH}, 1 kW, focus 19 mm above the work. 'Escaping' = what leaves the nozzle region going up (the "
         "tracer's `chamber` counts it, and also 'down': light that leaves below the horizontal, which is not followed "
         "further); it is then followed through the CAD child's head body, boot collar, silicone boot "
         f"and seal plate ([coaxial_head.py at 96bf6a80]({CAD}); simplified, estimate). Polar: degrees from "
         "straight up; azimuth: degrees from the way the beam points (0 = the push direction, the travel when "
         "pushing; with the CAD's positive tilt, world -X). W, and W/cm2 300 mm from the pool.\n",
         "| Case | Tilt | Fiber end | Escaping | Down | Head body | Boot collar | Boot | Seal plate | Clear | Clear: polar "
         "p1 / p50 / p99 | azimuth p1 / p50 / p99 | Peak at 300 mm | On the plate: radius, mm | azimuth |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---|---|"]
    for r in rows:
        p = r["parts_W"]
        pol = r.get("clear_polar_deg_p1_p50_p99")
        az = r.get("clear_azimuth_deg_p1_p50_p99")
        L.append(f"| {r['case']} | {r['tilt']}° | {r['fiber_end_W']:.0f} | {r['escaping_W']:.0f} | {r['down_W']:.0f} | "
                 f"{p['head body']:.0f} | {p['boot collar']:.0f} | {p['boot']:.0f} | {p['seal plate']:.0f} | "
                 f"{p['clear']:.0f} | " + (" / ".join(f"{x:.0f}" for x in pol) if pol else "-") + " | "
                 + (" / ".join(f"{x:.0f}" for x in az) if az else "-") + " | "
                 + (f"{r['peak_W_per_cm2_at_300mm']:.0f}" if "peak_W_per_cm2_at_300mm" in r else "-") + " | "
                 + (" / ".join(f"{x:.0f}" for x in r["plate_hit_r_mm_p1_p50_p99"]) if "plate_hit_r_mm_p1_p50_p99" in r
                    else "-") + " | "
                 + (" / ".join(f"{x:.0f}" for x in r["plate_hit_azimuth_deg_p1_p50_p99"])
                    if "plate_hit_azimuth_deg_p1_p50_p99" in r else "-") + " |")
    L += ["", f"**The push sector, every bead** ({N_SECTOR:,} rays each): the 27 beads of run_bead.py (3 settings x 3 "
          "shapes x 3 directions within 45° of the push), the escaping light pooled. 'Outside the cone' = escaping light "
          f"outside {KEEP_OUT['polar'][0]:.0f}-{KEEP_OUT['polar'][1]:.0f}° from vertical and ±{KEEP_OUT['azimuth']:.0f}° "
          "of the push direction (the keep-out cone this README first gave the CAD child); 'outside the zone' = outside "
          f"{KEEP_OUT_ZONE['polar'][0]:.0f}-{KEEP_OUT_ZONE['polar'][1]:.0f}° and ±{KEEP_OUT_ZONE['azimuth']:.0f}° (the zone "
          "README §7 gives it now). 'Down' = light leaving below the horizontal, not followed.\n",
          "| Tilt | Escaping, mean (W) | Escaping: polar p1 / p50 / p99 | azimuth p1 / p50 / p99 | Outside the cone: "
          "pooled / worst bead | Worst bead for it | Over 60° from vertical: pooled / most, one bead | Peak at 300 mm, "
          "one bead (W/cm2) | Most on the seal plate, one bead (W) | Most on the head body | Most on the boot and "
          "collar | Outside the zone: pooled / most, one bead | Down: pooled / most, one bead |",
          "|---:|---:|---|---|---|---|---|---:|---:|---:|---:|---|---|"]
    for t in sector:
        L.append(f"| {t['tilt']}° | {t['escaping_mean_W']:.0f} | "
                 + " / ".join(f"{x:.0f}" for x in t["escaping_polar_deg_p1_p50_p99"]) + " | "
                 + " / ".join(f"{x:.0f}" for x in t["escaping_azimuth_deg_p1_p50_p99"]) + " | "
                 f"{t['outside_cone_share_pooled'] * 100:.1f} % / {t['outside_cone_worst']['share'] * 100:.0f} % "
                 f"({t['outside_cone_worst']['W']:.0f} W) | {t['outside_cone_worst']['bead']} | "
                 f"{t['over_60deg_share_pooled'] * 100:.1f} % / {t['over_60deg_most_W']:.0f} W | "
                 f"{t['peak_W_per_cm2_at_300mm_most']:.0f} | "
                 f"{t['most_W']['seal plate']:.0f} | {t['most_W']['head body']:.0f} | "
                 f"{t['most_W']['boot'] + t['most_W']['boot collar']:.0f} | "
                 f"{t['outside_zone_share_pooled'] * 100:.1f} % / {t['outside_zone_most_W']:.0f} W | "
                 f"{t['down_share_pooled'] * 100:.1f} % / {t['down_most']['W']:.0f} W ({t['down_most']['bead']}) |")
    L += [""] + [f"- {t['tilt']}°: the peak irradiance comes from {t['peak_most_bead']['bead']} "
                 f"({t['peak_most_bead']['W_per_cm2']:.0f} W/cm2 300 mm away); the most light over 60° from vertical "
                 f"from {t['over_60deg_most_bead']['bead']} ({t['over_60deg_most_bead']['W']:.0f} W, peaking at "
                 f"{t['over_60deg_most_bead']['peak_W_per_cm2']:.0f} W/cm2)" for t in sector]
    L += [""] + [f"- {t['tilt']}°: on the seal plate, pooled over the beads: radius "
                 + " / ".join(f"{x:.0f}" for x in t["plate_hit_r_mm_p1_p50_p99"]) + " mm, azimuth "
                 + " / ".join(f"{x:.0f}" for x in t["plate_hit_azimuth_deg_p1_p50_p99"]) + "° (p1 / p50 / p99)"
                 for t in sector if t["plate_hit_r_mm_p1_p50_p99"]]
    L += ["", "By setting and by shape (escaping light, pooled over the rest): polar p1 / p50 / p99, the share outside "
          "the cone, and the share over 60° from vertical:", ""]
    for t in sector:
        L.append(f"- {t['tilt']}°: " + "; ".join(
            f"{m}: {' / '.join(f'{x:.0f}' for x in v['polar_p1_p50_p99'])}°, {v['outside_cone_share'] * 100:.0f} %, "
            f"{v['over_60deg_share'] * 100:.0f} %" for m, v in t["by_group"].items()))
    (HERE / "out" / H.out_name("cad_clearance", WHICH, ext=".md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


def push_sector(h, cu):
    """Every push bead at 10° and 15°: the escaping light pooled, its share outside KEEP_OUT, and the most any one
    bead puts on each CAD part."""
    res = []
    seed = 900
    for tilt in (10, 15):
        pol_all, az_all, w_all, per, by_set = [], [], [], [], {}
        pr_all, pa_all, pw_all = [], [], []               # where the light meets the seal plate, pooled
        for mode in MODES:
            for shape in SHAPES:
                for az0 in SECTOR_AZIMS:
                    seed += 1
                    work = S.Bead(mat_pool=cu["liquid_hi"], mat_solid=cu["hot"], mat_sub=cu["oxidized"], mode=mode,
                                  hatch=1.2, tilt_deg=tilt, azim_deg=az0, **SHAPES[shape])
                    tal, ex = H.run(h, work, n=N_SECTOR, seed=seed, record=True)
                    esc = ex["escape"]
                    lab, d_s, at_plate = classify(esc, work, h)
                    up = d_s[:, 2] > 0
                    # azimuth from the push direction (the travel), as in the named cases: 0 = the way the beam points
                    beam = work.to_s(np.array([[0.0, 0.0, -1.0]]))[0]
                    phi_b = math.atan2(beam[1], beam[0])
                    w = esc.w[up]                                 # W at 1 kW (each ray carries P / n)
                    pol = np.degrees(np.arccos(np.clip(d_s[up][:, 2], -1, 1)))
                    az = (np.degrees(np.arctan2(d_s[up][:, 1], d_s[up][:, 0]) - phi_b) + 180.0) % 360.0 - 180.0
                    inside = (pol >= KEEP_OUT["polar"][0]) & (pol <= KEEP_OUT["polar"][1]) & \
                             (np.abs(az) <= KEEP_OUT["azimuth"])
                    in_zone = (pol >= KEEP_OUT_ZONE["polar"][0]) & (pol <= KEEP_OUT_ZONE["polar"][1]) & \
                              (np.abs(az) <= KEEP_OUT_ZONE["azimuth"])
                    parts = {k: float(esc.w[(lab == k) & up].sum())
                             for k in ("head body", "boot collar", "boot", "seal plate", "clear")}
                    # irradiance 300 mm from the pool, all the escaping light: 2° x 2° direction bins, as above
                    hb, _, _ = np.histogram2d(pol, az, bins=[np.arange(0, 92, 2), np.arange(-180, 182, 2)], weights=w)
                    area_cm2 = (300 * math.radians(2)) ** 2 / 100 * np.sin(np.radians(np.arange(1, 91, 2)))[:, None]
                    low = pol > 60.0                              # near the horizontal: under the plate's rim, out
                    per.append(dict(bead=f"{mode}, {shape}, {az0}°", escaping_W=round(float(w.sum()), 1),
                                    down_W=round(float(esc.w[~up].sum()), 1),
                                    outside_zone_W=round(float(w[~in_zone].sum()), 1),
                                    outside_W=round(float(w[~inside].sum()), 1),
                                    outside_share=round(float(w[~inside].sum() / max(w.sum(), 1e-9)), 4),
                                    over_60deg_W=round(float(w[low].sum()), 1),
                                    peak_W_per_cm2_at_300mm=round(float((hb / np.maximum(area_cm2, 1e-9)).max()), 1),
                                    parts_W={k: round(v, 1) for k, v in parts.items()}))
                    pol_all.append(pol), az_all.append(az), w_all.append(w)
                    mp = (lab == "seal plate") & up
                    if mp.any():
                        xy = at_plate[mp]
                        pr_all.append(np.hypot(xy[:, 0], xy[:, 1]))
                        pa_all.append((np.degrees(np.arctan2(xy[:, 1], xy[:, 0]) - phi_b) + 180.0) % 360.0 - 180.0)
                        pw_all.append(esc.w[mp])
                    for key, grp in (("setting", mode), ("shape", shape)):
                        b = by_set.setdefault((key, grp), dict(pol=[], w=[], out=0.0, tot=0.0, low=0.0))
                        b["pol"].append(pol), b["w"].append(w)
                        b["out"] += float(w[~inside].sum())
                        b["tot"] += float(w.sum())
                        b["low"] += float(w[low].sum())
        pol, az, w = np.concatenate(pol_all), np.concatenate(az_all), np.concatenate(w_all)
        inside = (pol >= KEEP_OUT["polar"][0]) & (pol <= KEEP_OUT["polar"][1]) & (np.abs(az) <= KEEP_OUT["azimuth"])
        worst = max(per, key=lambda r: r["outside_W"])
        in_zone = (pol >= KEEP_OUT_ZONE["polar"][0]) & (pol <= KEEP_OUT_ZONE["polar"][1]) & \
                  (np.abs(az) <= KEEP_OUT_ZONE["azimuth"])
        down_tot = sum(r["down_W"] for r in per)
        most_down = max(per, key=lambda r: r["down_W"])
        most_peak = max(per, key=lambda r: r["peak_W_per_cm2_at_300mm"])
        most_low = max(per, key=lambda r: r["over_60deg_W"])
        res.append(dict(
            tilt=tilt, beads=len(per), escaping_mean_W=round(float(w.sum()) / len(per), 1),
            escaping_polar_deg_p1_p50_p99=[round(x, 1) for x in wpct(pol, w, (0.01, 0.5, 0.99))],
            escaping_azimuth_deg_p1_p50_p99=[round(x, 1) for x in wpct(az, w, (0.01, 0.5, 0.99))],
            outside_cone_share_pooled=round(float(w[~inside].sum() / w.sum()), 4),
            outside_zone_share_pooled=round(float(w[~in_zone].sum() / w.sum()), 4),
            outside_zone_most_W=max(r["outside_zone_W"] for r in per),
            down_share_pooled=round(down_tot / (down_tot + float(w.sum())), 4),
            down_most=dict(bead=most_down["bead"], W=most_down["down_W"]),
            peak_most_bead=dict(bead=most_peak["bead"], W_per_cm2=most_peak["peak_W_per_cm2_at_300mm"]),
            over_60deg_most_bead=dict(bead=most_low["bead"], W=most_low["over_60deg_W"],
                                      peak_W_per_cm2=most_low["peak_W_per_cm2_at_300mm"]),
            outside_cone_worst=dict(bead=worst["bead"], W=worst["outside_W"], share=worst["outside_share"]),
            over_60deg_share_pooled=round(float(w[pol > 60.0].sum() / w.sum()), 4),
            plate_hit_r_mm_p1_p50_p99=[round(x, 0) for x in wpct(np.concatenate(pr_all), np.concatenate(pw_all),
                                                                  (0.01, 0.5, 0.99))] if pr_all else None,
            plate_hit_azimuth_deg_p1_p50_p99=[round(x, 0) for x in wpct(np.concatenate(pa_all), np.concatenate(pw_all),
                                                                         (0.01, 0.5, 0.99))] if pr_all else None,
            over_60deg_most_W=max(r["over_60deg_W"] for r in per),
            peak_W_per_cm2_at_300mm_most=max(r["peak_W_per_cm2_at_300mm"] for r in per),
            most_W={k: round(max(r["parts_W"][k] for r in per), 1)
                    for k in ("head body", "boot collar", "boot", "seal plate", "clear")},
            by_group={f"{k[0]} {k[1]}": dict(polar_p1_p50_p99=[round(x, 1) for x in wpct(np.concatenate(v["pol"]),
                                                                                         np.concatenate(v["w"]),
                                                                                         (0.01, 0.5, 0.99))],
                                             outside_cone_share=round(v["out"] / max(v["tot"], 1e-9), 4),
                                             over_60deg_share=round(v["low"] / max(v["tot"], 1e-9), 4))
                      for k, v in by_set.items()},
            beads_detail=per))
        print(f"push sector {tilt}°: pooled outside the cone {res[-1]['outside_cone_share_pooled'] * 100:.1f} %, "
              f"worst {worst}", flush=True)
    return res


if __name__ == "__main__":
    main()
