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
              "process window and properties come from the twin's truth model. Since thread 5's rerun with thread 3's checks, the twin checks "
              "hot yield at 538 C, as thread 3 does (it was 650 C). The medians did not move: 53 of the part's 96 "
              "campaigns are identical, and a few BOFN and pKGFN seeds move either way."),
        issues=[("c1", "resolved in thread 1 (`1fa0c42`): its qualification columns now match thread 3's final "
                       "$354K-$1.85M and 293-811 days."),
                ("c2", "resolved in thread 2 (`7b0f06c`): the animation now ends with P1-T11, the third unit taken "
                       "to failure after the cut-up."),
                ("c5", "resolved in thread 5 (`394e5fa`): the twin checks yield at 538 C; P1's medians did not "
                       "move.")],
    ),
    "P2-tank": dict(
        route=("SDL's own 2024 route, which thread 3 follows: NASA-STD-6030 Class A1, fracture critical, AIAA S-080 "
               "and range safety (SSCMAN 91-710 Vol. 3); point-design coupons (68 specimens, not statistical "
               "allowables) and a tank campaign on SN1, SN2 and SN6. Added here: what SDL did not have to buy (machine "
               "qualification, a CT technique demonstration for the 0.008 in flaw, the range-safety package)."),
        twin=("FT-1 prints a wall-and-vane coupon as a stand-in for Ti-6Al-4V. P2, P4 and P5 share one Ti-6Al-4V "
              "truth and the same seeds, so P2's and P4's discovery milestones D1 and D2 are identical. Neither of "
              "thread 5's reruns touched P2's campaigns, which repeat the run at `4cd5c94` bit for bit. Since its P3 "
              "rerun the twin "
              "values a month sooner at thread 1's $148K instead of the earlier $163K, so only the dollar value of "
              "P2's speed-up moved (C11)."),
        issues=[("c1", "resolved in thread 1 (`1fa0c42`); small for P2."),
                ("c2", "resolved in thread 2 (`f6e24b1`): the animation follows SDL's campaign in thread 3's order, "
                       "with thermal cycling on SN1, cycling to failure on SN2 and burst on SN6."),
                ("c4", "resolved in thread 1 (`1fa0c42`): the printed tank is $60K at the mid estimate, so the "
                       "annual value is $5.1M; $40K stays as SDL's 2024 estimate at the low end."),
                ("c7", "the lead time is resolved in thread 1 (`1fa0c42`): 8-16 weeks printed."),
                ("c11", "resolved in thread 5 (`b88bf82`, results at `d3754b6`): the twin values P2's month at "
                        "$148K, as thread 1 does. The value of its speed-up fell by 9%; no day moved.")],
    ),
    "P3-fuelnozzle": dict(
        route=("14 CFR Part 33 with FAA AC 33.15-3 (2023) for powder-bed-fusion engine parts: design minimums with "
               "MMPDS rigor (C-basis sampling, 100 per orientation from 10 powder heats), proof and burst (33.64), "
               "vibration, the combustor and coking rigs, then the FAA's findings on the part's material, process and "
               "component tests. The engine-level tests (33.87 endurance, 33.90 inspection, teardown) are left to "
               "the engine program, as for P1. Reduced route: a change to an existing type design, as for the "
               "GE90-94B T25 housing."),
        twin=("FT-1 prints the Delavan exit end as the geometry proxy; the alloy (CoCr) is not confirmed for the "
              "LEAP tip. Since thread 5's rerun with thread 3's checks, the twin checks yield at 870 and 650 C and fatigue at 650 C, as thread "
              "3 does, and makes 10 powder lots. Its stand-in factors for the hot properties (0.36 and 0.90 of room "
              "temperature) shrink the feasible region from 6.5% to 1.7% of designs, which is why P3 is the slowest "
              "part. Its 96 campaigns were then rerun without the engine row (P3-T09), on another machine than the "
              "other five parts, with a control on the old matrix on the same machine. Of pKGFN's 97 days sooner at "
              "G4, 39 are the machine's and 58 the row's; the standard GP's 68 are all the row's, and BOFN's median "
              "seed qualifies again. The twin draws each G4 verdict from the stream discovery also uses, so a G4 "
              "that comes sooner is drawn again: in 26 of the 72 optimizer campaigns the first G4 came out "
              "differently, both ways. The four arms share one machine on P3, so they compare fairly with each "
              "other; P3's days beside another part's come from two machines (C10)."),
        issues=[("c1", "resolved in thread 1 (`ecbe7c8`): P3's columns now come from thread 3 at `0270678`, "
                       "$870K-$4.29M and 9.0-25.5 months, and its value of a 40% faster qualification is $2.98M."),
                ("c2", "resolved in thread 2: the burst test, P3-T11, is animated in place (`962afc3`), and the "
                       "sequence now ends at the coking rig, P3-T08 (`50df319`, re-cut and re-spliced at "
                       "`83c8b68`)."),
                ("c5", "resolved in thread 5 (`394e5fa`): hot yield at 870 and 650 C, fatigue at 650 C. P3 got "
                       "slower for every arm."),
                ("c6", "resolved in thread 5 (`1ae4030`): the twin makes 10 powder lots."),
                ("c7", "resolved in thread 4 (`03bc386`): its P3 letter and its Parker and GE Aerospace rows say "
                       "18 or 19 nozzles per LEAP engine, as threads 1, 2 and 3 do."),
                ("c9", "resolved in thread 3 (`155a475`): P3 is scoped as P1, with the engine-level tests left to "
                       "the engine program. Its mid cost falls from $13.6M to $2.58M and it moves from fifth to "
                       "fourth."),
                ("c10", "resolved in thread 1 (`ecbe7c8`), thread 2 (`83c8b68`) and thread 5 (`27ca4d1`): none "
                        "includes the engine row now. On the twin pKGFN reaches G5 on day 1,251 instead of 1,365; "
                        "about 39 of its 97 days at G4 are the machine's, not the row's.")],
    ),
    "P4-pylonbracket": dict(
        route=("CS-25 / 14 CFR Part 25 with EASA CM-S-008 Issue 04 (2025): A- or B-basis design values (25.613), a "
               "test program for the new fabrication method (25.605(b)), casting-style special factors (25.621: three "
               "static test articles), and damage tolerance (25.571) only if the bracket is a principal structural "
               "element."),
        twin=("FT-1 prints the bracket at 0.292x as a stand-in for Ti-6Al-4V. P2 and P4 share one Ti-6Al-4V truth "
              "and the same seeds, so their discovery milestones D1 and D2 are identical. Neither of thread 5's "
              "reruns touched P4's campaigns, which repeat the run at `4cd5c94` bit for bit. Arconic calls the part non-load-bearing; no "
              "tests of the real bracket are on record."),
        issues=[("c1", "resolved in thread 1 (`1fa0c42`); small for P4."),
                ("c2", "same order before and after; the narration's \"no yield\" is thread 3's \"no detrimental "
                       "deformation\" at limit load."),
                ("c8", "still open, and no number moves: the top regional targets would sign for military or "
                       "general titanium brackets, not for Part 25 certification of the A350 part.")],
    ),
    "P5-kickbracket": dict(
        route=("USAF substitution of a new material and process on a certified weapon system (AWB-1015, "
               "EZ-SB-13-001A and EZ-SB-19-01, 2019): S-basis tensile and a reduced fatigue equivalence against the "
               "aluminum part's design values, crack growth for the durability analysis, three static tests, then a "
               "trial installation that flies until the aircraft's next depot visit (1 to 6 years, an estimate)."),
        twin=("Read P5 at G4: thread 3's G5 is the in-service evaluation, so 4 to 7 of 24 seeds per arm miss G5 "
              "within five years. Since thread 5's rerun with thread 3's checks, the twin checks the bracket against a 7075-T6 aluminum "
              "bracket, a labeled stand-in because the original's alloy is not public, as thread 3's equivalence "
              "tests do. Every arm qualifies it sooner: 43-90 days sooner in the vertical lab and 23 in the "
              "conventional lab."),
        issues=[("c1", "resolved in thread 1 (`1fa0c42`): $83.1K-$497K and 17-88 months."),
                ("c5", "resolved in thread 5 (`394e5fa`): the twin checks P5 against a 7075-T6 stand-in for the "
                       "aluminum part it replaces.")],
    ),
    "P6-horn": dict(
        route=("NASA-STD-6030 Class C, which 6030 allows for a non-safety part on a CubeSat mission: a 6-coupon "
               "process qualification, 2 witness coupons per build, no allowables and no NDE requirement; then the "
               "RF tests (return loss, gain and patterns at 118.75 GHz) and GEVS protoflight vibration and thermal "
               "vacuum."),
        twin=("The only part FT-1 prints in its own alloy. Since thread 5's rerun with thread 3's checks, the twin checks tensile only, as "
              "thread 3's P6-M02 does. Nothing checks the horn's fatigue strength, which thread 3 leaves to the "
              "part-level vibration test (P6-T06). The conventional lab finds the print window late because it "
              "starts at 1.75 wt% copper, where no laser setting prints, and its rules cut copper only after an "
              "elongation verdict (thread 5's trace, `why_conventional_p6.md`)."),
        issues=[("c1", "resolved in thread 1 (`1fa0c42`); small for P6."),
                ("c5", "resolved in thread 5 (`394e5fa`): tensile only. The full grid confirms the quick local "
                       "check: the three vertical-lab arms finish within 17 days of each other, and the conventional "
                       "lab gets the horn approved in 6 of 24 seeds instead of 10."),
                ("c7", "resolved in thread 3 (`155a475`): P6-M01 cites issue 480 for the 319-type alloy; and in "
                       "thread 1 (`ecbe7c8`): Optisys is in Salt Lake City, as in thread 4.")],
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
    "c10": "Thread 3's P3 fix landed after threads 1, 2 and 5 read it",
    "c11": "The twin valued P2's time at thread 1's earlier price",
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
    L += ["", "**Test order** as thread 2 animated it, against thread 3's matrix:", "",
          f"| # | Animated (thread 2, `{B.PINS['t2']['commit'][:7]}`) | Matrix (thread 3, `{B.PINS['t3']['commit'][:7]}`) |",
          "|---|---|---|"]
    for i in range(max(len(order2), len(final))):
        a = f"{order2[i]['row_id']} {order2[i]['station']}" if i < len(order2) else "-"
        b = f"{final[i]['row_id']} {_short(final[i]['test'])}" if i < len(final) else "-"
        L.append(f"| {i + 1} | {a} | {b} |")
    L += ["", ("The order and the tests match." if same else
               f"**The two differ**; see [C2](CONSISTENCY.md#{anchor('c2')})."),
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
        if m4 is None:                                   # this arm's median seed does not reach G4 either
            vals.append(f"{B.ARM_LABEL[arm].split(' (')[0]} none (its median seed does not qualify the part)")
            continue
        vals.append(f"{B.ARM_LABEL[arm].split(' (')[0]} {m4:.1f} months, {'at least ' if lb else ''}{money(v4)}")
    best4 = min(("pkgfn", "bofn", "gp"), key=lambda a: B.t5_cell(D, pid, a, "G4")["median"] or 1e9)
    head = num(D["t1_total"][pid]["value_per_month_earlier_usd_mid"])
    rate = (f"at thread 1's {money(vm)} a month" if abs(head - vm) < 1 else
            f"at the twin's {money(vm)} a month (thread 1's value before its C4 fix; thread 1 now has {money(head)}, "
            f"which scales these by {head / vm:.2f}, [C11](CONSISTENCY.md#{anchor('c11')}))")
    L += ["",
          f"**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, {rate}: " + "; ".join(vals) +
          f". The fastest arm to G4 here is {B.ARM_LABEL[best4]}.",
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
    body.append(f"For all six parts, the volumes in thread 4's letters match thread 1's head "
                f"([C7](CONSISTENCY.md#{anchor('c7')})), and what thread 5 reads from threads 1 and 3 matches their "
                f"heads ([C3](CONSISTENCY.md#{anchor('c3')})). For this part:")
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
        "NDE and the review (thread 3). On the twin it is still the vertical lab's clearest win. pKGFN reaches G5 "
        "on day 866 at the median seed, 677 days before the conventional lab (day 1,543, which only 14 of 24 seeds "
        "reach), and at thread 1's $591K a month those 22 months are worth about $13M. Thread 5's rerun with thread "
        "3's checks tests hot yield at thread 3's 538 C, and the medians did not move (thread 5). Ursa Major in Berthoud, Colorado, leads "
        "the 15 letter targets. No Utah injector maker was found, and 6 of the 15 targets are regional (thread 4)."),
    "P2-tank": (
        "**Rank 5.** The tank has the best-documented qualification of the six and one of the smallest markets. SDL "
        "published its own 2024 campaign, and thread 3 follows it: $725K and 360 days at the mid case. About 85 "
        "ESPA-class and smaller tanks are bought a year, $5.1M a year at SDL's 2025 price of $60K, which thread 1 "
        "uses. The higher price lifted P2's score by half, but the fuel nozzle tip passed it once its engine tests "
        "left its qualification cost. All four arms qualify the tank on the twin, and neither rerun changed its "
        "days. BOFN is fastest, reaching G5 on day 577, and the conventional lab follows on day 792. At thread 1's "
        "$148K a month, which the twin now uses too, that 7-month gap is worth about $1.0M (thread 5; see "
        "[C11](CONSISTENCY.md#c11-the-twin-valued-p2s-time-at-thread-1s-earlier-price)). The anchor's own designer, "
        "the Space Dynamics Laboratory in North Logan, is first of thread 4's 76 targets (score 20, tied with two "
        "others)."),
    "P3-fuelnozzle": (
        "**Rank 4, close behind the kick-panel bracket.** The fuel nozzle tip is the largest market and the hardest "
        "door to open. GE prints every LEAP tip at Auburn, about 42,000 a year, worth $84.0M at an estimated $2,000 "
        "each, and no outsider can sell this part (thread 1). Thread 3 scopes it as it scopes the injector, with the "
        "engine-level tests left to the engine program: $2.58M and 525 days at the mid case, instead of $13.6M and "
        "768 days with them. The two rig campaigns are about half the cost, and the rows BYU runs with an outside "
        "lab are 8% (thread 3). Threads 1, 2 and 5 now use the same scope. On the twin, thread 3's hot checks make "
        "P3 the slowest part, but without the engine row every vertical-lab arm qualifies it. pKGFN reaches G5 on "
        "day 1,251 (20 of 24 seeds), the standard GP on day 1,279 and BOFN on day 1,287 (17 of 24 seeds each), and the "
        "conventional lab qualifies it in no seed (thread 5). P3 ran on another machine than the other parts, "
        "which accounts for 39 of pKGFN's 97 days sooner at G4 "
        "([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)). The regional letter "
        "targets, led by Beehive Industries in Centennial, Colorado, build nozzles for other engines on lighter "
        "routes than Part 33 (thread 4; see "
        "[C9](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33))."),
    "P4-pylonbracket": (
        "**Rank 6.** The pylon bracket ranks last. It has the smallest market of the six: about 530 printed "
        "titanium brackets a year on the A350 and 787, worth $1.31M. Printing it also costs about twice what "
        "machining does ($2,480 against $1,250, both estimates), so its case rests on weight and titanium lead "
        "times (thread 1). Qualification is moderate: $482K and 319 days at the mid case, with 35% of the cost in "
        "rows BYU runs (thread 3). On the twin the three vertical-lab arms reach G5 between day 541 and day 614, "
        "against day 634 for the conventional lab, so the network gains one to three months here. Neither of "
        "thread 5's reruns touched P4. The best regional letter targets are Hill's depot and Utah aerostructures shops. They "
        "would sign for military or general titanium brackets, not for the A350 part, which only Airbus and its "
        "suppliers buy (thread 4; see "
        "[C8](CONSISTENCY.md#c8-p4s-top-letter-targets-sign-for-military-or-general-brackets-not-the-a350-part))."),
    "P5-kickbracket": (
        "**Rank 3, with the fuel nozzle tip close behind.** The kick-panel bracket is a sustainment spare with its "
        "buyer next door. Hill AFB installed the anchor part in 2018, its F-22 depot is thread 4's first P5 target, "
        "and 7 of the part's 11 targets are in Utah. The exact part sells only 10-60 a year, so thread 1 counts the "
        "family of printed military aircraft spares instead: about 5,000 a year, worth $7.5M at printed prices. That "
        "estimate has the widest range of the six, $0.39M to $100M. Qualification is cheap ($290K at the mid case) "
        "but slow, because the in-service evaluation stretches approval to 1,595 days, or 52 months (thread 3). On "
        "the twin, checked now against an aluminum bracket as thread 3 tests it, the part is qualified (G4) between "
        "day 429 and day 455 in the vertical lab and on day 539 in the conventional lab, 43-90 and 23 days sooner "
        "than before (thread 5). Its score is 11% above the fuel nozzle tip's, so P5 keeps third place in 23 of the "
        "36 single moves. Valued by thread 1's yearly benefit of a qualified process, instead of the annual spend, "
        "P5 ranks first of the six."),
    "P6-horn": (
        "**Rank 1, in 33 of the 36 one-at-a-time moves.** The feed horn is the only anchor FT-1 can print in its "
        "own alloy, AlSi10Mg. It is also the cheapest and quickest to qualify: $120K and 184 days at the mid case. "
        "BYU can run 7 of its 17 rows alone and 4 more with an outside lab, together 32% of the cost (thread 3). "
        "Its market is mid-sized, about 2,440 satellite feed horns a year worth $9.76M at printed prices (thread 1). "
        "It has the most regional letter targets, 12 of 15, led by Weather Stream, Optisys and CU Boulder (thread "
        "4). Thread 5's rerun with thread 3's checks tests the horn's tensile properties only, as thread 3 does. The vertical lab's three "
        "arms now reach G5 within 17 days of each other (pKGFN day 510, BOFN 522, the standard GP 527), so pKGFN's "
        "lead on the horn is gone. The conventional lab gets it approved in 6 of 24 seeds instead of 10, so its "
        "median seed still misses the five-year horizon (thread 5). The full grid confirms the quick local check "
        "this synthesis ran ([C5](CONSISTENCY.md#p6-the-rerun-against-the-quick-local-check))."),
}


def write_all(D, rows, rank, scen) -> None:
    for pid in B.PARTS:
        text = page(D, pid, rows, rank, scen)
        text = B.replace_block(text, "takeaway", TAKEAWAY.get(pid, "*(takeaway to come)*"))
        (HERE / f"{pid}.md").write_text(text)
