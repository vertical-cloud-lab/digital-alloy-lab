"""The six part pages (same layout for each) for ``build_synthesis.py``, in PR 629's layout.

Every number on a page comes from ``inputs/`` (the threads' files at the pinned commits); the prose that is not
generated is in ``NOTES`` below. The opening paragraph of each page (``takeaway``) is written from the same inputs, so
its numbers are computed, not typed.
"""
from __future__ import annotations

import statistics

import build_synthesis as B
from build_synthesis import HORIZON, HERE, money, n0, num

GATE_NAME = {"D1": "print window", "D2": "coupon screen", "D3": "first article (FT-1)", "G1": "feedstock accepted",
             "G2": "process locked", "G3": "design values in hand", "G4": "part qualified",
             "G5": "approved for service"}
WHO = {"BYU": "BYU", "BYU+outside": "BYU + outside", "outside": "outside"}

# Hand-written prose per part: thread 3's planned route in a few lines, the twin's part-specific caveat, and the
# entries of CONSISTENCY.md that touch the part.
NOTES = {
    "E1-h2-burner": dict(
        route=("No regulator approves a burner for a land-based turbine: the OEM's specifications decide, with ASTM "
               "F3055 for printed IN718 (and ISO/ASTM 52907, 52941, 52904 and ASTM F3301 for powder, machine and "
               "process). Thread 3 plans an OEM point design: 3 powder lots and 6 builds for a tensile set sized for "
               "B-basis (30 per orientation), with LCF, HCF, creep, cyclic oxidation and a hydrogen screen; the "
               "geometry gate (E1-P02: the 342 holes and 19 bores open and to size, by CT); then CT, proof and leak, "
               "flow, a cut-up, the atmospheric and high-pressure rigs, the part's share of an engine validation, and "
               "about 8,000 h of field validation. FT-1 prints a 316L geometry proxy and the Aconity MIDI prints "
               "IN718. Reduced route: equivalence to an OEM's printed-IN718 database (10 tensile specimens per "
               "orientation and a short fatigue check); the rigs and field validation stay."),
        twin=("FT-1 can't print IN718 today (its powders are AlSi10Mg, then 316L), so the twin's truth model supplies "
              "IN718's window and properties, and the holes are measured on a tip printed beside the bars. E1's hole "
              "tolerance was widened from +-40 to +-50 um before any campaign ran, when a check of 60,000 random "
              "designs found 0.06% of them feasible (0.31% after); thread 5 labels it a judgment call. Thread 3's "
              "G5 holds about 8,000 h of field validation in a customer engine (E1-T10), so in five years 3-5 seeds "
              "of 12 reach G5 in the vertical lab and none in the conventional lab."),
        issues=[("c4", "still matches: the twin values a month sooner at thread 1's head, $1.26M."),
                ("c5", "resolved (thread 3, `845ca5a`): thread 3's mid case reaches G5 on day 1,143 counting from the "
                       "start of qualification, as its README now says; the twin counts from funding and includes "
                       "finding the print window."),
                ("c6", "resolved (threads 1 and 4, `484f1d7` and `ce06ab7`): thread 1's label and all 11 letters now "
                       "say FT-1 prints the injector's geometry in 316L, and the IN718 tips come from a partner's "
                       "machine.")],
    ),
    "I1-interbody-cage": dict(
        route=("FDA 510(k) to a printed predicate (Stryker's own K152304), under FDA's 2017 guidance on additively "
               "manufactured devices and the special controls of 21 CFR 888.3080: the line's IQ/OQ/PQ, worst-case "
               "build mapping, a powder reuse study, heat treatment and cleaning validation; ASTM F3001 material "
               "(oxygen at most 0.13 wt%) and lattice coupons that tie strut size to fatigue; then CT, the six ASTM "
               "F2077 tests, F2267 subsidence, expulsion, impaction and wear debris, with ISO 10993, sterilization, "
               "packaging and MR safety in parallel. The cage lattices' 0.16-0.37 mm struts are below FT-1's "
               "estimated 0.4 mm limit, so thread 3 takes the coupons from a finer-spot machine. The HDE route does "
               "not fit a cage."),
        twin=("FT-1 can't print Ti-6Al-4V today; the twin's truth supplies its window. Design values (G3) are "
              "measured on powder reused ten times against ASTM F3001's 0.13 wt% oxygen, and they fail in 19 of "
              "BOFN's 30 programs and 17 of the standard GP's 28. pKGFN passes the coupon screen (D2) in only 6 of 12 "
              "seeds. Thread 5 traces this to two mechanisms: in three seeds pKGFN abandons almost every set after a "
              "failed tensile, and in three it learns the true oxygen pickup per reuse and screens more strictly "
              "than BOFN, which keeps the literature's 0.005 wt% per reuse. **A labeled variant** (thread 5, "
              "simulated, beside the grid): a pKGFN whose search knows that a set failing its tensile yields no "
              "further data qualifies the cage in 7 of 12 seeds, against 3 for its control on the same runner and 4 "
              "in the grid; BOFN still leads at 9. What is left is the model's elongation node. What it would take: "
              "[README](README.md#what-it-would-take-e2-and-i1-outside-bofn)."),
        issues=[("c3", "resolved (thread 1, `484f1d7` and `0aeda12`; thread 4, `ce06ab7`): thread 1 now counts by "
                       "company and by each product's current site, Addivation in Reno and Xtant's TiPlus cages in "
                       "Montana, so both threads count 10 regional cage companies; no market number moves."),
                ("c6", "resolved (threads 1 and 4): the cage's geometry prints on FT-1 in 316L, and the Ti-6Al-4V "
                       "cages and lattice coupons come from a finer-spot partner machine, since the struts are below "
                       "FT-1's limit."),
                ("c7", "the twin ran on thread 3 at `2b3bc42`, where I1-M05 had 16 specimens instead of 19; the twin "
                       "doesn't read that row, so no gate day moves. Thread 3's later changes don't touch I1.")],
    ),
    "E2-cooled-vane": dict(
        route=("No public specification covers a printed gamma-prime alloy: the OEM's alloy, process, coating and "
               "engine-test specifications govern, with ASTM F3055 as the template and ASTM E139, E606, E2368, E466 "
               "and E21 as the test methods. Thread 3 plans design data for a new crack-free alloy near 50% gamma "
               "prime, led by creep rupture: 40 crack-screening coupons; 3 powder lots and 6 builds with a "
               "super-solvus heat treatment; rupture tests to about 1,000 h, 3,000-10,000 h, and 10,000-30,000 h "
               "running past release (E2-M06, at G5); LCF, TMF, HCF, oxidation, hot corrosion and coating "
               "compatibility; then CT, water flow and thermography, a cut-up, coating, the part's share of an engine "
               "validation and a lead row-1 set in a customer engine. The builds and the CT are sized on thread 2's "
               "rebuilt vane: two vanes a build on an EOS M 400-4 (E2-T01) and the large-part CT rate (E2-T02). "
               "Reduced route: print a published alloy whose database a partner holds (ABD-900AM has more than "
               "67,000 h of creep data), giving up DAL's own alloy."),
        twin=("FT-1 can't print the superalloy today; the twin's truth supplies a gamma-prime family (IN939 / CM247LC "
              "class) whose rupture base was raised from 2.30 to 2.35 decades before any campaign ran, when a check "
              "of 60,000 random designs found it all but infeasible (0.27% of designs feasible, 0.64% after). Its "
              "labels now name PSM's 501F-class vane beside the SGT-800 vane 1, with a trailing-edge coupon as the "
              "first article; the relabel moves no result. Design values fail in 14-17 of the vertical lab's 24-28 "
              "programs, and first articles in 41 of 73 (pKGFN) and 51 of 78 (BOFN). **A labeled ten-year variant** "
              "(simulated): G4 comes in 2-6 seeds of 12 per arm instead of 0-2, and every arm's median seed still "
              "misses it, so the limit is the material, not the horizon. The twin still reads thread 3 at "
              "`2b3bc42`, where the CT in E2's first article cost $1,200 and 7 days at the low case, not $12,000 and "
              "10 (C7). Why, and what it would take: [README](README.md#what-it-would-take-e2-and-i1-outside-bofn)."),
        issues=[("c1", "resolved (thread 2, `d695074`, `d5b4e53`, `b2f263b`): the vane is now PSM's own "
                       "(proprietary) nickel superalloy in thread 2's files, captions and re-voiced narration; "
                       "ABD-900AM stays only as GT2023-102648's candidate alloy."),
                ("c2", "resolved, and corrected here: the rebuilt vane's 247 mm chord is about three times the SGT-800 "
                       "vane 1's (82 mm, est.), not twice; the 115 mm the first round gave was the energy thread's "
                       "earlier model of PSM's own vane. Threads 1, 4 and 5 now describe PSM's vane and a "
                       "trailing-edge coupon, and thread 3 repriced the vane builds (E2-T01, $25K-$98K) and their CT "
                       "(E2-T02, $12K-$48K), which raised E2's mid cost from $1.45M to $1.50M; no rank moved."),
                ("c5", "thread 3's G5 (day 1,292 at the mid case) needs field validation and long rupture tests; "
                       "the twin's G1 alone comes on day 715-1,087, so G5 falls past five years even with no "
                       "failure."),
                ("c6", "resolved (threads 1, 2 and 4): every label and all 11 letters say FT-1 prints the "
                       "trailing-edge coupon's geometry in 316L, and the superalloy coupons come from a partner "
                       "machine."),
                ("c7", "open: the twin's E2 first article runs thread 3's E2-T02 at its low case, which thread 3 has "
                       "since raised from $1,200 and 7 days to $12,000 and 10 days; the grid was not rerun.")],
    ),
    "N2-irradiation-capsule": dict(
        route=("The reactor's experiment safety basis, as ORNL did it: an NQA-1 procurement or dedication plan, the "
               "print and weld procedures and witness bars; dimensions, CT, burst tests of sample capsules, a pressure "
               "and helium leak test of every insertion capsule, and the thermal analysis; then the authorization, a "
               "first irradiation of two capsules, PIE, and acceptance for routine use. The draft ASME Section III "
               "Division 5 code case for LPBF 316H is for structural components, and a capsule does not need it. "
               "Outside ORNL's programs, reactor time comes through DOE-NE's annual CINR call, about 13 months that "
               "are not in the totals (with them the mid case grows from 518 days to about 650). FT-1 prints the "
               "64 mm capsule whole only lying down."),
        twin=("The part closest to FT-1's powders: FT-1 prints 316L, and 316H would come from the lab's atomizer. The "
              "twin checks the printed wall (0.55 mm nominal) against FT-1's resolution limit and the burst of the "
              "11 mm housing against 30 MPa, a stand-in. N2 is the one part that every arm, the conventional lab "
              "included, qualifies at the median seed, and the vertical lab's lead is small."),
        issues=[("c5", "the twin's G5 (day 734-771) and thread 3's mid case (day 518) differ by about the twin's "
                       "discovery phase; neither waits for the 13 months of a CINR award."),
                ("c6", "\"prints whole on FT-1\" holds in 316L, lying down; thread 1's label now says so (\"in 316L "
                       "today and 316H from the atomizer\"), as thread 4's letters already did.")],
    ),
    "I3-patient-specific": dict(
        route=("A 510(k) for the design envelope, as KLS Martin's K163579 (FDA's AM guidance, patient-matched section; "
               "21 CFR 872.4760): IQ/OQ/PQ, the envelope and its validated automated check, build mapping, "
               "finishing, cleaning and the steam validation; ASTM F382 static and fatigue bending of worst-case "
               "plates against the predicate, ISO 10993 and MR safety; then each patient's plate released on its "
               "own record (I3-T08). The HDE route is only for a device with no predicate, as the patient-specific "
               "talus spacer (H200001)."),
        twin=("FT-1 can't print titanium today; the twin's truth supplies its window. After G4 the twin prints 20 "
              "patient plates, each its own lot, and checks them against the envelope (profile deviation at most "
              "0.15 mm): 90-95% pass at the median seed."),
        issues=[("c6", "resolved (threads 1 and 4): the plate's geometry prints on FT-1 in 316L, and the Ti-6Al-4V "
                       "plates come from partners' machines."),
                ("c7", "the twin ran on thread 3 at `2b3bc42`, where I3-T02 cost up to $2,400 at BYU alone; it now "
                       "costs up to $8,000 with an outside lab. No gate day moves."),
                ("c8", "resolved (thread 2, `d695074`; thread 5, `eaaecec`): the printed plate is Ti-6Al-4V in "
                       "thread 2's narration, title card and README and in thread 5's anchor label, CP titanium only "
                       "when machined. The sizes agree: 100 x 8 mm on a 120 degree arc has a 89.6 x 29.9 mm bounding "
                       "box.")],
    ),
    "N1-debris-filter": dict(
        route=("The fuel vendor's qualification under its 10 CFR 50 Appendix B program, then lead use under 10 CFR "
               "50.59 and the plant's Technical Specifications: a strut-scale process window (strut diameter within "
               "about 10%), three confirmatory builds, unirradiated and irradiated tensile (N1-M05, the largest "
               "single cost), autoclave tests, strut mechanics and fatigue; CT, dye penetrant, mechanical tests and "
               "four loop campaigns (pressure drop, debris capture, flow endurance, GSI-191); then the 50.59 package, "
               "8 lead use nozzles over one or two cycles with poolside inspections, and the region-reload review. "
               "Thread 3 sizes the test and lead-use nozzles on the AMBN: one 214 mm nozzle per build on the "
               "vendor's EOS M 290, 70-140 machine hours each. Reduced route: a second printed nozzle from the same "
               "vendor, machine and powder reuses the material data."),
        twin=("FT-1 can't print Alloy 718 today; the twin's truth supplies its window, with a placeholder cobalt "
              "limit. The pressure drop is computed from the printed struts by a screen formula, not measured in a "
              "flow loop. Thread 3's G5 holds lead use over refueling outages after irradiated tensile at G3, so in "
              "five years only 0-2 seeds of 12 reach G5 in any arm, though 7-10 reach G4. The twin reads thread 3 at "
              "`2b3bc42`, where N1-T01's test nozzles took 20-60 days, not 30-80 (C7)."),
        issues=[("c4", "the twin's campaigns were recorded with N1's earlier value of a month ($1.2M, thread 1 at "
                       "`ae11b5c`), but its tables use the head's $1.05M; they match."),
                ("c5", "thread 3's mid case reaches G5 on day 2,310, already past the twin's five-year horizon."),
                ("c6", "resolved (threads 1 and 4): the full-size filter strip's geometry prints on FT-1 in 316L, "
                       "and the Alloy 718 strut coupons and nozzles come from partners' machines."),
                ("c7", "open: thread 3's N1-T01 now takes 30-80 days instead of 20-60, a step the twin's G4 program "
                       "reads; the grid was not rerun."),
                ("c9", "new and open: thread 1's printed price, $7,820 at the mid ($3,160-$15,200), is below thread "
                       "3's cost of one nozzle's M 290 build at service-bureau rates ($11,500-$45,000). A higher price "
                       "would raise N1's value and score, not lower them.")],
    ),
}

ISSUE_TITLES = {
    "c1": "E2's printed alloy: ABD-900AM (thread 2) or not named (thread 4)",
    "c2": "E2's size: thread 2's rebuilt vane against the field models",
    "c3": "I1's regional makers: thread 1's FDA lookup against thread 4",
    "c4": "Values of time: the twin against thread 1's head",
    "c5": "Calendar time: thread 3's mid case against the twin's days",
    "c6": "Printability: what FT-1 can print today",
    "c7": "The twin ran on thread 3 at 2b3bc42, not its head",
    "c8": "Small differences with no downstream effect",
    "c9": "N1's printed price against the cost of printing one",
}
# headings that don't follow "Cn. title"
HEADING = {"c9": "C9 (new). N1's printed price against the cost of printing one"}


def anchor(cid: str) -> str:
    t = HEADING.get(cid, f"{cid} {ISSUE_TITLES[cid]}").lower()
    keep = "".join(ch for ch in t if ch.isalnum() or ch in " -")
    return keep.replace(" ", "-")


def _t1_rows(D, pid):
    return [r for r in D["t1"] if r["part_id"] == pid and r["customer_type"] != "all (total)"]


def _range(lo, mid, hi, f=n0):
    return f"{f(lo)} / **{f(mid)}** / {f(hi)}"


def section_market(D, pid) -> str:
    t = D["t1_total"][pid]
    L = [f"**What is counted:** {t['unit_counted']}.", "",
         "| Customer type | Role | Units a year, low / **mid** / high | Printed price, mid | Added to the total |",
         "|---|---|---|---|---|"]
    for r in _t1_rows(D, pid):
        L.append(f"| {r['customer_type']} | {r['role']} | "
                 f"{_range(num(r['units_low']), num(r['units_mid']), num(r['units_high']))} | "
                 f"{money(num(r['price_am_usd_mid']))} | {'yes' if r['counts_in_total'] == '1' else 'no'} |")
    L.append(f"| **all (total)** | | {_range(num(t['units_low']), num(t['units_mid']), num(t['units_high']))} | "
             f"{money(num(t['price_am_usd_mid']))} | |")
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
          f"Source: thread 1, [`market/cross-field/part_volumes.csv`]"
          f"({B.url_blob('t1', 'market/cross-field/part_volumes.csv')}) and its "
          f"[README]({B.url_blob('t1', 'market/cross-field/README.md')}) ([PR {B.PINS['t1']['pr']}]({B.url_pr('t1')}), "
          f"`{B.PINS['t1']['commit'][:7]}`)."]
    return "\n".join(L)


def _short(test: str, n: int = 70) -> str:
    """A test's name up to its first colon or bracket, cut at a word boundary if longer than n characters."""
    t = test.split(":")[0].split(" (")[0]
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(",;") + "..."


def section_where(D, pid) -> str:
    t_full, t_len, caption = B.T2_MEDIA[pid]
    still = B.url_raw("t2", f"assemblies/cross-field/stills/{pid}-inplace.jpg")
    expl = B.url_blob("t2", f"assemblies/cross-field/stills/{pid}-exploded.jpg")
    evid = B.url_blob("t2", f"assemblies/cross-field/stills/{pid}-evidence.jpg")
    vis = D["t2_vis"].get(pid, {})
    order2 = sorted([r for r in D["t2_order"] if r["part_id"] == pid], key=lambda r: int(r["seq"]))
    final = sorted([r for r in D["t3_tests"] if r["part_id"] == pid and r["sequence"]],
                   key=lambda r: int(r["sequence"]))
    same = [r["row_id"] for r in order2] == [r["row_id"] for r in final]
    L = [f"![{pid} in place: {caption}]({still})", "",
         f"*{caption[0].upper() + caption[1:]}: the last frame of thread 2's assembly animation, with the part "
         f"highlighted and its occluders ghosted (thread 2's "
         f"[`assemblies/cross-field/stills/`]({B.url_tree('t2', 'assemblies/cross-field/stills')})).*",
         "",
         f"- **Animation:** the part's own cut, `{pid}.mp4` ({t_len}, with `.srt` captions), and the full cut "
         f"`cross-field-six-parts-full-cut.mp4` from {t_full}, both on thread 2's draft release "
         f"`{B.T2_RELEASE_TAG}` on the [releases page]({B.T2_RELEASE}) (visible to repository members until it is "
         "published). Each cut runs the assembly, then the tests in thread 3's order.",
         f"- **Exploded view:** [`{pid}-exploded.jpg`]({expl}); **real photos and drawings beside the render:** "
         f"[`{pid}-evidence.jpg`]({evid}).",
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
    L += ["", ("The order and the tests match." if same else "**The two differ.**"),
          "",
          f"Source: thread 2, [`assemblies/cross-field/README.md`]({B.url_blob('t2', 'assemblies/cross-field/README.md')}) "
          f"and [`test_order.csv`]({B.url_blob('t2', 'assemblies/cross-field/test_order.csv')}) "
          f"([PR {B.PINS['t2']['pr']}]({B.url_pr('t2')}), `{B.PINS['t2']['commit'][:7]}`)."]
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
         "", "Gates, mid case (thread 3's `gates.csv`; day 0 is the start of qualification, not funding):", "",
         "| Gate | What it means | Day (low-high) | Spent to reach it, mid |", "|---|---|---|---|"]
    for g in gates:
        L.append(f"| {g['gate']} | {g['description']} | **{n0(num(g['day_mid']))}** ({n0(num(g['day_low']))}-"
                 f"{n0(num(g['day_high']))}) | {money(num(g['cost_to_gate_mid']))} |")
    L += ["", "Part-level tests on the qualification articles, in order:", "",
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
        L.append("- BYU alone: " + "; ".join(f"{r['row_id']} {_short(r['test'], 60)}" for r in byu) + ".")
    if both:
        L.append("- BYU + outside: " + "; ".join(f"{r['row_id']} {_short(r['test'], 60)}" for r in both) + ".")
    L += ["",
          f"Source: thread 3, [`qualification/cross-field/test_matrix.csv`]"
          f"({B.url_blob('t3', 'qualification/cross-field/test_matrix.csv')}), "
          f"[`summary.csv`]({B.url_blob('t3', 'qualification/cross-field/summary.csv')}), "
          f"[`gates.csv`]({B.url_blob('t3', 'qualification/cross-field/gates.csv')}), the "
          f"[README]({B.url_blob('t3', 'qualification/cross-field/README.md')}) and the "
          f"[Gantt chart]({B.url_blob('t3', f'qualification/cross-field/figures/gantt_{pid}.png')}) "
          f"([PR {B.PINS['t3']['pr']}]({B.url_pr('t3')}), `{B.PINS['t3']['commit'][:7]}`)."]
    return "\n".join(L)


def section_twin(D, pid) -> str:
    n = B.t5_cell(D, pid, "pkgfn", "G5")["n"]
    L = [f"Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across {n} seeds and "
         "how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery "
         "milestones; G1-G5 are thread 3's gates. Simulated.", "",
         "| Arm | " + " | ".join(f"{g} {GATE_NAME[g]}" for g in B.GATES) + " |",
         "|---|" + "---|" * len(B.GATES)]
    for arm in B.ARMS:
        L.append(f"| {B.ARM_LABEL[arm]} | " + " | ".join(B.fmt_cell(B.t5_cell(D, pid, arm, g)) for g in B.GATES) + " |")
    vals = []
    vm = None
    for arm in ("pkgfn", "bofn", "gp"):
        a = D["t5_arms"][(pid, arm)]
        vm = num(a["value_month_usd"])
        m4, v4 = num(a["months_saved_G4"]), num(a["value_saved_G4_usd"])
        lb = a["months_saved_G4_is_lower_bound"] == "True"
        if m4 is None:
            vals.append(f"{B.ARM_LABEL[arm].split(' (')[0]} none (its median seed does not qualify the part)")
            continue
        vals.append(f"{B.ARM_LABEL[arm].split(' (')[0]} {m4:.1f} months, {'at least ' if lb else ''}{money(v4)}")
    head = num(D["t1_total"][pid]["value_per_month_earlier_usd_mid"])
    rate = (f"at thread 1's {money(vm)} a month" if abs(head - vm) < 1 else
            f"at the twin's {money(vm)} a month (thread 1's head has {money(head)})")
    cands = [a for a in ("pkgfn", "bofn", "gp") if B.t5_cell(D, pid, a, "G4")["hit"]]
    best4 = min(cands, key=lambda a: B.t5_cell(D, pid, a, "G4")["median"]) if cands else None
    L += ["",
          f"**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, {rate}: " + "; ".join(vals) +
          ". \"At least\": the conventional lab's median seed misses G4, so the months are counted to day 1,826 only. " +
          (f"The fastest arm to G4 here is {B.ARM_LABEL[best4]}." if best4 else
           "No arm's median seed qualifies the part in five years."),
          "",
          f"**Caveat for this part.** {NOTES[pid]['twin']}",
          "",
          f"Figures: the part's [function network]"
          f"({B.url_blob('t5', f'vertical-lab/out/parts6-beyond/fig/dag_{pid}.png')}) in FLAIME's style, and the "
          f"[network beside the vertical lab's floor plan]"
          f"({B.url_blob('t5', f'vertical-lab/out/parts6-beyond/fig/dag_floor_{pid}.png')}), with each station "
          f"marked by the nodes it serves ([`stations.md`]({B.url_blob('t5', 'vertical-lab/out/parts6-beyond/stations.md')}) "
          "maps every node to today's DAL equipment).",
          "",
          f"Source: thread 5, [`vertical-lab/out/parts6-beyond/tables.md`]"
          f"({B.url_blob('t5', 'vertical-lab/out/parts6-beyond/tables.md')}) and [`summary.json`]"
          f"({B.url_blob('t5', 'vertical-lab/out/parts6-beyond/summary.json')}) "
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
          ("; ".join(f"{r['target']} ({r['score']})" for r in comm) if comm else "none ranked") + ".",
          "",
          f"Source: thread 4, [`market/cross-field/loi_targets.csv`]"
          f"({B.url_blob('t4', 'market/cross-field/loi_targets.csv')}), with the sector letter templates in "
          f"[`market/cross-field/loi/`]({B.url_tree('t4', 'market/cross-field/loi')}) "
          f"([PR {B.PINS['t4']['pr']}]({B.url_pr('t4')}), `{B.PINS['t4']['commit'][:7]}`). Roles only; nobody has "
          "been contacted."]
    return "\n".join(L)


def page(D, pid, rows, rank, scen) -> str:
    r = {x["part_id"]: x for x in rows}[pid]
    rk = {x["part_id"]: x for x in rank}[pid]
    t = D["t1_total"][pid]
    s = D["t3_sum"][pid]
    oat = [x for x in scen if x["group"] == "one at a time"]
    k = f"rank_{pid.split('-')[0]}"
    same = sum(x[k] == rk["rank"] for x in oat)
    lo, hi = min(x[k] for x in oat), max(x[k] for x in oat)

    def best(gate):
        cs = {a: B.t5_cell(D, pid, a, gate) for a in ("pkgfn", "bofn", "gp")}
        hit = [a for a in cs if cs[a]["hit"]]
        top = max(cs.values(), key=lambda c: c["reached"])
        if not hit:
            return f"not reached by day {HORIZON:,} in any vertical-lab arm (at most {top['reached']}/{top['n']} seeds)"
        a = min(hit, key=lambda a: cs[a]["median"])
        return f"{B.ARM_LABEL[a].split(' (')[0]} day {cs[a]['median']:,.0f} ({cs[a]['reached']}/{cs[a]['n']} seeds)"
    c4, c5 = B.t5_cell(D, pid, "conventional", "G4"), B.t5_cell(D, pid, "conventional", "G5")
    head = [
        f"# `{pid}`: {B.NAMES[pid]}",
        "",
        f"*One of six part pages in the [synthesis of the anchor wave on DAL issue 569](README.md). Every number is "
        f"an estimate or a simulation, and each section ends with the thread file it comes from. Built by "
        f"[`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*",
        "",
        "<!-- BEGIN generated: takeaway -->", "<!-- END generated: takeaway -->",
        "",
        "| | |", "|---|---|",
        f"| Field | {B.FIELD[pid]} |",
        f"| Material | {B.MATERIAL[pid]} |",
        f"| FT-1 prints the part's alloy today? | {B.FT1_ALLOY[pid]}; see [C6](CONSISTENCY.md#{anchor('c6')}) |",
        f"| Market rows count | {t['unit_counted']} |",
        f"| Units a year, low / mid / high | {_range(num(t['units_low']), num(t['units_mid']), num(t['units_high']))} |",
        f"| Printed price vs conventional, mid | {money(num(t['price_am_usd_mid']))} vs "
        f"{money(num(t['price_conv_usd_mid']))} |",
        f"| Annual value (units x printed price), mid | {money(num(t['annual_spend_usd_mid']))} (low "
        f"{money(num(t['annual_spend_usd_low']))}, high {money(num(t['annual_spend_usd_high']))}) |",
        f"| Qualification, mid (thread 3) | {money(num(s['cost_mid']))} and {n0(num(s['days_mid']))} days "
        f"({B.months(num(s['days_mid'])):.0f} months) |",
        f"| Twin, G4 part qualified (median seed) | fastest vertical-lab arm: {best('G4')}; conventional lab "
        f"{B.days_txt(c4)} ({c4['reached']}/{c4['n']} seeds) |",
        f"| Twin, G5 approved for service (median seed) | fastest vertical-lab arm: {best('G5')}; conventional lab "
        f"{B.days_txt(c5)} ({c5['reached']}/{c5['n']} seeds) |",
        f"| Letter-of-intent targets | {r['loi_targets_ranked']} ranked, {r['loi_targets_intermountain_west']} in "
        f"Utah or the Intermountain West ({r['loi_targets_utah']} in Utah); first: {r['loi_top_target']} |",
        f"| Rank in this synthesis (PR 629's rule) | **{rk['rank']} of 6** (score {float(rk['score']):,.1f}); the same "
        f"rank in {same} of 36 one-at-a-time moves, between {lo} and {hi} in all of them "
        f"([ranking](README.md#ranking)) |",
    ]
    body = head + [
        "", "## 1. Who buys it and how many a year (thread 1)", "", section_market(D, pid),
        "", "## 2. Where it sits (thread 2)", "", section_where(D, pid),
        "", "## 3. How it gets qualified (thread 3)", "", section_qual(D, pid),
        "", "## 4. Discovery to qualification on the twin (thread 5)", "", section_twin(D, pid),
        "", "## 5. Letters of intent: the top three (thread 4)", "", section_loi(D, pid),
        "", "## 6. Where the threads disagree for this part", "",
        f"Status at the threads' heads (second round). For all six parts, the 182 volume figures in thread 4's "
        f"letters match thread 1's head, and thread 2's animated test order matches thread 3's head "
        f"([C8](CONSISTENCY.md#{anchor('c8')})). For this part:", "",
    ]
    for cid, note in NOTES[pid]["issues"]:
        body.append(f"- **[{cid.upper()}. {ISSUE_TITLES[cid]}](CONSISTENCY.md#{anchor(cid)}):** {note}")
    return "\n".join(body) + "\n"


# ------------------------------------------------------------------------------------------------- takeaways
def _arm(a):
    return B.ARM_LABEL[a].split(" (")[0]


FT1_SENTENCE = {
    "E1-h2-burner": "FT-1 can't print IN718 today, so on FT-1 the injector is geometry in 316L; the IN718 article "
                    "comes from another machine (thread 3: the Aconity MIDI).",
    "I1-interbody-cage": "FT-1 can't print Ti-6Al-4V today, and the cage's 0.16-0.37 mm struts are below its "
                         "estimated 0.4 mm limit.",
    "E2-cooled-vane": "FT-1 can't print the superalloy today, and thread 2's rebuilt vane doesn't fit it even as a "
                      "full-size slice, so FT-1 prints a trailing-edge coupon in 316L as a geometry check.",
    "N2-irradiation-capsule": "FT-1 prints 316L today, not 316H, and fits the 64 mm capsule only lying down.",
    "I3-patient-specific": "FT-1 can't print titanium today, so on FT-1 the plate is test geometry only.",
    "N1-debris-filter": "FT-1 can't print Alloy 718 today, so on FT-1 the filter strip is test geometry only.",
}


def _seeds(c) -> str:
    return f"{c['reached']} of {c['n']} seeds"


def takeaway(D, pid, rows, rank) -> str:
    """The page's opening paragraph: the five threads read together, every number computed from inputs/."""
    rk = {x["part_id"]: x["rank"] for x in rank}[pid]
    t, s = D["t1_total"][pid], D["t3_sum"][pid]
    tg = B.targets_of(D, pid)
    share = (num(s["cost_mid_byu"]) + num(s["cost_mid_byu_outside"])) / num(s["cost_mid"])
    g4 = {a: B.t5_cell(D, pid, a, "G4") for a in B.ARMS}
    g5 = {a: B.t5_cell(D, pid, a, "G5") for a in B.ARMS}
    vert = ["pkgfn", "bofn", "gp"]

    def gate_sentence(g, label):
        hit = [a for a in vert if g[a]["hit"]]
        conv = g["conventional"]
        if not hit:
            mx = max(vert, key=lambda a: g[a]["reached"])
            return (f"no arm's median seed gets there within five years: at most {_seeds(g[mx])} do "
                    f"({_arm(mx)}), and {conv['reached']} for the conventional lab").replace("at most 1 of", "only 1 of").replace(" seeds do (", " seeds get there (").replace("only 1 of 12 seeds get there", "only 1 of 12 seeds gets there")
        fast = min(hit, key=lambda a: g[a]["median"])
        out = f"{_arm(fast)} gets there first, on day {g[fast]['median']:,.0f} at the median seed ({_seeds(g[fast])})"
        rest = []
        for a in vert:
            if a == fast:
                continue
            rest.append(f"{_arm(a)} on day {g[a]['median']:,.0f}" if g[a]["hit"] else
                        (f"{_arm(a)} in none of the {g[a]['n']} seeds" if g[a]["reached"] == 0 else
                         f"{_arm(a)} only in {_seeds(g[a])}"))
        out += "; " + " and ".join(rest)
        out += (f"; the conventional lab on day {conv['median']:,.0f} ({_seeds(conv)})" if conv["hit"] else
                (f"; the conventional lab in none of the {conv['n']} seeds" if conv["reached"] == 0 else
                 f"; the conventional lab only in {_seeds(conv)}"))
        return out
    twin = (f"On the twin (simulated), for G4 (part qualified) {gate_sentence(g4, 'G4')}. For G5 (approved for "
            f"service), {gate_sentence(g5, 'G5')}.")
    reg = [x for x in tg if x["region"] in B.REGIONAL]
    letters = (f"Thread 4 ranks {len(tg)} letter targets, {len(reg)} of them in Utah or the rest of the "
               f"Intermountain West; {tg[0]['target']} ({tg[0]['location']}) leads with a score of {tg[0]['score']} "
               "of 25.")
    return (f"**Rank {rk} of 6.** Thread 1 counts {n0(num(t['units_mid']))} a year ({t['counted_short']}) at "
            f"{money(num(t['price_am_usd_mid']))} each printed: {money(num(t['annual_spend_usd_mid']))} a year at "
            f"the mid estimates (low {money(num(t['annual_spend_usd_low']))}, high "
            f"{money(num(t['annual_spend_usd_high']))}; estimates). Thread 3's route costs "
            f"{money(num(s['cost_mid']))} and takes {n0(num(s['days_mid']))} days at the mid case "
            f"({money(num(s['cost_low']))}-{money(num(s['cost_high']))}; {n0(num(s['days_low']))}-"
            f"{n0(num(s['days_high']))} days), and the rows BYU runs, alone or with an outside lab, are {share:.0%} "
            f"of that cost. {twin} {letters} {FT1_SENTENCE[pid]}")


def write_all(D, rows, rank, scen) -> None:
    for pid in B.PARTS:
        text = page(D, pid, rows, rank, scen)
        text = B.replace_block(text, "takeaway", takeaway(D, pid, rows, rank))
        (HERE / f"{pid}.md").write_text(text)
