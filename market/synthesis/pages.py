"""The six part pages (same layout for each) for ``build_synthesis.py``.

Every number on a page comes from ``inputs/`` (the threads' files at the pinned commits); the prose that is not
generated is in ``NOTES`` below.
"""
from __future__ import annotations

import build_synthesis as B
from build_synthesis import HORIZON, HERE, money, n0, num

GATE_NAME = {"D1": "print window", "D2": "coupon screen", "D3": "first article (FT-1)", "G1": "feedstock accepted",
             "G2": "process locked", "G3": "design values in hand", "G4": "part qualified",
             "G5": "approved for flight or service"}
WHO = {"BYU": "BYU", "BYU+outside": "BYU + outside", "outside": "outside"}

# Hand-written prose per part: the one-paragraph picture, thread 3's planned route in two lines, the twin's
# part-specific caveat, and the entries of CONSISTENCY.md that touch the part.
NOTES = {
    "P1-injector": dict(
        route=("NASA-STD-6030 Class A1, fracture critical under NASA-STD-5019A, with NASA-STD-6033 for the machine and "
               "NASA-STD-5012C for an engine part: a lot-mature material property suite (5 powder lots, 10 builds), "
               "T99/95 tensile allowables from 100 specimens, HIP, CT of every unit, a cut-up pre-production article, "
               "then proof, cold flow and hot fire of two units. The engine-level campaign is left to the engine "
               "program. Reduced route: register a second supplier's process to an existing IN625 property suite "
               "(about 50 specimens instead of more than 200), if an owner shares one."),
        twin=("FT-1 prints the 36 mm face core as a stand-in; its powders are AlSi10Mg, then 316L, so the IN625 "
              "process window and properties come from the twin's truth model. The twin's hot property is yield at "
              "650 C, where thread 3 tests at 538 C."),
        issues=[("c1", "thread 1 costed P1 on the draft ($761K-$4.21M); the final is $354K-$1.85M over a longer "
                         "293-811 days, and thread 1's value of a faster qualification rises 18%."),
                ("c2", "the final matrix adds P1-T11, a pressure test of a third unit to failure after the cut-up; "
                       "the animation ends at P1-T04."),
                ("c5", "the twin checks yield at 650 C; thread 3 tests at 538 C, where IN625 is stronger, so the "
                       "twin is slightly harsh on P1.")],
    ),
    "P2-tank": dict(
        route=("SDL's own 2024 route, which thread 3 follows: NASA-STD-6030 Class A1, fracture critical, AIAA S-080 "
               "and range safety (SSCMAN 91-710 Vol. 3); point-design coupons (68 specimens, not statistical "
               "allowables) and a tank campaign on SN1, SN2 and SN6. Added here: what SDL did not have to buy (machine "
               "qualification, a CT technique demonstration for the 0.008 in flaw, the range-safety package)."),
        twin=("FT-1 prints a wall-and-vane coupon as a stand-in for Ti-6Al-4V. P2, P4 and P5 share one Ti-6Al-4V "
              "truth and one set of property minima on the twin, with the same seeds, so their discovery milestones "
              "D1 and D2 are identical; the three parts differ from the first article on."),
        issues=[("c1", "small for P2: thread 1's value of a faster qualification moves 2%."),
                ("c2", "the final matrix reorders SN1's tests and adds thermal cycling, cycling to failure on SN2 "
                       "and burst on SN6; the narration's 1,005 cycles are SN2's cycles to failure, not the "
                       "requirement."),
                ("c4", "$40K (thread 1) or under $60K (thread 3) for the printed tank. At $60K the annual value is "
                       "$5.1M and P2's score 63.3; the order holds."),
                ("c7", "lead time 8-13 weeks (thread 1) or about 16 weeks (thread 3), from the same two SDL "
                       "sources as C4.")],
    ),
    "P3-fuelnozzle": dict(
        route=("14 CFR Part 33 with FAA AC 33.15-3 (2023) for powder-bed-fusion engine parts: design minimums with "
               "MMPDS rigor (C-basis sampling, 100 per orientation from 10 powder heats), proof and burst (33.64), "
               "rig tests, and the 150-hour endurance and maintenance-inspection engine tests (33.87, 33.90). Reduced "
               "route: a change to an existing type design, as for the GE90-94B T25 housing."),
        twin=("FT-1 prints the Delavan exit end as the geometry proxy; the alloy (CoCr) is not confirmed for the "
              "LEAP tip. The twin's hot property is yield at 760 C (thread 3 tests at about 650 and 870 C), and it "
              "makes 5 powder lots for G1 where thread 3 asks for 10."),
        issues=[("c1", "thread 1 used $2.72M-$24.2M and 365-1,060 days; the final is $2.87M-$24.3M and "
                         "395-1,140 days (+6% on its value of a faster qualification)."),
                ("c2", "the final matrix adds P3-T11, a burst test of three tips, between the flow test and "
                       "vibration."),
                ("c5", "the twin checks yield at 760 C and fatigue at room temperature; thread 3 tests at about "
                       "650 and 870 C, and fatigue at temperature."),
                ("c6", "the twin makes 5 powder lots for G1; thread 3 asks for 10."),
                ("c7", "19 nozzles per LEAP engine in threads 3 and 4, 18.5 (18 or 19) in thread 1."),
                ("c9", "the regional targets qualify on lighter routes than Part 33. Without the notional engine-test "
                       "row ($11.0M), P3 costs about $2.6M and moves from fifth to fourth.")],
    ),
    "P4-pylonbracket": dict(
        route=("CS-25 / 14 CFR Part 25 with EASA CM-S-008 Issue 04 (2025): A- or B-basis design values (25.613), a "
               "test program for the new fabrication method (25.605(b)), casting-style special factors (25.621: three "
               "static test articles), and damage tolerance (25.571) only if the bracket is a principal structural "
               "element."),
        twin=("FT-1 prints the bracket at 0.292x as a stand-in for Ti-6Al-4V. P2, P4 and P5 share one Ti-6Al-4V "
              "truth and one set of property minima on the twin, so their discovery milestones D1 and D2 are "
              "identical. Arconic calls the part non-load-bearing; no tests of the real bracket are on record."),
        issues=[("c1", "small for P4: thread 1's value of a faster qualification moves 1%."),
                ("c2", "same order; the narration's \"no yield\" is thread 3's \"no detrimental deformation\" at "
                       "limit load."),
                ("c8", "the top regional targets would sign for military or general titanium brackets, not for "
                       "Part 25 certification of the A350 part.")],
    ),
    "P5-kickbracket": dict(
        route=("USAF substitution of a new material and process on a certified weapon system (AWB-1015, "
               "EZ-SB-13-001A and EZ-SB-19-01, 2019): S-basis tensile and a reduced fatigue equivalence against the "
               "aluminum part's design values, crack growth for the durability analysis, three static tests, then a "
               "trial installation that flies until the aircraft's next depot visit (1 to 6 years, an estimate)."),
        twin=("Read P5 at G4: thread 3's G5 is the in-service evaluation, so 4 to 8 of 24 seeds per arm miss G5 "
              "within five years. The twin checks the bracket against Ti-6Al-4V specification minima, where thread 3 "
              "checks it against the aluminum part's design values, which are lower."),
        issues=[("c1", "thread 1 used $57.9K-$367K; the final is $83.1K-$497K, and the 16-85 months in thread "
                         "1's README become 17-88."),
                ("c5", "the twin checks P5 against Ti-6Al-4V minima, thread 3 against the aluminum part it "
                       "replaces; the screen would get easier for every arm.")],
    ),
    "P6-horn": dict(
        route=("NASA-STD-6030 Class C, which 6030 allows for a non-safety part on a CubeSat mission: a 6-coupon "
               "process qualification, 2 witness coupons per build, no allowables and no NDE requirement; then the "
               "RF tests (return loss, gain and patterns at 118.75 GHz) and GEVS protoflight vibration and thermal "
               "vacuum."),
        twin=("The only part FT-1 prints in its own alloy. The twin's design-value gate (G3) also checks fatigue "
              "(70 MPa) and thermal conductivity (130 W/m-K), which thread 3's matrix does not test. The conventional "
              "lab fails that gate about twice per campaign (thread 5's README). In a quick local run with tensile "
              "only (CONSISTENCY.md), every arm reaches its coupon screen sooner. The vertical lab's three arms "
              "reach G5 between day 507 and day 540 (pKGFN unchanged, BOFN and the standard GP sooner), and "
              "the conventional lab reaches G5 in 6 of 24 seeds instead of 10."),
        issues=[("c1", "small for P6: thread 1's value of a faster qualification moves 1%."),
                ("c5", "the twin adds fatigue and thermal-conductivity checks that thread 3 does not test, and the "
                       "conventional lab fails the design values about twice per campaign. A quick local run with "
                       "thread 3's check alone keeps the gap: the vertical lab's arms reach G5 as soon or sooner, and the "
                       "conventional lab reaches it in 6 of 24 seeds instead of 10."),
                ("c7", "thread 3's P6-M01 row cites issue 279 for the 319-type alloy, which is issue 480; Optisys is "
                       "in Salt Lake City (thread 4) or West Jordan (thread 1).")],
    ),
}

ISSUE_TITLES = {
    "c1": "Thread 1's qualification columns come from thread 3's superseded draft",
    "c2": "Thread 2's test animations follow thread 3's draft order",
    "c4": "P2's printed price: $40K (thread 1) or under $60K (thread 3)",
    "c5": "The twin's property checks differ from thread 3's tests (P1, P3, P5, P6)",
    "c6": "The twin makes 5 powder lots for P3, where thread 3 asks for 10",
    "c3": "Thread 5's market and test inputs match the final files",
    "c7": "Small differences with no downstream effect",
    "c8": "P4's top letter targets sign for military or general brackets, not the A350 part",
    "c9": "P3's letter targets qualify on lighter routes than Part 33",
}


def _t1_rows(D, pid):
    return [r for r in D["t1"] if r["part_id"] == pid and r["customer_type"] != "all (total)"]


def _range(lo, mid, hi, f=n0):
    return f"{f(lo)} / **{f(mid)}** / {f(hi)}"


def section_market(D, pid) -> str:
    t = D["t1_total"][pid]
    L = [f"**What is counted:** {t['unit_counted']}.", "",
         "| Customer type | Role | What the row counts | Units a year, low / **mid** / high | Added to the total |",
         "|---|---|---|---|---|"]
    for r in _t1_rows(D, pid):
        L.append(f"| {r['customer_type']} | {r['role']} | {r['unit_counted']} | "
                 f"{_range(num(r['units_low']), num(r['units_mid']), num(r['units_high']))} | "
                 f"{'yes' if r['counts_in_total'] == '1' else 'no'} |")
    L.append(f"| **all (total)** | | | {_range(num(t['units_low']), num(t['units_mid']), num(t['units_high']))} | |")
    pa = [num(t[f"price_am_usd_{k}"]) for k in ("low", "mid", "high")]
    pc = [num(t[f"price_conv_usd_{k}"]) for k in ("low", "mid", "high")]
    sp = [num(t[f"annual_spend_usd_{k}"]) for k in ("low", "mid", "high")]
    sav = num(t["am_savings_vs_conv_usd_per_yr_mid"])
    L += ["",
          f"- **Price per part, printed:** {_range(*pa, f=money)}; **conventional:** {_range(*pc, f=money)}. "
          f"Lead time: {t['lead_am_weeks_low']}-{t['lead_am_weeks_high']} weeks printed, against "
          f"{t['lead_conv_weeks_low']}-{t['lead_conv_weeks_high']} weeks conventional.",
          f"- **Annual value (units x printed price):** {_range(*sp, f=money)} a year"
          + (f"; printing saves {money(sav)} a year against the conventional price at the mid estimates"
             if sav and sav > 0 else
             (f"; at the mid estimates printing costs {money(-sav)} a year more than the conventional route"
              if sav else "")) + ".",
          f"- **Incumbent supplier and process:** {t['incumbent_supplier_process']}.",
          f"- **Qualification difficulty (thread 1's 1-5 scale):** {t['qual_difficulty_1to5']}.",
          f"- **Yearly benefit of a qualified new alloy or process, mid:** {money(num(t['benefit_usd_per_yr_mid']))}, "
          f"so one month sooner is worth {money(num(t['value_per_month_earlier_usd_mid']))} (thread 1's value of "
          "time, which thread 5 also uses).",
          f"- **Status:** {t['status']}.",
          "",
          f"Source: thread 1, [`market/part_volumes.csv`]({B.url_blob('t1', 'market/part_volumes.csv')}) and its "
          f"[README]({B.url_blob('t1', 'market/README.md')}) ([PR {B.PINS['t1']['pr']}]({B.url_pr('t1')}), "
          f"`{B.PINS['t1']['commit'][:7]}`)."]
    return "\n".join(L)


def _short(test: str, n: int = 70) -> str:
    """A test's name up to its first colon or bracket, cut at a word boundary if longer than n characters."""
    t = test.split(":")[0].split(" (")[0]
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(",;") + "..."


def section_where(D, pid) -> str:
    t_s, t_label, caption = B.T2_MEDIA[pid]
    still = B.url_raw("t2", f"assemblies/stills/{pid}-in-place.jpg")
    expl = B.url_blob("t2", f"assemblies/stills/{pid}-exploded.jpg")
    vis = D["t2_vis"].get(pid, {})
    order2 = sorted([r for r in D["t2_order"] if r["part_id"] == pid], key=lambda r: int(r["seq"]))
    final = sorted([r for r in D["t3_tests"] if r["part_id"] == pid and r["sequence"]],
                   key=lambda r: int(r["sequence"]))
    same = [r["row_id"] for r in order2] == [r["row_id"] for r in final]
    L = [f"![{pid} in place: {caption}]({still})", "",
         f"*{caption[0].upper() + caption[1:]}: the last frame of thread 2's assembly animation, with the part "
         f"highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`]({B.url_blob('t2', 'assemblies/stills')})).*",
         "",
         f"- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at {t_label}]"
         f"({B.YOUTUBE}&t={t_s}s) (unlisted, a preliminary draft render). The part's own cut, `{pid}.mp4` with "
         f"captions, is on thread 2's draft release on the [releases page]({B.T2_RELEASE}) (visible to repository "
         "members until it is published).",
         f"- **Exploded view:** [`{pid}-exploded.jpg`]({expl}).",
    ]
    if vis:
        L.append(f"- **Visibility:** in the assembly shot the part is never less than {float(vis['min_visible']):.0%} "
                 f"visible (mean {float(vis['mean_visible']):.0%}, last frame {float(vis['last_frame_visible']):.0%}).")
    L += ["", "**Test order** as thread 2 animated it, against thread 3's final matrix:", "",
          "| # | Animated (thread 2, from thread 3's draft `0799ca6`) | Final matrix (thread 3, `a92010e`) |",
          "|---|---|---|"]
    for i in range(max(len(order2), len(final))):
        a = f"{order2[i]['row_id']} {order2[i]['station']}" if i < len(order2) else "-"
        b = f"{final[i]['row_id']} {_short(final[i]['test'])}" if i < len(final) else "-"
        L.append(f"| {i + 1} | {a} | {b} |")
    L += ["", ("The order and the tests match." if same else
               "**The two differ**; see [CONSISTENCY.md](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order)."),
          "",
          f"Source: thread 2, [`assemblies/README.md`]({B.url_blob('t2', 'assemblies/README.md')}) and "
          f"[`test_order.csv`]({B.url_blob('t2', 'assemblies/test_order.csv')}) ([PR {B.PINS['t2']['pr']}]"
          f"({B.url_pr('t2')}), `{B.PINS['t2']['commit'][:7]}`)."]
    return "\n".join(L)


def section_qual(D, pid) -> str:
    s = D["t3_sum"][pid]
    gates = [g for g in D["t3_gates"] if g["part_id"] == pid]
    rows = [r for r in D["t3_tests"] if r["part_id"] == pid]
    seq = sorted([r for r in rows if r["sequence"]], key=lambda r: int(r["sequence"]))
    byu = [r for r in rows if r["byu_or_outside"] == "BYU"]
    both = [r for r in rows if r["byu_or_outside"] == "BYU+outside"]
    share = (num(s["cost_mid_byu"]) + num(s["cost_mid_byu_outside"])) / num(s["cost_mid"])
    L = [f"**Planned route.** {NOTES[pid]['route']}", "",
         "| | Low | **Mid** | High |", "|---|---|---|---|",
         f"| Cost (sum of all {s['rows']} rows) | {money(num(s['cost_low']))} | **{money(num(s['cost_mid']))}** | "
         f"{money(num(s['cost_high']))} |",
         f"| Calendar days (critical path) | {n0(num(s['days_low']))} | **{n0(num(s['days_mid']))}** | "
         f"{n0(num(s['days_high']))} |",
         f"| Months | {B.months(num(s['days_low'])):.0f} | **{B.months(num(s['days_mid'])):.0f}** | "
         f"{B.months(num(s['days_high'])):.0f} |",
         "", "Gates, mid case (thread 3's `gates.csv`):", "",
         "| Gate | What it means | Day (low-high) | Spent to reach it, mid |", "|---|---|---|---|"]
    for g in gates:
        L.append(f"| {g['gate']} | {g['description']} | **{n0(num(g['day_mid']))}** ({n0(num(g['day_low']))}-"
                 f"{n0(num(g['day_high']))}) | {money(num(g['cost_to_gate_mid']))} |")
    L += ["", "Part-level tests on the qualification article, in order:", "",
          "| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |", "|---|---|---|---|---|---|"]
    for r in seq:
        L.append(f"| {r['sequence']} | {r['row_id']} | {r['test']} | {WHO[r['byu_or_outside']]} | "
                 f"{money(num(r['cost_low_usd']))}-{money(num(r['cost_high_usd']))} | {r['days_low']}-{r['days_high']} |")
    L += ["",
          f"**What BYU can run.** {len(byu)} of {s['rows']} rows at BYU alone, {len(both)} with an outside lab "
          f"(BYU for development and screening, an accredited lab for the record), {s['rows_outside']} outside only. "
          f"The rows BYU runs, alone or with an outside lab, are {share:.0%} of the mid cost.",
          ""]
    if byu:
        L.append("- BYU alone: " + "; ".join(f"{r['row_id']} {r['test'].split(' (')[0]}" for r in byu) + ".")
    if both:
        L.append("- BYU + outside: " + "; ".join(f"{r['row_id']} {r['test'].split(' (')[0].split(',')[0]}"
                                                 for r in both) + ".")
    L += ["",
          f"Source: thread 3, [`qualification/test_matrix.csv`]({B.url_blob('t3', 'qualification/test_matrix.csv')}), "
          f"[`summary.csv`]({B.url_blob('t3', 'qualification/summary.csv')}), "
          f"[`gates.csv`]({B.url_blob('t3', 'qualification/gates.csv')}), the "
          f"[README]({B.url_blob('t3', 'qualification/README.md')}) and the "
          f"[Gantt chart]({B.url_blob('t3', f'qualification/figures/gantt_{pid}.png')}) "
          f"([PR {B.PINS['t3']['pr']}]({B.url_pr('t3')}), `{B.PINS['t3']['commit'][:7]}`)."]
    return "\n".join(L)


def section_twin(D, pid) -> str:
    L = ["Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and "
         "how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery "
         "milestones; G1-G5 are thread 3's gates.", "",
         "| Arm | " + " | ".join(f"{g} {GATE_NAME[g]}" for g in B.GATES) + " |",
         "|---|" + "---|" * len(B.GATES)]
    for arm in B.ARMS:
        L.append(f"| {B.ARM_LABEL[arm]} | " + " | ".join(B.fmt_cell(B.t5_cell(D, pid, arm, g)) for g in B.GATES) + " |")
    vm = None
    vals = []
    for arm in ("pkgfn", "bofn", "gp"):
        a = D["t5_arms"][(pid, arm)]
        vm = num(a["value_month_usd"])
        m4, v4 = num(a["months_saved_G4"]), num(a["value_saved_G4_usd"])
        lb = a["months_saved_G4_is_lower_bound"] == "True"
        vals.append(f"{B.ARM_LABEL[arm].split(' (')[0]} {m4:.1f} months, {'at least ' if lb else ''}{money(v4)}")
    best4 = min(("pkgfn", "bofn", "gp"), key=lambda a: B.t5_cell(D, pid, a, "G4")["median"] or 1e9)
    L += ["",
          f"**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's "
          f"{money(vm)} a month: " + "; ".join(vals) + ". The fastest arm to G4 here is "
          f"{B.ARM_LABEL[best4]}.",
          "",
          f"**Caveat for this part.** {NOTES[pid]['twin']}",
          "",
          f"Figures: the part's [function network]({B.url_blob('t5', f'vertical-lab/out/parts6/fig/dag_{pid}.png')}) "
          f"in FLAIME's style, and the [network beside the vertical lab's floor plan]"
          f"({B.url_blob('t5', f'vertical-lab/out/parts6/fig/dag_floor_{pid}.png')}), with each station marked by "
          "the nodes it serves.",
          "",
          f"Source: thread 5, [`vertical-lab/out/parts6/tables.md`]({B.url_blob('t5', 'vertical-lab/out/parts6/tables.md')}) "
          f"and [`summary.json`]({B.url_blob('t5', 'vertical-lab/out/parts6/summary.json')}) "
          f"([byu-vcl PR {B.PINS['t5']['pr']}]({B.url_pr('t5')}), `{B.PINS['t5']['commit'][:7]}`). Every number is "
          "simulated."]
    return "\n".join(L)


def section_loi(D, pid) -> str:
    tg = B.targets_of(D, pid)
    L = ["| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |",
         "|---|---|---|---|---|---|---|"]
    for r in tg[:3]:
        L.append(f"| {r['part_rank']} (overall {r['rank']}) | {r['target']} | {r['location']} | "
                 f"{r['region'].replace('-', ' ')} | {r['score']} ({r['likelihood']} x {r['value']}) | "
                 f"{r['role_to_approach']} | {r['letter_they_provide']} |")
    comm = [r for r in tg if r["sector"] == "commercial"][:3]
    reg = [r for r in tg if r["region"] in B.REGIONAL]
    L += ["",
          f"{len(tg)} targets for this part, {len(reg)} of them in Utah or the rest of the Intermountain West "
          f"({sum(r['region'] == 'utah' for r in tg)} in Utah); {sum(int(r['score']) >= B.STRONG for r in reg)} "
          "of the regional ones score 12 or more.",
          "Best companies (thread 4's `sector` column): " +
          "; ".join(f"{r['target']} ({r['score']})" for r in comm) + ".",
          "",
          f"Source: thread 4, [`market/loi_targets.csv`]({B.url_blob('t4', 'market/loi_targets.csv')}), with each "
          f"part's letter in [`loi_letters.md`]({B.url_blob('t4', 'market/loi_letters.md')}) "
          f"([PR {B.PINS['t4']['pr']}]({B.url_pr('t4')}), `{B.PINS['t4']['commit'][:7]}`). Roles only; thread 4's "
          "CSV names people only where they spoke in public on the part."]
    return "\n".join(L)


def anchor(cid: str) -> str:
    t = f"{cid} {ISSUE_TITLES[cid]}".lower()
    keep = "".join(ch for ch in t if ch.isalnum() or ch in " -")
    return keep.replace(" ", "-")


def page(D, pid, rows, rank, scen) -> str:
    r = {x["part_id"]: x for x in rows}[pid]
    rk = {x["part_id"]: x for x in rank}[pid]
    t = D["t1_total"][pid]
    s = D["t3_sum"][pid]
    g5p, g5c = B.t5_cell(D, pid, "pkgfn", "G5"), B.t5_cell(D, pid, "conventional", "G5")
    g4p, g4c = B.t5_cell(D, pid, "pkgfn", "G4"), B.t5_cell(D, pid, "conventional", "G4")
    oat = [x for x in scen if x["group"] == "one at a time"]
    same = sum(x[f"rank_{pid.split('-')[0]}"] == rk["rank"] for x in oat)
    lo = min(x[f"rank_{pid.split('-')[0]}"] for x in oat)
    hi = max(x[f"rank_{pid.split('-')[0]}"] for x in oat)

    def days(c):
        return f"{c['median']:,.0f}" if c["hit"] else f"not reached by day {HORIZON:,}"
    head = [
        f"# `{pid}`: {B.NAMES[pid]}",
        "",
        f"*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a "
        f"simulation, and each section ends with the thread file it comes from. Built by "
        f"[`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*",
        "",
        "<!-- BEGIN generated: takeaway -->", "<!-- END generated: takeaway -->",
        "",
        "| | |", "|---|---|",
        f"| Material | {B.MATERIAL[pid]} |",
        f"| Market rows count | {t['unit_counted']} |",
        f"| Units a year, low / mid / high | {_range(num(t['units_low']), num(t['units_mid']), num(t['units_high']))} |",
        f"| Printed price vs conventional, mid | {money(num(t['price_am_usd_mid']))} vs "
        f"{money(num(t['price_conv_usd_mid']))} |",
        f"| Annual value (units x printed price), mid | {money(num(t['annual_spend_usd_mid']))} (low "
        f"{money(num(t['annual_spend_usd_low']))}, high {money(num(t['annual_spend_usd_high']))}) |",
        f"| Qualification, mid (thread 3) | {money(num(s['cost_mid']))} and {n0(num(s['days_mid']))} days "
        f"({B.months(num(s['days_mid'])):.0f} months) |",
        f"| Twin, days to G4 part qualified (median seed) | pKGFN {days(g4p)}; conventional lab {days(g4c)} |",
        f"| Twin, days to G5 approved (median seed) | pKGFN {days(g5p)}; conventional lab {days(g5c)} |",
        f"| Letter-of-intent targets | {r['loi_targets_ranked']} ranked, {r['loi_targets_intermountain_west']} in "
        f"Utah or the Intermountain West ({r['loi_targets_utah']} in Utah); first: {r['loi_top_target']} |",
        f"| Rank in this synthesis | **{rk['rank']} of 6** (score {rk['score']}); the same rank in {same} of 36 "
        f"one-at-a-time moves, between {lo} and {hi} in all of them ([ranking](README.md#ranking)) |",
    ]
    body = head + [
        "", "## 1. Who buys it and how many a year (thread 1)", "", section_market(D, pid),
        "", "## 2. Where it sits (thread 2)", "", section_where(D, pid),
        "", "## 3. How it gets qualified (thread 3)", "", section_qual(D, pid),
        "", "## 4. Discovery to qualification on the twin (thread 5)", "", section_twin(D, pid),
        "", "## 5. Letters of intent: the top three (thread 4)", "", section_loi(D, pid),
        "", "## 6. Where the threads disagree for this part", "",
    ]
    body.append(f"For all six parts, thread 5 read the final files of threads 1 and 3 "
                f"([C3](CONSISTENCY.md#{anchor('c3')})), and the volumes in thread 4's letters match thread 1's "
                f"([C7](CONSISTENCY.md#{anchor('c7')})). For this part:")
    body.append("")
    for cid, note in NOTES[pid]["issues"]:
        body.append(f"- **[{cid.upper()}. {ISSUE_TITLES[cid]}](CONSISTENCY.md#{anchor(cid)}):** {note}")
    return "\n".join(body) + "\n"


# The opening paragraph of each page: the five threads read together. Numbers are from inputs/ (see each section).
TAKEAWAY: dict = {
    "P1-injector": (
        "**Rank 2.** The injector has the second-largest market of the six. About 900 main injectors are built a "
        "year, worth $47.2M at printed prices, but most of that is captive: launch companies print their own, so a "
        "new alloy reaches them as a qualified material and its data, not as part orders (thread 1). Qualifying a "
        "printed flight injector is a NASA-STD-6030 Class A1 program of $1.10M and 552 days at the mid case. The "
        "rows BYU runs, alone or with an outside lab, are 14% of that cost; most of the rest is hot fire, special "
        "NDE and the review (thread 3). On the twin "
        "it is the vertical lab's clearest win. pKGFN reaches G5 on day 866 at the median seed, 677 days before the "
        "conventional lab (day 1,543, which only 14 of 24 seeds reach), and at thread 1's $591K a month those 22 "
        "months are worth about $13M (thread 5). Ursa Major in Berthoud, Colorado, leads the 15 letter targets. No "
        "Utah injector maker was found, and 6 of the 15 targets are regional (thread 4)."),
    "P2-tank": (
        "**Rank 4.** The tank has the best-documented qualification of the six and one of the smallest markets. "
        "SDL published its own 2024 campaign, and thread 3 follows it: $725K and 360 days at the mid case. About 85 "
        "ESPA-class and smaller tanks are bought a year. That comes to $3.4M a year at SDL's $40K estimate, which "
        "thread 1 uses, or $5.1M at the under-$60K price that thread 3 cites from SDL's 2025 presentation (see "
        "[C4](CONSISTENCY.md#c4-p2s-printed-price-40k-thread-1-or-under-60k-thread-3)). All four arms qualify it on "
        "the twin. BOFN is fastest, reaching G5 on day 577, and the conventional lab follows on day 792. At thread "
        "1's $163K a month, that 7-month gap is worth about $1.1M (thread 5). The anchor's own designer, the Space "
        "Dynamics Laboratory in North Logan, is first of thread 4's 76 targets (score 20, tied with two "
        "others)."),
    "P3-fuelnozzle": (
        "**Rank 5.** The fuel nozzle tip is the largest market and the hardest door to open. GE prints every LEAP "
        "tip at Auburn, about 42,000 a year, worth $84.0M at an estimated $2,000 each, and no outsider can sell this "
        "part (thread 1). Its Part 33 qualification is also the costliest of the six: $13.6M and 768 days at the mid "
        "case. 81% of that cost is a notional share of engine tests, and the rows BYU runs are 1% (thread 3). On the twin "
        "the standard GP reaches G5 first, on day 1,056. The conventional lab's median seed misses G5 within five "
        "years, and only 9 of 24 seeds reach it (thread 5). The regional letter targets, led by Beehive Industries "
        "in Centennial, Colorado, build nozzles for other engines. Their qualification routes are lighter than Part "
        "33, so for them thread 3's cost is an upper bound (thread 4; see "
        "[C9](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33))."),
    "P4-pylonbracket": (
        "**Rank 6.** The pylon bracket ranks last. It has the smallest market of the six: about 530 printed "
        "titanium brackets a year on the A350 and 787, worth $1.31M. Printing it also costs about twice what "
        "machining does ($2,480 against $1,250, both estimates), so its case rests on weight and titanium lead "
        "times (thread 1). Qualification is moderate: $482K and 319 days at the mid case, with 35% of the cost in "
        "rows BYU runs (thread 3). On the twin the three vertical-lab arms reach G5 between day 541 and day 614, against day "
        "634 for the conventional lab, so the network gains one to three months here (thread 5). The best regional "
        "letter targets are Hill's depot and Utah aerostructures shops. They would sign for military or general "
        "titanium brackets, not for the A350 part, which only Airbus and its suppliers buy (thread 4; see "
        "[C8](CONSISTENCY.md#c8-p4s-top-letter-targets-sign-for-military-or-general-brackets-not-the-a350-part))."),
    "P5-kickbracket": (
        "**Rank 3.** The kick-panel bracket is a sustainment spare with its buyer next door. Hill AFB installed the "
        "anchor part in 2018, its F-22 depot is thread 4's first P5 target, and 7 of the part's 11 targets are in "
        "Utah. The exact part sells only 10-60 a year, so thread 1 counts the family of printed military aircraft "
        "spares instead: about 5,000 a year, worth $7.5M at printed prices. That estimate has the widest range of "
        "the six, $0.39M to $100M. Qualification is cheap ($290K at the mid case) but slow, because the in-service "
        "evaluation stretches approval to 1,595 days, or 52 months (thread 3). On the twin the part is qualified "
        "(G4) between day 472 and day 520 in the vertical lab and on day 562 in the conventional lab (thread 5). "
        "Valued by thread 1's yearly benefit of a qualified process, instead of the annual spend, P5 ranks first of "
        "the six."),
    "P6-horn": (
        "**Rank 1, in 33 of the 36 one-at-a-time moves.** The feed horn is the only anchor FT-1 can print in its "
        "own alloy, AlSi10Mg. It is also the cheapest and quickest to qualify: $120K and 184 days at the mid case. "
        "BYU can run 7 of its 17 rows alone and 4 more with an outside lab, together 32% of the cost (thread 3). "
        "Its market is mid-sized, about 2,440 satellite "
        "feed horns a year worth $9.76M at printed prices (thread 1). It has the most regional letter targets, 12 of "
        "15, led by Weather Stream, Optisys and CU Boulder (thread 4). On the twin pKGFN reaches G5 on day 527, "
        "while the conventional lab's median seed misses the five-year horizon (thread 5). The twin also checks two "
        "properties that thread 3 does not test. A quick local run with thread 3's check alone keeps the gap: the "
        "conventional lab reaches approval in 6 of 24 seeds instead of 10 (see "
        "[C5](CONSISTENCY.md#a-quick-local-check-for-p6))."),
}


def write_all(D, rows, rank, scen) -> None:
    for pid in B.PARTS:
        text = page(D, pid, rows, rank, scen)
        text = B.replace_block(text, "takeaway", TAKEAWAY.get(pid, "*(takeaway to come)*"))
        (HERE / f"{pid}.md").write_text(text)
