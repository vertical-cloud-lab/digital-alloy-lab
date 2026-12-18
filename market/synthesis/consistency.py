"""Generated tables for CONSISTENCY.md (called by ``build_synthesis.py``)."""
from __future__ import annotations

import csv
import json
import math
import re
import statistics

import build_synthesis as B
from build_synthesis import HERE, INP, money, n0, num
from pages import GATE_NAME

# The twin's property checks (thread 5, twin/parts6/network.py at the pinned commit: Part.needs and REQ_*), and
# what thread 3's G3 rows test for the same part. Written out here because network.py is code, not a table.
TWIN_CHECKS = {
    "P1-injector": "yield 414 MPa and elongation 30% (AMS 5599); fatigue 240 MPa at 10^7 cycles (stand-in); "
                   "elongation at 77 K 25% (stand-in); **yield at 650 C** 240 MPa (stand-in)",
    "P2-tank": "yield 825 MPa and elongation 10% (ASTM F2924); fatigue 500 MPa at 10^7 cycles (stand-in)",
    "P3-fuelnozzle": "yield 450 MPa and elongation 8% (ASTM F75); fatigue 300 MPa at 10^7 cycles, **room "
                     "temperature** (stand-in); **yield at 760 C** 300 MPa (stand-in)",
    "P4-pylonbracket": "yield 825 MPa and elongation 10% (ASTM F2924); fatigue 500 MPa (stand-in)",
    "P5-kickbracket": "**yield 825 MPa and elongation 10% (ASTM F2924, Ti-6Al-4V); fatigue 500 MPa** (stand-in)",
    "P6-horn": "yield 180 MPa and elongation 6% (ASTM F3318, stand-ins); **fatigue 70 MPa** (stand-in); "
               "**thermal conductivity 130 W/m-K** (stand-in)",
}
VERDICT = {
    "P1-injector": "Hot property at 650 C in the twin, 538 C in thread 3. Low-cycle fatigue, fracture, hydrogen and "
                   "LOX compatibility are days and dollars in the twin and cannot fail.",
    "P2-tank": "Agree on what is checked (tensile and fatigue). Fracture and crack growth are days and dollars only.",
    "P3-fuelnozzle": "Hot property at one temperature (760 C) in the twin, two (about 650 and 870 C) in thread 3; "
                     "fatigue at room temperature in the twin, at temperature in thread 3. Creep and oxidation are "
                     "days and dollars only.",
    "P4-pylonbracket": "Agree on what is checked. Compression, bearing, shear and fracture are days and dollars only.",
    "P5-kickbracket": "The twin's bar is the titanium specification; thread 3's is equivalence to the aluminum part "
                      "it replaces, which is lower. The twin makes P5's screen and design values as hard as P2's "
                      "and P4's.",
    "P6-horn": "The twin adds fatigue and thermal conductivity; thread 3's G3 for the horn is tensile against F3318, "
               "density and chemistry. Vibration is a part-level test (P6-T06), not a coupon property.",
}


def c1_table(D) -> str:
    """Thread 1's snapshot of thread 3 (draft 32523ee) against thread 3's final summary, and thread 1's value of a
    40% faster qualification recomputed on the final numbers with thread 1's own formula."""
    L = ["| Part | Cost, low-high: thread 1 used (draft) | Final (thread 3) | Days, low-high: draft | Final | "
         "Value of a 40% faster qualification: thread 1 | Recomputed on the final numbers | Change |",
         "|---|---|---|---|---|---|---|---|"]
    for pid in B.PARTS:
        d, f, t1 = D["t3_draft_sum"][pid], D["t3_sum"][pid], D["t1_total"][pid]
        benefit = num(t1["benefit_usd_per_yr_mid"])
        t_lo = round(num(f["days_low"]) / B.DAYS_PER_MONTH, 1)
        t_hi = round(num(f["days_high"]) / B.DAYS_PER_MONTH, 1)
        c_mid = math.sqrt(num(f["cost_low"]) * num(f["cost_high"]))
        new = 0.4 * math.sqrt(t_lo * t_hi) * benefit / 12 + 0.2 * c_mid
        old = num(t1["faster_qual_value_usd_mid"])
        L.append(f"| `{pid}` | {money(num(d['cost_low']))}-{money(num(d['cost_high']))} | "
                 f"{money(num(f['cost_low']))}-{money(num(f['cost_high']))} | {n0(num(d['days_low']))}-"
                 f"{n0(num(d['days_high']))} | {n0(num(f['days_low']))}-{n0(num(f['days_high']))} | {money(old)} | "
                 f"{money(new)} | {(new - old) / old:+.0%} |")
    return "\n".join(L) + "\n"


def c2_table(D) -> str:
    L = ["| Part | Animated order (thread 2, from draft `0799ca6`) | Final order (thread 3, `a92010e`) | Rows added in "
         "the final | Same? |", "|---|---|---|---|---|"]
    for pid in B.PARTS:
        a = [r["row_id"] for r in sorted([r for r in D["t2_order"] if r["part_id"] == pid], key=lambda r: int(r["seq"]))]
        f = [r["row_id"] for r in sorted([r for r in D["t3_tests"] if r["part_id"] == pid and r["sequence"]],
                                         key=lambda r: int(r["sequence"]))]
        added = [x for x in f if x not in a]
        L.append(f"| `{pid}` | {' > '.join(x.split('-')[1] for x in a)} | {' > '.join(x.split('-')[1] for x in f)} | "
                 f"{', '.join(added) or '-'} | {'yes' if a == f else '**no**'} |")
    return "\n".join(L) + "\n"


def c3_table(D) -> str:
    s = D["sources"]
    t5f = s["t5"]["files"]
    rows = [("thread 1 `market/part_volumes.csv`", s["t1"]["files"]["market/part_volumes.csv"]["sha256"],
             t5f["vertical-lab/out/parts6/sources/part_volumes.csv"]["sha256"]),
            ("thread 3 `qualification/test_matrix.csv`", s["t3"]["files"]["qualification/test_matrix.csv"]["sha256"],
             t5f["vertical-lab/out/parts6/sources/test_matrix.csv"]["sha256"])]
    L = ["| File | sha256 of the final file | sha256 of thread 5's copy | Same? |", "|---|---|---|---|"]
    for name, a, b in rows:
        L.append(f"| {name} | `{a[:16]}...` | `{b[:16]}...` | {'yes' if a == b else '**no**'} |")
    L += ["", "| Part | Value of a month sooner: thread 1 | Used by the twin | Powder lots for G1: thread 3 | Made by "
          "the twin | Design-value specimens: thread 3 (first G3 tensile row) | Used by the twin |",
          "|---|---|---|---|---|---|---|"]
    for pid in B.PARTS:
        vm1 = num(D["t1_total"][pid]["value_per_month_earlier_usd_mid"])
        vm5 = num(D["t5_arms"][(pid, "pkgfn")]["value_month_usd"])
        rows3 = [r for r in D["t3_tests"] if r["part_id"] == pid]
        lots = [r for r in rows3 if r["gate"] == "G1" and "lot" in r["specimens_unit"]]
        n_lots = int(num(lots[0]["specimens"])) if lots else 1
        twin_lots = max(1, min(n_lots, 5))          # sources_map.apply_gates: q_lots = max(1, min(n_lots, 5))
        dv = [r for r in rows3 if r["gate"] == "G3" and "tensile" in r["test"].lower() and num(r["specimens"])]
        n_dv = int(num(dv[0]["specimens"])) if dv else 12
        L.append(f"| `{pid}` | {money(vm1)} | {money(vm5)}{'' if abs(vm1 - vm5) < 1 else ' **(differs)**'} | "
                 f"{n_lots} | {twin_lots}{'' if twin_lots == n_lots else ' **(capped)**'} | {n_dv} | {n_dv} |")
    return "\n".join(L) + "\n"


def c5_table(D) -> str:
    L = ["| Part | What the twin checks at D2 and G3 (thread 5, `network.py`) | What thread 3 tests for G3 "
         "(material rows) | Verdict |", "|---|---|---|---|"]
    for pid in B.PARTS:
        g3 = [r for r in D["t3_tests"] if r["part_id"] == pid and r["gate"] == "G3" and r["level"] == "material"]
        tests = "; ".join(f"{r['row_id'].split('-')[1]} {r['test'].split(',')[0].split(' (')[0]} ({r['specimens']})"
                          for r in g3)
        L.append(f"| `{pid}` | {TWIN_CHECKS[pid]} | {tests} | {VERDICT[pid]} |")
    return "\n".join(L) + "\n"


def letters_check(D) -> str:
    """Every 'low-high (mid m)' figure in thread 4's letter_volume column that cites thread 1, against thread 1's
    final rows for the same part."""
    triples = {}
    for r in D["t1"]:
        if r["units_low"]:
            triples.setdefault(r["part_id"], set()).add(
                tuple(f"{num(r[k]):,.0f}" for k in ("units_low", "units_high", "units_mid")))
    n = bad = 0
    misses = []
    for r in D["t4"]:
        v = r["letter_volume"].split("[thread 1")[0]
        for lo, hi, mid in re.findall(r"([\d,]+)-([\d,]+) \(mid ([\d,]+)\)", v):
            n += 1
            if (lo, hi, mid) not in triples[r["part_id"]]:
                bad += 1
                misses.append(f"{r['part_id']} {r['target']}: {lo}-{hi} (mid {mid})")
    out = (f"{n} volume figures in the `letter_volume` column of all {len(D['t4'])} targets checked against thread "
           f"1's final rows: **{n - bad} match, {bad} differ**.")
    if misses:
        out += " Differ: " + "; ".join(misses) + "."
    return out + "\n"


# ------------------------------------------------------------------ the quick local twin check (twin_check/)
TC = HERE / "twin_check" / "runs"
TC_GATES = ("D1", "D2", "D3", "G3", "G4", "G5")
TC_ALL = ("D1", "D2", "D3", "G1", "G2", "G3", "G4", "G5")
TC_SETS = [("pkgfn", "base", "pkgfn_base.jsonl"), ("pkgfn", "t3", "pkgfn_t3.jsonl"),
           ("bofn", "base", "bo_base.jsonl"), ("bofn", "t3", "bo_t3.jsonl"),
           ("gp", "base", "bo_base.jsonl"), ("gp", "t3", "bo_t3.jsonl"),
           ("conventional", "base", "conventional_base.jsonl"), ("conventional", "t3", "conventional_t3.jsonl")]
TC_LABEL = {"base": "as reported (tensile, fatigue, conductivity)", "t3": "thread 3's (tensile only)"}


def _jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def _day(r, g):
    d = r["gates_d"].get(g)
    return d if (d is not None and d <= B.HORIZON) else math.inf


def _tc_cell(R, g):
    v = sorted(_day(r, g) for r in R)
    m = statistics.median(v)
    n = sum(x != math.inf for x in v)
    return ("**not reached**" if m == math.inf else f"**{m:,.0f}**") + f" ({n}/{len(R)})"


def _seeds(R):
    s = sorted(r["seed"] for r in R)
    return f"{s[0]}-{s[-1]}" if s == list(range(s[0], s[-1] + 1)) else ", ".join(map(str, s))


def twin_check_md() -> str:
    """P6 on thread 5's engine with the reported checks and with thread 3's, from twin_check/runs/."""
    log = {(r["arm"], r["seed"]): r for r in _jsonl(TC / "thread5_P6.jsonl")}
    L = ["| Arm | Property checks | Seeds | " + " | ".join(f"{g} {GATE_NAME[g]}" for g in TC_GATES) +
         " | Design values failed per campaign, median | Same days as thread 5's log |",
         "|---|---|---|" + "---|" * (len(TC_GATES) + 2)]
    for arm, var, fn in TC_SETS:
        R = [r for r in _jsonl(TC / fn) if r["arm"] == arm]
        if not R:
            L.append(f"| {B.ARM_LABEL[arm]} | {TC_LABEL[var]} | not run |" + " |" * (len(TC_GATES) + 2))
            continue
        same = "-"
        if var == "base":
            k = sum(all(abs(_day(r, g) - _day(log[(arm, r["seed"])], g)) < 1e-6 if _day(r, g) != math.inf
                        else _day(log[(arm, r["seed"])], g) == math.inf for g in TC_ALL) for r in R)
            same = f"{k} of {len(R)}"
        dv = statistics.median((r.get("final") or {}).get("dv_fail", 0) for r in R)
        L.append(f"| {B.ARM_LABEL[arm]} | {TC_LABEL[var]} | {_seeds(R)} | " +
                 " | ".join(_tc_cell(R, g) for g in TC_GATES) + f" | {dv:g} | {same} |")
    return "\n".join(L) + "\n"


def write(D) -> None:
    blocks = {"c1": c1_table(D), "c2": c2_table(D), "c3": c3_table(D), "c5": c5_table(D),
              "letters": letters_check(D), "twin_check": twin_check_md()}
    path = HERE / "CONSISTENCY.md"
    text = path.read_text()
    for k, v in blocks.items():
        if k == "twin_check" and "BEGIN generated: twin_check" not in text:
            continue                       # the section is added once the check's runs are in
        text = B.replace_block(text, k, v)
    path.write_text(text)
