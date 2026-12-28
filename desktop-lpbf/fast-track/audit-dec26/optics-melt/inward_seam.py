"""Where do hatch-vector ends land once the supervisor's 'inward' back-reflection rule has turned the recipe?

Own check for the Dec 26 audit (optics-melt). It reads only the committed build file's vectors
(process/out/build_t3_three_bars_11mm.npz at PR 294's head) and applies the rule as the code states it
(control/ftctl/backref.py::_turn at 499a3a4): a hatch vector whose perpendicular foot from the lens axis falls inside
it is cut there and both halves are scanned toward the foot, so two vector ENDS meet at the foot with no overlap.

It reports, per bar:
  - on how many layers that seam crosses the machined specimen's reduced section and gauge length;
  - how many vector-end pairs end up inside the reduced section (zero in the recipe as written, where every hatch
    end lies in the 3.5 mm of stock that machining removes);
  - the extra scan time from the longer jumps;
  - what the galvo lag does at such an end (first-order lag, the build file's own delays).

Run:  python inward_seam.py [path/to/build_t3_three_bars_11mm.npz]
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
AXIS = np.array([0.0, -30.0])                # lens axis in the machine frame (control/ftctl/config.py Scan.y_offset_mm)

# ASTM E8/E8M sub-size flat specimen cut from a 104 x 13 mm blank: reduced section A = 32 mm, gauge G = 25 mm, W = 6 mm
RED_HALF, GAUGE_HALF, W_HALF = 16.0, 12.5, 3.0


def load(path):
    z = np.load(path, allow_pickle=False)
    segs = np.cumsum(z["seg_delta_um"].astype(np.int64), axis=0) / 1000.0          # mm
    meta = json.loads(str(z["meta"]))
    return segs, z["kind"], z["part"], z["layer_ptr"], meta


def turn(segs, kind):
    """Own implementation of the rule. Returns (new segs, new kind, source index, feet [n,2], foot source index)."""
    out, kout, src, feet, fsrc = [], [], [], [], []
    for i, s in enumerate(segs):
        if kind[i] != 0:
            out.append(s); kout.append(kind[i]); src.append(i)
            continue
        p0, p1 = s[:2], s[2:]
        d = p1 - p0
        L2 = float(d @ d)
        if L2 == 0:
            out.append(s); kout.append(0); src.append(i)
            continue
        t = float(-((p0 - AXIS) @ d) / L2)
        if 0.0 < t < 1.0:
            f = p0 + t * d
            out.append(np.r_[p0, f]); out.append(np.r_[p1, f]); kout += [0, 0]; src += [i, i]
            feet.append(f); fsrc.append(i)
        elif float(d @ (p0 - AXIS)) > 0:
            out.append(np.r_[p1, p0]); kout.append(0); src.append(i)
        else:
            out.append(s); kout.append(0); src.append(i)
    return (np.array(out).reshape(-1, 4), np.array(kout, np.uint8), np.array(src),
            np.array(feet).reshape(-1, 2), np.array(fsrc, int))


def scan_time(segs, kind, P, tm):
    """Seconds for one layer with RTC-style delays (own model: marks at their speed, jumps at v_jump, a jump delay that
    scales with the jump below jump_limit, a mark delay after each mark that is followed by a jump)."""
    v = np.where(kind == 0, P["v_hatch"], P["v_contour"])
    L = np.hypot(segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1])
    t = float(np.sum(L / v))
    gap = np.hypot(segs[1:, 0] - segs[:-1, 2], segs[1:, 1] - segs[:-1, 3])
    jumps = gap > 1e-9
    g = gap[jumps]
    jd = np.where(g >= tm["jump_limit"], tm["jump_delay"],
                  tm["jump_delay_min"] + (tm["jump_delay"] - tm["jump_delay_min"]) * g / tm["jump_limit"])
    t += float(np.sum(g / tm["v_jump"] + jd)) + float(jumps.sum()) * tm["mark_delay"]
    t += float((~jumps).sum()) * tm["polygon_delay"]
    return t, float(np.sum(g)), int(jumps.sum())


def lag_end(v, tau, off_delay, on_delay):
    """First-order galvo lag (time constant tau = the head's tracking error). The command runs at v and stops at the
    vector's end; the gate drops off_delay later. Returns how far short of the end the beam is when the gate drops, the
    beam's speed there, and the same for the start (gate rises on_delay after the command starts)."""
    short = v * tau * np.exp(-off_delay / tau)                     # mm short of the commanded end at gate-off
    v_off = v * np.exp(-off_delay / tau)
    x_on = v * (on_delay - tau * (1 - np.exp(-on_delay / tau)))    # mm past the commanded start at gate-on
    v_on = v * (1 - np.exp(-on_delay / tau))
    return dict(short_of_end_mm=float(short), speed_at_gate_off_mm_s=float(v_off), past_start_at_gate_on_mm=float(x_on),
                speed_at_gate_on_mm_s=float(v_on))


def upright(ang_deg, n_layers_gauge=1067, hatch=0.1):
    """Three upright 8 x 13 mm blanks in a row on the Ø40 plate (PR 562's tall Ø40 module: centers x = -11, 0, 11,
    y = 0; own placement from its "three in a row, 3.45 mm to the edge"). The seam of a layer is the line through the
    lens axis at right angles to the hatch. Counts the layers on which it crosses each blank and each machined
    6 x 6 mm gauge cross-section, over the angle sequence measured in the T3 build file."""
    out = {}
    for name, cx in (("left", -11.0), ("middle", 0.0), ("right", 11.0)):
        n_blank = n_gauge = 0
        ends = 0.0
        for a in ang_deg:
            phi = math.radians(a)
            n = np.array([-math.sin(phi), math.cos(phi)])          # seam direction from the axis
            if n[1] < 0:
                n = -n
            if n[1] < 1e-9:
                continue
            for half_x, half_y, kind in ((4.0, 6.5, "blank"), (3.0, 3.0, "gauge")):
                s0, s1 = (-half_y - AXIS[1]) / n[1], (half_y - AXIS[1]) / n[1]
                ss = np.linspace(s0, s1, 400)
                x = AXIS[0] + ss * n[0]
                inside = np.abs(x - cx) <= half_x
                if inside.any():
                    if kind == "blank":
                        n_blank += 1
                    else:
                        n_gauge += 1
                        ends += inside.mean() * (s1 - s0) / hatch
        out[name] = dict(share_of_layers_seam_in_blank=n_blank / len(ang_deg),
                         share_of_layers_seam_in_gauge_section=n_gauge / len(ang_deg),
                         layers_in_32mm_reduced_section=round(n_gauge / len(ang_deg) * n_layers_gauge),
                         end_pairs_in_reduced_section=round(ends / len(ang_deg) * n_layers_gauge))
    return out


def main():
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else FT / "process" / "out" / "build_t3_three_bars_11mm.npz"
    segs, kind, part, ptr, meta = load(path)
    P = meta["psets"]["nominal"]
    tm = meta["timing"] if isinstance(meta["timing"], dict) else json.loads(meta["timing"].replace("'", '"'))
    parts = meta["parts"] if isinstance(meta["parts"], list) else json.loads(meta["parts"].replace("'", '"'))
    n_layers = len(ptr) - 1
    res = dict(file=str(path.name), layers=n_layers, axis=AXIS.tolist(), parts=parts, per_bar={}, angles={})

    ang = np.zeros(n_layers)
    per = {p["name"]: dict(cy=p["cy"], layers_with_seam=0, layers_seam_in_reduced=0, layers_seam_in_gauge=0,
                           end_pairs_in_reduced=0, end_pairs_in_bar=0, hatch_lines=0, hatch_ends_in_reduced_asplanned=0,
                           seam_x_in_reduced=[]) for p in parts}
    t_plan = t_inward = 0.0
    jump_plan = jump_inward = 0.0
    n_vec_plan = n_vec_inward = 0
    worst_layer = (0.0, -1)
    for k in range(n_layers):
        a, b = int(ptr[k]), int(ptr[k + 1])
        s, kd, pt = segs[a:b], kind[a:b], part[a:b]
        h = s[kd == 0]
        d = h[:, 2:] - h[:, :2]
        Lh = np.hypot(d[:, 0], d[:, 1])
        dm = d[np.argmax(Lh)]
        ang[k] = np.degrees(np.arctan2(dm[1], dm[0])) % 180.0
        new, knew, src, feet, fsrc = turn(s, kd)
        t0, j0, _ = scan_time(s, kd, P, tm)
        t1, j1, _ = scan_time(new, knew, P, tm)
        t_plan += t0; t_inward += t1; jump_plan += j0; jump_inward += j1
        n_vec_plan += len(s); n_vec_inward += len(new)
        if t1 - t0 > worst_layer[0]:
            worst_layer = (t1 - t0, k)
        for i, p in enumerate(parts):
            name, cy = p["name"], p["cy"]
            hp = s[(kd == 0) & (pt == i)]
            per[name]["hatch_lines"] += len(hp)
            # hatch ends as planned (before the rule) that lie inside the machined reduced section
            for e in (hp[:, :2], hp[:, 2:]):
                per[name]["hatch_ends_in_reduced_asplanned"] += int(np.sum((np.abs(e[:, 0]) <= RED_HALF)
                                                                           & (np.abs(e[:, 1] - cy) <= W_HALF)))
            if len(feet) == 0:
                continue
            fp = feet[pt[fsrc] == i]
            if len(fp) == 0:
                continue
            per[name]["layers_with_seam"] += 1
            per[name]["end_pairs_in_bar"] += len(fp)
            inw = np.abs(fp[:, 1] - cy) <= W_HALF
            red = inw & (np.abs(fp[:, 0]) <= RED_HALF)
            gau = inw & (np.abs(fp[:, 0]) <= GAUGE_HALF)
            per[name]["end_pairs_in_reduced"] += int(red.sum())
            if red.any():
                per[name]["layers_seam_in_reduced"] += 1
                per[name]["seam_x_in_reduced"].append(round(float(np.mean(fp[red, 0])), 2))
            if gau.any():
                per[name]["layers_seam_in_gauge"] += 1
    for name, r in per.items():
        xs = np.array(r.pop("seam_x_in_reduced"))
        r["seam_x_in_reduced_min_max"] = [float(xs.min()), float(xs.max())] if len(xs) else None
        r["share_of_layers_seam_in_reduced"] = r["layers_seam_in_reduced"] / n_layers
        r["share_of_layers_seam_in_gauge"] = r["layers_seam_in_gauge"] / n_layers
        # volume density of end pairs in the reduced section: 32 x 6 mm x all layers x 0.03 mm
        vol = 2 * RED_HALF * 2 * W_HALF * n_layers * P["layer"]
        r["end_pairs_per_mm3_reduced"] = r["end_pairs_in_reduced"] / vol
        res["per_bar"][name] = r
    hx = np.minimum(ang, 180 - ang)            # angle from the X axis, 0..90
    res["angles"] = dict(min_from_x=float(hx.min()), max_from_x=float(hx.max()),
                         share_within_15deg_of_x=float(np.mean(hx <= 15)), share_within_30deg_of_x=float(np.mean(hx <= 30)),
                         first_ten=[round(float(a), 1) for a in ang[:10]])
    res["time"] = dict(plan_h=t_plan / 3600, inward_h=t_inward / 3600, extra_pct=100 * (t_inward / t_plan - 1),
                       plan_s_per_layer=t_plan / n_layers, inward_s_per_layer=t_inward / n_layers,
                       jump_m_plan=jump_plan / 1000, jump_m_inward=jump_inward / 1000,
                       vectors_plan=n_vec_plan, vectors_inward=n_vec_inward,
                       worst_layer_extra_s=worst_layer[0], worst_layer=worst_layer[1])
    tau = tm["tracking_error"]
    res["lag"] = {
        "as_committed (on 250 us, off 500 us)": lag_end(P["v_hatch"], tau, tm["laser_off_delay"], tm["laser_on_delay"]),
        "off delay 1.0 ms": lag_end(P["v_hatch"], tau, 1.0e-3, tm["laser_on_delay"]),
        "off delay 1.5 ms": lag_end(P["v_hatch"], tau, 1.5e-3, tm["laser_on_delay"]),
        "off delay 2.0 ms": lag_end(P["v_hatch"], tau, 2.0e-3, tm["laser_on_delay"]),
    }
    # energy per length near an end relative to the steady track: v / v(x). Distance over which it exceeds 1.5x and 2x
    for name, off in (("as_committed", tm["laser_off_delay"]), ("off 1.5 ms", 1.5e-3)):
        t = np.linspace(0, off, 2001)
        x_rem = P["v_hatch"] * tau * np.exp(-t / tau)             # mm still to go
        ratio = np.exp(t / tau)                                    # v / v(t)
        res["lag"][f"line_energy_{name}"] = dict(
            ratio_at_gate_off=float(ratio[-1]),
            mm_lit_above_1p5x=float(x_rem[np.searchsorted(ratio, 1.5)] - x_rem[-1]) if ratio[-1] > 1.5 else 0.0,
            mm_lit_above_2x=float(x_rem[np.searchsorted(ratio, 2.0)] - x_rem[-1]) if ratio[-1] > 2.0 else 0.0)
    res["upright_three_on_40"] = upright(ang)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "inward_seam.json").write_text(json.dumps(res, indent=1))

    print(f"{path.name}: {n_layers} layers; hatch angle from X: {hx.min():.1f}..{hx.max():.1f} deg; "
          f"{100 * np.mean(hx <= 15):.0f} % of layers within 15 deg of X, {100 * np.mean(hx <= 30):.0f} % within 30 deg")
    print("bar      seam on layers | seam in reduced section | in gauge length | end pairs in reduced section "
          "(as planned: hatch ends there) | per mm3")
    for name, r in res["per_bar"].items():
        print(f"{name:8s} {r['layers_with_seam']:4d} of {n_layers} | {r['layers_seam_in_reduced']:4d} "
              f"({100 * r['share_of_layers_seam_in_reduced']:.0f} %) | {r['layers_seam_in_gauge']:4d} "
              f"({100 * r['share_of_layers_seam_in_gauge']:.0f} %) | {r['end_pairs_in_reduced']:6d} "
              f"({r['hatch_ends_in_reduced_asplanned']}) | {r['end_pairs_per_mm3_reduced']:.1f}   x range "
              f"{r['seam_x_in_reduced_min_max']}")
    tt = res["time"]
    print(f"scan time, whole build: plan {tt['plan_h']:.2f} h ({tt['plan_s_per_layer']:.1f} s/layer), inward "
          f"{tt['inward_h']:.2f} h ({tt['inward_s_per_layer']:.1f} s/layer), +{tt['extra_pct']:.1f} %; jumps "
          f"{tt['jump_m_plan']:.0f} m -> {tt['jump_m_inward']:.0f} m; vectors {tt['vectors_plan']} -> {tt['vectors_inward']}")
    for k, v in res["lag"].items():
        print(" lag,", k, {a: round(b, 3) for a, b in v.items()})
    print("upright blanks on the Ø40 (own placement), same angle sequence:")
    for k, v in res["upright_three_on_40"].items():
        print(f"  {k:6s}: seam crosses the blank on {100 * v['share_of_layers_seam_in_blank']:.0f} % of layers, the 6 x 6 "
              f"gauge section on {100 * v['share_of_layers_seam_in_gauge_section']:.0f} % "
              f"({v['layers_in_32mm_reduced_section']} of 1067 layers in the 32 mm reduced section, "
              f"{v['end_pairs_in_reduced_section']} end pairs)")


if __name__ == "__main__":
    main()
