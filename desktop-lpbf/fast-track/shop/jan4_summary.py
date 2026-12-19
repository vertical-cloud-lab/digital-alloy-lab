"""The Jan 4 ME Orders list, summed by vendor, and the review doc's section on it.

Reads shop/out/jan4.csv, jan4-totals.json and late-dates.json (from shop/jan4_list.py) and writes
shop/out/jan4-summary.md (every vendor, the merged changes) and shop/out/jan4-doc.md ("## The Jan 4 ME Orders list":
how to place it, the vendor orders in the order to place them, and the lines that need a decision).

    python3 shop/jan4_summary.py
"""
import collections
import csv
import json
import pathlib
import re

OUT = pathlib.Path(__file__).resolve().parent / "out"
rows = list(csv.DictReader(open(OUT / "jan4.csv", newline="")))
t = json.load(open(OUT / "jan4-totals.json"))
late = json.load(open(OUT / "late-dates.json"))["late_mid"]
RANK = {"D": 0, "C1": 1.1, "C2": 1.2, "C3": 1.3, "C4": 1.4, "1": 2, "2": 3, "3": 4, "4": 5, "S": 9}
UNNAMED = "(vendor to choose)"
RV = re.compile(r"\[(optics|power|cooling) (KEEP|CHANGE|ADD|DROP|ONLY IF|ALT)\] ")


def ext(r):
    try:
        return float(r["price_each_usd"] or 0) * float(r["qty"] or 0)
    except ValueError:
        return 0.0


def kind(r):
    p = r["priority"]
    if p in ("D", "S"):
        return p
    if "ALTERNATIVE" in r["note"]:
        return "alt"
    return "cond" if p.startswith("C") else "now"


def acts(r):
    return [(w, a) for w, a in RV.findall(r["note"] + " ")]


def r500(x):
    return f"about ${round(x / 500) * 500:,.0f}" if x >= 1000 else f"${x:,.0f}"


def cell(s, n=None):
    s = str(s).replace("|", "/").replace("\n", " ").strip()
    if n and len(s) > n:
        s = s[:n - 1].rsplit(" ", 1)[0].rstrip(",;:(") + "..."
    return s


def label(r):
    lab = r["price_label"].lower()
    for k in ("vendor", "estimate", "repo read", "plan", "no quote", "no price"):
        if lab.startswith(k):
            return k
    return "estimate"


def short_item(s):
    s = s.strip()
    for sep in (": ", ", ", " ("):
        i = s.find(sep, 18)
        if 0 < i <= 60:
            return cell(s[:i])
    return cell(s, 60)


RVTEXT = re.compile(r"\[(optics|power|cooling) (KEEP|CHANGE|ADD|DROP|ONLY IF|ALT)\] (.*?)"
                    r"(?=; \[(?:optics|power|cooling) |; need-by |; lead \d|; slack |$)")


def short_note(r):
    parts = r["note"].split("; ")
    rv = RVTEXT.findall(r["note"])
    main = [m for m in rv if m[1] != "KEEP"] or rv
    text = ""
    if main:
        text = f"{main[0][0]}: {main[0][2]}"
    else:
        for p in parts:
            if p.startswith(("DROP", "CHANGE", "CONDITIONAL", "NEW", "ALTERNATIVE", "IDEC", "AutomationDirect read",
                             "the review found", "Solutions Direct read", "Zaber read", "ship to the freight")):
                text = p
                break
    text = cell(text, 120) if text else ""
    flag = "two reviewers; " if parts and parts[0].startswith("FLAG") else ""
    wd = any(p.startswith("need-by ") and "reviewer's" in p for p in parts)
    lead = next((re.match(r"lead (\d+-\d+) working days", p) for p in parts if p.startswith("lead ")), None)
    sl = next((re.match(r"slack (-?\d+) working days middle, (-?\d+) high", p) for p in parts if p.startswith("slack ")),
              None)
    if r["priority"] == "D":
        lead = sl = None
    tail = ", ".join(x for x in ((f"lead {lead.group(1)} d" if lead else ""),
                                 (f"slack {sl.group(1)}/{sl.group(2)} d" if sl else ""),
                                 ("reviewer's need-by" if wd else "")) if x)
    return cell("; ".join(x for x in (flag + text, tail) if x))


# ------------------------------------------------------------------ vendors
V = collections.OrderedDict()
for r in rows:
    k = kind(r)
    if k in ("D", "S"):
        continue
    v = V.setdefault(r["vendor"], dict(n=0, usd=0.0, cond=0.0, alt=0.0, best=9, best_now=9, need="9999", rows=[],
                                       labels=set()))
    v["n"] += 1
    v[{"now": "usd", "cond": "cond", "alt": "alt"}[k]] += ext(r)
    v["best"] = min(v["best"], RANK.get(r["priority"], 6))
    if k == "now":
        v["best_now"] = min(v["best_now"], RANK.get(r["priority"], 6))
    if r["need_by"] and k != "alt":
        v["need"] = min(v["need"], r["need_by"])
    rid = re.sub(r" \((B\d{4}|PR .*)\)$", "", r["row"])
    if rid and rid not in v["rows"] and not re.fullmatch(r"B\d{4}", rid):
        v["rows"].append(rid)
    v["labels"].add(label(r))


def vlabel(v):
    ls = [x for x in ("vendor", "repo read", "estimate", "plan", "no quote") if x in v["labels"]]
    return ", ".join(ls)


def placed_key(kv):
    k, v = kv
    special = k == UNNAMED or v["usd"] + v["cond"] == 0
    return (special, v["best_now"] if v["best_now"] < 9 else 8, v["need"], -v["usd"])


vend = sorted(V.items(), key=placed_key)
tot, cond, alt = t["total"], t["conditional"], t["alternatives"]
pend = sum(ext(r) for r in rows if kind(r) == "cond" and "Dec 18 order" in r["note"])
extra_cond = cond - pend
plan_left, head = t["left_to_buy_hardware"], t["headroom"]
over = tot + pend - plan_left
chiller = t["merge_change_by_vendor"].get("Boss Laser (S&A / TEYU dealer)", 0.0)
unnamed = dict(V.get(UNNAMED, dict(n=0, usd=0.0)))
# lines to order (now or conditional); an alternative with no vendor yet is counted with its condition, not here
unnamed["n"] = sum(1 for r in rows if r["vendor"] == UNNAMED and kind(r) in ("now", "cond"))
L = []
L.append("# The Jan 4 ME Orders list: summary by vendor (Dec 19 review)\n")
L.append(f"`out/jan4.csv` has **{len(rows)} lines**: every `now` line of the $35k cap plan "
         f"(`budget-35k/out/plan-rows.csv` on this branch) not bought on Dec 18, plus port plate S, with the optics, "
         f"power and cooling reviewers' change files merged (`shop/jan4-changes/`, "
         f"{sum(1 for m in t['merged'])} change lines). Prices are list prices before tax and shipping: vendor reads "
         f"Dec 12-19, repo reads (Digi-Key and Mouser refused the rig Dec 19) and estimates, labeled on each line.\n")
L.append(f"- **Unconditional lines: ${tot:,.2f}** ({r500(tot)}); before the merge, ${t['before_merge']['total']:,.2f}.")
L.append(f"- **Conditional lines: ${cond:,.2f}**: the pending four ${pend:,.2f} (only if the Dec 18 order did not go "
         f"through) and ${extra_cond:,.2f} of extras (tools only if none can be borrowed, the PTB2 plugs, the DB-25 "
         f"bench cable, the inhibitor only if the manual asks). **Alternatives: ${alt:,.2f}**, not added anywhere: each "
         f"replaces a listed line only if its condition holds.")
L.append(f"- **Against the cap** (`budget-35k/out/summary.json`): the plan's left-to-buy hardware is ${plan_left:,.2f} "
         f"and its headroom ${head:,.2f}. Unconditional lines plus the pending four come to ${tot + pend:,.2f}: "
         f"${over:,.2f} more than the plan, so "
         + (f"the headroom becomes ${head - over:,.2f}" if head >= over else f"the plan goes ${over - head:,.2f} over the cap")
         + " (estimate, before shipping and duties). "
         f"The chiller change (CW-6000 at $1,395 and $250 freight against $747 and $100) is ${chiller:,.2f} of it.")
L.append(f"- **No vendor's order passes $3,500**: the largest is {t['largest_vendor']['vendor']} at "
         f"${t['largest_vendor']['usd']:,.2f}. An order over $3,500 becomes a purchase order (5-15 office days, "
         f"`byu_orders.py`); don't split one vendor's order to stay under it.")
L.append(f"- **{unnamed['n']} lines have no vendor yet** ({UNNAMED}, ${unnamed['usd']:,.2f}): name one before "
         f"approving.")
L.append("- **Priority:** D = drop; C<n> = conditional or an alternative (the reviewers' '0'), n its slack class; "
         "1 = one working day of slack or less in the middle or high case; 2 = 2-3 days; 3 = 4-8; 4 = more (the note "
         "gives the latest approval date still in time); S = PSC stock, not a purchase.")
L.append(f"- **Need-by** is the late date of the step a line feeds in `jan4_v2.py`'s middle case: S1's frame and the "
         f"cabinet wiring {late['S1a']}, S1's optics {late['S1b']}, S2's box {late['S2a']}, full power {late['S2b']}, "
         f"FT-0 in the box {late['F0a']}, purge {late['F0b']}, first tracks {late['F0c']}; 117 EB's stock "
         f"{late['STOCK']}, the flat pieces {late['FLAT']}; the cooling loop 3 working days before S2's box (commissioning); "
         f"the used stage's acceptance test Jan 13; FT-1's parts by first tracks. A reviewer's earlier date is kept where it comes "
         f"from a return window, a bench gate or the stage's keep/return test.\n")
L.append("## By vendor (in the order to place them)\n")
L.append("| # | vendor | lines | Jan 4 total | conditional | alternatives | first need-by | highest priority | prices | rows |")
L.append("|---:|---|---:|---:|---:|---:|---|---|---|---|")
n = 0
for k, v in vend:
    special = k == UNNAMED or v["usd"] + v["cond"] == 0
    if not special:
        n += 1
    best = [p for p, r_ in RANK.items() if r_ == (v["best_now"] if v["best_now"] < 9 else v["best"])][0]
    L.append(f"| {'' if special else n} | {cell(k)} | {v['n']} | ${v['usd']:,.2f} | "
             f"{'$' + format(v['cond'], ',.2f') if v['cond'] else ''} | {'$' + format(v['alt'], ',.2f') if v['alt'] else ''} | "
             f"{v['need'] if v['need'] != '9999' else ''} | {best} | {vlabel(v)} | {cell(', '.join(v['rows']), 70)} |")
L.append("")
flags = sorted({m for r in rows for m in re.findall(r"FLAG: row (.+?) has changes from (.+?); all notes kept", r["note"])})
if flags:
    L.append("**Rows two reviewers change** (each line keeps every note and starts with FLAG): "
             + "; ".join(f"{k} ({w})" for k, w in flags) + ".\n")
L.append("## The reviewers' change lines, merged\n")
L.append("| reviewer | line | action | row | part number | applied to |")
L.append("|---|---:|---|---|---|---|")
for m in t["merged"]:
    L.append(f"| {m['reviewer']} | {m['line']} | {m['action']} | {cell(m['row'])} | {cell(m['part'], 40)} | "
             f"{cell(', '.join(m['targets']) or 'a new line', 50)} |")
L.append("")
L.append("An ONLY IF line with a target turns it conditional; CHANGE replaces the target's vendor, part, quantity and "
         "price; an ALT line is a new alternative; a DROP with no target is kept as a D line so the office doesn't add "
         "it. Lines two reviewers change carry a FLAG and both notes.")
open(OUT / "jan4-summary.md", "w").write("\n".join(L) + "\n")

# ------------------------------------------------------------------ the doc's section
pick = [r for r in rows if r["priority"] in ("D", "1", "2") or r["priority"].startswith("C")
        or any(a != "KEEP" for _, a in acts(r))]
pick.sort(key=lambda r: (RANK.get(r["priority"], 6), r["need_by"] or "9999"))
ad = t["largest_vendor"]
G = []
G.append("## The Jan 4 ME Orders list\n")
G.append(f"`shop/jan4_list.py` builds the list from the $35k cap plan's unbought lines and merges the optics, power and "
         f"cooling reviewers' changes (`shop/jan4-changes/`). It has {len(rows)} lines: {r500(tot)} unconditional, "
         f"plus ${pend:,.0f} of conditional reorders and ${extra_cond:,.0f} of conditional extras, at list prices "
         f"before tax and shipping (vendor reads, repo reads and estimates, labeled per line).\n")
G.append(f"- **Approve the list in ME Orders by Wed Dec 23**, so the office places it Mon Jan 4 (ask the ME Orders "
         f"office whether an approval through Jan 3 still makes Jan 4, and whether a line can be taken off an approved "
         f"request: question 5 under Questions to send, question 3 in `out/questions-dec19.md`). That is 1 working day "
         f"sooner on every state than Tue Jan 5 (model, section 1). **Leave out these rows, which wait on the laser's "
         f"unboxing** (read the working day after it lands, Dec 29 to Jan 5): L1/C2 (new) USB-RS232 set; L1 (new) M12 "
         f"mates (vendor to choose; not L-com's PPA00017-6FT cord); L7 (new) DA-15 and BNC lead (vendor to choose; not "
         f"L-com's CSMN25MM-10); A35 (or A35 alt) lens, which goes in the second request only if S2 uses the parked beam (section 6); A41b, the laser's BSPP water adapters; and B0302 (L10w), the "
         f"inhibitor, only if the laser's manual asks for it. **Leave out A06, A06 alt and A21 too if Boss hasn't "
         f"answered by Dec 23.** Send those as one second request the day the laser's rear panel and labels are read, "
         f"Tue Jan 5 at the latest, so the office places it by Wed Jan 6. Place the orders in the order of the table below. No vendor's order passes $3,500 (the largest "
         f"is {ad['vendor']}, {r500(ad['usd'])}), so each is one card purchase by the office; don't split one "
         f"further. **Leave out of the request whatever will go on the card**: the cord; the X-USBDC (with its two PTB2) "
         f"and the two HDR-150-15 if they are reordered on the card (sections 7 and 8); and, with a raised limit, the S1 "
         f"wall's rows, A36-A39 and perhaps the chiller (only 80/20's order if the raise is small; section 1, What to do "
         f"3). A vendor with lines in both then gets one card order and one office order (question 2 under Questions to "
         f"send). Nothing is then bought twice.")
G.append("- **80/20 cut only.** The two end-tap lines are dropped (D): tap the 15 center bores in 117 EB (about 1 h, "
         "estimate). With the taps, 80/20 ships on its 7-10 day machining schedule and every state slips 5 working "
         "days (model).")
G.append(f"- **Conditional lines (C) aren't in the total.** The pending four ({'$' + format(pend, ',.0f')}) are reorders "
         f"only if a Dec 18 order didn't go through: check Mon Dec 21, and reorder the X-USBDC on the card before "
         f"Dec 24. The tools are bought only if none can be borrowed, and the inhibitor goes in the second request "
         f"only if the laser's manual asks. The alternatives (A06's CW-5200, A35's Ø9 lens, L8b's #29-605 and #17-561 "
         f"windows) replace their line only if its condition holds. E1 alt is bought only if Saginaw's ship date is "
         f"after about Jan 15 (section 1, What to do 5): it then replaces E1's reorder if the Dec 18 order didn't go "
         f"through, or is a second box (about $700) if it did, unless that order can be canceled.")
G.append("- **Addresses.** Address every package to a full-time BYU employee. The bench (B1, Global Industrial) and "
         "the chiller (A06, if it ships LTL) go to the freight address (ELLB dock, 2350 N Freedom Blvd). Everything "
         "else goes to the parcel address.")
early_lines = [r for r in rows if r["need_by"] and r["need_by"] < "2027-01-04" and kind(r) == "now"]
alt_unnamed = [r["row"] for r in rows if r["vendor"] == UNNAMED and kind(r) == "alt"]
LEAVE_OUT = ("L1/C2 (new)", "L1 (new)", "L7 (new)", "A41b (new)", "A41b")
LATER_NAME = {"L1/C2 (new)": "USB-RS232 set", "L1 (new)": "M12 mates", "L7 (new)": "DA-15 and BNC lead",
              "A41b (new)": "BSPP adapters"}
later = [r for r in rows if r["vendor"] == UNNAMED and kind(r) in ("now", "cond") and r["row"] in LEAVE_OUT]
G.append(f"- **Before approving:** name a vendor for the {unnamed['n'] - len(later)} lines marked 'vendor to choose' "
         f"that go in the Dec 23 approval (the other {len(later)}, "
         + ", ".join(f"{r['row']} {LATER_NAME.get(r['row'], short_item(r['item']))}" for r in later)
         + f", are named with the second request; {r500(unnamed['usd'])} for all {unnamed['n']}, mostly estimates"
         + (f"; {unnamed['n'] + len(alt_unnamed)} with {', '.join(alt_unnamed)}, whose vendor is picked only if it is "
            f"needed" if alt_unnamed else "")
         + f"). Decide A06 if Boss Laser has answered by Dec 23: the CW-6000 only with Boss's word that SKU 400019 "
         f"ships as a 110 V DH or DI **and** Sterling's OK to go about $400 over the cap; otherwise the CW-5200 (A06 "
         f"alt, whose freight on A21 is about $100 rather than $250, estimate; section 5). If Boss hasn't answered, "
         f"leave A06, A06 alt and A21 out. With the limit raised for the S1 wall, buy the chiller on the card by Mon Dec 28 "
         f"if Boss answers and the cap is settled by then (if it is in the Dec 23 approval, only once ME Orders confirms "
         f"it has taken it off); if the card hasn't bought it and it isn't in the Dec 23 approval, put it in the Dec 30 "
         f"request (section 1, What to do 3; section 5). Without that raise, a chiller left out of the Dec 23 approval "
         f"goes in the second request. Either way, the CW-5200 if Boss is still silent the day it goes in. Settle MK-02d and MK-02e's DXFs: redrawn for the head tilt by Dec 23, or bought as drawn "
         f"(section 2). "
         + (f"{'One line needs' if len(early_lines) == 1 else str(len(early_lines)) + ' lines need'} "
            f"to be in hand before Jan 4 ("
            + ", ".join(f"{short_item(r['item'])}, {r['vendor']}, ${ext(r):,.0f}" for r in early_lines)
            + f"): buy {'it' if len(early_lines) == 1 else 'them'} on the card the day Facilities names the laser's "
            f"receptacle and breaker (through Wed Dec 30), and leave {'it' if len(early_lines) == 1 else 'them'} out "
            f"of the Dec 23 approval. If Facilities answers later, put {'it' if len(early_lines) == 1 else 'them'} in "
            f"the second request, or in a request of {'its' if len(early_lines) == 1 else 'their'} own if that has "
            f"gone (sections 1 and 8)." if early_lines else ""))
late = []
for r in rows:
    m = re.search(r"slack (-?\d+) working days middle, (-?\d+) high", r["note"])
    if r["priority"] in ("1", "2") and r not in early_lines and m and int(m.group(1)) < 0 and int(m.group(2)) < 0:
        late.append((r, int(m.group(1)), int(m.group(2))))
if late:
    G.append("- **Late in both cases at list leads** (priority 1 and 2; working days against the line's need-by): "
             + "; ".join(f"{r['row']} {short_item(r['item'])} ({a}/{b})" for r, a, b in late)
             + ". Buy these from local or distributor stock the week of Jan 4 (estimate), or check that their step can "
               "start without them.")
G.append(f"- **Against the cap:** the merged lines cost about ${round(over / 10) * 10:,.0f} more than the plan's lines "
         f"(${chiller:,.0f} of it the chiller change), against ${head:,.0f} of headroom, so the list goes over the $35k "
         f"cap by about ${round((over - head) / 50) * 50:,.0f} before shipping and duties (estimate). With the CW-5200 "
         f"and its $100 freight, about ${round((head - over + chiller) / 50) * 50:,.0f} of headroom is left. So the "
         f"CW-6000 needs Sterling's OK to go over the cap, or that much cut elsewhere; without it, buy the CW-5200 "
         f"(section 5). Conditional extras bought (${extra_cond:,.0f}), a second box (E1 alt, about $700) if Saginaw "
         f"ships late, and a blast cabinet ($150-300, section 3) if none can be borrowed would come out of the "
         f"headroom too.\n")
G.append("**The vendor orders, in the order to place them** (highest priority, then first need-by; list prices):\n")
G.append("| order # | vendor | lines | total | first need-by | highest priority | rows |")
G.append("|---:|---|---:|---|---|---|---|")
n = 0
for k, v in vend:
    special = k == UNNAMED or v["usd"] + v["cond"] == 0
    if not special:
        n += 1
    best = [p for p, r_ in RANK.items() if r_ == (v["best_now"] if v["best_now"] < 9 else v["best"])][0]
    total = f"${v['usd']:,.2f} ({vlabel(v)})" if v["usd"] else ""
    if v["cond"]:
        total = (total + " + " if total else "") + f"${v['cond']:,.2f} if conditional"
    if k == UNNAMED:
        total = f"${v['usd']:,.2f} (estimate): not one order"
    G.append(f"| {'-' if special else n} | {cell(k)} | {v['n']} | {total} | {v['need'] if v['need'] != '9999' else ''} | "
             f"{best} | {cell(', '.join(v['rows']), 60)} |")
G.append("")
G.append("Lines of priority D, C, 1 and 2, and every line a reviewer changed or added (each is the list price and its "
         "label; need-by is the middle case; the slack is middle/high, in working days):\n")
G.append("| priority | row | vendor | part number | qty | item | each | need-by | note |")
G.append("|---|---|---|---|---:|---|---|---|---|")
for r in pick:
    pe = r["price_each_usd"]
    each = (f"${float(pe):,.2f} {label(r)}" if float(pe) >= 1 else f"${pe} {label(r)}") if pe else label(r)
    G.append(f"| {r['priority']} | {cell(r['row'])} | {cell(r['vendor'], 30)} | {cell(r['part_number'], 30)} | "
             f"{r['qty']} | {short_item(r['item'])} | {each} | {r['need_by']} | {short_note(r)} |")
G.append("")
G.append(f"All {len(rows)} lines, with each line's lead, in-hand dates, slack and full notes, are in `out/jan4.csv`; "
         f"`out/jan4-summary.md` sums them by vendor.")
open(OUT / "jan4-doc.md", "w").write("\n".join(G) + "\n")
print(f"summary: {len(L)} lines; doc: {len(G)} lines, {len(pick)} line rows, {n} vendor orders")
