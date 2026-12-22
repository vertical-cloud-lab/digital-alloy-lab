#!/usr/bin/env python3
"""Chapter 1, v2.1 (issue 476): the Dec 18 purchases and the Dec 19 rubber-duck review, laid over v2's beats.

build_storyboard.py still builds v2's chapter from PR 562's plan of Dec 17, byte for byte. Its main() then calls
apply(), which edits the beats that the Dec 18 buys and the Dec 19 review made wrong, adds the ones they call for, marks
each "v21" (a blue badge in its header), and renumbers the chapter. Every new number comes from PR 294's branch at
es.BASE21, read with es.base_file():

- budget-35k/bought.csv: the sixteen Dec 18 orders (twelve bought, four pending), each with its price, the vendor's
  delivery estimate, the date it is first needed and its return terms;
- shop/rubber-duck-dec18.md: the review (sections 1, 5, 7, 8, 9 and 10 here: the middle case, the chiller, the used
  Zaber, the laser's cord and the head's lash-up, receiving over the break, and the cap after round 2);
- shop/out/jan4.csv: the Jan 4 ME Orders list (414 lines), for the vendor beats' new line counts and dates;
- budget-35k/README.md row 15 (the RTC4 and the PC, bought later only if the board misses its Jan 12 gate) and
  PR 556's PROTOCOL.md section 6 (the board's bench checks, used as the gate's pass mark: the review names none).
"""
from __future__ import annotations

import csv
import datetime as dt
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL = "desktop-lpbf/fast-track/video/every-step/ch1"
FTP = "desktop-lpbf/fast-track/"


def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def img(name, caption="", full=False):
    v = {"type": "image", "path": f"{REL}/assets/{name}"}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def table(title, cols, rows, tags=None, full=False):
    v = {"type": "table", "title": title, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def lst(title, rows):
    return {"type": "list", "title": title, "rows": [dict(text=t, value=v, **({"tag": g} if g else {}))
                                                    for t, v, g in rows]}


def D(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def md(d: dt.date) -> str:
    return f"{d:%b} {d.day}"


def span(lo: str, hi: str) -> str:
    if not lo:
        return "not known"
    a, b = D(lo), D(hi or lo)
    if a == b:
        return md(a)
    if a.month == b.month:
        return f"{md(a)}-{b.day}"
    return f"{md(a)} - {md(b)}"


# ------------------------------------------------------------------------------------------- the pinned sources
def load(es) -> dict:
    bought = list(csv.DictReader(open(es.base_file(FTP + "budget-35k/bought.csv"))))
    jan4 = list(csv.DictReader(open(es.base_file(FTP + "shop/out/jan4.csv"))))
    review = es.base_file(FTP + "shop/rubber-duck-dec18.md").read_text()
    for need in ("$34,213", "$787", "Thu Jan 28", "Mon Feb 8", "CW-5200", "Procon", "C13"):
        assert need in review, f"the review no longer says {need}"
    by = {r["row"]: r for r in bought}
    return {"bought": bought, "by": by, "jan4": jan4}


def jan4_vendor(c: dict) -> dict:
    """Per vendor on the Jan 4 list: unconditional lines (not C, not dropped), their total and middle-case dates."""
    out = defaultdict(lambda: {"n": 0, "usd": 0.0, "dates": []})
    for r in c["jan4"]:
        if r["priority"].startswith("C") or r["priority"] == "D":
            continue
        v = out[r["vendor"]]
        v["n"] += 1
        v["usd"] += float(r["qty"] or 0) * float(r["price_each_usd"] or 0)
        m = re.search(r"in hand (\w{3} \d+) middle", r["note"])
        if m:
            v["dates"].append(dt.datetime.strptime(m.group(1) + " 2027", "%b %d %Y").date()
                              if m.group(1).startswith("Jan") or m.group(1).startswith("Feb")
                              else dt.datetime.strptime(m.group(1) + " 2026", "%b %d %Y").date())
    return out


# ------------------------------------------------------------------------------------------- pictures
def draw(c: dict, h: dict):
    """The two new charts, in the builder's style (h is its globals: _plt, _title, _save and the colors)."""
    plt = h["_plt"]()
    import matplotlib.dates as mdates
    BG, INK, INK2, GRID = h["BG"], h["INK"], h["INK2"], h["GRID"]
    BLUE, WARN, RED, GREEN = h["BLUE"], h["WARN"], h["RED"], h["GREEN"]
    used = {"L1", "L3", "L4", "G5", "M1d"}
    rows = [r for r in c["bought"] if r["status"] == "bought"]
    rows.sort(key=lambda r: (r["arrives_low"], r["arrives_high"]))
    short = {"L1": "Laser, IPG YLR-400, used", "L3": "Scan head, hurrySCAN 25, used", "L4": "f-theta lens, LINOS, used",
             "G5": "Trace O2 analyzer, used", "M1d": "Zaber X-LSM150A stage, used", "L9": "Beam dump, Kentek ABD-2CNP",
             "A30": "5 scan controller boards", "C5": "Zaber 48 V supply", "H2b + M1e": "CN708 limit + M8 plug",
             "H2b": "HRP-600-24 heater supply", "F1e": "MK-24-S (Xometry)", "L8 + bed": "Five Xometry pieces"}
    # 1. what lands when
    fig = plt.figure(figsize=(18.4, 8.8))
    _title, _save = h["_title"], h["_save"]
    _title(fig, "The twelve Dec 18 orders: when each lands",
           "budget-35k/bought.csv at ef2f433 (vendor estimates). Amber: used one-offs. Gray: BYU closed. Tick: first needed")
    ax = fig.add_axes([0.25, 0.08, 0.72, 0.76])
    d0, d1 = dt.date(2026, 12, 20), dt.date(2027, 1, 14)
    for a, b in ((dt.date(2026, 12, 24), dt.date(2026, 12, 25)), (dt.date(2026, 12, 31), dt.date(2027, 1, 1))):
        ax.axvspan(a, b + dt.timedelta(days=1), color="#2a2a2a", zorder=0)
    d = d0
    while d <= d1:
        if d.weekday() >= 5:
            ax.axvspan(d, d + dt.timedelta(days=1), color="#171b22", zorder=0)
        d += dt.timedelta(days=1)
    for i, r in enumerate(rows):
        y = len(rows) - 1 - i
        lo, hi = D(r["arrives_low"]), D(r["arrives_high"]) + dt.timedelta(days=1)
        col = WARN if r["row"] in used else BLUE
        ax.barh(y, (hi - lo).days, left=lo, height=0.56, color=col, zorder=2)
        nb = D(r["need_by"])
        if d0 <= nb <= d1:
            ax.plot([nb, nb], [y - 0.38, y + 0.38], color=INK, lw=3, zorder=3)
        ax.text(hi + dt.timedelta(hours=8), y, f"${float(r['paid_usd']):,.0f}", va="center", fontsize=17, color=INK2)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['row']}  {short.get(r['row'], r['item'][:28])}" for r in rows][::-1], fontsize=17)
    ax.set_xlim(d0, d1)
    ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[21, 24, 28, 31, 4, 7, 11, 14]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
    ax.tick_params(axis="x", labelsize=17)
    ax.grid(axis="x", color=GRID, lw=0.8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    _save(fig, "v21-arrivals.png")

    # 2. return windows against the first powered test (the review's middle case)
    fig = plt.figure(figsize=(18.4, 8.8))
    _title(fig, "Return windows against the first powered test",
           "Lands: bought.csv. Window closes and first test: the review, sections 1, 7, 8, 9 (model, middle case)")
    ax = fig.add_axes([0.25, 0.1, 0.72, 0.74])
    items = [  # row, label, lands lo-hi, window closes lo-hi, test date, test label
        ("L3", "Scan head, used", "2026-12-22", "2026-12-26", "2027-01-21", "2027-01-25", "2027-01-15",
         "lash-up by Jan 15; S1 checks Jan 21"),
        ("L4", "f-theta lens, used", "2026-12-22", "2026-12-28", "2027-01-21", "2027-01-27", "2027-01-20",
         "S1 optics Jan 20"),
        ("G5", "Trace O2 analyzer, used", "2026-12-23", "2026-12-30", "2027-01-22", "2027-01-29", "2026-12-30",
         "room air the day it lands"),
        ("L1", "Laser, used", "2026-12-28", "2026-12-31", "2027-01-27", "2027-01-30", "2027-01-25",
         "S2 full power Jan 25"),
        ("M1d", "Zaber stage, used", "2026-12-29", "2026-12-30", "2027-01-28", "2027-01-29", "2027-01-08",
         "accept by Jan 8 (Jan 13 latest)"),
    ]
    for i, (row, lab, a, b, wa, wb, t, tl) in enumerate(items):
        y = len(items) - 1 - i
        ax.plot([D(a), D(wb)], [y, y], color=GRID, lw=2, zorder=1)
        ax.barh(y, (D(b) - D(a)).days + 1, left=D(a), height=0.5, color=BLUE, zorder=2)
        ax.barh(y, (D(wb) - D(wa)).days + 1, left=D(wa), height=0.5, color=RED, zorder=2)
        ax.plot([D(t)], [y], marker="D", ms=16, color=INK, zorder=3)
        ax.text(D(t), y + 0.38, tl, ha="center", fontsize=16, color=INK)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{x[0]}  {x[1]}" for x in items][::-1], fontsize=18)
    ax.set_xlim(dt.date(2026, 12, 20), dt.date(2027, 2, 2))
    ax.set_ylim(-0.6, len(items) - 0.2)
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
    ax.tick_params(axis="x", labelsize=17)
    ax.grid(axis="x", color=GRID, lw=0.8)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.text(0.25, 0.03, "blue: lands (vendor estimate)    red: return window closes (estimate)    "
             "diamond: first powered test or acceptance (model)", fontsize=16, color=INK2)
    _save(fig, "v21-windows.png")


# ------------------------------------------------------------------------------------------- the beats
SRC21 = "PR 294's branch at ef2f433: budget-35k/bought.csv, shop/rubber-duck-dec18.md"


def bought_section(c: dict) -> list[dict]:
    by = c["by"]
    sec = "Bought on Dec 18"

    def paid(r):
        return f"${float(by[r]['paid_usd']):,.0f}"

    def lands(r):
        return span(by[r]["arrives_low"], by[r]["arrives_high"])

    one = [("L1", "Laser, IPG YLR-400, used", "OCO Industrial"), ("L3", "Scan head, hurrySCAN 25, used", "eBay"),
           ("L4", "f-theta lens, LINOS 254 mm, used", "eBay"), ("G5", "Trace O2 analyzer, used", "eBay"),
           ("M1d", "Zaber X-LSM150A stage, used", "eBay, Israel"), ("L9", "Beam dump, Kentek ABD-2CNP", "Kentek")]
    rest = [("A30", "5 scan controller boards", "JLCPCB"), ("C5", "Zaber 48 V supply", "Zaber"),
            ("H2b + M1e", "CN708 limit controller, M8 plug", "Digi-Key"), ("H2b", "HRP-600-24 heater supply", "Mouser"),
            ("F1e", "MK-24-S, the T3 well block", "Xometry"),
            ("L8 + bed", "MK-02a, MK-02b, MK-03, MK-04, 10 x MK-05", "Xometry")]
    pend = [("E1", "Saginaw stainless box", "not stated"), ("L6", "2 x HDR-150-15, the head's ±15 V", "Mouser"),
            ("M1e", "Zaber X-USBDC cable", "Zaber"), ("C3", "24DIA16 input board + USB-RS485", "not stated")]
    tot_b = sum(float(r["paid_usd"]) for r in c["bought"] if r["status"] == "bought")
    tot_p = sum(float(r["paid_usd"]) for r in c["bought"] if r["status"] == "pending")
    n_b = sum(1 for r in c["bought"] if r["status"] == "bought")
    n_p = sum(1 for r in c["bought"] if r["status"] == "pending")
    assert (n_b, n_p) == (12, 4), (n_b, n_p)
    B = []
    B.append(dict(section=sec, heading="", v21="new",
                  say="Bought on December 18. Version two of this video was made that morning, before anything was "
                      "bought. That day twelve orders went through and four more were placed but not confirmed. "
                      "This section shows what was bought, when it lands, and what the cap looks like now.",
                  visual={"type": "title", "text": "Bought on Dec 18",
                          "sub": "Twelve orders bought, four pending: budget-35k/bought.csv on PR 294's branch"},
                  facts=[]))
    B.append(dict(section=sec, heading="The used one-offs, and the dump", v21="new",
                  say=f"First, the used one-offs. The laser came to about $2,000 with its U P S shipping, a little "
                      f"under what the plan carried. The scan head was just under $1,500, the lens $555 and the "
                      f"analyzer $660. The Zaber stage was under $1,500, with an import fee still due on delivery. And "
                      f"the beam dump is a Kentek, about $420, because the E K S M A was out of stock.",
                  visual=table("Bought Dec 18: the one-offs (bought.csv)", ["Row", "What", "From", "Paid", "Lands (vendor)"],
                               [[r, w, f, paid(r), lands(r)] for r, w, f in one]
                               + [["", "The six together", "", f"${sum(float(by[r]['paid_usd']) for r, _, _ in one):,.0f}", ""]],
                               ["source"] * (len(one) + 1), full=True),
                  facts=[F("Bought", "Fri Dec 18", "source"), F("One-offs", "$6,530 with the dump", "source"),
                         F("Lands", "Dec 22-31 (vendors)", "estimate"),
                         F("Zaber's import fee", "$120 counted, about $150", "estimate")]))
    B.append(dict(section=sec, heading="The other six orders", v21="new",
                  say="The other six: five scan controller boards from J L C P C B, about $580, due January 4 to 7. "
                      "Zaber's 48 volt supply, the limit controller and the heater supply. And two Zometry orders: "
                      "M K 24 S on its own, about $290, and five pieces for about $820 after a holiday discount of "
                      "about $400. M K zero seven was left out: port plate S replaces it.",
                  visual=table("Bought Dec 18: boards, supplies, Xometry (bought.csv)", ["Row", "What", "From", "Paid", "Lands (vendor)"],
                               [[r, w, f, paid(r), lands(r)] for r, w, f in rest]
                               + [["", "All twelve Dec 18 orders", "", f"${tot_b:,.0f}", "Dec 22 - Jan 8"]],
                               ["source"] * (len(rest) + 1), full=True),
                  facts=[F("Xometry, five pieces", "$820 (plan $1,131)", "source"), F("MK-24-S", "$290", "source"),
                         F("MK-07", "left out: port plate S", "source"), F("Boards", "Jan 4-7", "estimate"),
                         F("All twelve", f"${tot_b:,.0f}", "source")]))
    B.append(dict(section=sec, heading="Four orders not confirmed yet", v21="new",
                  gap="Not confirmed yet: the box, the head's ±15 V supplies, the X-USBDC and the input board (check Mon Dec 21)",
                  say=f"Four orders were placed but not confirmed: the stainless box, the scan head's two 15 volt "
                      f"supplies, Zaber's U S B cable and the input board, about ${tot_p:,.0f} together. Check them "
                      f"on Monday, December 21. The cable has to be reordered on the card before December 24 if it "
                      f"didn't go through, since the stage's test needs it.",
                  visual=table("Pending (bought.csv)", ["Row", "What", "From", "If it went through"],
                               [[r, w, f, paid(r)] for r, w, f in pend], ["gap"] * len(pend)),
                  facts=[F("Pending", f"{n_p} orders, ${tot_p:,.0f}", "source"), F("Check", "Mon Dec 21", "source"),
                         F("Reorders", "on the Jan 4 list, conditional", "source")]))
    B.append(dict(section=sec, heading="The cap after the Dec 18 orders: $787 under", v21="new",
                  say="The review re-ran the cap check on December 19 with the twelve orders in. The plan comes to "
                      "about $34,000 against $35,000: $787 under. The orders came in $148 under their plan rows, mostly "
                      "from Zometry's discount. About $25,000 is left to buy.",
                  visual=table("bom-full/check.py --cap, Dec 19 (review section 10)",
                               ["When", "Now total", "Under the cap", "Left to buy"],
                               [["Before the Dec 18 orders", "$34,361", "$639", "$27,131"],
                                ["With the twelve bought", "$34,213", "$787", "$25,273"],
                                ["With the pending four too", "$34,219", "$781", "$24,404"]], ["model"] * 3),
                  facts=[F("Now total", "$34,213", "model"), F("Headroom", "$787", "model"),
                         F("Orders vs plan", "$148 under", "model"), F("Left to buy", "$25,273", "model")]))
    B.append(dict(section=sec, heading="What the $787 has to cover", v21="new",
                  gap="Not decided: the chiller, and whether the plan may go about $400 over the cap",
                  say="The review's own changes use most of that. The chiller it prefers, Boss Laser's C W six "
                      "thousand, plus about $390 of other parts, puts the plan about $400 over the cap. With the "
                      "smaller C W fifty-two hundred, about $400 is left. Not counted yet: Zaber's duties, any "
                      "conditional tools, a second box if Saginaw ships late, and a blast cabinet if none can be "
                      "borrowed. So the bigger chiller needs Sterling's OK to go over.",
                  visual=lst("Against $787 of headroom (review section 10, estimates)", [
                      ("Loop R, the dump's flow switch, the cord, cables, plugs, diodes", "about +$390", "estimate"),
                      ("Chiller: Boss CW-6000 and its freight, more than the plan", "+$798", "estimate"),
                      ("With the CW-6000: over the cap by", "about $400", "estimate"),
                      ("With the CW-5200 instead: left under the cap", "about $400", "estimate"),
                      ("Not counted: duties on Zaber's two parts", "about $40", "estimate"),
                      ("Not counted: conditional tools and extras", "$429", "source"),
                      ("Not counted: a second box if Saginaw ships late", "about $700", "estimate"),
                      ("Not counted: a blast cabinet, if none is borrowed", "$150-300", "estimate")]),
                  facts=[F("Headroom", "$787", "model"), F("With CW-6000", "about $400 over", "estimate"),
                         F("With CW-5200", "about $400 left", "estimate")]))
    B.append(dict(section=sec, heading="The Jan 4 list: the rest of the order", v21="new",
                  say="Everything else is on the January 4 list: 414 lines, about $25,500 at list prices, in 65 "
                      "vendor orders, none over $3,500. Approve it in ME Orders by Wednesday, December 23, so the "
                      "office places it January 4. A few lines wait for the laser's unboxing and Boss's answer, and "
                      "go in a second request by January 5. Forty lines still need a vendor named.",
                  visual=lst("shop/out/jan4.csv (review, the Jan 4 list)", [
                      ("Lines", "414", "source"), ("Unconditional, at list prices", "about $25,500", "source"),
                      ("Vendor orders (largest: AutomationDirect, about $3,000)", "65", "source"),
                      ("Approve in ME Orders by", "Wed Dec 23", "source"),
                      ("Second request (laser's unboxing, Boss's answer) by", "Tue Jan 5", "source"),
                      ("Lines with no vendor named yet", "40", "gap"),
                      ("80/20 lengths cut only: tap 15 ends in 117 EB", "saves 5 working days", "model"),
                      ("The laser's cord: on the card once Facilities names the breaker", "$32", "source")]),
                  facts=[F("Lines", "414", "source"), F("Total", "about $25,500", "source"),
                         F("Approve by", "Wed Dec 23", "source"), F("Placed", "Mon Jan 4 (Tue Jan 5 middle case)", "model"),
                         F("No vendor yet", "40 lines", "gap")]))
    return B


def timeline_beats() -> dict:
    """The review's middle case replaces v2's critical path (model, section 1)."""
    cases = [["Dec 17 plan", "Jan 11-12", "~Jan 13", "Jan 14-15", "~Feb 4"],
             ["Middle (placed Jan 5)", "Thu Jan 21", "Mon Jan 25", "Thu Jan 28", "Mon Feb 8"],
             ["High leads", "Mon Jan 25", "Wed Jan 27", "Mon Feb 1", "Tue Feb 16"],
             ["Best (placed Jan 4)", "Thu Jan 14", "Tue Jan 19", "Fri Jan 22", "Fri Jan 29"],
             ["Approved before Jan 4", "Wed Jan 20", "Fri Jan 22", "Wed Jan 27", "Fri Feb 5"],
             ["Office backlog (Jan 6)", "Fri Jan 22", "Tue Jan 26", "Fri Jan 29", "Tue Feb 9"]]
    crit = dict(heading="The critical path: first tracks about Jan 28", v21="changed",
                gap="Not answered yet: the LSO's registration, EHS's review, Facilities' 208 V circuit (no date)",
                say="The review re-ran the critical path from the January 4 list. In its middle case, with the order "
                    "placed Tuesday, January 5, S one's checks finish Thursday, January 21, full power into the dump "
                    "comes Monday, January 25, first tracks Thursday, January 28, and F T one's first coupons Monday, "
                    "February 8. The best case is about a week sooner and the high case about a week later. The "
                    "approvals still sit outside the team's control.",
                visual=table("The cases (review section 1, model)", ["Case", "S1 done", "S2 power",
                                                                       "Tracks", "Coupons"], cases,
                             ["model"] * len(cases)),
                facts=[F("S1 checks", "Thu Jan 21", "model"), F("S2 full power", "Mon Jan 25", "model"),
                       F("First tracks", "Thu Jan 28", "model"), F("First coupons", "Mon Feb 8", "model"),
                       F("v2 said", "Jan 14; Jan 26 - Feb 4", "estimate")])
    free = dict(heading="Three changes that cost nothing", v21="new",
                say="Three changes cost nothing and set the date. Order the 80/20 lengths cut only: end taps put "
                    "the whole order on a slower schedule, five working days on every state, for $46 and an hour of "
                    "tapping. Get the January 4 list approved by December 23: one day. And ask for a higher card "
                    "limit to buy the S one parts, about $7,000, by December 28: first tracks then move to about "
                    "January 22.",
                visual=lst("What sets the first-tracks date (review section 1, model)", [
                    ("80/20 cut only: drop the end taps, tap 15 bores in 117 EB", "5 working days", "model"),
                    ("Approve the Jan 4 list by Wed Dec 23", "1 working day", "model"),
                    ("A higher card limit: the S1 parts (about $7,000) by Mon Dec 28", "first tracks about Jan 22", "model"),
                    ("Send the LSO's and EHS's requests on Mon Dec 21", "3-9 days of float", "model")]),
                facts=[F("End taps", "$46, about 1 h", "estimate"), F("S1 parts", "about $7,000", "estimate"),
                       F("Card by Dec 28", "first tracks about Jan 22", "model")])
    rest = dict(heading="The rest lands mid-January", v21="changed",
                say="The rest of the order wasn't placed on December 17 as the plan had it. Only twelve orders "
                    "went through, on December 18, so everything else now reaches its vendor about January 5. In the "
                    "review's middle case, SendCutSend's S one pieces land January 13, the bench and the 24 volt "
                    "supply January 14, and 80/20's lengths January 15, if they are cut only. Then S one's frame "
                    "and the cabinet wiring are done Tuesday, January 19.",
                visual=table("Middle case: placed Tue Jan 5 (review section 1, model)", ["What", "In hand or done"],
                             [["Every unbought order reaches its vendor", "Tue Jan 5"],
                              ["SendCutSend's S1 pieces", "Wed Jan 13"],
                              ["The bench, by freight; C5's 24 V supply", "Thu Jan 14"],
                              ["80/20's order, cut only", "Fri Jan 15"],
                              ["S1's frame and the cabinet wiring", "Tue Jan 19 (Mon Jan 18 a holiday)"],
                              ["S1's optics", "Wed Jan 20"],
                              ["The BYU-built piston", "Mon Jan 25"]], ["model"] * 7),
                facts=[F("Placed", "Tue Jan 5", "model"), F("80/20", "Fri Jan 15", "model"),
                       F("S1 frame and wiring", "Tue Jan 19", "model"), F("Piston", "Mon Jan 25", "model")])
    return {"crit": crit, "free": free, "rest": rest}


def edits(c: dict) -> dict:
    """v2 id -> (v2 heading, changes). The heading is checked, so a drift in v2's builder fails loudly."""
    by = c["by"]
    jv = jan4_vendor(c)
    E = {}

    def vendor(vid, name, key=None):
        v = jv.get(key or name)
        return vid, name, v

    E["1.0002"] = ("What changed since the first version", dict(
        say="A lot changed since the first version of this video. The order is now cut to fit the cap. A scan "
            "controller board replaces the Windows P C, and the R T C four card is now only a fallback, bought if "
            "the board fails its bench gate. A used Zaber re-coater and a B Y U-built screw piston replace two new "
            "stages, and the piston drives three swappable build modules. A chiller replaces the building's chilled "
            "water. And the order now counts B Y U's own ordering lag, the return terms of every critical part, and "
            "a receiving procedure. Version 2.1 adds what was bought on December 18 and what the December 19 review "
            "changed.",
        rows={1: {"text": "Scan controller board in place of the Windows PC; the RTC4 a fallback, not bought"},
              4: {"text": "A chiller in place of the chilled-water loop (which one: open)"}},
        add_row=("v2.1: the Dec 18 orders and the Dec 19 review (PR 294)", "ef2f433", "source"),
        facts_set={"Now total": F("Now total", "$34,213 (Dec 19)", "model")},
        facts_add=[F("v2.1 reads", "PR 294 @ ef2f433", "source")]))
    E["1.0005"] = ("Before, now and later", dict(
        say="Before the cap, FT-1's order rows came to about $62,000 of hardware. On December 17, the plan on open "
            "pull request 562 bought about $33,000 now. With the shipping that is known and the sales tax on card "
            "and eBay buys, that came to about $34,000 against the cap, $971 under. After the December 18 orders, "
            "the December 19 check puts it $787 under. About $26,000 more waits for a later budget.",
        facts_set={"Headroom": F("Headroom", "$971 Dec 17; $787 Dec 19", "model")}))
    E["1.0003"] = ("What this chapter rests on", dict(
        say="The base is the fast-track branch as it stood on December 18. Most of this chapter also rests on open "
            "pull requests, each pinned to the commit read here. A beat that uses one says so in its header. The "
            "beats marked as changed in version 2.1 read pull request 294's branch as it stood on December 22.",
        add_trow=["PR 294 (v2.1)", "ef2f433", "bought.csv, the Dec 19 review, the Jan 4 list"],
        facts_add=[F("v2.1 reads", "PR 294 @ ef2f433, Dec 22", "source")]))
    E["1.0016"] = ("The office's calendar over the break", dict(
        gap="Open with the ME office (Audrey asks Mon Dec 21): does 350 EB take in parcels Dec 21-23 and 28-30?",
        say="Over the break, the ME office places orders on December 17 and 18, then not again until January 4. "
            "B Y U closes December 24 and 25, December 31 and January 1, and January 18. Whether 350 E B takes in "
            "parcels on December 21 to 23 and 28 to 30 is still a question for the office: Audrey asks on Monday, "
            "December 21. The review found the bracketed dates too kind: a carrier doesn't hold a missed parcel "
            "until January 4."))
    E["1.0017"] = ("Approved Thursday: placed, then in hand", dict(
        say="Here is the lag worked out for six typical rows, all approved on Thursday, December 17. Through ME "
            "Orders, a part with a two to four day lead is in hand December 22 to 28. On the card, the same part "
            "comes a day sooner. Freight adds the dock's two days. A purchase order isn't placed until mid-January. "
            "That approval didn't happen as planned: twelve orders were bought on December 18, and the rest wait "
            "for the January 4 list.",
        facts_set={"Dates": F("Dec 17 approval", "not made: 12 orders Dec 18, the rest Jan 4", "source")}))
    E["1.0020"] = ("Freight over 70 lb: the ELLB dock", dict(
        heading="Freight over 70 lb: the ELLB dock",
        say="Anything shipped by freight goes to B Y U's freight dock at the E L L B, not to the mail room, and "
            "that adds about two working days. The laser was going to be the one freight order. It now comes by "
            "U P S instead, as a hundred-pound parcel to the parcel address, since regular packages must not go to "
            "the freight address. The dock is for the January 4 list's bench, and the chiller if it ships by L T L.",
        facts_set={"Laser": F("Laser", "100 lb, UPS parcel (not LTL)", "source"),
                   "Freight rows": F("Freight now", "the bench (B1); the chiller if LTL", "source")}))
    # ---- the now list's one-offs: what was bought
    E["1.0022"] = ("The laser: a used 400 W IPG, from OCO", dict(
        say="The laser is a used I P G Y L R-400, 400 watts, single mode, from OCO Industrial in El Paso. It was "
            "bought on December 18 for about $2,000 with its U P S shipping, a little under what the plan carried, "
            "and the $300 to $600 of freight is gone. OCO's thirty-day guarantee runs from delivery, with an R M A.",
        facts=[F("Bought", "Dec 18, OCO Industrial", "source"), F("Paid", "$2,190 with UPS", "source"),
               F("Lands", span(by["L1"]["arrives_low"], by["L1"]["arrives_high"]), "estimate"),
               F("Returns", "OCO's 30 days, with an RMA", "source"), F("Window closes", "Jan 27-30", "estimate"),
               F("First needed", "S1", "source")]))
    E["1.0023"] = ("The scan head: a used hurrySCAN 25", dict(
        say="The scan head is a used SCANLAB hurrySCAN 25, 25 millimeter aperture, bought on eBay from C D N "
            "Systems for just under $1,500 with shipping and tax. It lands December 22 to 26. Returns are thirty days, "
            "and the buyer pays, so its window closes January 21 to 25.",
        facts=[F("Bought", "Dec 18, eBay", "source"), F("Paid", "$1,435", "source"),
               F("Lands", span(by["L3"]["arrives_low"], by["L3"]["arrives_high"]), "estimate"),
               F("Window closes", "Jan 21-25", "estimate"), F("Return shipping", "buyer", "source"),
               F("First needed", "S1", "source")]))
    E["1.0024"] = ("The f-theta lens: 254 mm, used", dict(
        say="The f-theta lens is a used LINOS, 254 millimeter focal length for 1064 nanometers, bought for about "
            "$555 with shipping and tax. It lands December 22 to 28, and its window closes January 21 to 27.",
        facts=[F("Bought", "Dec 18, eBay", "source"), F("Paid", "$555", "source"),
               F("Lands", span(by["L4"]["arrives_low"], by["L4"]["arrives_high"]), "estimate"),
               F("Window closes", "Jan 21-27", "estimate"), F("First needed", "S1", "source")]))
    E["1.0025"] = ("The RTC4 card: insurance, returnable", dict(
        heading="The RTC4 card: not bought, a fallback",
        say="The R T C four card was not bought, and neither was a P C. Only the scan controller board can drive "
            "the head now. If the board misses its January 12 bench gate, the fallback is a used card, about $400, "
            "and a P C: C A E D M's at no cost, or a refurbished OptiPlex at $415. A used card then takes about a "
            "week.",
        facts=[F("Status", "not bought", "source"), F("Bought if", "the board misses Jan 12", "source"),
               F("Card", "about $400, used", "source"), F("PC", "$0 (CAEDM) or $414.99", "source"),
               F("Lead then", "about a week", "estimate")]))
    E["1.0026"] = ("The trace oxygen analyzer: used", dict(
        say="The trace oxygen analyzer is a used Alpha Omega Series 3000, bought for about $660 with shipping and "
            "tax. It says the box is inert before the laser fires. It lands December 23 to 30, and the review "
            "reads it on room air the day it lands.",
        facts=[F("Bought", "Dec 18, eBay", "source"), F("Paid", "$660", "source"),
               F("Lands", span(by["G5"]["arrives_low"], by["G5"]["arrives_high"]), "estimate"),
               F("Window closes", "Jan 22-29", "estimate"), F("First needed", "FT-0", "source")]))
    E["1.0027"] = ("The beam dump and its flow check", dict(
        heading="The beam dump: a Kentek, not the EKSMA",
        gap="Not drawn yet: the dump's stand and the holder for its −12 mm lens",
        say="The E K S M A dump was out of stock, so the dump bought on December 18 is a Kentek A B D 2 C N P, a "
            "two-inch target rated to one kilowatt, for about $420. It takes a 10 millimeter water tube on "
            "push-to-connect fittings, not E K S M A's banjos, and it runs on tap water. Kentek's limit is 150 "
            "watts per square centimeter on the target, so a negative lens spreads the beam first. Its stand and "
            "lens holder aren't drawn yet.",
        visual=lst("L9: the Kentek ABD-2CNP (bought.csv; fast-track README 3.2; review 5-6)", [
            ("Two-inch target, water-cooled, rated 1 kW", "$420", "source"),
            ("Lands, by ground from New Hampshire", span(by["L9"]["arrives_low"], by["L9"]["arrives_high"]), "estimate"),
            ("Water tube, 10 mm OD, push-to-connect fittings", "no banjos", "source"),
            ("Water: tap, through a 20 psi regulator and a vacuum breaker", "loop R", "source"),
            ("Flow at 201-500 W (Kentek)", "2.8 L/min or more", "source"),
            ("Power density on the target (Kentek)", "under 150 W/cm²", "source"),
            ("A −12 mm lens at about 120 mm; target 137 mm or more below", "review 6", "source"),
            ("The stand and the lens holder", "not drawn", "gap")]),
        facts=[F("Bought", "Dec 18, Kentek", "source"), F("Paid", "$420", "source"),
               F("Lands", span(by["L9"]["arrives_low"], by["L9"]["arrives_high"]), "estimate"),
               F("Returns", "Kentek's terms, not read", "gap"), F("First needed", "S2", "source")]))
    l9 = [r for r in c["jan4"] if (r["row"].startswith("L9") or r["row"].startswith("L11")
                                   or "tap-water kit" in r["item"]) and not r["priority"].startswith("C")
          and r["priority"] != "D"]
    l9_usd = sum(float(r["qty"] or 0) * float(r["price_each_usd"] or 0) for r in l9)
    trows = []
    for r in l9[:10]:
        it = re.sub(r"\s*\(.*", "", r["item"])
        if len(it) > 56:
            it = it[:56].rsplit(",", 1)[0]
        trows.append([r["row"].split()[0].replace("new", "new line"), f"{r['qty']} x {it}",
                      f"${float(r['qty'] or 0) * float(r['price_each_usd'] or 0):,.2f}"])
    E["1.0028"] = ("L9 on the card: every line", dict(
        heading="The dump's other lines, on the Jan 4 list",
        say=f"The dump's other lines are now on the January 4 list: {len(l9)} lines, about ${l9_usd:,.0f}. A "
            f"turbine flowmeter, two thermocouples in tees, push-on hose and barbs, a flow switch on the tap-water "
            f"line, and the tap-water kit itself. The banjos and the crowfoot are gone.",
        visual=table("L9, L11 and the tap-water kit (shop/out/jan4.csv)", ["Row", "Item", "Cost"], trows,
                     [("estimate" if r["price_label"] == "estimate" else "source") for r in l9[:10]]),
        facts=[F("Lines", str(len(l9)), "source"), F("Total", f"${l9_usd:,.0f}", "source"),
               F("Route", "ME Orders, Jan 4 list", "source")]))
    E["1.0029"] = ("The recoater: a used Zaber, from Israel", dict(
        say="The re-coater is a used Zaber X-L-S-M one fifty A, bought on eBay from a business seller in Israel "
            "for under $1,500 with shipping and tax. An import fee is due on delivery: the plan counts $120, but "
            "Zaber's own tariff page puts motorized stages at 15 percent, about $150. Pay it the day it comes, or "
            "the parcel goes back. Accept the stage by January 8, January 13 at the latest, and open any return by "
            "January 22.",
        facts=[F("Paid", "$1,270", "source"), F("Import fee", "$120 counted, about $150", "estimate"),
               F("Lands", span(by["M1d"]["arrives_low"], by["M1d"]["arrives_high"]), "estimate"),
               F("Window closes", "about Jan 28-29", "source"), F("Accept by", "Fri Jan 8 (Jan 13 latest)", "source"),
               F("Top speed", "26 mm/s (40 used)", "source")]))
    E["1.0030"] = ("The screw piston's bought parts", dict(
        say="The piston is built at B Y U: a 12 millimeter ball screw, two rails, a closed-loop NEMA 17 motor, "
            "inductive home and over-travel switches, and a magnetic linear scale. None of it was bought on "
            "December 18: its parts are on the January 4 list. About $350 of parts for a stage that would cost "
            "about $3,000 new. In the review's middle case it is ready January 25, and doesn't set the date.",
        facts_set={"Screw kit": F("Ready", "Mon Jan 25 (middle case)", "model")}))
    E["1.0032"] = ("ME Orders: the vendors", dict(
        say="Through ME Orders, the now list was 365 lines from 63 vendors, about $25,000. The biggest orders are "
            "AutomationDirect's cabinet, Digi-Key's safety relay and small parts, and 80/20's extrusion. Those "
            "lines now go on the January 4 list, placed about January 5.",
        facts_set={"Placed": F("Placed", "Jan 4-5 (Jan 4 list)", "model")}))
    E["1.0033"] = ("The chiller: a TEYU CW-6000DN", dict(
        heading="The chiller: the CW-6000DN is out",
        gap="Not bought: the chiller (Boss's CW-6000 if Boss confirms 110 V at 10.2 A or less and the cap may go over; else the CW-5200)",
        say="The Cloudray C W six thousand D N was ruled out on December 18. The review's pick is Boss Laser's C W "
            "six thousand, about $1,500, if Boss confirms a 110 volt model at 10.2 amps or less and Sterling accepts "
            "going about $400 over the cap. Otherwise Boss's C W fifty-two hundred, $747, rated 1.43 kilowatts "
            "against a load of 1.2 to 1.5 kilowatts. Neither is bought. Order by January 6.",
        visual=table("The chiller (review section 5)", ["Unit", "Cost", "Bought if"],
                     [["Cloudray CW-6000DN", "$999", "ruled out Dec 18"],
                      ["Boss CW-6000 (SKU 400019)", "$1,395, 3 kW", "Boss confirms 110 V at 10.2 A or less, and the cap may go about $400 over"],
                      ["Boss CW-5200 (SKU 400018)", "$747, 1.43 kW", "otherwise; log its water 30 min at 400 W at S2"],
                      ["The load: laser, head, optics", "1.2-1.5 kW", ""]],
                     ["source", "source", "source", "estimate"]),
        facts=[F("CW-6000DN", "ruled out Dec 18", "source"), F("CW-6000", "$1,395", "source"),
               F("CW-5200", "$747, 1.43 kW", "source"), F("Load", "1.2-1.5 kW", "estimate"),
               F("Order by", "Wed Jan 6", "source"), F("Bought", "no", "gap")]))
    E["1.0034"] = ("The chamber window: Edmund fused silica", dict(
        heading="The chamber window: not ordered yet",
        gap="Not ordered yet: Edmund #29-606 (\"contact us\" on Dec 19); needed by about Jan 22",
        say="The chamber window is Edmund's 100 millimeter fused silica, 5 millimeters thick, with the near "
            "infrared coating, number 29-606, $905. It hasn't been ordered yet: on December 19, Edmund's page said "
            "to contact them. It is needed by about January 22. If Edmund can't make that, order its twin, 29-605, the last one "
            "in stock, and failing that the uncoated 17-561 for S two and F T zero.",
        facts=[F("Window", "Edmund #29-606, $905", "source"), F("Ordered", "no: \"contact us\"", "gap"),
               F("Needed by", "about Jan 22", "model"), F("Then", "#29-605, 1 in stock, $905", "source"),
               F("Last resort", "#17-561 uncoated, $595", "source")]))
    E["1.0035"] = ("The box: a stainless NEMA 4X enclosure", dict(
        gap="Not confirmed yet: the Saginaw box's order and ship date",
        say="The box that becomes the build chamber: a Saginaw 304 stainless NEMA 4X enclosure, 16 by 12 by 8 "
            "inches. Its order on December 18 is still pending, about $690 if it went through. B Y U cuts its "
            "holes from January 6. If Saginaw's ship date is after about January 15, a second box, about $700, is "
            "on the list as a conditional line.",
        facts=[F("Status", "pending", "gap"), F("Cost", "$690 if it went through", "source"),
               F("Needed by", "Mon Jan 4", "source"), F("Cutouts", "VF-4, from Wed Jan 6", "source"),
               F("Fallback", "a second box, about $700", "estimate")]))
    E["1.0036"] = ("The room oxygen monitor: a Macurco OX-6", dict(
        facts_set={"In hand": F("In hand", "Jan 11-12 (Jan 4 list)", "model")}))
    E["1.0038"] = ("The board's enclosure: a Hammond 1590D", dict(
        facts_set={"In hand": F("In hand", "Jan 8-11 (Jan 4 list)", "model")}))
    E["1.0098"] = ("Two open PRs disagree on the analyzer", dict(
        facts_set={"Window": F("Window", "closes Jan 22-29", "estimate"),
                   "Argon test": F("Argon test", "once G1b is in, about Jan 19", "model")}))
    E["1.0100"] = ("The room oxygen monitor stays sealed", dict(
        say="The room oxygen monitor goes back only unopened, so it stays sealed until its test. It is on the "
            "January 4 list and lands about January 11. Then power it from 24 volts, read room air, and let a "
            "little argon into a bag over its sensor. It passes if it reads 20.9 percent in air, falls in argon, "
            "and trips its alarm relay at 19.5.",
        facts_set={"Test": F("Test", "after it lands, about Jan 11-12", "model")}))
    E["1.0037"] = ("The scan controller board: 5 from JLCPCB", dict(
        say="The scan controller board: five boards assembled by J L C P C B in Shenzhen, bought on December 18 "
            "for about $580 with U P S duties prepaid. They land January 4 to 7. Custom boards can't go back; a "
            "fault is a complaint with photos within three months.",
        facts=[F("Vendor", "JLCPCB", "source"), F("Paid", "$580", "source"),
               F("Lands", span(by["A30"]["arrives_low"], by["A30"]["arrives_high"]), "estimate"),
               F("Returns", "custom build, none", "source"), F("Bench gate", "Tue Jan 12", "source")]))
    E["1.0041"] = ("Xometry", dict(
        say="Zometry: two orders went in on December 18. Five pieces, the window ring and flange, the well "
            "block, the bed piece and ten discs, came to about $820 after a holiday discount of about $400, due "
            "about January 6. M K 24 S, the T three well block, is its own order, about $290, January 5 to 8. "
            "M K zero seven was skipped: port plate S replaces it, drawn by December 28 and made in 117 E B "
            "January 6 to 8.",
        visual=table("Xometry, bought Dec 18 (bought.csv)", ["Piece", "Order", "Paid", "Lands"],
                     [["MK-02a window ring, MK-02b window flange", "five pieces", "$820 together", "about Jan 6"],
                      ["MK-03 well block, MK-04, 10 x MK-05", "five pieces", "(holiday discount about $400)", "about Jan 6"],
                      ["MK-24-S, the T3 well block", "its own order", "$290", "Jan 5-8"],
                      ["MK-07, the rod gland plate", "skipped", "$0 (plan row $203.46 kept)", "port plate S, BYU, Jan 6-8"]],
                     ["source", "source", "source", "source"]),
        facts=[F("Five pieces", "$820", "source"), F("MK-24-S", "$290", "source"),
               F("Lands", "Jan 5-8", "estimate"), F("MK-07", "skipped: port plate S", "source"),
               F("Returns", "made to order; remade if out of tolerance", "source")]))
    E["1.0042"] = ("Digi-Key", dict(
        say="Digi-Key: 13 lines, about $1,500. The safety relay, the limit controller, relays and small parts, "
            "and the piston's Teensy board and linear scale. The limit controller and the recoater's M8 plug were "
            "bought on December 18, about $280. The rest is on the January 4 list.",
        facts_set={"In hand": F("Bought Dec 18", "CN708 + M8 plug, $280", "source")}))
    E["1.0053"] = ("TRC Electronics", dict(
        say="TRC Electronics: 5 lines, about $420. Mean Well supplies: the heaters' 24 volt supply, the scan "
            "head's plus and minus 15 volts. Final sale to end users. The heater supply was bought at Mouser "
            "instead on December 18, about $200, and the two 15 volt supplies were ordered there too, still "
            "pending.",
        facts_set={"In hand": F("Bought Dec 18", "HRP-600-24 at Mouser, $200", "source")}))
    E["1.0061"] = ("Bought now, but on no order-list row", dict(
        gap="",
        say="Eight build consumables were in the now total but had no row in the order list: anti-seize, wipes, "
            "threadlocker, Kapton tape, isopropyl alcohol, lens tissue, cutting fluid and a spool of filament. "
            "The January 4 list now gives them a route: ME Orders.",
        facts_set={"Route": F("Route", "ME Orders, Jan 4 list", "source")}))
    E["1.0065"] = ("Owned items, each with a check first", dict(
        facts_set={"Headroom": F("Headroom", "$787 (Dec 19)", "model")}))
    E["1.0071"] = ("What lands when", dict(
        heading="What lands when: the Dec 18 orders",
        say="Each bar is one of the twelve orders bought on December 18, from the early to the late end of the "
            "vendor's estimate. The used one-offs are in amber. Most land between December 22 and 31, across two "
            "B Y U holidays, in gray, and the boards and Zometry's pieces January 4 to 8. The white tick is the "
            "day each is first needed.",
        visual=img("v21-arrivals.png", full=True),
        facts=[F("Orders", "12 bought, 4 pending", "source"), F("Used, due Dec 22-31", "about $6,100", "source"),
               F("With the new parts", "about $7,000", "source"), F("BYU closed", "Dec 24-25, Dec 31 - Jan 1", "source")]))
    E["1.0073"] = ("If 350 EB is closed over the break", dict(
        heading="A missed parcel goes back, not to Jan 4",
        gap="Open with the ME office (Audrey asks Mon Dec 21): does 350 EB take in parcels Dec 21-23 and 28-30?",
        say="Version two said a parcel that 350 E B didn't take in would simply wait for January 4. The review "
            "found it doesn't. U P S and FedEx try three times, then send it back, and a held parcel waits five "
            "to ten days at most. So: carrier alerts on every order, a full-time B Y U employee's name on every "
            "label, and a same-day redirect for each missed delivery. Without them, about $7,000 of the December "
            "18 orders could be on their way back by January 5.",
        visual=lst("Receiving over the break (review section 9)", [
            ("UPS and FedEx: three attempts, then back to the seller", "vendor", "source"),
            ("A held parcel waits", "5-10 days", "source"),
            ("Carrier alerts on every order (UPS My Choice, FedEx Delivery Manager)", "Sterling, by Dec 21", "source"),
            ("A full-time BYU employee's name on every label", "Sterling", "source"),
            ("A missed delivery: redirect it the same day to a hold", "whoever receives", "source"),
            ("Pay each import fee the day it comes", "Zaber's stage and supply", "source"),
            ("If nobody does: on their way back by about Jan 5", "about $7,000", "model")]),
        facts=[F("Attempts", "3, then returned", "source"), F("Hold", "5-10 days at most", "source"),
               F("At risk", "about $7,000", "model"), F("Cost of the fix", "$0", "source")]))
    E["1.0081"] = ("Who receives, and when", dict(
        say="The break plan gives receiving to Audrey: a receiving checklist from home on December 19 and 20, the "
            "room set up on the 21st, then receiving on December 21 to 23, 28 to 30 and January 4. Josh takes "
            "January 5. Pull request 545 adds Jacob in person until December 22. The laser needs two people and a "
            "hand truck: it is a hundred-pound parcel.",
        facts_set={"Laser check-in": F("Laser", "100 lb parcel: two people", "source")}))
    E["1.0083"] = ("The laser's crate", dict(
        heading="The laser: a 100 lb parcel",
        say="The laser comes by U P S as a hundred-pound parcel. Two people and a hand truck. Let it warm up "
            "overnight before opening it, so water doesn't condense on the fiber's end, and ask OCO whether its "
            "water circuit was drained before it shipped. Then, outside only: the label, the fiber jacket, the "
            "Q B H cap, and water at the ports. No water and no power until the laser safety officer registers it.",
        facts=[F("Parcel", "about 100 lb, UPS", "source"), F("Warm up", "overnight before opening", "estimate"),
               F("Power", "not before the LSO", "source"), F("Window", "OCO's 30 days, closes Jan 27-30", "estimate")],
        caption="v4 chapter 1 (mock arrival; the laser now comes as a UPS parcel, not a crate by freight)"))
    E["1.0090"] = ("Return windows against the tests", dict(
        say="Each row is a used part: when it lands, when its window closes, and its first powered test in the "
            "review's middle case. The head's window closes first, January 21 to 25, and it first moves at S one's "
            "checks on January 21, unless the bench lash-up drives it by January 15. The laser reaches full power "
            "January 25, two to five days before its window closes. The stage is accepted by January 8.",
        visual=img("v21-windows.png", full=True),
        facts=[F("Head", "closes Jan 21-25", "estimate"), F("Laser", "closes Jan 27-30", "estimate"),
               F("Stage", "closes Jan 28-29", "source"), F("Laser's margin", "2-5 days (middle case)", "model")]))
    E["1.0091"] = ("Who pays to send it back", dict(
        say="On eBay, a part that fails is not as described, and the seller pays. A change of mind is the "
            "buyer's: about $90 to $300 to send the Zaber back to Israel, and the import fee is lost. The laser "
            "was bought from OCO with its thirty-day guarantee and an R M A, and it ships as a parcel, so a return "
            "no longer means freight.",
        facts_set={"eBay": F("Laser", "OCO's 30 days, with an RMA", "source")}))
    E["1.0092"] = ("The laser: four steps, 30 days", dict(
        gap="At risk: emission inside 30 days needs the LSO, Facilities' 208 V circuit (no date), a C13 cord, the chiller (not bought) and S2's box",
        say="The laser's test has four steps. Unbox it with no power, and check the pins with a meter. Power it on "
            "with emission disabled once Facilities' 208 volt circuit exists, through a C thirteen cord: the cord "
            "is rated 15 amps, so it needs a 15 amp breaker and an L six fifteen R, or the electrician's OK on 20 "
            "amps. Then, only after the laser safety officer's sign-off, fire it into the dump. In the middle case "
            "that is January 25, and its window closes January 27 to 30.",
        facts=[F("Window", "Jan 27-30 (Feb 3 if it lands Jan 4)", "estimate"), F("Cord", "C13, 15 A, $32", "source"),
               F("Breaker", "15 A + L6-15R, or OK on 20 A", "source"), F("208 V circuit", "no date", "gap"),
               F("Full power", "Mon Jan 25 (middle case)", "model"), F("Risk", "high", "source")]))
    E["1.0094"] = ("Scan head and RTC4, as a pair", dict(
        heading="The scan head: no RTC4, the board drives it",
        gap="Not measured yet: the used head's hole pattern, thread depth and turret, and the lens's cell and thread (on arrival)",
        say="No R T C four or P C was bought, so the head is no longer tested against the card. The day it lands: "
            "photos, the mirrors by flashlight, the connector pins, and its plus and minus 15 volts from a bench "
            "supply limited to half an amp. Measure its hole pattern, thread depth and turret, and the lens's "
            "thread, since they were drawn from datasheets. Then, once the board passes its January 12 gate, a "
            "bench lash-up drives the head, done by Friday, January 15.",
        visual=img("head.png", "The used hurrySCAN 25 (listing photo)"),
        facts=[F("Day it lands", "±15 V at 0.5 A limit", "source"), F("Measure", "holes, threads, turret", "gap"),
               F("Bench gate", "Tue Jan 12", "source"), F("Lash-up done", "Fri Jan 15", "source"),
               F("Window closes", "Jan 21-25", "estimate")]))
    E["1.0095"] = ("The used Zaber recoater", dict(
        say="The used Zaber is tested the day its U S B cable lands, with Zaber's 48 volt supply. Detect it in "
            "Zaber Launcher, home it, move it end to end, then check it repeats to two hundredths of a millimeter "
            "on a dial indicator. Accept it by January 8, January 13 at the latest, and open any return by "
            "January 22. The carrier collects the import fee before or at delivery, so whoever receives needs a "
            "way to pay.",
        facts_set={"Test": F("Accept by", "Fri Jan 8 (Jan 13 latest)", "source")}))
    E["1.0096"] = ("The chiller: no returns, a warranty", dict(
        heading="The chiller: not bought yet",
        gap="Not bought: the chiller (Boss CW-6000 or CW-5200; order by Wed Jan 6)",
        say="The chiller isn't bought. Cloudray's unit is out, and Boss Laser's answer on a 110 volt model decides "
            "between its C W six thousand and the C W fifty-two hundred. Its test the day it lands is the same: "
            "fill it with distilled water, loop the outlet to the return, set 22 degrees, and watch it hold within "
            "half a degree for thirty minutes. With the smaller one, also log its water for thirty minutes at 400 "
            "watts at S two; over 24 degrees, order the bigger one.",
        facts=[F("Pick", "Boss CW-6000, else CW-5200", "source"), F("Order by", "Wed Jan 6", "source"),
               F("Pass", "22 ± 0.5 °C for 30 min", "source"), F("CW-5200 at S2", "under 24 °C at 400 W", "source"),
               F("Bought", "no", "gap")]))
    E["1.0097"] = ("The lens, the window, the analyzer", dict(
        say="The lens is checked the day it lands, after it warms up: the label, the thread, and both faces under "
            "a grazing flashlight. The window isn't ordered yet; when it comes it stays in its box until its seat "
            "is ready, so it can still go back. The trace analyzer reads room air the day it lands, then argon "
            "from the lab's cylinder.",
        facts=[F("Lens", "warm up, then both faces", "source"), F("Window", "not ordered", "gap"),
               F("Analyzer", "room air the day it lands", "source"), F("Risk", "low", "source")]))
    E["1.0099"] = ("The board: no returns, a complaint", dict(
        facts_set={"Lands": F("Lands", span(by["A30"]["arrives_low"], by["A30"]["arrives_high"]), "estimate")}))
    E["1.0103"] = ("The incoming-test schedule", dict(
        say="Here is the schedule now. Open every box the day it lands, and let the optics warm up first. The "
            "head gets its power check the day it lands and its bench lash-up by January 15. The laser's check-in "
            "is outside only. The Zaber is accepted by January 8. There is no R T C four to decide on: it wasn't "
            "bought.",
        visual=table("Incoming tests (review sections 7-9)", ["When", "What"],
                     [["Mon Dec 21", "check the four pending orders; carrier alerts; ask 350 EB about parcels"],
                      ["Dec 22-30, each day a box lands", "photos, labels, optics by eye; the analyzer on room air"],
                      ["the day L6 and the head are in", "the head's ±15 V at a 0.5 A limit"],
                      ["Dec 28-30 or Jan 4", "the laser, outside only: label, fiber, QBH cap, water at the ports"],
                      ["the day X-USBDC lands", "the Zaber's bench test; accept by Fri Jan 8"],
                      ["Jan 4-7", "the boards: count, loupe, power at a quarter amp"],
                      ["Tue Jan 12", "the board's bench gate"],
                      ["by Fri Jan 15", "the head driven on the bench lash-up"],
                      ["Fri Jan 22", "last day to open the Zaber's return"],
                      ["Mon Jan 25 (middle case)", "the laser at full power, before Jan 27-30"]],
                     ["source"] * 9 + ["model"]),
        facts=[F("RTC4 decision", "none: not bought", "source"), F("Zaber", "accept by Jan 8", "source"),
               F("Head lash-up", "by Jan 15", "source")]))
    E["1.0104"] = ("Messages to send before paying", dict(
        say="Send these, so the answers are in writing. Ask OCO whether the laser's thirty days can run from first "
            "power or to mid-February, and whether its water was drained before it shipped. Ask Boss Laser "
            "whether its C W six thousand ships as a 110 volt model at 10.2 amps or less. Ask Edmund for the "
            "window's ship date, and Facilities for the laser's receptacle and breaker. The review's questions "
            "are written out for Sterling to send.",
        facts=[F("Sent", "none recorded", "gap"), F("Questions", "shop/out/questions-dec19.md", "source"),
               F("From", "the buying account", "source")]))
    E["1.0105"] = ("The Nilfisk check decides the cap", dict(
        say="The assumptions audit ranks the thin headroom among its top risks. If the lab's Nilfisk vacuum fails "
            "its check, buying a listed one costs about $3,000. Against the $787 left after the December 18 "
            "orders, that is about $2,500 over the cap, before the review's own changes. So read the Nilfisk's "
            "nameplate, and get Nilfisk's written approval for the alloy, before ordering.",
        facts=[F("Vacuum", "$3,190", "source"), F("Headroom", "$787 (Dec 19)", "model"),
               F("Over if it fails", "about $2,400", "model")]))
    E["1.0106"] = ("The chiller: price, pressure and current", dict(
        heading="The chiller: capacity, pressure and current",
        gap="Not answered yet: Boss Laser on a 110 V CW-6000 at 10.2 A or less",
        say="The review found three chiller risks. The order list's $747 unit is Boss's C W fifty-two hundred, "
            "rated 1.43 kilowatts, not the 2.4 it was taken for, against a load of 1.2 to 1.5 kilowatts. A series loop ran "
            "the laser at the top of I P G's 1.5 to 3.5 bar window, past it if a line blocks: loop R puts the "
            "laser alone on the chiller, with a booster whose relief is set to 35 P S I. And the chiller must draw "
            "10.2 amps or less on circuit C.",
        visual=lst("Loop R (review section 5)", [
            ("The laser alone on the chiller's line", "2.0-2.3 bar at its inlet", "model"),
            ("Procon booster, Marathon motor, relief set to 35 psi (2.4 bar)", "$447", "source"),
            ("A blocked line at that setting", "2.64-2.88 bar", "model"),
            ("The head on a needle-valved branch", "about 1 L/min", "estimate"),
            ("The dump on tap water, 20 psi regulator, vacuum breaker", "not the chiller", "source"),
            ("The chiller on circuit C", "10.2 A or less", "source"),
            ("Flow switch on the laser's line, gauges, strainer", "on the Jan 4 list", "source")]),
        facts=[F("A06 as listed", "CW-5200, 1.43 kW", "source"), F("Load", "1.2-1.5 kW", "estimate"),
               F("Relief", "35 psi", "source"), F("Chiller current", "10.2 A or less", "source")]))
    E["1.0107"] = ("The PC fallback and the card's price", dict(
        heading="The fallback: an RTC4 and a PC, if needed",
        say="The R T C four card and the Windows P C both wait on the scan controller board's January 12 bench "
            "gate. With no card to copy, its pass mark is this: the board's frames decode cleanly with sigrok's X Y "
            "two one hundred decoder on a logic analyzer, a command of plus or minus 1,000 moves the spot about 2.7 "
            "millimeters, it reads the head's status bits, it traces the calibration grid with the guide beam, and "
            "it drops the gate on all three watchdog tests. If it misses, buy a used card, about $340 to $400, and "
            "use C A E D M's P C or a $415 OptiPlex.",
        facts=[F("Bench gate", "Tue Jan 12", "source"), F("Pass mark", "PR 556's checks, less the RTC4 copy", "source"),
               F("Card", "$340-400, used", "source"), F("OptiPlex", "$414.99", "source"), F("CAEDM's PC", "$0", "source")]))
    E["1.0108"] = ("Open items against the headroom", dict(
        say="Several open items each cost more than what is left. After the December 18 orders the headroom is "
            "$787, and the review's own changes use most of it. A failed vacuum check alone would put the plan "
            "far over.",
        visual=table("Open costs against $787 (review section 10; PR 561)", ["Open item", "Cost if it lands"],
                     [["Nilfisk fails: a listed vacuum", "$3,190"],
                      ["The review's changes, with the CW-5200", "about $390"],
                      ["... with the CW-6000 instead", "about $1,190"],
                      ["A second box, if Saginaw ships late", "about $700"],
                      ["Conditional tools and extras", "$429"],
                      ["A blast cabinet, if none is borrowed", "$150-300"],
                      ["Board misses Jan 12: an RTC4 and a PC", "$340-815"],
                      ["Remake MK-02d and MK-02e for the head tilt", "about $80"],
                      ["Headroom, Dec 19", "$787"]],
                     ["source", "estimate", "estimate", "estimate", "source", "estimate", "source", "estimate", "model"]),
        facts=[F("Headroom", "$787", "model"), F("Review's changes", "$390 or $1,190", "estimate")]))
    E["1.0110"] = ("Where the sources disagree", dict(
        say="For reviewers, here is where the sources disagree. The totals differ by branch and by date. The two "
            "open pull requests differ on the analyzer's air test. First coupons were February 4 under the break "
            "plan, late January under pull request 562, and February 8 under the review's middle case. And the receiving "
            "draft still sends the laser to the freight dock, where it can't go now.",
        visual=table("Disagreements", ["What", "One source", "The other"],
                     [["Now total", "PR 562, Dec 17: $34,029", "check.py, Dec 19: $34,213"],
                      ["Now total, other PRs", "PR 517: $34,957", "PR 506: $34,996"],
                      ["Zaber requisition", "order-now.md §0: send it", "its cap section: don't"],
                      ["G5's air test", "PR 563: read room air", "PR 505: not until the manual allows"],
                      ["First coupons", "break plan: ~Feb 4; PRs 562, 556: ~Jan 26-27", "review, middle case: Mon Feb 8"],
                      ["The laser's delivery", "PR 505 P-01: the ELLB dock", "bought.csv: a UPS parcel"],
                      ["Build powder", "PR 517: now, $830", "PR 562: not in the total"],
                      ["The Zaber's import fee", "plan: $120", "Zaber's 15 %: about $150"]],
                     ["model", "model", "source", "source", "model", "source", "source", "estimate"])))
    E["1.0111"] = ("What this chapter couldn't show", dict(
        say="Some things no file says yet. Four December 18 orders aren't confirmed. The office hasn't said "
            "whether it takes in parcels over the break. The chiller and the window aren't ordered, and Facilities' "
            "208 volt circuit has no date. E H S hasn't said where the powder and the third cylinder go. And nobody "
            "has added up the budget with every open pull request merged.",
        visual=lst("Gaps", [
            ("Four Dec 18 orders not confirmed: box, ±15 V supplies, X-USBDC, input board", "gap", "gap"),
            ("350 EB over the break: Audrey asks the ME office Dec 21", "gap", "gap"),
            ("The chiller: Boss's 110 V answer, and the cap", "gap", "gap"),
            ("The window #29-606: not ordered", "gap", "gap"),
            ("Facilities' 208 V circuit and the laser's breaker", "gap", "gap"),
            ("Powder storage and the third cylinder: EHS", "gap", "gap"),
            ("Nilfisk nameplate and written OK", "gap", "gap"),
            ("The used head and lens: measured on arrival", "gap", "gap"),
            ("The total with every open PR merged", "gap", "gap")]),
        facts=[F("Gaps", "9", "gap")]))
    E["1.0112"] = ("Next: making the parts", dict(
        say="That's the order: twelve orders bought on December 18, $787 under the cap, and the January 4 list for "
            "the rest. In the review's middle case, first tracks come about January 28 and first coupons about "
            "February 8. Chapter two makes the parts: B Y U's shop, the screw piston and the modules, Zometry's "
            "pieces, the printed parts and the two boards."))
    # ---- the vendor beats: their lines are now on the Jan 4 list
    for vid in [f"1.{i:04d}" for i in range(39, 59)]:
        E.setdefault(vid, ("*", {"vendor": True}))
    return E, jv


def apply(beats: list[dict], es, h: dict) -> list[dict]:
    c = load(es)
    E, jv = edits(c)
    tl = timeline_beats()
    out = []
    for b in beats:
        bid = b["id"]
        if bid in E:
            want, ch = E[bid]
            if ch.get("vendor"):
                v = jv.get(b["heading"])
                if v and v["n"]:
                    dates = sorted(v["dates"])
                    when = f"{md(dates[0])} - {md(dates[-1])}" if dates else "not stated"
                    fx = [f for f in b["facts"] if f["k"] not in ("In hand", "Order-list rows")]
                    fx.append(F("Jan 4 list", f"{v['n']} lines, ${v['usd']:,.0f}", "source"))
                    fx.append(F("In hand", f"{when} (middle case)", "model"))
                    b["facts"] = fx[:6]
                    b["v21"] = "changed"
            else:
                assert want == b["heading"], (bid, want, b["heading"])
                for k in ("say", "heading", "gap", "visual", "facts"):
                    if k in ch:
                        b[k] = ch[k]
                if "caption" in ch:
                    b["visual"] = dict(b["visual"], caption=ch["caption"])
                for k, f in (ch.get("facts_set") or {}).items():
                    b["facts"] = [f if x["k"] == k else x for x in b["facts"]]
                b["facts"] = (b["facts"] + list(ch.get("facts_add") or []))[:6]
                if ch.get("rows"):
                    rows = b["visual"]["rows"]
                    for i, r in ch["rows"].items():
                        rows[i] = dict(rows[i], **r)
                if ch.get("add_row"):
                    t, v, g = ch["add_row"]
                    b["visual"]["rows"] = (b["visual"]["rows"] + [dict(text=t, value=v, tag=g)])[:9]
                if ch.get("add_trow"):
                    vis = b["visual"]
                    vis["rows"] = vis["rows"][:9] + [ch["add_trow"]]
                    vis["tags"] = (vis.get("tags") or [])[:9] + ["source"]
                b["v21"] = "changed"
        out.append(b)
        if bid == "1.0003":
            out.extend(bought_section(c))
        if bid == "1.0072":
            pass
    # the timeline: 1.0072 becomes the middle case's arrivals, 1.0075 the cases; a new beat after it
    res = []
    for b in out:
        if b.get("heading") == "Rows that can land late":
            b.update({k: v for k, v in tl["rest"].items()})
            b.pop("prs", None)
        if b.get("heading") == "The critical path: parts and approvals":
            b.update({k: v for k, v in tl["crit"].items()})
            b.pop("prs", None)
            res.append(b)
            res.append(dict(section=b["section"], gap="", **tl["free"]))
            continue
        res.append(b)
    # the beats that now read PR 294's branch, not an open PR, drop their PR badge
    for b in res:
        if b.get("v21") and b.get("heading") in {"The RTC4 card: not bought, a fallback", "The chiller: the CW-6000DN is out",
                                                 "The beam dump: a Kentek, not the EKSMA",
                                                 "The dump's other lines, on the Jan 4 list",
                                                 "What lands when: the Dec 18 orders", "A missed parcel goes back, not to Jan 4",
                                                 "Return windows against the tests", "The incoming-test schedule",
                                                 "The scan head: no RTC4, the board drives it", "The chiller: not bought yet",
                                                 "The chiller: capacity, pressure and current"}:
            b.pop("prs", None)
    for i, b in enumerate(res):
        b["id"] = f"1.{i + 1:04d}"
        b.setdefault("facts", [])
        b.setdefault("gap", "")
    return res
