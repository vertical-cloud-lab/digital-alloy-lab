#!/usr/bin/env python3
"""Compare crosstalk.json results of several boards (see crosstalk_rerun.sh).

    python3 crosstalk_compare.py <committed crosstalk.json> <name>=<crosstalk.json>=<board_geom.json> ... <out.json>

The first named board is the reference (rev A): its rerun is compared with the committed result to show the rerun
reproduces it, and the other boards are compared with it pair by pair. "ratio" is the model's peak crosstalk on the
victim divided by the victim's limit (0.8 V on logic, 0.1 V on analog nets).
"""
import json
import sys

committed, *named, outpath = sys.argv[1:]
ref = json.load(open(committed))
key = lambda p: (p["aggressor"], p["victim"])
res, out = {}, {"committed_result": committed.split("scan-controller/")[-1], "boards": {}}
for item in named:
    name, xt, geom = item.split("=")
    d, g = json.load(open(xt)), json.load(open(geom))
    res[name] = {key(p): p for p in d["pairs"]}
    worst = sorted(d["pairs"], key=lambda p: -p["ratio"])[:6]
    out["boards"][name] = {"tracks_read": len(g["tracks"]), "vias_read": len(g["vias"]), "pairs": len(d["pairs"]),
                           "worst_pairs": [{"aggressor": p["aggressor"], "victim": p["victim"], "share_of_limit": round(p["ratio"], 3),
                                            "coupled_mm": p["coupled_mm"], "limit_V": p["limit_V"]} for p in worst]}
first = named[0].split("=")[0]
a = {key(p): p["ratio"] for p in ref["pairs"]}
b = {k: p["ratio"] for k, p in res[first].items()}
out["rerun_of_first_board_against_committed"] = {"same_pairs": set(a) == set(b), "largest_difference_in_share_of_limit": max(abs(a[k] - b[k]) for k in a if k in b)}
for name in list(res)[1:]:
    A, R = res[first], res[name]
    rises = sorted(((R[k]["ratio"] - (A[k]["ratio"] if k in A else 0.0), k) for k in R), reverse=True)[:8]
    out["boards"][name]["against_" + first] = {
        "pairs_new": len(set(R) - set(A)), "pairs_gone": len(set(A) - set(R)),
        "largest_rises": [{"aggressor": k[0], "victim": k[1], "from": round(A[k]["ratio"], 3) if k in A else None, "to": round(R[k]["ratio"], 3),
                           "coupled_mm": [A[k]["coupled_mm"] if k in A else None, R[k]["coupled_mm"]],
                           "model_gap_mm": [A[k]["min_gap_mm"] if k in A else None, R[k]["min_gap_mm"]]} for _, k in rises]}
json.dump(out, open(outpath, "w"), indent=1)
print("rerun of", first, "against the committed result:", out["rerun_of_first_board_against_committed"])
for name, v in out["boards"].items():
    w = v["worst_pairs"][0]
    print(f"{name}: {v['tracks_read']} tracks, {v['pairs']} pairs, worst {w['aggressor']} -> {w['victim']} at {w['share_of_limit'] * 100:.1f} % of its limit")
    for r in v.get("against_" + first, {}).get("largest_rises", [])[:4]:
        print(f"     {r['aggressor']} -> {r['victim']}: {r['from']} -> {r['to']}")
