"""Why the turned T3 program is refused for short marks (for the scan-controller audit; finding F2).

PR 653's system review reports that the committed T3 program fails the firmware's short-mark rule (FW-5) on 84 of
366 layers, and on 242 of 366 once the hatch is turned inward, and says of the second "I did not trace why". FW-5
refuses a run of marks whose travel over its gate-on time averages under 100 mm/s. For a single mark of length L at
speed v with the gate held (off delay - on delay) longer than the travel, that is
    L / (L / v + t_extra) < 100 mm/s.
This script counts, per layer, the marks under that length before and after my implementation of the rule
(inward_seam.turn), to see whether the cut at the foot explains the jump.
"""
import json
import pathlib

import numpy as np

import inward_seam as S

BUILD = pathlib.Path(__file__).resolve().parents[2] / "process" / "out" / "build_t3_three_bars_11mm.npz"
V_HATCH, V_CONT = 1250.0, 800.0            # mm/s, from the build file's metadata
T_EXTRA = 500e-6 - 250e-6                  # s: laser-off delay less laser-on delay (FW-14)
FLOOR = 100.0                              # mm/s


def l_min(v):
    return FLOOR * T_EXTRA / (1 - FLOOR / v)


segs, kind, part, ptr, meta = S.load(BUILD)
n_layers = len(ptr) - 1
rows = dict(before=0, after=0, new_layers=0)
short_before = short_after = 0
new_short_from_cut = 0
for i in range(n_layers):
    a, b = int(ptr[i]), int(ptr[i + 1])
    s, k = segs[a:b], kind[a:b]
    L = np.hypot(s[:, 2] - s[:, 0], s[:, 3] - s[:, 1])
    lim = np.where(k == 0, l_min(V_HATCH), l_min(V_CONT))
    sb = int(((L < lim) & (L > 0)).sum())
    t, kt, src, feet, fsrc = S.turn(s, k)
    Lt = np.hypot(t[:, 2] - t[:, 0], t[:, 3] - t[:, 1])
    limt = np.where(kt == 0, l_min(V_HATCH), l_min(V_CONT))
    sa = int(((Lt < limt) & (Lt > 0)).sum())
    short_before += sb
    short_after += sa
    rows["before"] += sb > 0
    rows["after"] += sa > 0
    rows["new_layers"] += (sa > 0) and (sb == 0)
out = dict(short_mark_limit_um=dict(hatch=l_min(V_HATCH) * 1e3, contour=l_min(V_CONT) * 1e3),
           layers_with_a_short_mark=rows, short_marks=dict(before=short_before, after=short_after),
           layers=n_layers)
pathlib.Path(__file__).with_name("out").joinpath("short_marks.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
