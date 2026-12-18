#!/usr/bin/env python3
"""Summary tables from the scans' outputs, for the README (issue 514). Reads out/*.json for every head that has
them (B, the sourced head, unsuffixed; A and C as *_headA / *_headC) and writes out/summary.md. No tracing.

    python summarize.py      # < 1 s
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
HEADS = {"B": "sourced head (BC104-class, D30 biconvex)", "A": "first-pass estimated head (plano-convex)",
         "C": "the CAD child's head (Edinburgh OE CL100, 2 inch)"}
TILTS = [0, 3, 6, 10, 15]


def load(stem, which):
    f = OUT / (stem + ("" if which == "B" else "_head" + which) + ".json")
    return json.loads(f.read_text()) if f.exists() else None


def fe(r):
    return r["core"] + r["cladding"] + r.get("fiber_unguided", 0.0) + r["ferrule"] + r["qbh_face"]


def walls(r):
    return sum(r.get(k, 0.0) for k in ("collimator_housing", "collimator_mount", "upper_tube", "focus_mount",
                                       "lower_tube", "window_mount", "drawer"))


def nozzle(r):
    return r.get("bore", 0.0) + r.get("tip_face", 0.0) + r.get("outer_cone", 0.0)


def sector(tilt, az):
    if not tilt:
        return "level"
    az %= 360
    return "push" if 225 <= az <= 315 else "drag" if 45 <= az <= 135 else "across"


def flat_table(which, L):
    d = load("flat", which)
    if d is None:
        return
    real = [r for r in d["rows"] if r["lens"] != "ideal" and r["defocus"] == 19.0]
    L.append(f"\n### Flat cold plate, head {which} ({HEADS[which]})\n")
    L.append("Fiber end (core + cladding + holder + QBH face), W, at 1 kW, focus 19 mm above the plate; "
             "[core / cladding] for the level head. Rough surfaces: facet model, RMS slope 0.08 (machined) or 0.4 "
             "(grit-blasted).\n")
    L.append("| Plate | 0° | 3° | 6° | 10° | 15° | Nozzle at 10° (absorbed) | Chamber at 10° | Head walls at 3° |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for al, fin in (("Cu", "polished"), ("Cu", "machined"), ("Cu", "blasted"), ("NAB", "polished"),
                    ("NAB", "blasted"), ("CuNi90", "polished"), ("CuNi90", "blasted"), ("CuNi70", "polished"),
                    ("steel", "polished"), ("steel", "blasted")):
        sub = {r["tilt"]: r for r in real if r["alloy"] == al and r["finish"] == fin}
        if not sub:
            continue
        cells = []
        for t in TILTS:
            r = sub[t]
            c = f"{fe(r):.0f}"
            if t == 0:
                c += f" [{r['core']:.1f} / {r['cladding']:.0f}]"
            cells.append(c)
        L.append(f"| {al} {fin} | " + " | ".join(cells) + f" | {nozzle(sub[10]):.0f} | {sub[10]['chamber']:.0f} | "
                 f"{walls(sub[3]):.0f} |")
    neg = [r for r in d["rows"] if r["lens"] != "ideal" and r["defocus"] == -19.0 and r["alloy"] == "Cu"
           and r["finish"] == "polished"]
    if neg:
        L.append("\nFocus 19 mm below the plate instead, polished Cu: " +
                 ", ".join(f"{r['tilt']}° {fe(r):.0f} W" for r in sorted(neg, key=lambda r: r["tilt"])) + ".")


def bead_table(which, L):
    d = load("bead", which)
    if d is None:
        return
    rows = [r for r in d["rows"] if r.get("alloy", "Cu") == "Cu"]
    has_tap = "mon_tap" in rows[0]
    L.append(f"\n### Realistic beads, head {which} ({HEADS[which]})\n")
    L.append("Largest value over 3 bead shapes, 3 settings (on a plate, on a thin wall, beside the last track of a "
             "pad), both focus signs and the scan directions in each sector (12 directions, every 30°). Push: the "
             "beam points along the travel (within 45°); drag: it points back at the bead; across: the head leans "
             "across the track. Cu pool (liquid, R 0.90), hot solid bead. W at 1 kW.\n")
    hdr = "| Tilt | Sector | Cases | Fiber end | Core | Cladding | Head walls | Nozzle | Chamber (mean) |"
    sep = "|---:|---|---:|---:|---:|---:|---:|---:|---:|"
    if has_tap:
        hdr += " Tap |"
        sep += "---:|"
    L += [hdr, sep]
    for t in TILTS:
        for sec in ("level", "push", "across", "drag"):
            sub = [r for r in rows if r["tilt"] == t and sector(t, r["azim"]) == sec]
            if not sub:
                continue
            line = (f"| {t}° | {sec} | {len(sub)} | {max(fe(r) for r in sub):.0f} | {max(r['core'] for r in sub):.2f} | "
                    f"{max(r['cladding'] for r in sub):.1f} | {max(walls(r) for r in sub):.0f} | "
                    f"{max(nozzle(r) for r in sub):.0f} | {sum(r['chamber'] for r in sub) / len(sub):.0f} |")
            if has_tap:
                line += f" {max(r['mon_tap'] for r in sub):.0f} |"
            L.append(line)
    # by mode at 10° push
    L.append("\nAt 10°, push sector, by setting (largest fiber end, W): " + ", ".join(
        f"{m} {max(fe(r) for r in rows if r['tilt'] == 10 and r['mode'] == m and sector(10, r['azim']) == 'push'):.1f}"
        for m in ("plate", "wall", "pad")) + ".")
    rr = d.get("worst_rerun") or []
    if rr:
        L.append("\nWorst cases rerun with 4x the rays in Cu, NAB and CuNi 90/10 (fiber end, W): " + "; ".join(
            f"{r['mode']} {r['shape']} {r['tilt']}° az {r['azim']}: " + ", ".join(
                f"{x['alloy']} {fe(x):.0f}" for x in rr if (x['mode'], x['shape'], x['tilt'], x['azim'], x['defocus'])
                == (r['mode'], r['shape'], r['tilt'], r['azim'], r['defocus']))
            for r in rr if r["alloy"] == "Cu") + ".")


def cap_table(which, L):
    d = load("pool_scan", which)
    if d is None:
        return
    L.append(f"\n### Smooth pool caps (convex domes and concave dishes), head {which} ({HEADS[which]})\n")
    L.append("Scan with ideal lenses over cap radius (5 to 150 mm, both signs, and flat), pool width (2.5 and 4 mm), "
             "and the pool center's offset from the beam (±2.5 mm; the table keeps offsets within 1.5 mm); Cu "
             "liquid at R 0.90; W at 1 kW. Largest core and largest fiber end per tilt, with the cap that gives it.\n")
    L.append("| Tilt | Largest core (cap) | Largest fiber end (cap) | Real lenses, same caps: core / cladding / holder |")
    L.append("|---:|---|---|---|")
    for t in TILTS:
        sub = [r for r in d["rows"] if r["tilt"] == t and abs(r["y0"]) <= 1.5]
        rc = max(sub, key=lambda r: r["core"])
        rf = max(sub, key=lambda r: r["core"] + r["cladding"] + r["ferrule"] + r["qbh_face"])
        real = [r for r in d.get("worst_rerun", []) if r["tilt"] == t and r["lens"] != "ideal"]

        def cap(r):
            rcv = r["Rc"] if r["Rc"] is not None else float("inf")
            return f"Rc {rcv:g}, {r['w']:g} mm, offset {r['y0']:g}, focus {r['defocus']:+.0f}"
        rl = "; ".join(f"{cap(r)}: {r['core']:.1f} / {r['cladding']:.0f} / {r['ferrule'] + r['qbh_face']:.0f}"
                       for r in real)
        L.append(f"| {t}° | {rc['core']:.1f} W ({cap(rc)}) | "
                 f"{rf['core'] + rf['cladding'] + rf['ferrule'] + rf['qbh_face']:.0f} W ({cap(rf)}) | {rl} |")


def powder_table(which, L):
    d = load("powder", which)
    if d is None:
        return
    L.append(f"\n### Powder-covered plates, head {which} ({HEADS[which]})\n")
    L.append("Spheres of 45-150 µm dropped on the plate (polished particles), 3 random beds each; fiber end, W at "
             "1 kW: mean (largest).\n")
    covers = sorted({s["cover"] for s in d["summary"]})
    for al in sorted({s["alloy"] for s in d["summary"]}):
        L.append(f"\n{al}:\n")
        L.append("| Cover | Plate | " + " | ".join(f"{t}°" for t in TILTS) + " |")
        L.append("|---|---|" + "---:|" * len(TILTS))
        for c in covers:
            for p in sorted({s["plate"] for s in d["summary"]}):
                sub = {s["tilt"]: s for s in d["summary"] if (s["alloy"], s["cover"], s["plate"]) == (al, c, p)}
                if not sub:
                    continue
                L.append(f"| {c} (coverage {sub[0]['coverage']:.2f}) | {p} | " + " | ".join(
                    f"{sub[t]['fiber_end_mean']:.0f} ({sub[t]['fiber_end_max']:.0f})" for t in TILTS if t in sub) + " |")


def main():
    L = ["# Summary tables (generated by summarize.py from out/*.json; do not edit by hand)"]
    for which in ("B", "A", "C"):
        flat_table(which, L)
    for which in ("B", "A", "C"):
        bead_table(which, L)
    for which in ("B", "A", "C"):
        cap_table(which, L)
    for which in ("B", "A", "C"):
        powder_table(which, L)
    (OUT / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
