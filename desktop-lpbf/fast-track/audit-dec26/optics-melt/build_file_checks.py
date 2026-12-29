"""Three small readings of the committed build files (PR 294's head, 499a3a4), for the Dec 26 audit (optics-melt).

1. Distance of every part from the lens axis, against the 15 mm keep-out that `ftctl` checks and the interim rule
   in process/README.md ("every line above 50 W goes 30 mm or more from the lens axis"), which nothing checks.
2. The laser energy a T3 layer puts into the plate, and the layer time that the design's own heat figure
   (46.1 W shed at +10 K, fast-track/README.md lines 344-347) then allows.
3. Where the hatch ends sit relative to the contour's path (the junction that F2's note on the skin uses).

Only the vectors and the parameter sets stored in the build files are read; no repo code is imported.

Run:  python build_file_checks.py
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from inward_seam import AXIS, FT, load          # the loader and the lens axis (0, -30) used by the other checks

OUT = pathlib.Path(__file__).resolve().parent / "out"
BUILDS = ("build_first_coupons_15mm.npz", "build_t3_three_bars_11mm.npz")
R_KEEP_OUT, R_INTERIM = 15.0, 30.0             # mm: ftctl's BackReflection.r_min_mm, and the interim rule's radius
SHED_W = 46.1                                  # W the plate sheds at +10 K (the design's figure)
RECOAT_S = {"base stage": 5.6, "PR 562's used stage": 11.8}
SCAN_S = {"as planned": 34.2, "hatch turned inward": 41.0}      # inward_seam.py's scan times a layer


def seg_dist(segs):
    """Nearest distance from the lens axis to each vector (a segment), mm."""
    a, b = segs[:, :2], segs[:, 2:]
    d = b - a
    l2 = (d * d).sum(1)
    l2 = np.where(l2 == 0, 1.0, l2)
    t = np.clip(((AXIS - a) * d).sum(1) / l2, 0.0, 1.0)
    c = a + t[:, None] * d
    return np.hypot(c[:, 0] - AXIS[0], c[:, 1] - AXIS[1])


def part_names(meta, ids):
    parts = meta.get("parts")
    if isinstance(parts, list):
        return {i: str(parts[i].get("name", i)) for i in ids}
    return {i: str(i) for i in ids}


def axis_distance(name):
    segs, kind, part, lp, meta = load(FT / "process" / "out" / name)
    d = seg_dist(segs)
    ids = sorted(set(part.tolist()))
    names = part_names(meta, ids)
    rows = []
    for i in ids:
        m = part == i
        sg = segs[m]
        rows.append({
            "part": names[i],
            "x_mm": [round(float(sg[:, [0, 2]].min()), 1), round(float(sg[:, [0, 2]].max()), 1)],
            "y_mm": [round(float(sg[:, [1, 3]].min()), 1), round(float(sg[:, [1, 3]].max()), 1)],
            "nearest_to_axis_mm": round(float(d[m].min()), 1),
            "vectors_inside_30mm_pct": round(100.0 * float((d[m] < R_INTERIM).mean()), 1),
            "vectors_inside_15mm": int((d[m] < R_KEEP_OUT).sum()),
        })
    return {"layers": int(len(lp) - 1), "vectors": int(len(segs)), "parts": rows}


def layer_energy():
    segs, kind, part, lp, meta = load(FT / "process" / "out" / "build_t3_three_bars_11mm.npz")
    ps = meta["psets"]["nominal"]
    length = np.hypot(segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1])            # mm
    e = []
    for i in range(len(lp) - 1):
        a, b = lp[i], lp[i + 1]
        lh = length[a:b][kind[a:b] == 0].sum()
        lc = length[a:b][kind[a:b] == 1].sum()
        e.append(ps["P_hatch"] * lh / ps["v_hatch"] + ps["P_contour"] * lc / ps["v_contour"])   # W * mm / (mm/s) = J
    e = np.array(e)
    n = len(e)
    res = {"layers": n, "vectors": int(len(segs)), "energy_per_layer_J": {"mean": round(float(e.mean())), "min": round(float(e.min())), "max": round(float(e.max()))},
           "design_energy_per_layer_J": 8300, "shed_W": SHED_W, "heat_limited": {}, "scan_and_recoat": {}, "crossover_absorbed_share": {}}
    for a_share in (0.3, 0.6):
        t = a_share * float(e.mean()) / SHED_W
        res["heat_limited"][f"absorbed {a_share:.1f}"] = {"layer_s": round(t, 1), "build_h": round(t * n / 3600.0, 2)}
    for sname, s in SCAN_S.items():
        for rname, r in RECOAT_S.items():
            key = f"{sname}, {rname}"
            res["scan_and_recoat"][key] = {"layer_s": round(s + r, 1), "build_h": round((s + r) * n / 3600.0, 2)}
            res["crossover_absorbed_share"][key] = round((s + r) * SHED_W / float(e.mean()), 3)
    return res


def junction(name, layer=5):
    segs, kind, part, lp, meta = load(FT / "process" / "out" / name)
    a, b = lp[layer], lp[layer + 1]
    sg, kd, pt = segs[a:b], kind[a:b], part[a:b]
    ids = sorted(set(pt.tolist()))
    names = part_names(meta, ids)
    rows = []
    for i in ids:
        h = sg[(pt == i) & (kd == 0)]
        c = sg[(pt == i) & (kd == 1)]
        if len(h) == 0 or len(c) == 0:
            continue
        inset = [float(h[:, [0, 2]].min() - c[:, [0, 2]].min()), float(c[:, [0, 2]].max() - h[:, [0, 2]].max()),
                 float(h[:, [1, 3]].min() - c[:, [1, 3]].min()), float(c[:, [1, 3]].max() - h[:, [1, 3]].max())]
        rows.append({"part": names[i], "hatch_vectors": int(len(h)), "contour_vectors": int(len(c)),
                     "hatch_ends_inside_contour_path_mm": [round(v, 3) for v in inset]})
    return {"layer": layer, "parts": rows}


def main():
    res = {"axis_distance": {n: axis_distance(n) for n in BUILDS},
           "layer_energy_t3": layer_energy(),
           "junction": {n: junction(n) for n in BUILDS}}

    # self-checks: the T3 vector count is the one the other scripts and the repo's own table give, and the
    # energy a layer agrees with the design's 8.3 kJ to 2 %
    le = res["layer_energy_t3"]
    assert le["vectors"] == 666_456, le["vectors"]
    assert abs(le["energy_per_layer_J"]["mean"] / le["design_energy_per_layer_J"] - 1.0) < 0.02, le["energy_per_layer_J"]

    OUT.mkdir(exist_ok=True)
    (OUT / "build_file_checks.json").write_text(json.dumps(res, indent=1) + "\n")

    for n in BUILDS:
        r = res["axis_distance"][n]
        print(f"== {n}: {r['layers']} layers, {r['vectors']:,} vectors")
        for p in r["parts"]:
            print(f"   {p['part']:>6}: x {p['x_mm'][0]}..{p['x_mm'][1]}, y {p['y_mm'][0]}..{p['y_mm'][1]}; nearest to the axis "
                  f"{p['nearest_to_axis_mm']} mm; inside 30 mm: {p['vectors_inside_30mm_pct']} % of its vectors; inside 15 mm: {p['vectors_inside_15mm']}")
    print(f"== T3 layer energy: mean {le['energy_per_layer_J']['mean']:,} J (min {le['energy_per_layer_J']['min']:,}, max {le['energy_per_layer_J']['max']:,}); the design says 8.3 kJ")
    for k, v in le["heat_limited"].items():
        print(f"   heat-limited, {k}: {v['layer_s']} s a layer, {v['build_h']} h")
    for k, v in le["scan_and_recoat"].items():
        print(f"   {k}: {v['layer_s']} s a layer, {v['build_h']} h; the heat sets the layer time above {100 * le['crossover_absorbed_share'][k]:.1f} % absorbed")
    for n in BUILDS:
        for p in res["junction"][n]["parts"]:
            print(f"== {n}, layer {res['junction'][n]['layer']}, {p['part']}: hatch ends inside the contour's path by "
                  f"{p['hatch_ends_inside_contour_path_mm']} mm (x low, x high, y low, y high)")


if __name__ == "__main__":
    main()
