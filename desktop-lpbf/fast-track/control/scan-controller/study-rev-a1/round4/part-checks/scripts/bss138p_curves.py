#!/usr/bin/env python3
"""Read the limit curves of Nexperia's BSS138P data sheet from the PDF's own vector paths (no eyeballing).

    python3 -I bss138p_curves.py <BSS138P.pdf> <out.json>

Fig. 7 (page 7): sub-threshold drain current against gate-source voltage at 25 C, V_DS = 5 V; minimum, typical and
maximum curves. Fig. 12 (page 8): gate-source threshold voltage at I_D = 0.25 mA against ambient temperature; maximum,
typical and minimum curves. The plot frames are found as the 160 x 160 pt grids; axes are the printed ones
(Fig. 7: 0 to 2.0 V, 1e-6 to 1e-3 A log; Fig. 12: -60 to 180 C, 0 to 2.0 V).
"""
import json
import math
import sys
sys.path.append("/home/runner/.local/lib/python3.14/site-packages")  # pip --user; python3 -I hides it
import pymupdf


def polylines(d, gap=1.5):
    """Split a path's line items into separate polylines where the pen jumps."""
    out, cur = [], []
    for it in d["items"]:
        if it[0] != "l":
            continue
        a, b = it[1], it[2]
        if cur and math.hypot(a.x - cur[-1][0], a.y - cur[-1][1]) > gap:
            out.append(cur)
            cur = []
        if not cur:
            cur.append((a.x, a.y))
        cur.append((b.x, b.y))
    if cur:
        out.append(cur)
    return out


def find(page, frame_at):
    """The grid (0.3 pt lines, 160 x 160) whose top-left is near frame_at, and the 1.0 pt curve path inside it."""
    frame = curves = None
    for d in page.get_drawings():
        r = d["rect"]
        if abs(r.width - 160) < 1 and abs(r.height - 160) < 1 and abs(r.x0 - frame_at[0]) < 3 and abs(r.y0 - frame_at[1]) < 3:
            frame = r
    for d in page.get_drawings():
        r = d["rect"]
        if frame and d.get("width") and abs(d["width"] - 1.0) < 0.01 and len(d["items"]) > 100 and r.x0 >= frame.x0 - 1 and r.x1 <= frame.x1 + 1 \
                and r.y0 >= frame.y0 - 1 and r.y1 <= frame.y1 + 1:
            curves = d
    return frame, curves


def interp(pts, key, val):
    """Linear interpolation along a polyline: pts are (a, b); return b where a == val (key picks which is 'a')."""
    for (p, q) in zip(pts, pts[1:]):
        a0, a1 = p[key], q[key]
        if (a0 - val) * (a1 - val) <= 0 and a0 != a1:
            t = (val - a0) / (a1 - a0)
            return p[1 - key] + t * (q[1 - key] - p[1 - key])
    return None


doc = pymupdf.open(sys.argv[1])
res = {"source": "Nexperia BSS138P product data sheet, Rev. 1, 2 November 2010", "method": "vector paths of the PDF, linear interpolation"}

# ---- Fig. 7
frame, cv = find(doc[6], (341.4, 141.5))
lines = sorted(polylines(cv), key=lambda L: min(p[0] for p in L))
names = ["minimum", "typical", "maximum"]
fig7 = {}
for name, L in zip(names, [l for l in lines if len(l) > 20][:3]):
    pts = [((x - frame.x0) / frame.width * 2.0, -6 + (frame.y1 - y) / frame.height * 3.0) for x, y in L]   # (V_GS, log10 I_D)
    row = {}
    lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)
    row["curve_spans_log10_A"] = [round(lo, 3), round(hi, 3)]
    for label, i in (("1uA", 1e-6), ("3uA", 3e-6), ("10uA", 1e-5), ("26uA", 26e-6), ("100uA", 1e-4), ("250uA", 250e-6), ("1mA", 1e-3)):
        li = min(max(math.log10(i), lo + 1e-6), hi - 1e-6)     # the curves end at the frame: clamp to their ends
        v = interp(pts, 1, li)
        row["V_GS_at_" + label] = None if v is None else round(v, 3)
    row["slope_mV_per_decade_1uA_to_10uA"] = round(1000 * (row["V_GS_at_10uA"] - row["V_GS_at_1uA"]) / (-5 - max(lo, -6)), 1)
    row["slope_mV_per_decade_10uA_to_100uA"] = round(1000 * (row["V_GS_at_100uA"] - row["V_GS_at_10uA"]), 1)
    row["slope_mV_per_decade_100uA_to_1mA"] = round(1000 * (row["V_GS_at_1mA"] - row["V_GS_at_100uA"]) / (min(hi, -3) + 4), 1)
    for vg in (0.40, 0.50, 0.60, 0.70, 0.80):
        li = interp(pts, 0, vg)
        row["I_D_at_%.2fV_uA" % vg] = None if li is None else round(10 ** li * 1e6, 2)
    fig7[name] = row
res["fig7_subthreshold_25C_VDS5V"] = fig7

# ---- Fig. 12
frame, cv = find(doc[7], (93.8, 430.5))
lines = sorted([l for l in polylines(cv) if len(l) > 20], key=lambda L: min(p[1] for p in L))   # top curve first = maximum
fig12 = {}
for name, L in zip(["maximum", "typical", "minimum"], lines[:3]):
    pts = [(-60 + (x - frame.x0) / frame.width * 240.0, (frame.y1 - y) / frame.height * 2.0) for x, y in L]   # (T, V)
    row = {}
    for t in (-40, 0, 25, 50, 70, 85, 100, 125, 150):
        v = interp(pts, 0, t)
        row["V_at_%dC" % t] = None if v is None else round(v, 3)
    row["slope_mV_per_K_25_to_85C"] = round(1000 * (row["V_at_85C"] - row["V_at_25C"]) / 60, 2)
    row["slope_mV_per_K_0_to_25C"] = round(1000 * (row["V_at_25C"] - row["V_at_0C"]) / 25, 2)
    fig12[name] = row
res["fig12_threshold_at_250uA_vs_temperature"] = fig12
json.dump(res, open(sys.argv[2], "w"), indent=1)
print(json.dumps(res, indent=1))
