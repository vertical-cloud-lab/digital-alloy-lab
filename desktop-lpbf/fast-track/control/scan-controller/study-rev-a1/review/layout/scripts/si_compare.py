#!/usr/bin/env python3
"""Compare the repo's other signal-integrity results (RS-422 pairs, ringing, barrier) between boards.

    python3 si_compare.py <committed sim/si/out dir> <name>=<that board's sim/si/out dir> [...] <out.json>

The out dirs are the ones crosstalk_rerun.sh leaves in its scratch folder. The first named board is the reference.
"""
import json
import sys

committed, *named, outpath = sys.argv[1:]
dirs = dict(item.split("=", 1) for item in named)
first = next(iter(dirs))
load = lambda d, f: json.load(open(f"{d}/{f}"))


def flat(x, pre=""):
    out = {}
    if isinstance(x, dict):
        for k, v in x.items():
            out.update(flat(v, f"{pre}/{k}"))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out.update(flat(v, f"{pre}/{i}"))
    else:
        out[pre] = x
    return out


out = {"rs422_pairs": {}, "ringing": {}, "barrier": {}}
ref_skew = {k: round(v["skew_ps"], 1) for k, v in load(committed, "rs422_routed.json")["pairs"].items()}
for name, d in dirs.items():
    pairs = load(d, "rs422_routed.json")["pairs"]
    out["rs422_pairs"][name] = {k: {"legs_mm": {a: b["total"] for a, b in v["legs_mm"].items()}, "skew_ps": round(v["skew_ps"], 1),
                                    "Zdiff_uncoupled_ohm": [round(x, 1) for x in v["Zdiff_uncoupled_ohm"]]} for k, v in pairs.items()}
    nets = load(d, "ringing.json")["nets"]
    out["ringing"][name] = {k: {"length_mm": v["length_mm"], "one_way_delay_ns": v["one_way_delay_ns"],
                                "worst_overshoot_V": round(max(p["overshoot_V"] for p in v["pads"].values()), 3),
                                "default_drive_overshoot_V": round(next(iter(v["pads"].values()))["overshoot_V"], 3),
                                "recrosses_VIH": any(p["recrosses_VIH"] for p in v["pads"].values())} for k, v in nets.items()}
    fb, fa = flat(load(d, "barrier.json")), flat(load(dirs[first], "barrier.json"))
    out["barrier"][name] = {"values": len(fb), "values_differing_from_" + first: sum(1 for k in fa if fa[k] != fb.get(k)),
                            "copper_in_barrier_bands_other_than_pads": load(d, "barrier.json")["checks"]["copper_in_bands_not_pads"],
                            "nets_in_two_domains": load(d, "barrier.json")["checks"]["nets_in_two_domains"]}
out["rerun_of_first_board_gives_committed_skews"] = ref_skew == {k: v["skew_ps"] for k, v in out["rs422_pairs"][first].items()}
json.dump(out, open(outpath, "w"), indent=1)
print("rerun of", first, "gives the committed pair skews:", out["rerun_of_first_board_gives_committed_skews"])
for name in dirs:
    r = out["rs422_pairs"][name]
    print(name, "| largest pair skew", max(v["skew_ps"] for v in r.values()), "ps | longest leg", max(max(v["legs_mm"].values()) for v in r.values()), "mm",
          "| worst overshoot", max(v["worst_overshoot_V"] for v in out["ringing"][name].values()), "V; any net back across VIH:",
          any(v["recrosses_VIH"] for v in out["ringing"][name].values()), "| barrier values differing:", out["barrier"][name]["values_differing_from_" + first])
