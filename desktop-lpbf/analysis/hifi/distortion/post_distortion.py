"""Read a make_distortion.py case's model.dat: the monitor nodes' displacements at the end of every step.

Prints and writes (results.json, steps.csv): after each lump has cooled, the lift of the top surface at the bar ends
relative to the bar centers (the curl a recoater meets), the newest lump's top at its end against its nominal height,
the plate's bow (corner and end against center) and the final distortion after cooling and release. Units um.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys


def read_dat(p):
    blocks, cur, t = [], None, None
    for ln in pathlib.Path(p).read_text().splitlines():
        m = re.match(r"\s*displacements \(vx,vy,vz\) for set MON and time\s+([0-9.Ee+-]+)", ln)
        if m:
            t = float(m.group(1)); cur = {}; blocks.append((t, cur)); continue
        if cur is not None:
            f = ln.split()
            if len(f) == 4 and f[0].isdigit():
                cur[int(f[0])] = tuple(float(v) for v in f[1:])
            elif ln.strip() and not f[0].isdigit():
                cur = None
    return blocks


def main(case):
    case = pathlib.Path(case)
    meta = json.loads((case / "case_meta.json").read_text())
    blocks = read_dat(case / "model.dat")
    # one block per step end: CalculiX prints at the end of each step (step k ends at total time k)
    by_step = {}
    for t, d in blocks:              # CalculiX prints every increment; a step ends at an integer total time
        if abs(t - round(t)) < 1e-6:
            by_step[int(round(t))] = d
    nl = meta["lumps"]; lump = meta["lump_mm"]; mon = meta["monitors"]
    rows = []
    for s in sorted(by_step):
        d = by_step[s]
        if s == 1:
            label, k = "start", 0
        elif s <= 1 + 2 * nl:
            k = (s - 1 + 1) // 2; label = f"lump {k} {'hot' if (s % 2 == 0) else 'cooled'}"
        elif s == 2 + 2 * nl:
            label, k = "cooled to 25 C", nl
        else:
            label, k = "released", nl
        z = f"z{k * lump:.2f}"
        m = mon.get(z)
        uz = lambda n: d.get(n, (0, 0, 0))[2] * 1e3   # mm -> um
        row = dict(step=s, label=label, top_mm=k * lump)
        if m and k > 0:
            row.update(curl_center_bar_um=uz(m["c_end"]) - uz(m["c_mid"]), curl_outer_bar_um=uz(m["o_end"]) - uz(m["o_mid"]),
                       end_rise_center_um=uz(m["c_end"]), end_rise_outer_um=uz(m["o_end"]))
        p = mon["plate"]
        row.update(plate_corner_um=uz(p["corner"]), plate_end_mid_um=uz(p["end_mid"]), plate_center_um=uz(p["center"]))
        rows.append(row)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    (case / "steps.csv").write_text(",".join(keys) + "\n" + "\n".join(",".join(f"{r.get(k, '')}" if not isinstance(r.get(k), float) else f"{r[k]:.3f}" for k in keys) for r in rows) + "\n")
    cooled = [r for r in rows if r["label"].endswith("cooled") and "curl_center_bar_um" in r]
    res = dict(case=case.name, T_plate_C=meta["T_plate_C"], lumps=nl, lump_mm=lump, h_mm=meta["h_mm"],
               max_curl_during_build_um=max((max(r["curl_center_bar_um"], r["curl_outer_bar_um"]) for r in cooled), default=None),
               max_end_rise_during_build_um=max((max(r["end_rise_center_um"], r["end_rise_outer_um"]) for r in cooled), default=None),
               final=rows[-1], after_cooling=[r for r in rows if r["label"] == "cooled to 25 C"][0] if any(r["label"] == "cooled to 25 C" for r in rows) else None,
               kind="model (thermo-elasto-plastic FE, layer-lumped)")
    (case / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in rows:
        print(" ".join(f"{k}={v:.1f}" if isinstance(v, float) else f"{k}={v}" for k, v in r.items()))
    return res


if __name__ == "__main__":
    main(sys.argv[1])
