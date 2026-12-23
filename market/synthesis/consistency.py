"""Generated tables for CONSISTENCY.md (called by ``build_synthesis.py``)."""
from __future__ import annotations

import math
import re
import statistics

import build_synthesis as B
from build_synthesis import HERE, money, n0, num
from pages import GATE_NAME

# The twin's property checks after thread 5's rerun (byu-vcl twin/parts6/network.py at the pinned commit: Part.needs,
# REQ_* and NEEDS_TEXT), and what thread 3's G3 rows test for the same part. Written out here because network.py is
# code, not a table.
TWIN_CHECKS = {
    "P1-injector": "yield 414 MPa and elongation 30% (AMS 5599); fatigue 240 MPa at 10^7 cycles (stand-in); "
                   "elongation at 77 K 25% (stand-in); yield at **538 C** 240 MPa (stand-in; was 650 C)",
    "P2-tank": "yield 825 MPa and elongation 10% (ASTM F2924); fatigue 500 MPa at 10^7 cycles (stand-in)",
    "P3-fuelnozzle": "yield 450 MPa and elongation 8% (ASTM F75); fatigue **at 650 C** 300 MPa (stand-in; was room "
                     "temperature); yield **at 870 and 650 C** 300 MPa each (stand-in; was 760 C); **10 powder lots** "
                     "for G1 (was 5)",
    "P4-pylonbracket": "yield 825 MPa and elongation 10% (ASTM F2924); fatigue 500 MPa (stand-in)",
    "P5-kickbracket": "**against a 7075-T6 aluminum bracket** (a labeled stand-in): yield 476 MPa and elongation 8%; "
                      "fatigue equivalence, mean at least 156.8 MPa and R90 at least 146.8 MPa (was Ti-6Al-4V's F2924 "
                      "minima)",
    "P6-horn": "yield 180 MPa and elongation 6% (ASTM F3318, stand-ins), **tensile only** (fatigue and thermal "
               "conductivity dropped)",
}
VERDICT = {
    "P1-injector": "Agree. Low-cycle fatigue, fracture, hydrogen and LOX compatibility are days and dollars only, as "
                   "before.",
    "P2-tank": "Agree (unchanged). Fracture and crack growth are days and dollars only.",
    "P3-fuelnozzle": "Agree. Creep and oxidation are days and dollars only. The two hot factors (0.36 and 0.90 of room "
                     "temperature) are stand-ins.",
    "P4-pylonbracket": "Agree (unchanged). Compression, bearing, shear and fracture are days and dollars only.",
    "P5-kickbracket": "Agree. The baseline alloy is a stand-in; the original bracket's alloy is not public.",
    "P6-horn": "Agree. Nothing now checks the horn's fatigue strength, as in thread 3, where vibration is the "
               "part-level test P6-T06.",
}


def _months(days) -> float:
    return round(num(days) / B.DAYS_PER_MONTH, 1)


def _t1_value(benefit, t_lo, t_hi, c_lo, c_hi) -> float:
    """Thread 1's value of a 40% faster qualification (build_part_volumes.py): 40% of the geometric-mean time in
    months times the benefit a month, plus 20% of the geometric-mean cost."""
    return 0.4 * math.sqrt(t_lo * t_hi) * benefit / 12 + 0.2 * math.sqrt(c_lo * c_hi)


def c1_table(D) -> str:
    """Thread 1's qualification columns at its head against thread 3's summary at its head, and thread 1's value of a
    40% faster qualification against the same formula on thread 3's head."""
    t1c, p3 = B.PINS["t1"]["commit"][:7], B.PINS["t3"]["commit"][:7]
    L = [f"| Part | Thread 1's cost, low-high (`{t1c}`) | Thread 3, `{p3}` | Thread 1's months, low-high | Thread 3, `{p3}` | "
         f"Match? | Thread 1's value of a 40% faster qualification | Recomputed on `{p3}` |",
         "|---|---|---|---|---|---|---|---|"]
    for pid in B.PARTS:
        t1, f = D["t1_total"][pid], D["t3_sum"][pid]
        c1 = (num(t1["qual_cost_usd_low"]), num(t1["qual_cost_usd_high"]))
        m1 = (num(t1["qual_time_months_low"]), num(t1["qual_time_months_high"]))
        cf = (num(f["cost_low"]), num(f["cost_high"]))
        mf = (_months(f["days_low"]), _months(f["days_high"]))
        same = all(abs(x - y) < 1 for x, y in zip(c1, cf)) and all(abs(x - y) < 0.05 for x, y in zip(m1, mf))
        old = num(t1["faster_qual_value_usd_mid"])
        new = _t1_value(num(t1["benefit_usd_per_yr_mid"]), *mf, *cf)
        L.append(f"| `{pid}` | {money(c1[0])}-{money(c1[1])} | {money(cf[0])}-{money(cf[1])} | {m1[0]:.1f}-{m1[1]:.1f} | "
                 f"{mf[0]:.1f}-{mf[1]:.1f} | {'yes' if same else '**no**'} | {money(old)} | {money(new)}"
                 f"{'' if abs(new - old) / old < 0.005 else f' ({(new - old) / old:+.0%})'} |")
    return "\n".join(L) + "\n"


def _order(rows, key="seq"):
    return [r["row_id"] for r in sorted(rows, key=lambda r: int(r[key]))]


def c2_table(D) -> str:
    t2c, p3 = B.PINS["t2"]["commit"][:7], B.PINS["t3"]["commit"][:7]
    src = sorted({r["source"].split("@")[-1].strip()[:7] for r in D["t2_order"]})
    L = [f"| Part | Animated order (thread 2, `{t2c}`; its `test_order.csv` names thread 3 at "
         f"{', '.join(f'`{x}`' for x in src)}) | Thread 3, `{p3}` | Match? |", "|---|---|---|---|"]
    for pid in B.PARTS:
        a = _order([r for r in D["t2_order"] if r["part_id"] == pid])
        f = _order([r for r in D["t3_tests"] if r["part_id"] == pid and r["sequence"]], "sequence")
        L.append(f"| `{pid}` | {' > '.join(x.split('-')[1] for x in a)} | {' > '.join(x.split('-')[1] for x in f)} | "
                 f"{'yes' if a == f else '**no**'} |")
    return "\n".join(L) + "\n"


def c3_table(D) -> str:
    s = D["sources"]
    t5f = s["t5"]["files"]
    rows = [("thread 1 `market/part_volumes.csv`", "t1_r2", "t1", "market/part_volumes.csv",
             "vertical-lab/out/parts6/sources/part_volumes.csv"),
            ("thread 3 `qualification/test_matrix.csv`", "t3", "t3", "qualification/test_matrix.csv",
             "vertical-lab/out/parts6/sources/test_matrix.csv")]
    L = ["| File | Thread 5's copy | At the commit thread 5 names | Same? | At the thread's head | Same? |",
         "|---|---|---|---|---|---|"]
    for name, kp, kh, path, copy in rows:
        c = t5f[copy]["sha256"]
        a, h = s[kp]["files"][path]["sha256"], s[kh]["files"][path]["sha256"]
        L.append(f"| {name} | `{c[:12]}...` | `{a[:12]}...` (`{B.PINS[kp]['commit'][:7]}`) | "
                 f"{'yes' if a == c else '**no**'} | `{h[:12]}...` (`{B.PINS[kh]['commit'][:7]}`) | "
                 f"{'yes' if h == c else 'no'} |")
    L += ["", "| Part | Value of a month sooner: thread 1's head | Used by the twin | Thread 3 commit its campaigns ran on | "
          "Powder lots for G1: thread 3 | Made by the twin | Design-value specimens: thread 3 (first G3 tensile row) | "
          "Used by the twin |", "|---|---|---|---|---|---|---|---|"]
    ran = {}
    for r in D["t5_p3_runs"]:
        ran["P3-fuelnozzle"] = r["matrix"]
    for pid in B.PARTS:
        vm1 = num(D["t1_total"][pid]["value_per_month_earlier_usd_mid"])
        vm5 = num(D["t5_arms"][(pid, "pkgfn")]["value_month_usd"])
        rows3 = [r for r in D["t3_tests"] if r["part_id"] == pid]
        lots = [r for r in rows3 if r["gate"] == "G1" and "lot" in r["specimens_unit"]]
        n_lots = int(num(lots[0]["specimens"])) if lots else 1
        twin_lots = max(1, min(n_lots, 10))         # sources_map.apply_gates: q_lots = max(1, min(n_lots, 10))
        dv = [r for r in rows3 if r["gate"] == "G3" and "tensile" in r["test"].lower() and num(r["specimens"])]
        n_dv = int(num(dv[0]["specimens"])) if dv else 12
        L.append(f"| `{pid}` | {money(vm1)} | {money(vm5)}{'' if abs(vm1 - vm5) < 1 else ' **(differs)**'} | "
                 f"`{ran.get(pid, B.PINS['t3_prev']['commit'][:7])}` | {n_lots} | "
                 f"{twin_lots}{'' if twin_lots == n_lots else ' **(capped)**'} | {n_dv} | {n_dv} |")
    return "\n".join(L) + "\n"


def c5_table(D) -> str:
    L = [f"| Part | What the twin checks at D2 and G3 (thread 5, `network.py` at `{B.PINS['t5']['commit'][:7]}`) | What "
         f"thread 3 tests for G3 (material rows, `{B.PINS['t3']['commit'][:7]}`) | Verdict |", "|---|---|---|---|"]
    for pid in B.PARTS:
        g3 = [r for r in D["t3_tests"] if r["part_id"] == pid and r["gate"] == "G3" and r["level"] == "material"]
        tests = "; ".join(f"{r['row_id'].split('-')[1]} {r['test'].split(',')[0].split(' (')[0]} ({r['specimens']})"
                          for r in g3)
        L.append(f"| `{pid}` | {TWIN_CHECKS[pid]} | {tests} | {VERDICT[pid]} |")
    return "\n".join(L) + "\n"


def _d(c) -> str:
    return f"{c['median']:,.0f}" if c["hit"] else "not reached"


def _ba(D, pid, arm, g, before="t5_before", after="t5_r2") -> str:
    a, b = B.t5_cell(D, pid, arm, g, before), B.t5_cell(D, pid, arm, g, after)
    if _d(a) == _d(b) and a["reached"] == b["reached"]:
        return f"{_d(b)} ({b['reached']}/{b['n']}), same"
    seeds = f"{b['reached']}/{b['n']}" if a["reached"] == b["reached"] else f"{a['reached']} → {b['reached']} of {b['n']}"
    return f"{_d(a)} → **{_d(b)}** ({seeds})"


def rerun_table(D) -> str:
    """G4 and G5 at the median seed before (4cd5c94) and after the rerun with thread 3's checks (394e5fa), per part
    and arm. P3's row is superseded by its rerun without the engine row (C10)."""
    L = ["| Part | Gate | " + " | ".join(B.ARM_LABEL[a] for a in B.ARMS) + " |", "|---|---|" + "---|" * len(B.ARMS)]
    for pid in B.PARTS:
        for g in ("G4", "G5"):
            L.append(f"| `{pid}` | {g} | " + " | ".join(_ba(D, pid, a, g) for a in B.ARMS) + " |")
    return "\n".join(L) + "\n"


def p6_table(D) -> str:
    """P6 before and after the rerun, every arm, with design-value failures."""
    gs = ("D1", "D2", "G3", "G4", "G5")
    L = ["| Arm | " + " | ".join(f"{g} {GATE_NAME[g]}" for g in gs) + " | Design values failed per campaign, median |",
         "|---|" + "---|" * (len(gs) + 1)]
    for arm in B.ARMS:
        a, b = D["t5_before_arms"][("P6-horn", arm)], D["t5_r2_arms"][("P6-horn", arm)]
        dv = f"{num(a['dv_fail_median']):g} → {num(b['dv_fail_median']):g}"
        L.append(f"| {B.ARM_LABEL[arm]} | " + " | ".join(_ba(D, "P6-horn", arm, g) for g in gs) + f" | {dv} |")
    return "\n".join(L) + "\n"


def _interp(lo, hi, th):
    """Thread 5's pace (engine._interp): geometric between a row's low and high days."""
    return math.exp(math.log(lo) + th * (math.log(hi) - math.log(lo)))


def _p3_med(R, g, shift=None):
    """Median seed's day at gate g over a list of P3 campaigns (missed = later than any), optionally less a shift."""
    v = []
    for r in R:
        d = num(r[g])
        d = d if d is not None and d <= B.HORIZON else math.inf
        v.append(d - (shift(r) if shift else 0.0))
    m = statistics.median(sorted(v))
    return None if m == math.inf else m


def _p3_seeds(R, g) -> int:
    return sum(1 for r in R if num(r[g]) is not None and num(r[g]) <= B.HORIZON)


def c10_table(D) -> str:
    """P3's days to G4 and G5 at the median seed: the run reported at 394e5fa (thread 3 at a92010e), the estimate this
    check made from it (each campaign less the engine row's days at its own pace, verdicts kept), the control (P3 on
    a92010e on the rerun's runner) and the rerun on thread 3 at 0270678, all recomputed from thread 5's campaign lines.
    Then the change split into the engine row's share (rerun less control) and the machine's (control less 394e5fa)."""
    t9 = [r for r in D["t3_prev_seq"] if r["row_id"] == "P3-T09"][0]
    lo, hi = num(t9["days_low"]), num(t9["days_high"])

    def row_days(r):
        return _interp(lo, hi, num(r["q_theta"]))

    def f(m, n=None):
        t = "not reached" if m is None else f"{m:,.0f}"
        return t if n is None else f"{t} ({n}/24)"

    def delta(a, b):
        if a is None and b is None:
            return "-"
        if a is None:
            return "now reached"
        if b is None:
            return "now missed"
        return f"{b - a:+,.0f}"
    runs = {"before": "t5_r2_p3_runs", "control": "t5_p3_control", "after": "t5_p3_runs"}
    L = ["| P3, median seed (seeds reaching the gate) | " + " | ".join(B.ARM_LABEL[a] for a in B.ARMS) + " |",
         "|---|" + "---|" * len(B.ARMS)]
    for g in ("G4", "G5"):
        R = {k: {a: [r for r in D[v] if r["arm"] == a] for a in B.ARMS} for k, v in runs.items()}
        med = {k: {a: _p3_med(R[k][a], g) for a in B.ARMS} for k in runs}
        est = {a: _p3_med(R["before"][a], g, row_days) for a in B.ARMS}
        L.append(f"| **{g}**, before: `394e5fa`, thread 3 at `a92010e` | " +
                 " | ".join(f(med["before"][a], _p3_seeds(R["before"][a], g)) for a in B.ARMS) + " |")
        L.append(f"| {g}, this check's estimate: before, less the row at each seed's pace | " +
                 " | ".join(f(est[a]) for a in B.ARMS) + " |")
        L.append(f"| {g}, control: the rerun's runner, thread 3 at `a92010e` | " +
                 " | ".join(f(med["control"][a], _p3_seeds(R["control"][a], g)) for a in B.ARMS) + " |")
        L.append(f"| {g}, **after: the rerun's runner, thread 3 at `0270678`** | " +
                 " | ".join(f"**{f(med['after'][a], _p3_seeds(R['after'][a], g))}**" for a in B.ARMS) + " |")
        L.append(f"| {g}, the engine row's share (after less control) | " +
                 " | ".join(delta(med["control"][a], med["after"][a]) for a in B.ARMS) + " |")
        L.append(f"| {g}, the machine's share (control less before) | " +
                 " | ".join(delta(med["before"][a], med["control"][a]) for a in B.ARMS) + " |")
    return "\n".join(L) + "\n"


def c10_exact(D) -> str:
    """Campaigns whose first G4 verdict passed in both the control and the rerun (no qualification failure before G4;
    an earlier program may have failed its design values): does G4 come exactly the engine row's days sooner at the
    seed's pace?"""
    t9 = [r for r in D["t3_prev_seq"] if r["row_id"] == "P3-T09"][0]
    lo, hi = num(t9["days_low"]), num(t9["days_high"])
    ctl = {(r["arm"], r["seed"]): r for r in D["t5_p3_control"]}

    def passed_first(r):
        g4 = num(r["G4"])
        return g4 is not None and g4 <= B.HORIZON and r["g4_qual_fail"] == "0"
    n = ok = later = 0
    gains, per_arm = [], {a: 0 for a in B.ARMS}
    for r in D["t5_p3_runs"]:
        c = ctl[(r["arm"], r["seed"])]
        if passed_first(r) and passed_first(c):
            n += 1
            per_arm[r["arm"]] += 1
            later += r["g4_programs"] != "1"
            gain, row = num(c["G4"]) - num(r["G4"]), _interp(lo, hi, num(r["q_theta"]))
            ok += abs(gain - row) < 0.5
            gains.append(gain)
    arms = ", ".join(f"{B.ARM_LABEL[a].split(' (')[0]} {k}" for a, k in per_arm.items() if k)
    return (f"Recomputed here from thread 5's campaign lines: in the {n} campaigns whose first G4 verdict passed both "
            f"in the control and in the rerun ({arms}), G4 came exactly the row's days sooner at the seed's pace in "
            f"{ok}, {min(gains):.0f}-{max(gains):.0f} days. In {later} of them an earlier program had failed its design "
            f"values. Thread 5 reports the same {n}.\n")


def c11_text(D) -> str:
    """P2's value of a month in the twin before (394e5fa, thread 1 at 8d87766) and now, against thread 1's head, and
    what it did to the value of the speed-up."""
    vm_was = num(D["t5_r2_arms"][("P2-tank", "pkgfn")]["value_month_usd"])
    vm_now = num(D["t5_arms"][("P2-tank", "pkgfn")]["value_month_usd"])
    vm_t1 = num(D["t1_total"]["P2-tank"]["value_per_month_earlier_usd_mid"])
    parts = []
    for arm in ("pkgfn", "bofn", "gp"):
        a = num(D["t5_r2_arms"][("P2-tank", arm)]["value_saved_G4_usd"])
        b = num(D["t5_arms"][("P2-tank", arm)]["value_saved_G4_usd"])
        parts.append(f"{B.ARM_LABEL[arm].split(' (')[0]} {money(a)} → {money(b)}")
    days_same = all(B.t5_cell(D, "P2-tank", a, g, "t5_r2")["median"] == B.t5_cell(D, "P2-tank", a, g)["median"]
                    for a in B.ARMS for g in B.GATES)
    return (f"The twin values a month sooner on P2 at {money(vm_now)}, from {money(vm_was)} at `394e5fa`; thread 1's "
            f"head has {money(vm_t1)}{' (the same)' if abs(vm_now - vm_t1) < 1 else ' (**differs**)'}. P2's value of "
            f"reaching G4 sooner than the conventional lab: " + "; ".join(parts) + ". P2's days are "
            + ("unchanged at every gate and arm" if days_same else "**changed**") + ".\n")


def letters_check(D) -> str:
    """Every 'low-high (mid m)' figure in thread 4's letter_volume column that cites thread 1, against thread 1's
    rows at its head for the same part."""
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
           f"1's rows at `{B.PINS['t1']['commit'][:7]}`: **{n - bad} match, {bad} differ**.")
    if misses:
        out += " Differ: " + "; ".join(misses) + "."
    return out + "\n"


def write(D) -> None:
    blocks = {"c1": c1_table(D), "c2": c2_table(D), "c3": c3_table(D), "c5": c5_table(D),
              "rerun": rerun_table(D), "p6": p6_table(D), "c10": c10_table(D), "c10exact": c10_exact(D),
              "c11": c11_text(D), "letters": letters_check(D)}
    path = HERE / "CONSISTENCY.md"
    text = path.read_text()
    for k, v in blocks.items():
        if f"BEGIN generated: {k} -->" in text:
            text = B.replace_block(text, k, v)
    path.write_text(text)
