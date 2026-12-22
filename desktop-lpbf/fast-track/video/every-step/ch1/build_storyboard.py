#!/usr/bin/env python3
"""Chapter 1 of the every-step video, v2 (issue 476): Ordering, receiving and incoming tests.

Writes storyboard.json, order-now-path.csv and assets/* in this folder from the repo's own files, so every number on
screen traces to a file:

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch1/build_storyboard.py

v1 (at 4582bad) counted the order from PR 473's fastener-level BOM and PR 466's order list. v2 counts it from the
$35,000 plan instead, as it stands on open PR 562 (es.OPEN_PRS pins every head; files are read with es.pr_file):

- PR 562 budget-35k/: README.md (the summary, the cuts, the later list, the BYU-built options, the PSC wire),
  out/plan-rows.csv (every order row and added line with its phase, route and cost), out/summary.json,
  out/order-now-cap.csv (each order-list row's status under the cap), adds.csv; shop/order-now.md as re-marked under
  the cap (sections 0, 0a, 8); shop/out/order-now.csv (each row's route, approve-by, placed and in-hand dates, the
  same file as the base's); build-modules/cad/out (renders, copied into assets/).
- The base (169c14b, es.BASE): budget-35k/out/summary.json (the merged plan), shop/byu_orders.py (BYU's ordering lag,
  imported and run for the calendar and the worked examples), shop/break-plan.md (people and the critical path), the
  CAD renders and listing screenshots under img/, cad/vendor/, control/scan-controller/ and sourcing/img/.
- PR 563 shop/returns.md and returns.csv (return terms, windows, return shipping, incoming tests and their dates).
- PR 505 procedures/01-receiving.md (the receiving procedure draft); PR 517 supply/README.md (the build powder, the
  stock part numbers, the receiving address and the storage plan); PR 561 assumptions-audit/README.md (the risks);
  PR 545 shop/break-plan.md (Jacob in person Dec 17-22); every open PR's budget-35k/out/summary.json (each re-ran the
  budget on its own branch).
"""
from __future__ import annotations

import csv
import datetime as dt
import importlib.util
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FT = ROOT / "desktop-lpbf/fast-track"
REL = "desktop-lpbf/fast-track/video/every-step/ch1"
ASSETS = HERE / "assets"
SCR = Path("/tmp/es/ch1")
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402  (the shared renderer: OPEN_PRS, pr_file, heavy_slot)

FTP = "desktop-lpbf/fast-track/"
CAP = 35000.0
NOW_PR = 562                    # the plan this chapter shows: three build modules under the cap


def P(pr: int, rel: str) -> Path:
    """A fast-track file at an open PR's pinned head."""
    return es.pr_file(pr, FTP + rel)


def B(rel: str) -> Path:
    """A fast-track file on the base."""
    return FT / rel


US = {"aluminium": "aluminum", "Aluminium": "Aluminum", "fibre": "fiber", "colour": "color", "centre": "center",
      "grey": "gray", "metre": "meter", "litre": "liter", "anodis": "anodiz", "labelled": "labeled",
      "modelling": "modeling", "licence": "license", "behaviour": "behavior", "analyse": "analyze",
      "optimis": "optimiz", "organis": "organiz", "neighbour": "neighbor", "favour": "favor",
      "authorisation": "authorization", "authorised": "authorized"}


def us(s: str) -> str:
    for k, v in US.items():
        s = re.sub(rf"\b{k}", v, s)
    return s


def money(x: float, cents: bool | None = None) -> str:
    if x is None:
        return "-"
    if cents is None:
        cents = abs(x) < 100 and abs(x - round(x)) > 0.004
    return f"${x:,.2f}" if cents else f"${x:,.0f}"


def r500(x: float) -> int:
    return int(round(x / 500.0) * 500)


def say_money(x: float) -> str:
    """A price as narration says it: over $1,000 rounded to the nearest $500."""
    if x >= 1000:
        return f"about ${r500(x):,}"
    if x >= 100:
        return f"about ${int(round(x / 10.0) * 10)}"
    return f"${x:.0f}"


def num(v, d=0.0):
    try:
        return float(str(v).replace("$", "").replace(",", ""))
    except (TypeError, ValueError):
        return d


def day(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])


def dshort(s) -> str:
    d = s if isinstance(s, dt.date) else day(s)
    return d.strftime("%a %b %-d")


def dmd(s) -> str:
    d = s if isinstance(s, dt.date) else day(s)
    return d.strftime("%b %-d")


def dsay(s) -> str:
    d = s if isinstance(s, dt.date) else day(s)
    return d.strftime("%B %-d")


def rcsv(p: Path) -> list[dict]:
    return list(csv.DictReader(open(p, newline="")))


def unmd(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s.replace("**", "").replace("<br>", "; ").replace("`", "").strip()


def md_tables(md: str, heading: str) -> list[list[dict]]:
    """Every table under the first heading that starts with `heading`, up to the next heading."""
    lines = md.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith(heading))
    tables, hdr, rows = [], None, []
    for ln in lines[i + 1:]:
        if ln.startswith("#"):
            break
        if not ln.startswith("|"):
            if rows:
                tables.append(rows)
            hdr, rows = None, []
            continue
        cells = [unmd(c) for c in ln.strip().strip("|").split("|")]
        if hdr is None:
            hdr = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        rows.append(dict(zip(hdr, cells)))
    if rows:
        tables.append(rows)
    return tables


def md_table(md: str, heading: str) -> list[dict]:
    return md_tables(md, heading)[0]


def md_block(md: str, begin: str) -> list[dict]:
    """The table between <!-- BEGIN x --> and <!-- END x -->."""
    m = re.search(rf"<!-- BEGIN {begin} -->(.*?)<!-- END {begin} -->", md, re.S)
    return md_tables("## x\n" + m.group(1), "## x")[0]


def short(s: str, n: int = 60) -> str:
    s = us(re.sub(r"\s+", " ", unmd(s))).strip(" ,;:")
    if len(s) <= n:
        return s
    cut = s[:n - 1]
    if " " in cut[n // 2:]:
        cut = cut[:cut.rfind(" ")]
    return cut.rstrip(" ,;:(-") + "…"


def join_words(ws: list[str]) -> str:
    ws = [w for w in ws if w]
    if len(ws) <= 1:
        return "".join(ws)
    return ", ".join(ws[:-1]) + " and " + ws[-1]


NUMW = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
        10: "ten", 11: "eleven", 12: "twelve"}


def nword(n: int) -> str:
    return NUMW.get(n, str(n))


def chunks(xs, n):
    """Split into the fewest pieces of at most n, as even as possible."""
    if not xs:
        return []
    k = math.ceil(len(xs) / n)
    size = math.ceil(len(xs) / k)
    return [xs[i:i + size] for i in range(0, len(xs), size)]


MON = {"Dec": 12, "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4}


def drange(s: str):
    """The first date or date range in a phrase ('Dec 28 - Jan 5', 'Jan 17-22', 'about Jan 28-29'): (start, end)."""
    m = re.search(r"\b(Dec|Jan|Feb|Mar|Apr) (\d{1,2})(?:\s*-\s*(?:(Dec|Jan|Feb|Mar|Apr) )?(\d{1,2}))?", s or "")
    if not m:
        return None

    def mk(mon, d):
        return dt.date(2026 if mon == "Dec" else 2027, MON[mon], int(d))
    a = mk(m.group(1), m.group(2))
    b = mk(m.group(3) or m.group(1), m.group(4)) if m.group(4) else a
    return a, b


# ------------------------------------------------------------------------------------------- the files
def load() -> dict:
    c = {}
    c["readme"] = P(NOW_PR, "budget-35k/README.md").read_text()
    c["sum"] = json.load(open(P(NOW_PR, "budget-35k/out/summary.json")))
    c["sum_base"] = json.load(open(B("budget-35k/out/summary.json")))
    c["plan"] = rcsv(P(NOW_PR, "budget-35k/out/plan-rows.csv"))
    c["cap"] = {r["id"]: r for r in rcsv(P(NOW_PR, "budget-35k/out/order-now-cap.csv"))}
    c["adds"] = {r["add_id"]: r for r in rcsv(P(NOW_PR, "budget-35k/adds.csv"))}
    c["byu"] = rcsv(P(NOW_PR, "budget-35k/byu-built.csv"))
    c["on"] = {r["id"]: r for r in rcsv(P(NOW_PR, "shop/out/order-now.csv"))}
    c["om"] = P(NOW_PR, "shop/order-now.md").read_text()
    c["ret_md"] = P(563, "shop/returns.md").read_text()
    c["ret"] = {r["id"]: r for r in rcsv(P(563, "shop/returns.csv"))}
    c["recv"] = P(505, "procedures/01-receiving.md").read_text()
    c["supply"] = P(517, "supply/README.md").read_text()
    c["audit"] = P(561, "assumptions-audit/README.md").read_text()
    c["bp"] = B("shop/break-plan.md").read_text()
    c["bp545"] = P(545, "shop/break-plan.md").read_text()
    c["prsum"] = {}
    for pr in (562, 563, 561, 517, 505, 506, 556, 500, 510):
        try:
            c["prsum"][pr] = json.load(open(P(pr, "budget-35k/out/summary.json")))
        except FileNotFoundError:
            pass
    spec = importlib.util.spec_from_file_location("byu_orders", B("shop/byu_orders.py"))
    bo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bo)
    c["bo"] = bo
    c["bo_doc"] = B("shop/byu_orders.py").read_text()
    for r in c["plan"]:
        for k in ("cost_now", "cost_later", "cost_if_check_fails", "cost_base", "cost_listed"):
            r[k] = num(r.get(k))
    return c


# ------------------------------------------------------------------------------------------- the storyboard
class Story:
    def __init__(self):
        self.beats: list[dict] = []

    def add(self, section, heading, say, visual, facts=None, gap="", min_s=None, prs=None):
        assert len(facts or []) <= 6, heading
        b = {"id": f"1.{len(self.beats) + 1:04d}", "section": section, "heading": heading, "say": say,
             "visual": visual, "facts": facts or [], "gap": gap}
        if prs:
            b["prs"] = sorted(set(prs), key=lambda p: (p != NOW_PR, p))
        if min_s:
            b["min_s"] = min_s
        self.beats.append(b)
        return b


def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def img(name: str, caption: str = "", full: bool = False) -> dict:
    v = {"type": "image", "path": f"{REL}/assets/{name}"}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def repo_img(path: str, caption: str = "") -> dict:
    v = {"type": "image", "path": path}
    if caption:
        v["caption"] = caption
    return v


def table(title, cols, rows, tags=None, full=False) -> dict:
    v = {"type": "table", "title": title, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def lst(title, rows) -> dict:
    return {"type": "list", "title": title, "rows": [dict(text=t, value=v, **({"tag": g} if g else {}))
                                                    for t, v, g in rows]}


V4CLIP = "desktop-lpbf/fast-track/video/v4/out/chapters/ch1-720p.mp4"
V4T = {"box": (36.8, 44.38), "L4": (30.0, 35.0), "E1": (84.52, 93.5), "L5b": (106.22, 110.32),
       "L1": (112.12, 118.86), "L3": (120.66, 128.8), "E4": (134.8, 143.8)}   # v4's timeline.json, its unpack events


def clip(key: str, caption: str) -> dict:
    t0, t1 = V4T[key]
    return {"type": "clip", "path": V4CLIP, "t0": t0, "t1": t1, "crop": "v4", "caption": caption}


# ------------------------------------------------------------------------------------------- intro
def intro(S: Story, c: dict):
    s = c["sum"]
    S.add("Chapter 1", "", "Chapter one: ordering, receiving and incoming tests. FT-1 now has a hard cap of $35,000 for "
          "hardware. This chapter goes through what is bought now and what waits, how B Y U places each order and when "
          "it lands, what a person does when each box arrives, and the test each critical part has to pass before its "
          "return window closes.",
          {"type": "title", "text": "Chapter 1 · Ordering, receiving and incoming tests",
           "sub": "The now list under the $35,000 cap, BYU's ordering lag, arrivals, receiving, and each test inside its return window"})
    S.add("Chapter 1", "What changed since the first version",
          "A lot changed since the first version of this video. The order is now cut to fit the cap. A scan controller "
          "board replaces the Windows P C, and the R T C four card stays only as returnable insurance. A used Zaber "
          "re-coater and a B Y U-built screw piston replace two new stages, and the piston drives three swappable build "
          "modules. A chiller replaces the building's chilled water. And the order now counts B Y U's own ordering lag, "
          "the return terms of every critical part, and a receiving procedure.",
          lst("Since v1 (4582bad)", [
              ("The $35,000 hardware cap: now and later lists", money(CAP), "source"),
              ("Scan controller board in place of the Windows PC; the RTC4 kept as returnable insurance", "", ""),
              ("Used Zaber recoater and a BYU-built screw piston, in place of two new stages", "", ""),
              ("Three build modules on one screw drive (open PR 562)", "3", "source"),
              ("A TEYU chiller in place of the chilled-water loop", "", ""),
              ("BYU's ordering lag: ME Orders, quotes and POs, the card, 350 EB", "", ""),
              ("Return terms and incoming tests (open PR 563)", "", ""),
              ("Receiving procedure draft (PR 505); address, storage, powder (PR 517)", "", ""),
              ("Assumptions audit: the risks that touch ordering (PR 561)", "", "")]),
          [F("v1", "4582bad, 123 beats", "source"), F("Base", es.BASE[:7], "source"),
           F("Plan shown", f"PR {NOW_PR} @ {es.OPEN_PRS[NOW_PR][:7]}", "source"),
           F("Now total", money(s["now_total"]), "model"), F("Cap", money(CAP), "source")],
          min_s=10, prs=[562, 563, 505, 517, 561])
    rows = [["base", es.BASE[:7], "the merged plan: $34,951 now, byu_orders.py, break-plan.md, CAD"]]
    what = {562: "the plan shown: three build modules, now under the cap", 563: "return terms, windows, incoming tests",
            505: "receiving procedure draft (P-01)", 517: "receiving address, storage, powder, stock part numbers",
            561: "assumptions audit: the ordering risks", 545: "break plan with Jacob in person Dec 17-22",
            556: "Pico 2 XY2-100 controller (budget re-run only)", 500: "install and power (budget re-run only)",
            506: "wiring and gas (budget re-run only)"}
    for pr in (562, 563, 505, 517, 561, 545, 556, 500, 506):
        rows.append([f"PR {pr}", es.OPEN_PRS[pr][:7], what[pr]])
    S.add("Chapter 1", "What this chapter rests on",
          "The base is the fast-track branch as it stood on December 18. Most of this chapter also rests on open pull "
          "requests, each pinned to the commit read here. A beat that uses one says so in its header.",
          table("Sources, pinned (es.py OPEN_PRS)", ["Source", "Head", "What it gives this chapter"], rows,
                ["source"] * len(rows)),
          [F("Open PRs used", f"{len(rows) - 1}", "source"), F("Read", "Dec 18, 2026", "source")],
          min_s=10, prs=[562, 563, 505, 517, 561, 545, 556, 500, 506])


# ------------------------------------------------------------------------------------------- the cap
def cap_section(S: Story, c: dict):
    s, sb = c["sum"], c["sum_base"]
    sec = "The $35,000 cap"
    S.add(sec, "", "The cap. Sterling has $35,000 for hardware now, labor excluded. Everything in this chapter is "
          "sorted into now, bought for the first working FT-1, and later, bought from a later budget.",
          {"type": "title", "text": "The $35,000 hardware cap", "sub": "What is bought now, what waits, and what each open PR says"})
    S.add(sec, "Before, now and later",
          f"Before the cap, FT-1's order rows came to {say_money(s['before_hardware_with_dec17_reads'])} of hardware. "
          f"The plan on open pull request 562 buys {say_money(s['now_hardware'])} now. With the shipping that is known "
          f"and the sales tax on card and eBay buys, that is {say_money(s['now_total'])} against the cap, "
          f"${s['headroom']:,.0f} under. {say_money(s['later_hardware']).capitalize()} more waits for a later budget.",
          img("cap.png"),
          [F("Before", money(s["before_hardware_with_dec17_reads"]), "model"), F("Now, hardware", money(s["now_hardware"]), "model"),
           F("+ shipping, + tax", f"{money(s['now_shipping_known'])} + {money(s['now_sales_tax'])}", "model"),
           F("Now, against the cap", money(s["now_total"]), "model"), F("Headroom", money(s["headroom"]), "model"),
           F("Later", money(s["later_hardware"]), "model")], min_s=10, prs=[562])
    rows = md_block(c["readme"], "summary")
    trs = [[short(r[""], 70), r["hardware"], r.get("shop time and services (labor, outside the cap)", "")] for r in rows]
    S.add(sec, "The summary, as budget.py writes it",
          f"Here is the summary table itself. Labor is outside the cap: B Y U's own shop time is "
          f"{say_money(s['services_order_rows'])}. If sales tax were charged on everything, the now total would be "
          f"{say_money(s['now_total_if_tax_on_everything'])}, over the cap. The card and eBay buys are taxed; ME Orders "
          "and purchase orders are exempt.",
          table("budget-35k/README.md, summary (PR 562)", ["", "Hardware", "Labor"], trs[:10], ["model"] * len(trs[:10])),
          [F("Tax rate", "7.45 % (Provo)", "source"), F("Taxed buys", money(s["now_taxed_purchases"]), "model"),
           F("Tax on all", money(s["now_total_if_tax_on_everything"]), "model"),
           F("Shop time", money(s["services_order_rows"]), "model")], min_s=12, prs=[562])
    # base vs PR 562, by area
    rows = []
    for a, v in sorted(s["by_area"].items(), key=lambda kv: -abs(kv[1]["now"] - sb["by_area"].get(kv[0], {}).get("now", 0))):
        b0 = sb["by_area"].get(a, {}).get("now", 0.0)
        d = v["now"] - b0
        if abs(d) >= 1:
            rows.append([a, money(b0), money(v["now"]), ("+" if d > 0 else "−") + money(abs(d))])
    rows = rows[:9]
    rows.append(["Now, against the cap", money(sb["now_total"]), money(s["now_total"]),
                 ("+" if s["now_total"] > sb["now_total"] else "−") + money(abs(s["now_total"] - sb["now_total"]))])
    S.add(sec, "The base says $49 under; PR 562 says $971",
          f"The merged plan is ${sb['headroom']:,.0f} under the cap. Pull request 562 adds the shared module interface "
          f"and the tall 40 millimeter module, and pays for them with the bench already in C B 154, one argon cylinder "
          f"instead of two, and the T3 bed's two-cylinder header, which now waits. So its now total is "
          f"{say_money(sb['now_total'] - s['now_total'])} lower. This chapter shows pull request 562's plan.",
          table("Now, by sub-assembly: base vs PR 562 (summary.json)", ["Sub-assembly", "Base", "PR 562", "Change"], rows,
                ["model"] * len(rows)),
          [F("Base headroom", money(sb["headroom"], cents=True), "model"), F("PR 562 headroom", money(s["headroom"], cents=True), "model"),
           F("Base later", money(sb["later_hardware"]), "model"), F("PR 562 later", money(s["later_hardware"]), "model")],
          min_s=12, prs=[562])
    S.add(sec, "Every open PR re-ran the budget",
          "Each open pull request re-ran the budget on its own branch, and none includes the others' changes. Pull "
          "request 517 adds the build powder and comes to $43 under. 505 is $29 under, and 506 only $4 under. Nobody "
          "has computed the total with all of them merged, and the build powder isn't in pull request 562's figure.",
          img("prs.png"),
          [F("Base", money(sb["now_total"]), "model")] +
          [F(f"PR {pr}", money(c["prsum"][pr]["now_total"]), "model") for pr in (562, 517, 506) if pr in c["prsum"]] +
          [F("All merged", "not computed", "gap")],
          gap="Not computed yet: the now total with every open PR merged", min_s=11,
          prs=[562, 517, 505, 506, 556, 500, 563, 561, 510])
    S.add(sec, "Now and later, by sub-assembly",
          "By sub-assembly, the laser and beam path, the box, the frame and the safety chain are bought whole. "
          "Monitoring is almost all later, and so is most of the lab safety equipment the room may already have. The "
          "added lines are the substitutes bought in place of cut ones.",
          img("areas.png"),
          [F("Monitoring later", money(s["by_area"]["Monitoring"]["later"]), "model"),
           F("Laser path now", money(s["by_area"]["Laser and beam path"]["now"]), "model"),
           F("Substitutes now", money(s["by_area"]["Added lines (substitutes)"]["now"]), "model")], min_s=9, prs=[562])
    cuts = md_block(c["readme"], "cuts")
    body = [r for r in cuts if r["rank"].strip()]
    tot = next((r for r in cuts if not r["rank"].strip()), None)
    parts = chunks(body, 9)
    say0 = ("Every cut is ranked by dollars saved per unit of risk. Risk runs from one, nothing first coupons need, "
            "to three, used or new-built hardware that can cost commissioning time. Monitoring waits for after first "
            "coupons. The lab's own vacuum, Class D extinguisher and bench stand in for new ones, each after a check.")
    says = [say0, "The next cuts: the used re-coater and the B Y U-built piston, the eyewash and first-aid kits, and "
            "the bench already in the room.", "The last cuts are small: the Windows P C waits on the scan controller "
            "board's bench gate, and the T3 bed's second cylinder waits on the industrial hygienist."]
    c["cuts_body"], c["cuts_tot"] = body, tot
    S.add(sec, "The cuts, ranked by dollars per unit of risk", say0 + " " + says[1],
          img("cuts.png", full=True), [], min_s=16, prs=[562])
    S.add(sec, "Kept: what a safety review requires",
          "Nothing a safety review requires is cut. The laser safety officer asked for an emission light, signs and "
          "written procedures: all kept. So are the interlocks, the Class 1 box and its window, three pairs of laser "
          "glasses, the room oxygen monitor, the beam dump, and the trace analyzer that says the box is inert.",
          img("kept.png"),
          [F("Eyewear", "3 pairs, OD 7+", "source"), F("Room O2 monitor", "S4, bought now", "source"),
           F("Class D", "the room's Amerex B570", "source"), F("Rule", "safety items never cut", "source")],
          min_s=10, prs=[562])


# ------------------------------------------------------------------------------------------- BYU's ordering lag
def lag_records(doc: str) -> list[list[str]]:
    m = re.search(r"from Sterling's comment:\n\n(.*?)\n\nThe routes", doc, re.S)
    out = []
    for ln in m.group(1).splitlines():
        ln = ln.strip()
        if not ln:
            continue
        parts = re.split(r"\s{2,}", ln, maxsplit=1)
        if len(parts) == 2:
            out.append([parts[0].strip(), parts[1].strip()])
    return out


def routes_section(S: Story, c: dict):
    bo, s = c["bo"], c["sum"]
    sec = "How BYU orders"
    S.add(sec, "", "How B Y U places an order. Approval is only the start: an office places the order, the vendor ships "
          "to a mail room or a freight dock, and someone carries it to the lab.",
          {"type": "title", "text": "How BYU places an order", "sub": "Three routes, an office's calendar, a mail room and a freight dock"})
    S.add(sec, "Three routes, three lags",
          "There are three routes. ME Orders: Sterling approves, and the office places the order one office day later, "
          "so an in-stock part is in hand two to four business days after approval. A quote or purchase order, for "
          "anything over the card's $3,500 limit, takes one to three weeks before the vendor even has it. And "
          "Sterling's card, placed the day he approves it, with the same $3,500 limit.",
          lst("shop/byu_orders.py", [
              ("ME Orders: placed 1 office day after approval", "2-4 bd", "source"),
              ("Quote or PO (over $3,500, new vendor, quotes)", f"{bo.PO_DAYS[0]}-{bo.PO_DAYS[2]} office days", "source"),
              ("Sterling's card: placed the day it's approved", "same day", "source"),
              ("Card limit, per transaction; don't split an order", money(bo.CARD_LIMIT), "source"),
              ("Competitive bids recommended from", "$5,000", "source"),
              ("eBay: 'special purchasing requirements will apply'", "card", "source"),
              ("Parcels: Mail Services, then 350 EB", "", ""),
              ("Freight over 70 lb: the ELLB dock", f"+{bo.CENTRAL_RECEIVING_DAYS} bd", "estimate")]),
          [F("Card limit", money(bo.CARD_LIMIT), "source"), F("PO lag", f"{bo.PO_DAYS[1]} office days expected", "source"),
           F("Over 70 lb", f"+{bo.CENTRAL_RECEIVING_DAYS} working days", "estimate"),
           F("eBay", "allowed (Sterling, Dec 17)", "source")], min_s=11)
    rec = lag_records(c["bo_doc"])
    S.add(sec, "The lab's own records of the lag",
          "These are the lab's own records. An argon regulator came the day after approval, and aluminum rod in two "
          "days. A camera order took four business days for its first box. One powder order was never placed before "
          "its quote expired, and a purchase order sent December 8 was still going back and forth on December 16.",
          table("Approval to arrival (byu_orders.py, from Sterling's comment)", ["Order", "Approval to arrival"],
                [[short(a, 46), short(b, 70)] for a, b in rec[:10]], ["source"] * len(rec[:10])),
          [F("Fastest", "about 1 day", "source"), F("Typical", "2-4 business days", "source"),
           F("PO", "weeks, still open", "source")], min_s=11)
    S.add(sec, "The now list, by route",
          f"By route, most of the now list goes through ME Orders: {say_money(sum(r['cost_now'] for r in c['plan'] if r['phase'] == 'now' and r['via'] == 'ME Orders'))}. "
          f"The used one-offs and the beam dump go on Sterling's card, {say_money(sum(r['cost_now'] for r in c['plan'] if r['phase'] == 'now' and r['via'] == chr(83) + 'terling' + chr(39) + 's card'))}. "
          "The used re-coater is its own eBay order, and the screw piston's motor, screw and rails go on the card. Two "
          "small rows still say quote or purchase order, left from the Zaber stages the plan no longer buys.",
          img("routes.png"),
          [F(k or "not on the order list", money(v), "model") for k, v in route_totals(c)[:6]], min_s=10, prs=[562])
    S.add(sec, "The office's calendar over the break",
          "Over the break, the ME office is expected to place orders on December 17 and 18, then not again until "
          "January 4. B Y U closes December 24 and 25, December 31 and January 1, and January 18. Whether 350 E B takes "
          "in packages on December 21 to 23 and 28 to 30 is still a question for the office, so every date has a "
          "bracketed twin: the day it would be in hand if 350 E B takes nothing in until January 4.",
          img("calendar.png"),
          [F("Office places", "Dec 17-18, then Jan 4", "estimate"), F("Holidays", "Dec 24-25, Dec 31-Jan 1, Jan 18", "source"),
           F("350 EB, Dec 21-30", "unknown: ask the office", "gap"), F("Classes start", "Wed Jan 6", "source")],
          gap="Open with the ME office: does 350 EB take in packages Dec 21-23 and 28-30?", min_s=12)
    ex = []
    for via, lo, hi, heavy in (("ME Orders", 1, 2, False), ("ME Orders", 2, 4, False), ("Sterling's card", 1, 2, False),
                               ("ME Orders", 3, 7, True), ("quote or PO", 3, 10, False), ("ME Orders", 5, 10, False)):
        w = bo.when(via, lo, hi, heavy=heavy)
        ex.append([via + (", freight" if heavy else ""), f"{lo}-{hi} bd", dshort(w["placed"]),
                   f"{dmd(w['lo'])} - {dmd(w['hi'])}", dmd(w["closed"])])
    S.add(sec, "Approved Thursday: placed, then in hand",
          "Here is the lag worked out for six typical rows, all approved on Thursday, December 17. Through ME Orders, a "
          "part with a two to four day lead is in hand December 22 to 28. On the card, the same part comes a day "
          "sooner. Freight adds the dock's two days. A purchase order isn't placed until mid-January.",
          table("byu_orders.when(), approved Thu Dec 17", ["Route", "Lead", "Placed", "In hand", "If 350 EB closed"],
                ex, ["model"] * len(ex)),
          [F("Approved", "Thu Dec 17", "source"), F("Model", "byu_orders.py", "model"),
           F("Dates", "mock: nothing is ordered yet", "estimate")], min_s=11)
    sec0 = md_table(c["om"], "## 0. Thursday morning")
    S.add(sec, "Thursday morning, in this order",
          "On Thursday morning the order list says: first, ask the office about the break. Second, start anything that "
          "needs a quote or a purchase order, since it is the slowest. Under the cap that is nothing: the used Zaber "
          "re-coater replaces the stage requisition, and the plan says not to send it. Third, use the card where it "
          "changes something. Everything else goes through ME Orders.",
          lst("shop/order-now.md, sections 0 and the cap's changes (PR 562)", [
              ("1. Ask the ME office: orders and packages Dec 21-23, 28-30?", "first", ""),
              ("2. Quotes and POs first: 5-15 office days each", "", "source"),
              ("   Under the cap: don't send the Zaber requisition", "superseded", "source"),
              ("3. Card where it changes something (one-offs, cut-offs)", "", ""),
              ("4. Everything else through ME Orders", "", ""),
              (f"Section 0 still lists the Zaber stages as a PO ({len(sec0)} rows)", "stale", "source")]),
          [F("Order day", "Thu Dec 17", "source"), F("Cap's re-mark", "Thu Dec 17", "source"),
           F("Finding", "section 0 not re-marked", "source")], min_s=11, prs=[562])
    card = md_table(c["om"], "### 0a. Card candidates")
    S.add(sec, "Where the card changes something",
          "The card skips the office's queue. It matters where a cut-off, a one-off or scarce stock is involved: "
          "SendCutSend's machined pieces by one in the afternoon, Mountain time, the used one-offs, which can sell, and "
          "the temperature controllers, of which AutomationDirect had only three left. After December 18, the card is "
          "the only way to place a new order before January 4.",
          table("Card candidates (order-now.md §0a)", ["Order", "Price", "What the card changes"],
                [[short(r["order"], 34), short(r["price"], 16), short(r["what the card changes"], 78)] for r in card[:8]],
                ["source"] * len(card[:8])),
          [F("Card limit", "$3,500 a purchase", "source"), F("After Dec 18", "card only, until Jan 4", "model")],
          min_s=12, prs=[562])
    heavy = [(i, o) for i, o in c["on"].items() if o.get("over_70_lb")]
    rows = []
    for i, o in heavy:
        st = c["cap"].get(i, {}).get("status", "")
        rows.append([i, short(o["over_70_lb"], 40), short(st, 30)])
    S.add(sec, "Freight over 70 lb: the ELLB dock",
          "Anything over seventy pounds goes to B Y U's freight dock at the E L L B, not to the mail room, and that adds "
          "about two working days. Under the cap, the laser is the one freight order bought now: a hundred-pound crate "
          "from El Paso. The bench and the gas stand aren't bought, and the chiller, at 43 to 62 kilograms, ships the "
          "same way.",
          img("laser-listing.png", "OCO Industrial's M6860 page, read Dec 11 (sourcing/img)"),
          [F("Laser", "100 lb, LTL freight", "source"), F("Dock", "ELLB, 2350 N Freedom Blvd", "source"),
           F("Adds", f"{bo.CENTRAL_RECEIVING_DAYS} working days", "estimate"), F("Chiller", "43-62 kg", "source"),
           F("Freight rows", f"{len(rows)} in the order list", "source")], min_s=10, prs=[563])


def route_totals(c: dict) -> list[tuple[str, float]]:
    t = defaultdict(float)
    for r in c["plan"]:
        if r["phase"] == "now":
            t[r["via"]] += r["cost_now"]
    return sorted(t.items(), key=lambda kv: -kv[1])


# ------------------------------------------------------------------------------------------- the now list
VNOTE = {
    "AutomationDirect": "Most of the control cabinet: the enclosure, DIN rail, terminal blocks, breakers, supplies and the temperature controllers.",
    "Digi-Key": "The safety relay, the limit controller, relays and small parts, and the piston's Teensy board and linear scale.",
    "80/20 Inc.": "The aluminum extrusion for the bench frame, the scan-head frame and the fiber mast, cut to length, with brackets and T-nuts.",
    "Xometry": "The machined pieces bought outside over the break: the box's ports and plates, and the T3 well block with its bore.",
    "Brennan Industries": "Stainless tube fittings for the gas line and the exhaust.",
    "MSC Industrial Supply": "Fittings, hose barbs, stock and the build consumables: anti-seize, wipes, threadlocker and tape.",
    "SendCutSend": "Laser-cut and bent sheet pieces, the two machined frame pieces, and the hoppers.",
    "Speedy Metals": "Aluminum bar and plate, cut to length, for the pieces B Y U's shop makes, and the module stock.",
    "McMaster-Carr": "Stock, gas fittings, valves, the HEPA housing and small hardware, read live on December 17.",
    "Thorlabs": "The three pairs of laser safety glasses and the bed's optic mounts.",
    "Uline": "Lockout, gloves, the cylinder wall brackets and the spill kit's pails.",
    "OSH Cut": "Laser-cut plates, picked up at will-call in Spanish Fork.",
    "Swagelok": "Compression fittings for the gas panel.",
    "Fastenal": "Fasteners the other vendors don't stock.",
    "Bolt Depot": "The loose screws, nuts and washers, counted from the model with spares.",
    "TRC Electronics": "Mean Well supplies: the heaters' 24 volt supply, the scan head's plus and minus 15 volts. Final sale to end users.",
    "IDEC": "The interlock station's operators: the E-stop, the key switch, RESET and the emission lamp.",
    "Global Industrial": "Flame-resistant lab coats and grounding wires.",
    "": "Lines with no vendor chosen yet, each priced from a similar part.",
}


SAFETY_PIC = ("img/cad-safety-inside.png", "all", "Room safety items: eyewear, LOTO, spill kit (base CAD)")
VPIC = {
    "AutomationDirect": ("img/electrical/cabinet-exploded.png", "all", "The control cabinet, exploded (base CAD)"),
    "Digi-Key": ("img/electrical/parts-maker.png", "box:0,0,1,0.6", "Cabinet parts from the makers' own CAD (base)"),
    "80/20 Inc.": ("cad/vendor/enclosure-frame/img/before-after-frame.png", "right", "The extrusion frame (base CAD)"),
    "Xometry": ("cad/vendor/motion-powder/img/bed-t3.png", "right", "The T3 well block and its bed (base CAD)"),
    "Brennan Industries": ("img/gas-vacuum/exploded-exhaust-ft-1.png", "all", "The exhaust line, exploded (base CAD)"),
    "MSC Industrial Supply": ("img/gas-vacuum/parts-3.png", "all", "Vacuum and gas fittings (base CAD)"),
    "SendCutSend": ("quotes/screenshots/sendcutsend_cart_FT-1.png", "top", "SendCutSend's cart for FT-1's sheet pieces (quotes/)"),
    "Speedy Metals": ("fab/img/drawings-contact.png", "top", "Drawings of pieces BYU makes from this stock (fab/)"),
    "McMaster-Carr": ("img/gas-vacuum/parts-1.png", "all", "Gas parts, from the makers' CAD (base)"),
    "Thorlabs": SAFETY_PIC, "Uline": SAFETY_PIC, "Global Industrial": SAFETY_PIC,
    "OSH Cut": ("quotes/screenshots/browser/oshcut_flat_set_standard_1.png", "all", "OSH Cut's quote page for the flat set (quotes/)"),
    "Swagelok": ("img/gas-vacuum/before-after-panel-ft-1.png", "right", "The gas panel (base CAD)"),
    "TRC Electronics": ("img/electrical/cabinet.png", "all", "The cabinet with its Mean Well supplies (base CAD)"),
    "IDEC": ("img/electrical/station.png", "right", "The interlock station: E-stop, key, RESET, lamp (base CAD)"),
}
VPIC_DEFAULT = ("img/cad-ft-1.png", "all", "FT-1, the whole machine (base CAD)")


def vshow(v: str) -> str:
    return v if v else "No vendor chosen yet"


def vsay(v: str) -> str:
    if not v:
        return "Lines with no vendor chosen yet"
    s = re.sub(r"\s*\(.*?\)", "", v).strip()
    return s


def row_tag(r: dict, c: dict) -> str:
    txt = (r.get("price_status", "") + " " + r.get("source", "")).lower()
    if r["kind"] == "added line":
        txt += " " + c["adds"].get(r["bom_id"], {}).get("price_basis", "").lower()
    return "estimate" if "estimate" in txt else "source"


def qty_of(r: dict) -> str:
    q = num(r["qty"])
    return f"{q:g}" if q else "-"


def onlist_dates(c: dict, ids: list[str]):
    lo = [c["on"][i]["in_hand_low"] for i in ids if i in c["on"] and c["on"][i]["in_hand_low"]]
    hi = [c["on"][i]["in_hand_high"] for i in ids if i in c["on"] and c["on"][i]["in_hand_high"]]
    cl = [c["on"][i]["in_hand_if_350eb_closed"] for i in ids if i in c["on"] and c["on"][i]["in_hand_if_350eb_closed"]]
    return (min(lo) if lo else ""), (max(hi) if hi else ""), (max(cl) if cl else "")


def onelines(c: dict) -> dict:
    """The one-off and part beats: order-list id -> (picture, heading, narration)."""
    return {
        "L1": ("laser.png", "The laser: a used 400 W IPG, from OCO",
               "The laser is a used I P G Y L R-400, 400 watts, single mode, from OCO Industrial in El Paso. It is about "
               "$2,000 on OCO's eBay listing, plus freight. Buy it on eBay, where the seller pays for a return; OCO's own "
               "store makes the buyer pay, and charges ten percent for a change of mind."),
        "L3": ("head.png", "The scan head: a used hurrySCAN 25",
               "The scan head is a used SCANLAB hurrySCAN 25, 25 millimeter aperture, on eBay from Leander, Texas, for "
               "about $1,500 with delivery. Returns are thirty days, and the buyer pays."),
        "L4": ("lens.png", "The f-theta lens: 254 mm, used",
               "The f-theta lens is a used LINOS, 254 millimeter focal length for 1064 nanometers, about $540. Its seller "
               "pays for returns and gives a thirty-day warranty."),
        "L5b": ("rtc4.png", "The RTC4 card: insurance, returnable",
                "The used R T C four card, $400 plus shipping, is now insurance. The scan controller board drives the head; "
                "the card is tested once in a borrowed Windows P C and goes back inside its thirty days if the board passes "
                "its January 12 bench gate."),
        "G5": ("analyzer.png", "The trace oxygen analyzer: used",
               "The trace oxygen analyzer is a used Alpha Omega Series 3000, $650 plus shipping, the last one listed. It "
               "says the box is inert before the laser fires, so it is kept."),
        "L9": ("dump.png", "The beam dump and its flow check",
               "The beam dump is an EKSMA one kilowatt water-cooled dump, with a flowmeter, a thermocouple and the hose "
               "fittings for the calorimetric power check. It read out of stock, so it goes on the card and is decided by "
               "December 22."),
    }


def nowlist_section(S: Story, c: dict):
    plan = [r for r in c["plan"] if r["phase"] == "now"]
    sec = "The now list"
    S.add(sec, "", "The now list, route by route and vendor by vendor. First the card: the used one-offs. Then the "
          "eBay re-coater and the piston's parts. Then ME Orders, vendor by vendor.",
          {"type": "title", "text": "The now list, route by route", "sub": "Every order bought now under the cap, with its lines and when it lands"})
    one = onelines(c)
    for i in ("L1", "L3", "L4", "L5b", "G5", "L9"):
        rs = [r for r in plan if r["order_list_id"] == i]
        tot = sum(r["cost_now"] for r in rs)
        o = c["on"].get(i, {})
        ret = c["ret"].get(i, {})
        pic, head, say = one[i]
        facts = [F("Route", rs[0]["via"] if rs else "-", "source"),
                 F("Cost now", money(tot), "model" if len(rs) > 1 else "source"),
                 F("In hand", f"{dmd(o['in_hand_low'])} - {dmd(o['in_hand_high'])}" if o.get("in_hand_low") else "no date", "estimate")]
        if ret:
            facts.append(F("Return window", short(ret["window"], 34), "source"))
            facts.append(F("Return shipping", short(ret["who_pays_return"], 34) + (f", {ret['return_shipping_est']}" if ret["return_shipping_est"] else ""), "source"))
        facts.append(F("First needed", f"{o.get('first_needed_state', '')}, {dmd(o['need_by'])}" if o.get("need_by") else "-", "source"))
        S.add(sec, head, say, img(pic), facts[:6], min_s=9, prs=[562, 563])
    l9 = sorted([r for r in plan if r["order_list_id"] == "L9"], key=lambda r: -r["cost_now"])
    S.add(sec, "L9 on the card: every line",
          f"The beam dump's order is {len(l9)} lines from seven sellers, all on the card: the dump, the flowmeter, the "
          "thermocouple probe, push-on hose, banjos and barbs.",
          ctable("l9-lines.png", "img/lo-dump-cad.png", "box:0.667,0.06,1,1",
                 "The dump's water side: banjos and push-on hose (base CAD, lo-dump-cad.png)",
                 "L9, calorimetric power check: every line", "plan-rows.csv at PR 562; route: Sterling's card",
                 ["Qty", "Item", "Vendor", "Cost"],
                 [[qty_of(r), short(r["description"], 60), short(r["vendor"], 24), money(r["cost_now"])] for r in l9[:10]],
                 [row_tag(r, c) for r in l9[:10]], [60, 480, 175, 100]),
          [F("Lines", f"{len(l9)}", "source"), F("Total", money(sum(r['cost_now'] for r in l9)), "model"),
           F("Route", "Sterling's card", "source")], min_s=len(l9[:10]) + 1, prs=[562])
    # eBay: the used Zaber
    z = [r for r in plan if r["via"] == "eBay"]
    S.add(sec, "The recoater: a used Zaber, from Israel",
          "The re-coater is a used Zaber X-L-S-M one fifty A, the last unit on eBay, from a business seller in Israel: "
          "$999, plus $199 of expedited shipping and an import fee the listing doesn't state. The plan assumes $120. It "
          "has no encoder, so the control software re-homes it every few layers, and it tops out at 26 millimeters per "
          "second.",
          img("zaber.png", "Its envelope matches the drawn X-LSM150B-E03 (PR 484)"),
          [F("Stage", money(z[0]["cost_now"]) if z else "-", "source"), F("Shipping", "$199, expedited", "source"),
           F("Import fee", "$120 assumed", "estimate"), F("Returns", "30 days, buyer pays", "source"),
           F("Top speed", "26 mm/s (40 used)", "source"), F("Total", money(sum(r['cost_now'] for r in z)), "model")],
          min_s=10, prs=[562, 563])
    pis = sorted([r for r in plan if r["kind"] == "added line" and r["parts_csv_id"] == "B0176"
                  or (r["kind"] == "added line" and c["adds"].get(r["bom_id"], {}).get("replaces") == "B0176")],
                 key=lambda r: r["bom_id"])
    S.add(sec, "The screw piston's bought parts",
          "The piston is built at B Y U: a 12 millimeter ball screw, two rails, a closed-loop NEMA 17 motor, inductive "
          "home and over-travel switches, and a magnetic linear scale. The motor, screw and rails go on the card; the "
          "switches, the Teensy board and the scale through ME Orders. About $350 of parts for a stage that would cost "
          "about $3,000 new.",
          img("piston.png", "Tall Ø40 module on the BYU drive, from below (PR 562's build-modules CAD)"),
          [F("Parts", money(sum(r['cost_now'] for r in pis)), "model"), F("Lines", f"{len(pis)}", "source"),
           F("New X-VSR20A", "$3,025, later", "source"), F("Thrust", "about 294 N usable", "model"),
           F("Screw kit", "arrives about Jan 7", "estimate")], min_s=10, prs=[562])
    S.add(sec, "The piston's lines",
          "Here are the piston's lines, with the stock for the pieces B Y U makes in January.",
          ctable("piston-lines.png", "pr562:build-modules/cad/out/section-y0.png", "all",
                 "Section through the tall module on the BYU drive (PR 562's build-modules CAD)",
                 "The screw piston's bought parts (added lines)", "adds.csv and plan-rows.csv at PR 562",
                 ["Qty", "Item", "Vendor", "Route", "Cost"],
                 [[qty_of(r), short(r["description"].replace("BYU-built piston: ", ""), 50), short(r["vendor"], 20),
                   r["via"], money(r["cost_now"])] for r in pis[:10]], [row_tag(r, c) for r in pis[:10]],
                 [50, 360, 180, 120, 105]),
          [F("Lines", f"{len(pis)}", "source"), F("Total", money(sum(r['cost_now'] for r in pis)), "model")],
          min_s=len(pis[:10]) + 1, prs=[562])
    # ME Orders, vendor by vendor
    me = [r for r in plan if r["via"] == "ME Orders" and r["order_list_id"] not in ("L1", "L3", "L4", "L5b", "G5", "L9")
          and not (r["kind"] == "added line" and c["adds"].get(r["bom_id"], {}).get("replaces") == "B0176")]
    byv = defaultdict(list)
    for r in me:
        byv[r["vendor"]].append(r)
    vt = sorted(byv.items(), key=lambda kv: -sum(r["cost_now"] for r in kv[1]))
    c["me_vendors"] = vt
    S.add(sec, "ME Orders: the vendors",
          f"Through ME Orders, the now list is {len(me)} lines from {len(byv)} vendors, "
          f"{say_money(sum(r['cost_now'] for r in me))}. The biggest orders are AutomationDirect's cabinet, Digi-Key's "
          "safety relay and small parts, and 80/20's extrusion.",
          img("vendors.png"),
          [F("Lines", f"{len(me)}", "model"), F("Vendors", f"{len(byv)}", "model"),
           F("Total", money(sum(r['cost_now'] for r in me)), "model"), F("Placed", "Fri Dec 18", "model")],
          min_s=9, prs=[562])
    pics = {"Solutions Direct (Saginaw)": ("box.png", "The box: a stainless NEMA 4X enclosure"),
            "JLCPCB": ("board.png", "The scan controller board: 5 from JLCPCB"),
            "Newark (Hammond, LAPP, Harwin, TE), McMaster-Carr, Adafruit": ("enclosure.png", "The board's enclosure: a Hammond 1590D"),
            "Cloudray Laser (S&A / TEYU dealer)": ("chiller.png", "The chiller: a TEYU CW-6000DN"),
            "Edmund Optics": ("box.png", "The chamber window: Edmund fused silica"),
            "JMAC Supply": ("o2.png", "The room oxygen monitor: a Macurco OX-6")}
    psay = {"Solutions Direct (Saginaw)": "The box that becomes the build chamber: a 304 stainless NEMA 4X wall-mount "
                                          "enclosure, 16 by 12 by 8 inches, from Solutions Direct. B Y U cuts its holes "
                                          "in January. Returns: thirty days from purchase, unused.",
            "JLCPCB": "The scan controller board: five boards assembled by J L C P C B in Shenzhen, delivered with U P S "
                      "duties and the tariff, an estimate built from live reads. Custom boards can't go back; a fault is "
                      "a complaint with photos within three months.",
            "Newark (Hammond, LAPP, Harwin, TE), McMaster-Carr, Adafruit":
                "The board's enclosure: a Hammond die-cast aluminum box, with a hood, E M C glands and a ground stud. "
                "B Y U cuts its openings and bends the hood.",
            "Cloudray Laser (S&A / TEYU dealer)":
                "The chiller: a Teyu C W six thousand D N, 110 volts, at $999 from Cloudray, plus about $200 of freight, "
                "assumed. The listing says not in stock, consult before buying, and Cloudray takes no thirty-day returns "
                "at $1,000 or more. Its order-list row waits until Cloudray answers in writing.",
            "Edmund Optics": "The chamber window: 100 millimeter fused silica, 5 millimeters thick, from Edmund Optics, "
                             "with the cover slide that takes the spatter. Edmund takes stock returns within thirty days "
                             "of purchase.",
            "JMAC Supply": "The room oxygen monitor: a Macurco O X 6 from J M A C Supply, at $553.50 with free shipping. "
                           "Opening its box ends the return, so it stays sealed until its test."}
    big, small = [], []
    for v, rs in vt:
        if v in pics:
            pic, head = pics[v]
            rs = sorted(rs, key=lambda r: -r["cost_now"])
            ids = sorted({r["order_list_id"] for r in rs if r["order_list_id"]} | {r["parts_csv_id"] for r in rs if r["parts_csv_id"] and not r["parts_csv_id"].startswith("B0")})
            e, l_, cl = onlist_dates(c, ids)
            ret = next((c["ret"][i] for i in ids if i in c["ret"]), None)
            facts = [F("Vendor", short(vshow(v), 30)), F("Cost now", money(sum(r['cost_now'] for r in rs)), "model"),
                     F("Lines", f"{len(rs)}", "source")]
            if e:
                facts.append(F("In hand", f"{dmd(e)} - {dmd(l_)}" + (f" [{dmd(cl)}]" if cl and cl != l_ else ""), "estimate"))
            if ret:
                facts.append(F("Returns", short(ret["window"], 34), "source"))
                facts.append(F("Risk", short(ret["risk"], 30), "source"))
            gap = ""
            if v.startswith("Cloudray"):
                gap = "Not answered yet: Cloudray's US ship date and return terms"
            capn = {"box.png": "The window seats in the box's lid port; no picture of the window itself (base CAD)"} \
                if v == "Edmund Optics" else {}
            S.add(sec, head, psay[v], img(pic, capn.get(pic, "")), facts[:6], gap=gap, min_s=10, prs=[562, 563])
        elif len(rs) >= 3:
            big.append((v, rs))
        else:
            small.extend(rs)
    for v, rs in big:
        rs = sorted(rs, key=lambda r: -r["cost_now"])
        tot = sum(r["cost_now"] for r in rs)
        ids = sorted({r["order_list_id"] for r in rs if r["order_list_id"]})
        e, l_, cl = onlist_dates(c, ids)
        if len(rs) > 10:
            shown = rs[:9]
            rest = rs[9:]
        else:
            shown, rest = rs, []
        cells = [[qty_of(r), short(r["description"], 60), short(r["part_number"], 18) or "-", money(r["cost_now"])] for r in shown]
        tags = [row_tag(r, c) for r in shown]
        if rest:
            cells.append(["", f"… and {len(rest)} more lines", "", money(sum(r['cost_now'] for r in rest))])
            tags.append("model")
        note = VNOTE.get(v, "")
        say = f"{vsay(v)}: {len(rs)} lines, {say_money(tot)}. {note}".strip()
        retn = next((c["ret"][i]["returns"] for i in ids if i in c["ret"] and vsay(v).split()[0].lower() in c["ret"][i]["returns"].lower()), "")
        facts = [F("Route", "ME Orders", "source"), F("Lines", f"{len(rs)}", "source"), F("Order total", money(tot), "model")]
        if e:
            facts.append(F("In hand", f"{dmd(e)} - {dmd(l_)}" + (f" [{dmd(cl)}]" if cl and cl != l_ else ""), "estimate"))
        else:
            facts.append(F("In hand", "no date: not on the order list", "gap"))
        if retn:
            facts.append(F("Returns", short(retn, 40), "source"))
        facts.append(F("Order-list rows", short(" ".join(ids), 30) or "-", "source"))
        vp, vpart, vcap = VPIC.get(v, VPIC_DEFAULT)
        slug = re.sub(r"[^a-z0-9]+", "-", vshow(v).lower()).strip("-")[:24]
        S.add(sec, vshow(v) if len(vshow(v)) <= 48 else short(vshow(v), 48), say,
              ctable(f"v-{slug}.png", vp, vpart, vcap, f"{vshow(v)}: bought now through ME Orders",
                     f"{len(rs)} lines, {money(tot)}; plan-rows.csv at PR 562", ["Qty", "Item", "Part no.", "Cost"],
                     cells, tags, [55, 430, 215, 115]),
              facts[:6], min_s=len(cells) + 1, prs=[562])
    small = sorted(small, key=lambda r: -r["cost_now"])
    stot = sum(r["cost_now"] for r in small)
    nv = len({r["vendor"] for r in small})
    sp, rest = [small[:9], small[9:17]], small[17:]
    pics2 = [("img/electrical/parts-maker.png", "box:0,0.6,0.5,1", "Small parts, from the makers' own CAD (base)"),
             ("img/cad-ft-1.png", "all", "FT-1, the whole machine (base CAD)")]
    for j, ch in enumerate(sp):
        if not ch:
            continue
        vs = []
        for r in ch:
            if vsay(r["vendor"]) not in vs:
                vs.append(vsay(r["vendor"]))
        rows_ = [[short(vshow(r["vendor"]), 22), qty_of(r), short(r["description"], 64), money(r["cost_now"])] for r in ch]
        tg = [row_tag(r, c) for r in ch]
        if j == 1 and rest:
            rows_.append(["", "", f"… and {len(rest)} more lines", money(sum(r['cost_now'] for r in rest))])
            tg.append("model")
        say = (f"Then the small orders: {len(small)} lines from {nv} vendors, one or two lines each, "
               f"{say_money(stot)} together. The biggest are from {join_words(vs[:3])}." if j == 0 else
               f"And the rest, from {join_words(vs[:3])} and others, down to a few dollars a line.")
        S.add(sec, f"Small ME Orders ({j + 1} of 2)", say,
              ctable(f"small-{j + 1}.png", *pics2[j], "One- and two-line orders through ME Orders",
                     f"{len(small)} lines from {nv} vendors, {money(stot)}; plan-rows.csv at PR 562",
                     ["Vendor", "Qty", "Item", "Cost"], rows_, tg, [205, 55, 445, 110]),
              [F("Lines", f"{len(small)}", "source"), F("Vendors", f"{nv}", "model"), F("Cost", money(stot), "model"),
               F("Route", "ME Orders", "source")], min_s=len(rows_) + 1, prs=[562])
    nol = [r for r in plan if r["via"] == ""]
    S.add(sec, "Bought now, but on no order-list row",
          f"{nword(len(nol)).capitalize()} build consumables are in the now total but have no row in the order list: "
          "anti-seize, wipes, threadlocker, Kapton tape, isopropyl alcohol, lens tissue, cutting fluid and a spool of "
          "filament. They need a route.",
          table("Not on the order list (plan-rows.csv)", ["Qty", "Item", "Vendor", "Cost"],
                [[qty_of(r), short(r["description"], 56), short(r["vendor"], 22), money(r["cost_now"])] for r in nol[:10]],
                [row_tag(r, c) for r in nol[:10]]),
          [F("Lines", f"{len(nol)}", "source"), F("Cost", money(sum(r['cost_now'] for r in nol)), "model"),
           F("Route", "none yet", "gap")], gap="No route yet: the build consumables' order", min_s=len(nol[:10]) + 1,
          prs=[562, 517])


# ------------------------------------------------------------------------------------------- what waits
def later_section(S: Story, c: dict):
    sec = "What waits"
    s = c["sum"]
    lt = md_block(c["readme"], "later")
    S.add(sec, "", f"What waits. {say_money(s['later_hardware']).capitalize()} of hardware is bought later, each item on "
          "its own trigger: after first coupons, if E H S asks, if an owned item fails its check, or as an upgrade.",
          {"type": "title", "text": "What waits, and when it is bought", "sub": "The later list, with each item's trigger"})
    S.add(sec, "The later list, by trigger",
          "Here is the later list, each bar one decision, colored by what triggers the purchase. The chilled-water loop, "
          "the new Zaber stages and the PicoScope are the biggest. Most of the monitoring waits for after first coupons.",
          img("later.png"),
          [F("Later", money(s["later_hardware"]), "model"), F("Decisions", f"{len(lt)}", "model"),
           F("Full machine", money(s["full_machine_hardware"]), "model")], min_s=10, prs=[562])
    ltop = sorted(lt, key=lambda r: -num(r["cost later"]))
    shown, rest = ltop[:9], ltop[9:]
    rows_ = [[short(r["decision"], 44), r["rows"], r["cost later"], short(r["when"], 70)] for r in shown]
    if rest:
        rows_.append([f"… and {len(rest)} more decisions", f"{sum(int(num(r['rows'])) for r in rest)}",
                      money(sum(num(r['cost later']) for r in rest)), ""])
    S.add(sec, "Later, and when",
          "The biggest items and their triggers. The loop waits for Facilities to approve the tie-in; the new stages "
          "are upgrades only; the glovebox waits for the next budget. The trace analyzer's sample pump comes at "
          "commissioning, only if the box can't push its own sample.",
          ctable("later-list.png", "img/cad-cooling-skid.png", "all",
                 "The chilled-water loop's skid, the biggest item bought later (base CAD)",
                 "The later list, and when each item is bought", "budget-35k/README.md at PR 562",
                 ["Decision", "Rows", "Cost", "When"], rows_, ["model"] * len(rows_), [245, 60, 115, 395]),
          [F("Decisions", f"{len(lt)}", "source"), F("Later", money(s["later_hardware"]), "model")],
          min_s=len(rows_) + 2, prs=[562])
    S.add(sec, "Owned items, each with a check first",
          f"Four things are taken as already in the lab, each after a check: the Nilfisk vacuum, the room's Class D "
          f"extinguisher, the respirators, and the atomizer's powder storage. And now the bench in C B 154 too. If one "
          f"fails, it is bought: up to {say_money(s['later_if_owned_items_fail_checks'])}. The vacuum alone breaks the cap.",
          clst("owned.png", "img/cad-safety-inside.png", "all", "The room's Class D and the powder cabinet (base CAD)",
               "Owned items: bought only if the check fails", "budget-35k/README.md at PR 562", [
              ("Nilfisk CFM 118EXP: Class II Div 1 Group E, and Nilfisk's OK for AlSi10Mg", "$3,190", "source"),
              ("Class D: the room's Amerex B570 within 75 ft of travel", "$920", "source"),
              ("Powder cabinet: the atomizer's storage", "$665", "source"),
              ("Respirators: operators fit-tested on the lab's masks", "$131", "source"),
              ("Bench in CB 154: free, flat, knock test, 141 x 117 mm opening", "$769", "source"),
              ("If all fail (bench not counted)", money(s["later_if_owned_items_fail_checks"]), "model")]),
          [F("Headroom", money(s["headroom"]), "model"), F("Vacuum if it fails", "$3,190", "source"),
           F("Checked yet", "no", "gap")], gap="Not checked yet: the Nilfisk's nameplate and Nilfisk's written OK for AlSi10Mg",
          min_s=11, prs=[562])
    psc = md_block(c["readme"], "psc")
    S.add(sec, "From PSC stock: the wire to pull",
          "The hookup wire isn't bought. The Project Support Center has spools, so ten wire rows are pulled from stock, "
          "with twenty percent extra.",
          ctable("psc.png", "img/electrical/cabinet.png", "all", "The control cabinet, wired from PSC's spools (base CAD)",
                 "From PSC stock: the wire to pull", "budget-35k/README.md at PR 562", ["Row", "Wire", "In the BOM", "Pull"],
                 [[r["row"], short(r["wire"], 50), r["length in the BOM"], r["pull from PSC (with 20 % extra)"]] for r in psc[:10]],
                 ["model"] * len(psc[:10]), [90, 405, 160, 160]),
          [F("Rows", f"{len(psc)}", "source"), F("Saved", "$893", "model"), F("Extra", "20 %", "source")],
          min_s=len(psc[:10]) + 1, prs=[562])
    byu = c["byu"]
    cols = list(byu[0].keys())
    k_opt, k_bought, k_hours, k_ver = cols[0], next(k for k in cols if "bought" in k), next(k for k in cols if "hour" in k), cols[-1]
    S.add(sec, "BYU-built options",
          "Eight items were checked as B Y U-built. Nothing on the now list changes. Building the glovebox, the "
          "cylinder stand and the lights later takes about $3,500 to $4,000 off the later list, for 17 to 34 hours of "
          "B Y U labor. The beam dump and the machine's sealed box stay bought.",
          ctable("byu-built.png", "img/cad-ft-1.png", "all", "FT-1, the whole machine (base CAD)",
                 "BYU-built options, checked one by one", "byu-built.csv at PR 562", ["Option", "Bought", "Hours", "Verdict"],
                 [[short(r[k_opt], 40), r[k_bought], r[k_hours], short(r[k_ver], 70)] for r in byu[:10]],
                 ["estimate"] * len(byu[:10]), [215, 100, 85, 415]),
          [F("Later saved", f"${s['byu_later_saves'][0]:,.0f}-{s['byu_later_saves'][1]:,.0f}", "estimate"),
           F("Labor", f"{s['byu_later_hours'][0]:.0f}-{s['byu_later_hours'][1]:.0f} h", "estimate")],
          min_s=12, prs=[562])


# ------------------------------------------------------------------------------------------- stock and powder
def stock_section(S: Story, c: dict):
    sec = "Stock and powder"
    st = md_table(c["supply"], "## 6. Stock")
    S.add(sec, "Stock part numbers: Speedy first",
          "In the first version, most of the shop's stock had no part number, and two lists named different vendors. "
          "Pull request 517 settles it: Speedy Metals first, as the bill of materials has it, because the cap counts "
          "those prices. McMaster is the fallback for a size that can't arrive in time.",
          ctable("stock.png", "fab/img/drawings-contact.png", "box:0,0.45,1,0.9",
                 "Drawings of pieces BYU makes from this stock (fab/)", "Stock for the shop's pieces: Speedy Metals first",
                 "supply/README.md §6 at PR 517", ["Piece", "Speedy Metals", "McMaster fallback"],
                 [[r["piece"], short(r["Speedy Metals, cut to length (bom-full row, FT-1)"], 60), short(r["McMaster fallback"], 56)]
                  for r in st[:10]], ["source"] * len(st[:10]), [175, 345, 295]),
          [F("Rows", f"{len(st)}", "source"), F("Speedy ships", "2-3 business days", "source"),
           F("McMaster", "about $130 more", "model")], min_s=len(st[:10]) + 2, prs=[517])
    S.add(sec, "The build powder, on the list now",
          "The build powder was on no list in the first version. Pull request 517 adds it: 10 kilograms of Carpenter "
          "Additive's AlSi10Mg, 20 to 63 microns, from Additive Plus, $830 plus hazmat freight, in two sealed 5 kilogram "
          "containers. It waits on one decision: where E H S lets 22 pounds of aluminum powder be kept. Pull request "
          "562's now total doesn't include it.",
          clst("powder.png", "img/hopper_413_iso_after.png", "all", "Where the powder goes: the hopper (base CAD)",
               "P2: the build powder, on the list now", "supply/README.md §1 at PR 517", [
              ("Carpenter PowderRange AlSi10Mg, 20-63 µm, AMS7018", "10 kg", "source"),
              ("Additive Plus, in stock, ships next business day", "$830", "source"),
              ("Hazmat ground freight (UN 1309 or UN 1396)", "$50-150", "estimate"),
              ("First builds need 400-825 g", "12-25x", "model"),
              ("Order-list group: wait, on EHS's storage answer", "wait", "source"),
              ("In PR 562's now total", "no", "gap")]),
          [F("Amount", "10 kg (22 lb)", "source"), F("Price", "$830", "source"), F("Freight", "$50-150", "estimate"),
           F("PR 517's total", money(c["prsum"][517]["now_total"]) if 517 in c["prsum"] else "-", "model")],
          gap="Open with EHS: where 22 lb of aluminum powder may be stored", min_s=12, prs=[517, 562])


# ------------------------------------------------------------------------------------------- arrivals
def arrival_rows(c: dict) -> list[dict]:
    out = []
    for i, cp in c["cap"].items():
        st = cp["status"]
        o = c["on"].get(i)
        if not o or not st.startswith("buy now"):
            continue
        if not o["in_hand_high"]:
            continue
        out.append({"id": i, "item": o["item"], "state": o["first_needed_state"], "need": o["need_by"],
                    "lo": o["in_hand_low"] or o["in_hand_high"], "hi": o["in_hand_high"],
                    "closed": o["in_hand_if_350eb_closed"], "via": o["via"], "sub": False})
    # substitutes, with PR 563's dates
    last = md_tables(c["ret_md"], "## Incoming-test schedule")[1]
    sub = {"M1d": ("A17: used Zaber (eBay)", "FT-1"), "A30 (JLC boards)": ("A30: scan controller boards", "S1"),
           "Xometry": ("Xometry pieces and the T3 block", "FT-0")}
    for r in last:
        if r["part"] in sub:
            d = drange(r["in hand"])
            if not d:
                continue
            name, stt = sub[r["part"]]
            need = next((o["need_by"] for o in c["on"].values() if o["first_needed_state"] == stt and o["need_by"]), "")
            if r["part"] == "M1d":
                need = c["on"]["M1d"]["need_by"]
            out.append({"id": r["part"].split()[0], "item": name, "state": stt, "need": need, "lo": d[0].isoformat(),
                        "hi": d[1].isoformat(), "closed": "", "via": "", "sub": True})
    return out


def arrivals_section(S: Story, c: dict):
    sec = "When the boxes land"
    rows = arrival_rows(c)
    c["arr"] = rows
    late = [r for r in rows if r["need"] and r["hi"] > r["need"]]
    S.add(sec, "", "When the boxes land. Nothing has been ordered in these files, so the dates are a mock: each row "
          "approved on Thursday, December 17, then B Y U's lag, then the seller's own lead time.",
          {"type": "title", "text": "When the boxes land", "sub": "Mock arrivals: approved Thu Dec 17, with BYU's lag and each seller's lead"})
    S.add(sec, "What lands when",
          f"Each bar is one order-list row bought now, from the early to the late end of its lead, grouped by the state "
          f"that first needs it. The white tick is the day that state needs it. {len(late)} rows, in amber, can land "
          "late. The hollow dots are where a row would land if 350 E B takes nothing in until January 4.",
          img("arrivals.png", full=True),
          [], min_s=14, prs=[562, 563])
    S.beats[-1]["facts"] = []

    def lrow(r):
        return [r["id"], short(r["item"], 40), f"{r['state']}, {dmd(r['need'])}" if r["need"] else r["state"],
                f"{dmd(r['lo'])} - {dmd(r['hi'])}", dmd(r["closed"]) if r["closed"] else "-"]
    order = ["S1", "S2", "FT-0", "FT-1"]
    lt = sorted(late, key=lambda r: (order.index(r["state"]) if r["state"] in order else 9, r["hi"], r["id"]))
    rows_ = [lrow(r) for r in lt[:9]]
    if len(lt) > 9:
        rows_.append(["", f"… and {len(lt) - 9} more rows", "", "", ""])
    S.add(sec, "Rows that can land late",
          "The late rows for S1 are the frame: 80/20's cut lengths and the plates, which ship in up to ten business "
          "days, and the laser, by freight. The shop's first frame session is planned around them. After S1 come the "
          "substitutes, whose dates come from their listings: the used Zaber about December 29 to 30, and Xometry's "
          "pieces January 4 to 5.",
          table("Late for the state that needs them (order-now.csv; PR 563)", ["Row", "Item", "Needed", "In hand", "If closed"],
                rows_, ["estimate"] * len(rows_)),
          [F("Late rows", f"{len(late)} of {len(rows)}", "estimate"), F("Approved", "Thu Dec 17", "estimate"),
           F("Dates", "lead's high end, mock", "estimate")], min_s=len(rows_) + 2, prs=[562, 563])
    moved = [r for r in rows if r["closed"] and r["closed"] != r["hi"] and r["closed"] > r["hi"]]
    S.add(sec, "If 350 EB is closed over the break",
          f"If the mail room takes nothing in from December 19 to January 3, {len(moved)} of the {len(rows)} rows move, "
          "most to Monday, January 4. That costs little, because the assembly steps wait for the frame and the "
          "approvals anyway. It does cost return-window days on the used parts: eBay counts thirty days from its "
          "estimated delivery, not from when the box reaches the lab.",
          img("closed.png"),
          [F("Rows that move", f"{len(moved)}", "model"), F("To", "Mon Jan 4", "model"),
           F("eBay window", "from its estimate", "source"), F("Ask", "the ME office, Dec 17", "source")],
          gap="Open with the ME office: does 350 EB take in packages Dec 21-23 and 28-30?", min_s=11, prs=[562, 563])
    hol = md_table(c["om"], "## 8. Holiday")
    S.add(sec, "Holiday closures and cut-offs",
          "The days that are both B Y U workdays and carrier delivery days are December 17 and 18, 21 to 23, 28 to 30, "
          "and January 4 to 6. Zaber warns its lead times may run long until January 4, and SendCutSend's cut-off is "
          "noon Pacific.",
          table("Closures and cut-offs, read Dec 16 (order-now.md §8)", ["Who", "Closed", "Cut-offs"],
                [[short(x["who"], 22), short(x["closed"], 44), short(x["cut-offs and lead times (as the page says)"], 64)]
                 for x in hol][:10], ["source"] * min(10, len(hol))),
          [F("BYU closed", "Dec 24-25, Dec 31-Jan 1, Jan 18", "source"),
           F("Delivery days", "Dec 17-18, 21-23, 28-30, Jan 4-6", "source"),
           F("Not readable", "FedEx, Thorlabs, Digi-Key, McMaster", "gap")], min_s=11, prs=[562])
    cp = md_table(c["bp"], "## Critical path")
    S.add(sec, "The critical path: parts and approvals",
          "The break plan's answer is the same as before: the shop isn't the critical path; approvals are. The laser "
          "safety officer, Facilities' circuit, E H S's review and now the office's queue are outside the team's "
          "control. First tracks come about January 14. First coupons come about February 4 in the break plan, but "
          "about January 26 to 27 in pull requests 562 and 556, which drop the new Zaber stages' purchase order.",
          table("Critical path (break-plan.md)", ["Step", "Earliest", "Waits on"],
                [[short(x["Step"], 40), short(x["Earliest"], 28), short(x["Waits on"], 70)] for x in cp][:10],
                ["estimate"] * min(10, len(cp))),
          [F("First tracks", "about Thu Jan 14", "estimate"), F("Coupons (break plan)", "about Thu Feb 4", "estimate"),
           F("Coupons (PRs 562, 556)", "about Jan 26-27", "estimate"), F("Shortest path", "14 working days", "estimate")],
          gap="Not answered yet: the LSO's registration, EHS's review, the office's break hours", min_s=14,
          prs=[561, 562])


# ------------------------------------------------------------------------------------------- receiving
def receiving_section(S: Story, c: dict):
    sec = "Receiving"
    rv, sp = c["recv"], c["supply"]
    S.add(sec, "", "Receiving. Every box is met, opened, counted, checked, logged and shelved the day it lands. A draft "
          "procedure now covers it, and it is waiting for review by E H S and the laser safety officer.",
          {"type": "title", "text": "Receiving: every box, the day it lands", "sub": "P-01, a draft for EHS and the LSO (open PR 505); the address and storage plan (open PR 517)"})
    addr = md_table(sp, "## 8. The receiving address")
    S.add(sec, "Where each kind of box is addressed",
          "Most parcels are addressed to the Mechanical Engineering department at 350 Engineering Building, attention "
          "the person who ordered, for C B 154. Freight over seventy pounds goes to the E L L B freight dock. The gas "
          "supplier brings the argon cylinder straight to C B 154. And the powder waits until E H S says where a hazmat "
          "parcel may come in.",
          table("The receiving address (supply/README.md §8, PR 517)", ["What", "Ship to", "Then"],
                [[short(r["what"], 40), short(r["ship to"], 60), short(r["then"], 48)] for r in addr], ["source"] * len(addr)),
          [F("Parcels", "350 EB, Attn: the orderer", "source"), F("Freight", "ELLB dock", "source"),
           F("Mail Services", "Mon-Fri 8:15-5:15", "source"), F("ELLB ZIP", "not in the repo", "gap")],
          min_s=12, prs=[517])
    S.add(sec, "Before the first box",
          "Before the first box, set up a receiving shelf in C B 154 with bins labeled by parts list i d, and open the "
          "receiving log, one row per order line. Have a box cutter, calipers, a phone camera, tape and a marker, "
          "gloves and lens tissue for optics, and an E S D mat and wrist strap for boards.",
          lst("P-01 §3 (procedures/01-receiving.md, PR 505)", [
              ("Receiving shelf in CB 154: bins by parts.csv id", "", ""),
              ("Receiving log: one row per order line", "", ""),
              ("Box cutter with a retracting blade", "", ""),
              ("Calipers 0-150 mm, 0.01 mm", "", "source"),
              ("Phone camera; masking tape and a marker", "", ""),
              ("Nitrile gloves and lens tissue for optics", "", ""),
              ("ESD mat and wrist strap for boards; zip bags", "", "")]),
          [F("Who", "the receiving lead (Audrey)", "source"), F("Set up", "Mon Dec 21", "source"),
           F("Log", "forms/receiving-log.csv", "source")], min_s=10, prs=[505])
    S.add(sec, "Every box: meet it, open it, count it",
          "For freight, walk round the crate before signing, and write any damage on the delivery receipt. Photograph "
          "the label, start the point-of-view video, and lift anything over about 50 pounds with two people. Open along "
          "the tape with the blade shallow. Count every line against the packing slip and the order: a different part "
          "number is a wrong part, even if it looks the same.",
          clip("box", "v4 chapter 1: a box opened (mock)"),
          [F("1", "freight: damage on the receipt first", "source"), F("2", "photo, POV video; 2 people over 50 lb", "estimate"),
           F("3", "open along the tape", "source"), F("4", "count vs slip and order", "source"),
           F("Fasteners", "stay in their bags", "source")], min_s=12, prs=[505])
    S.add(sec, "Every box: damage, log, shelve, tell",
          "Look for dents, bent pins, cracks and chipped glass, and photograph any damage with the label. Log one row "
          "per line. Label each part with its i d and put it in its bin. The same day, tell whoever ordered it about a "
          "shortage, a wrong part or damage. And write each part's last return day in the log: windows don't all start "
          "at delivery.",
          lst("P-01 §4, steps 5-9 (PR 505)", [
              ("5. Damage: dents, bent pins, cracks, chipped glass; photo", "", ""),
              ("6. Log: date, vendor, order, tracking, id, qty, photos", "", ""),
              ("7. Label with the parts.csv id; into its bin", "", ""),
              ("8. Same day: tell the orderer of any problem", "same day", "source"),
              ("9. Write the return-by date from returns.csv", "", "source"),
              ("   eBay: 30 days from its estimated delivery", "30 days", "source"),
              ("   Edmund window: 30 days from purchase", "30 days", "source"),
              ("   SendCutSend: problems within 10 days", "10 days", "source"),
              ("   S4, room O2 monitor: stays sealed until its test", "", "source")]),
          [F("Keep", "all packing until settled", "source"), F("Claims", "the orderer", "source")], min_s=12, prs=[505, 563])
    bp545 = c["bp545"]
    jac = "Jacob, in person Dec 17-22" if "in person Dec 17-22" in bp545 else "Jacob"
    S.add(sec, "Who receives, and when",
          "The break plan gives receiving to Audrey: a receiving checklist from home on December 19 and 20, the room set "
          "up on the 21st, then receiving on every working day to January 4. Josh takes the laser's check-in on "
          "December 30. Pull request 545 adds Jacob in person until December 22; he receives the shop session's stock "
          "on December 18.",
          table("Receiving days (break-plan.md; PR 545)", ["Day", "Who", "What"],
                [["Dec 19-20", "Audrey (remote)", "receiving checklist: what to measure on each piece"],
                 ["Mon Dec 21", "Audrey", "CB 154 prep; receiving shelf and bins"],
                 ["Dec 21-23", "Audrey", "receiving; open every box the day it lands"],
                 ["Fri Dec 18", jac + " (PR 545)", "101 CTB's stock and tooling, if the session is on"],
                 ["Dec 28-30", "Audrey; Josh Dec 30", "receiving; the laser check-in (Dec 30)"],
                 ["Mon Jan 4", "Audrey", "receiving; anything held over the break"],
                 ["Tue Jan 5", "Josh", "receiving"]],
                ["source"] * 7),
          [F("Receiving lead", "Audrey", "source"), F("Laser check-in", "Josh, Wed Dec 30", "source"),
           F("Jacob", "in person to Dec 22", "source")], min_s=11, prs=[545])
    ms = md_table(rv, "### 5.2 Measure on arrival")
    rows_ = [[short(r["Line"], 14), short(r["What"], 50), short(r["Measure"], 76)] for r in ms[:9]]
    if len(ms) > 9:
        rows_.append(["", f"… and {len(ms) - 9} more parts", ""])
    S.add(sec, "Measure on arrival",
          "Some parts were drawn from photos or estimates, because their makers publish no drawing. Each is measured "
          "when it arrives, before anything is cut to fit it. The laser's collimator comes first: its mount's bore is "
          "cut to it. Then the scan controller's Hammond box, the used Zaber's envelope and holes, and the piston's "
          "bought parts, before its base plate and carrier are made in January.",
          ctable("measure.png", "img/lo-collimator.png", "right",
                 "The laser's collimator: measured first, since its mount's bore is cut to it (base CAD)",
                 "Measure on arrival: parts drawn from photos", "P-01 §5.2 at PR 505", ["Line", "What", "Measure"],
                 rows_, ["source"] * len(rows_), [110, 300, 405]),
          [F("Parts", f"{len(ms)}", "source"), F("Then", "the owner redraws it", "source"),
           F("Tool", "calipers", "source")], min_s=len(rows_) + 2, prs=[505])
    for key, head, say in (("L1", "The laser's crate", "The laser comes by freight in a hundred-pound crate. Inspect the "
                            "crate at the dock before signing. Then the label, the warranty seals, a dry water circuit, "
                            "and, unpowered, the interlock pins against the manual. It stays crated until S1's bench is up, "
                            "and unpowered until the laser safety officer registers it."),
                           ("L3", "The scan head's box", "The scan head: photograph the label, look into the aperture "
                            "with a flashlight for burns or chips, and listen for loose parts. Cap the aperture; never "
                            "touch the mirrors."),
                           ("E1", "The stainless box", "The stainless box that becomes the chamber: check the door, the "
                            "latches and the walls before any hole is cut. Its seller takes it back only unused."),
                           ("E4", "The 80/20 lengths", "The 80/20 lengths: check every one against the cut list the day "
                            "they land. Cut lengths can't be returned, and shipping damage has to be reported within "
                            "fifteen days.")):
        facts = {"L1": [F("Crate", "about 100 lb", "source"), F("Before signing", "damage on the receipt", "source"),
                        F("Power", "not before the LSO", "source"), F("Window", "30 days from delivery", "source")],
                 "L3": [F("Aperture", "25 mm", "source"), F("Correction table", "with the head?", "gap"),
                        F("Window", "closes Jan 17-22", "source")],
                 "E1": [F("Box", "16 x 12 x 8 in, 304", "source"), F("Returns", "30 days, unused", "source"),
                        F("Cut", "Jan 6, on the VF-4", "source")],
                 "E4": [F("Returns", "cut lengths: none", "source"), F("Damage", "within 15 days", "source"),
                        F("Ends", "tapped in the shop", "source")]}[key]
        S.add(sec, head, say, clip(key, "v4 chapter 1 (mock arrival)"), facts, min_s=10, prs=[505, 563])
    stg = md_table(sp, "### 9.4 The rest")
    S.add(sec, "The storage plan",
          "Where each kind of part waits. Powder, sealed, in the atomizer's powder storage. Cylinders upright on the "
          "wall bracket, strapped twice. Optics in a closed cabinet or a sealed tub with desiccant, away from the "
          "powder. Stock and gauges in the shop. Electronics in their bags; used one-offs in their boxes until tested.",
          table("Storage (supply/README.md §9, PR 517)", ["What", "Where", "How"],
                [["powder (P2)", "CB 154, the atomizer's storage", "sealed; opened only in the glove bag"],
                 ["argon cylinders", "CB 154, S22's wall bracket", "strapped at 1/3 and 2/3 height"],
                 ["optics", "CB 154, closed cabinet or tub", "desiccant; away from the powder"]] +
                [[short(r["what"], 30), short(r["where"], 34), short(r["how"], 50)] for r in stg[:6]],
                ["estimate"] * (3 + len(stg[:6]))),
          [F("Rooms", "117 EB, CB 154", "source"), F("Places", "not agreed yet", "estimate")], min_s=11, prs=[517])
    S.add(sec, "Cylinders: a hazardous receipt",
          "Cylinders are hazardous receipts. The bracket is anchored, and a trained person meets the supplier, before "
          "one is accepted. Check the label, the cap and the test date. Move it only on a cart, and strap it to the wall "
          "at once, twice. The inert-gas booth takes at most two cylinders, not manifolded, so FT-1's one cylinder is a "
          "third in the room, pending E H S.",
          clst("cylinders.png", "img/gas-vacuum/before-after-supply-ft-1.png", "right",
               "The argon supply: cylinder, regulator and wall bracket (base CAD)", "Cylinders: a hazardous receipt",
               "P-01 §6.1 at PR 505", [
              ("0. Bracket anchored; a trained person meets the delivery", "", ""),
              ("1. Label, valve cap, test-date stamp; refuse if not", "", ""),
              ("2. Cylinder cart only, capped", "", ""),
              ("3. Strapped twice, at 1/3 and 2/3 height", "2 straps", "source"),
              ("4. Serial number in the receiving log", "", ""),
              ("Booth rule: at most two, not manifolded", "2", "source"),
              ("FT-1's cylinder: a third in CB 154", "pending EHS", "gap")]),
          [F("Now", "1 cylinder, size 300", "source"), F("T3 header", "later", "source")],
          gap="Open with EHS: where FT-1's cylinder stands, as a third in the room", min_s=12, prs=[505, 517, 562])


# ------------------------------------------------------------------------------------------- incoming tests
def tests_section(S: Story, c: dict):
    sec = "Incoming tests"
    rm = c["ret_md"]
    S.add(sec, "", "Incoming tests. Every critical part gets a short test that ends in pass or fail, inside its return "
          "window. Each is filmed, and labels and serial numbers are photographed: on a failure, that is the evidence "
          "for a not-as-described return.",
          {"type": "title", "text": "Incoming tests, inside each return window", "sub": "Return terms, who pays to send it back, and the test (open PR 563)"})
    S.add(sec, "Return windows against the tests",
          "Each row is a critical part: when it lands, when its window closes, and when its test is planned. The scan "
          "head's window closes first, about January 17 to 22. The laser's runs to early February, but its full test "
          "needs the laser safety officer, the circuit and the chiller. The chiller has no date at all.",
          img("windows.png", full=True), [], min_s=14, prs=[563])
    crit = md_table(rm, "## The table: critical parts")
    rows = []
    for r in crit[:10]:
        rows.append([short(r["part"].split(" ")[0], 10), short(r["window"], 40), short(r["who pays return shipping"], 26),
                     short(r["return shipping (est.)"], 26), short(r["risk"], 14)])
    S.add(sec, "Who pays to send it back",
          "On eBay, a part that fails is not as described, and the seller pays. A change of mind is the buyer's: about "
          "$90 to $300 to send the Zaber back to Israel, and the import fee is lost. The laser's return, by freight, would "
          "cost $300 to $600 each way in OCO's own store, which is why it is bought on eBay.",
          table("Critical parts (returns.md, PR 563)", ["Part", "Window", "Who pays", "Return ship.", "Risk"],
                rows, ["source"] * len(rows)),
          [F("High risk", "L1, L10, M1d", "source"), F("eBay", "Money Back Guarantee", "source"),
           F("Ask each seller", "45 days", "source")], min_s=12, prs=[563])
    tl1 = [("1. Unbox, no power: crate at the dock, label, fiber, collimator, dry water circuit", "Dec 30, Josh", "source"),
           ("2. Interlock pins, unpowered: continuity against the manual", "10 min", "source"),
           ("3. Power on, no emission: alarms, hours, guide beam, interlock status", "once 220 V", "source"),
           ("4. Low power into the dump: 10, 25, 50 % for a minute each", "~Jan 13, with the LSO", "source")]
    S.add(sec, "The laser: four steps, 30 days",
          "The laser's test has four steps. Unbox it with no power, and check the pins with a meter. Power it on with "
          "emission disabled once a 220 volt outlet exists, and read its alarms and hours. Then, only after the laser "
          "safety officer's sign-off, fire it into the dump at ten, twenty-five and fifty percent. Its window closes "
          "January 27 to February 4. Ask OCO in writing to start the thirty days at first power-on.",
          img("laser.png"),
          [F("Window", "Jan 27 - Feb 4", "source"), F("Steps 1-2", "Wed Dec 30, Josh", "source"),
           F("Step 3", "once 220 V exists", "source"), F("Step 4", "about Jan 13, with the LSO", "estimate"),
           F("Risk", "high", "source")],
          gap="At risk: emission inside 30 days needs the LSO, the 208 V circuit, the chiller and the dump", min_s=13,
          prs=[563, 505])
    S.add(sec, "The laser test, step by step",
          "Here are the laser's steps with their pass marks. Each ends in pass or fail, and the crate and packing stay "
          "until it has passed.",
          clst("laser-steps.png", "img/lo-laser.png", "right", "The YLR-400's chassis (base CAD)",
               "The laser test, step by step", "T-L1 in shop/returns.md at PR 563",
               tl1 + [("Pass, step 3: no fault but 'interlock open'; guide beam seen", "", ""),
                      ("Pass, step 4: no alarms; dump's rise about right", "", "")]),
          [F("Facilities", "adding the 208 V circuit", "source"), F("Keep", "the crate, until it passes", "source")],
          min_s=12, prs=[563])
    S.add(sec, "Scan head and RTC4, as a pair",
          "The scan head and the R T C four card are tested together, in a borrowed Windows tower, since the plan buys "
          "no P C now. Install the card and its driver, toggle its laser outputs, drive the head through a square with "
          "a flashlight in the aperture, and record the card's frames as the reference the new board must match. The "
          "P C and SCANLAB's software have to be lined up by December 23.",
          img("pc.png", "The Windows PC (C1) is later: borrow one for the test"),
          [F("When", "Tue Dec 29, Josh", "source"), F("Time", "about 2.5 h", "source"),
           F("Head window", "closes Jan 17-22", "source"), F("Card window", "closes Jan 20-29", "source"),
           F("Keep or return card", "decide Fri Jan 15", "source")],
          gap="Not lined up yet: a borrowed Windows PC and SCANLAB's RTC4 software (by Dec 23)", min_s=13, prs=[563, 556])
    S.add(sec, "The used Zaber recoater",
          "The used Zaber is tested the day it lands if the lab has a 24 to 48 volt supply, or January 5 with its own. "
          "Detect it in Zaber Launcher, home it, move it end to end, then check it repeats to two hundredths of a "
          "millimeter on a dial indicator. The carrier collects the import fee before delivery, so whoever receives over "
          "the break needs the tracking number and a way to pay.",
          img("zaber.png"),
          [F("In hand", "about Dec 29-30", "source"), F("Window", "closes about Jan 28-29", "source"),
           F("Test", "Tue Jan 5 (Chris, Josh)", "source"), F("Pass", "repeats within 0.02 mm", "source"),
           F("Travel", "152.4 mm", "source"), F("Risk", "high", "source")], min_s=12, prs=[563])
    S.add(sec, "The chiller: no returns, a warranty",
          "The chiller is the unknown. Cloudray offers no thirty-day return at $1,000 or more, and stock may ship from "
          "China. Its test, the day it lands: fill it with distilled water, loop the outlet to the return, set 22 degrees "
          "Celsius, and watch it hold within half a degree for thirty minutes. Don't order it until Cloudray answers in "
          "writing.",
          img("chiller.png"),
          [F("Returns", "none at $1,000 or more", "source"), F("Warranty", "24 months (Cloudray)", "source"),
           F("Pass", "22 ± 0.5 °C for 30 min", "source"), F("Ship date", "unknown", "gap"), F("Risk", "high", "source")],
          gap="Not answered yet: Cloudray's US ship date and return terms", min_s=12, prs=[563, 561])
    S.add(sec, "The lens, the window, the analyzer",
          "The lens and the window are checked the day they land: the label, the size, and both faces under a grazing "
          "flashlight. The window stays in its box until its seat is ready, so it can still go back. The trace analyzer "
          "reads room air, then argon from the lab's cylinder on January 7.",
          img("lens.png"),
          [F("Lens", "seller pays returns", "source"), F("Window", "30 days from purchase", "source"),
           F("Analyzer", "air, then argon Jan 7", "source"), F("Risk", "low", "source")], min_s=11, prs=[563])
    S.add(sec, "Two open PRs disagree on the analyzer",
          "Here two open pull requests disagree. The returns plan reads room air on the analyzer's top range. The "
          "receiving draft says not to put its trace cell on room air until the manual says it may: a trace cell is made "
          "for parts per million. The manual hasn't been read. Settle it before the analyzer lands.",
          clst("analyzer-disagree.png", "img/gas-vacuum/parts-2.png", "tile:2,0,4",
               "The trace analyzer, an Alpha Omega Series 3000 (base CAD)", "Two open PRs disagree on the analyzer",
               "T-G5 in returns.md (PR 563) against P-01 §5.1 (PR 505)", [
              ("PR 563: air on the top range, 20.9 ± 0.5 %, then argon", "20.9 %", "source"),
              ("PR 505: don't put the cell on room air until the manual allows", "", "source"),
              ("config.py sets the range to", "10,000 ppm", "source"),
              ("The analyzer's manual", "not read", "gap")]),
          [F("Window", "closes Jan 20-27", "source"), F("Argon test", "Thu Jan 7", "source")],
          gap="Not read yet: the analyzer's manual, on air exposure", min_s=12, prs=[563, 505])
    S.add(sec, "The board: no returns, a complaint",
          "The scan controller boards can't go back. J L C P C B takes a complaint with photos within three months. So "
          "photograph the box before opening it, then both sides of each board. Inspect under a loupe, power one from a "
          "bench supply limited to a quarter amp, check the five and three point three volt rails, and flash a test "
          "build. Two good boards pass.",
          img("board.png"),
          [F("Lands", "about Dec 30 - Jan 5", "source"), F("Complaint", "within 3 months", "source"),
           F("Draw", "0.1-0.16 A at 24 V", "model"), F("Rails", "5.0 and 3.3 V ± 5 %", "source"),
           F("Pass", "2 of 5 boards", "source"), F("Bench gate", "Tue Jan 12", "source")], min_s=12, prs=[563])
    S.add(sec, "The room oxygen monitor stays sealed",
          "The room oxygen monitor goes back only unopened, so it stays sealed until January 7. Then power it from 24 "
          "volts, read room air, and let a little argon into a bag over its sensor. It passes if it reads 20.9 percent "
          "in air, falls in argon, and trips its alarm relay at 19.5.",
          img("o2.png"),
          [F("Returns", "90 days, unopened only", "source"), F("Test", "Thu Jan 7, Audrey", "source"),
           F("Air", "20.9 ± 0.5 %", "source"), F("Alarm", "19.5 %", "source"), F("Warranty", "2 years (Macurco)", "source")],
          min_s=11, prs=[563])
    S.add(sec, "Made-to-order pieces: report fast",
          "The made-to-order pieces are measured against their drawings the day they land. SendCutSend wants problems "
          "within ten days, so its machined frame pieces, landing December 22 to 23, are checked on December 23. OSH Cut "
          "allows thirty business days, and Xometry 180 days, though a remake from overseas would miss FT-1.",
          repo_img("desktop-lpbf/fast-track/quotes/screenshots/oshcut_cart_MK-12.png", "An OSH Cut quote in the repo (quotes/screenshots)"),
          [F("SendCutSend", "10 days", "source"), F("OSH Cut", "30 business days", "source"),
           F("Xometry", "180 days", "source"), F("Check", "Wed Dec 23, Josh", "source")], min_s=11, prs=[563])
    fin = [("TRC: ±15 V and 48 V supplies, HRP-600 (L6, C5, H2b)", "final sale", "source"),
           ("PartsSource: non-sparking tools, lines under $250", "final sale", "source"),
           ("Global Industrial: refunds as store credit only", "credit", "source"),
           ("80/20, Speedy Metals, MSC: cut lengths", "no returns", "source"),
           ("LulzBot heaters: not once installed; check resistance", "30 days", "source"),
           ("RS (the IDEC box): written rejection", "10 days", "source"),
           ("Thorlabs: only with its written consent", "", "source")]
    S.add(sec, "Final sale, or close to it",
          "Some sellers take nothing back from end users, or only as credit. Each of these is checked the day it lands: "
          "power up the supplies, look over the tools, and check the cut lengths and the heaters' resistance before "
          "anything is fitted.",
          clst("final-sale.png", "img/electrical/parts-maker.png", "box:0,0,0.62,0.26",
               "Mean Well supplies and other cabinet parts (makers' CAD, base)", "Final sale, or close to it",
               "returns.md at PR 563: 'At checkout' and the rest by seller", fin),
          [F("Rule", "check the day it lands", "source"), F("Digi-Key", "none flagged non-returnable", "source")],
          min_s=11, prs=[563])
    sched = md_tables(rm, "## Incoming-test schedule")[0]
    S.add(sec, "The incoming-test schedule",
          "Here is the schedule. Open every box the day it lands. The scan head and the card are tested as a pair on "
          "December 29, the laser checked in on December 30, the Zaber on January 5, the analyzer and the room monitor "
          "on January 7. On January 15, Sterling decides whether the R T C four card goes back.",
          table("Incoming-test schedule (returns.md, PR 563)", ["Day", "Who", "Tests"],
                [[short(r["day"], 18), short(r["who"], 22), short(r["tests"], 80)] for r in sched[:10]],
                ["estimate"] * len(sched[:10])),
          [F("Days", f"{len(sched)}", "source"), F("If 350 EB closed", "most move to Jan 4-5", "source")],
          min_s=12, prs=[563])
    S.add(sec, "Messages to send before paying",
          "Before paying, send these, so the answers are in writing. Ask OCO to start the laser's thirty days at first "
          "power-on, to send a video of it booting, and to drain the water for winter freight. Ask each eBay seller for "
          "forty-five days. Ask Cloudray for a ship date and return terms, SCANLAB for the card's software, and C A E D M "
          "for a P C to borrow.",
          clst("messages.png", "sourcing/img/2026-12-11-laser-1-oco-m6860.png", "all",
               "OCO's eBay listing for the laser, read Dec 11 (sourcing/)", "Messages to send before paying",
               "returns.md at PR 563", [
              ("OCO (L1): 30 days from power-up, or 60; pre-ship video; drain", "", ""),
              ("Each eBay seller (L3, L4, L5b, G5, M1d): 45 days", "45 days", "source"),
              ("Cloudray (L10): US ship date, US returns, freight", "", ""),
              ("SCANLAB (L3, L5b): the RTC4 software for Windows", "", ""),
              ("CAEDM or a lab: a Windows tower for Tue Dec 29", "by Dec 23", "source")]),
          [F("Sent", "none recorded", "gap"), F("From", "the buying account", "source")],
          gap="Not recorded yet: which messages were sent, and the answers", min_s=12, prs=[563])


# ------------------------------------------------------------------------------------------- risks
def risks_section(S: Story, c: dict):
    sec = "Risks"
    s, sb = c["sum"], c["sum_base"]
    m = re.search(r"puts the now total about \$[\d,]+\s+over\s*\(\$([\d,]+)\)", c["readme"])
    over = num(m.group(1)) if m else None
    m2 = re.search(r"still leaves about \$[\d,]+\s+over\s*\(\$([\d,]+)\)", c["readme"])
    over2 = num(m2.group(1)) if m2 else None
    c["nilfisk"] = (over, over2)
    S.add(sec, "The Nilfisk check decides the cap",
          f"The assumptions audit ranks the thin headroom among its top risks. If the lab's Nilfisk vacuum fails its "
          f"check, buying a listed one costs about $3,000, and the plan is about ${r500(over or 0):,} over the cap. Even with "
          f"only the shallow 40 millimeter module, it is still about ${r500(over2 or 0):,} over. So read the Nilfisk's "
          "nameplate, and get Nilfisk's written approval for the alloy, before ordering.",
          img("nilfisk.png"),
          [F("Vacuum", "$3,190", "source"), F("Over, all modules", money(over or 0), "model"),
           F("Over, shallow Ø40 only", money(over2 or 0), "model"), F("Headroom", money(s["headroom"]), "model")],
          gap="Not checked yet: the Nilfisk's nameplate and Nilfisk's written OK for AlSi10Mg", min_s=12, prs=[561, 562])
    S.add(sec, "The chiller: price, pressure and current",
          "The chiller carries three risks. The $999 on Cloudray's page is the default 220 volt variant's price, and "
          "the D N's wasn't confirmed, nor the freight. Its pump can reach 5.2 bar near shut-off, against the laser's "
          "3.5 bar limit, and the relief valve moved to later with the loop. And it can draw up to 17.4 amps, against "
          "16 amps continuous on a 20 amp circuit. A gauge and a clamp meter on day zero settle both.",
          clst("chiller-risk.png", str(ASSETS / "chiller.png"), "box:0,0.08,0.66,1",
               "The chiller's box, to scale (sizes from returns.md, PR 563)", "The chiller: price, pressure and current",
               "Assumptions audit, top risk 3 (PR 561)", [
              ("Price shown: the default 220 V variant's", "$999", "source"),
              ("DN variant's price and the freight", "not confirmed", "gap"),
              ("Pump near shut-off", "up to 5.2 bar", "source"),
              ("IPG's limit at the laser", "3.5 bar", "source"),
              ("Nameplate current, max", "17.4 A", "source"),
              ("Continuous on a 20 A circuit", "16 A", "model"),
              ("Day-0 check: a $10-35 gauge, a clamp meter", "", "estimate")]),
          [F("Flips if", "under 3.2 bar, 16 A or less", "source"), F("Freight", "$200 assumed", "estimate")],
          gap="Not confirmed yet: the CW-6000DN's price, freight, pump pressure and nameplate current", min_s=13, prs=[561, 563])
    S.add(sec, "The PC fallback and the card's price",
          "The Windows P C waits on the scan controller board's January 12 bench gate. If the board misses it, the "
          "fallback is a refurbished OptiPlex at $415, or C A E D M's P C at no cost. The R T C four card now lists at "
          "$340 with free shipping, against the $409 the plan carries, which frees about $70.",
          img("pc.png", "The Windows PC (C1), later: only if the board misses Jan 12"),
          [F("Bench gate", "Tue Jan 12", "source"), F("OptiPlex", "$414.99", "source"), F("CAEDM's PC", "$0", "source"),
           F("RTC4 now", "$340, free shipping", "source"), F("Plan carries", "$408.80", "model")], min_s=11, prs=[561, 562])
    S.add(sec, "Open items against the headroom",
          f"Several open items each cost more than the merged plan's ${sb['headroom']:,.0f} of headroom. Pull request "
          f"562's ${s['headroom']:,.0f} covers some of them, but not the vacuum.",
          table("Open costs (assumptions audit, top risk 6; PR 561)", ["Open item", "Cost if it lands"],
                [["Nilfisk fails: a listed vacuum", "$3,190"], ["Board misses Jan 12: a Windows PC", "$414.99 or $0"],
                 ["Performance level d relays", "$143-286"], ["Chiller path's relief valve and gauge", "$125-160"],
                 ["Chiller freight (assumed in the plan)", "$200"], ["V-coated cover slide in place of uncoated", "$200-400"],
                 ["Base headroom", money(sb["headroom"], cents=True)], ["PR 562 headroom", money(s["headroom"], cents=True)]],
                ["source", "source", "source", "source", "estimate", "estimate", "model", "model"]),
          [F("Base", money(sb["headroom"]), "model"), F("PR 562", money(s["headroom"]), "model")], min_s=12, prs=[561, 562])
    S.add(sec, "Prices read again on Dec 17",
          "The audit re-read the big used listings late on December 17. The laser and the lens match the plan. The card "
          "is cheaper. The chiller's variant price isn't confirmed. The scan head and the Zaber couldn't be read: eBay "
          "returned an error page and a bot check.",
          ctable("prices.png", "img/electrical/rtc4-slot-clip.png", "all",
                 "The RTC4 card: $340 on its listing now, against $409 in the plan (base CAD)",
                 "Prices read again on Dec 17", "Listing reads, Dec 17 23:52-23:56 UTC (assumptions audit, PR 561)",
                 ["Part", "Plan", "Read"],
                [["L1 laser (OCO)", "$2,399.99 with $300 freight", "$2,099.99, 1 in stock: matches"],
                 ["L4 f-theta lens", "$539.99", "$539.99: matches"],
                 ["L5b RTC4 card", "$408.80", "$340, free shipping"],
                 ["L10 chiller (Cloudray)", "$999 + $200 freight", "'Not in Stock, Consult'; DN price unconfirmed"],
                 ["L3 scan head", "$1,286.29", "not read: eBay error page"],
                 ["M1d used Zaber", "$999 + $199 + fee", "not read: bot check"]],
                ["source"] * 6, [210, 260, 345]),
          [F("Read", "through the lab Pi", "source"), F("Not read", "2 of 6", "gap")], min_s=11, prs=[561])


# ------------------------------------------------------------------------------------------- wrap-up
def wrapup_section(S: Story, c: dict):
    sec = "Wrap-up"
    s, sb = c["sum"], c["sum_base"]
    S.add(sec, "Where the sources disagree",
          "For reviewers, here is where the sources disagree. The totals differ by branch. The order list's Thursday "
          "steps still send a Zaber requisition the cap cancels. The two open pull requests differ on the analyzer's air "
          "test. First coupons are February 4 in the break plan, and late January in pull request 562. And the chiller's "
          "weight went from an assumed 30 to 40 kilograms to 43 to 62.",
          table("Disagreements", ["What", "One source", "The other"],
                [["Now total", f"base: {money(sb['now_total'])}", f"PR 562: {money(s['now_total'])}"],
                 ["Now total, other PRs", f"PR 517: {money(c['prsum'][517]['now_total'])}", f"PR 506: {money(c['prsum'][506]['now_total'])}"],
                 ["Zaber requisition", "order-now.md §0: send it", "its cap section: don't"],
                 ["G5's air test", "PR 563: read room air", "PR 505: not until the manual allows"],
                 ["First coupons", "break-plan.md: ~Thu Feb 4", "PRs 562, 556: ~Jan 26-27"],
                 ["Chiller weight", "adds.csv A21: 30-40 kg", "PR 563: 43-62 kg"],
                 ["Build powder", "PR 517: now, $830", "PR 562: not in the total"],
                 ["L1's seller", "order list: OCO's store", "PR 563: OCO's eBay listing"],
                 ["RTC4 price", "plan: $408.80", "PR 561's read: $340"]],
                ["model", "model", "source", "source", "estimate", "source", "source", "source", "source"]),
          [F("Base", es.BASE[:7], "source"), F("PR 562", es.OPEN_PRS[562][:7], "source")], min_s=14,
          prs=[562, 517, 506, 563, 505, 561])
    S.add(sec, "What this chapter couldn't show",
          "Some things no file says yet. Nothing is recorded as ordered, so the arrivals are a mock. The office hasn't "
          "said whether it takes in packages over the break. E H S hasn't said where the powder and the third cylinder "
          "go. Cloudray hasn't answered. And nobody has added up the budget with every open pull request merged.",
          lst("Gaps", [
              ("Nothing recorded as ordered: arrivals are a mock", "gap", "gap"),
              ("350 EB over the break: ask the ME office", "gap", "gap"),
              ("Powder storage and the third cylinder: EHS", "gap", "gap"),
              ("Nilfisk nameplate and written OK", "gap", "gap"),
              ("Cloudray: ship date, returns, the DN's price", "gap", "gap"),
              ("A borrowed PC and the RTC4 software by Dec 23", "gap", "gap"),
              ("The analyzer's manual on air exposure", "gap", "gap"),
              ("The build consumables' route", "gap", "gap"),
              ("The total with every open PR merged", "gap", "gap")]),
          [F("Gaps", "9", "gap")], min_s=12)
    S.add(sec, "Next: making the parts",
          f"That's the order: {say_money(s['now_total'])} now, under the $35,000 cap, most of it in hand by early "
          "January, each critical part tested inside its window. Chapter two makes the parts: B Y U's shop, the screw "
          "piston and the modules, Xometry's pieces, the printed parts and the two boards.",
          {"type": "title", "text": "Next: Chapter 2 · Making parts", "sub": "BYU's shop, Xometry and the flat parts, printed parts, the boards"})


# ------------------------------------------------------------------------------------------- pictures
BG, INK, INK2, GRID, AXIS = "#0d1117", "#efefef", "#9c9c9c", "#303030", "#474747"
BLUE, WARN, OTHER, RED, GREEN = "#338ced", "#fbb315", "#6e7681", "#f85149", "#3fb950"


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 20, "text.color": INK, "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": AXIS, "figure.facecolor": BG,
                         "axes.facecolor": BG, "savefig.facecolor": BG})
    return plt


def _title(fig, t, sub):
    fig.text(0.02, 0.955, t, fontsize=26, color=INK, weight="bold")
    fig.text(0.02, 0.91, sub, fontsize=18, color=INK2)


def _save(fig, name):
    ASSETS.mkdir(parents=True, exist_ok=True)
    fig.savefig(ASSETS / name, dpi=100)
    import matplotlib.pyplot as plt
    plt.close(fig)


def kfmt(x, p=None):
    return f"${x / 1000:.0f}k" if x else "$0"


def draw_cap(c):
    plt = _plt()
    s = c["sum"]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.10, 0.10, 0.86, 0.72])
    xs = [0, 1, 2, 3]
    ax.bar(0, s["before_hardware_with_dec17_reads"], width=0.6, color=OTHER, zorder=2)
    ax.bar(1, s["now_hardware"], width=0.6, color=BLUE, zorder=2)
    ax.bar(1, s["now_shipping_known"], bottom=s["now_hardware"], width=0.6, color="#7fb5f0", zorder=2)
    ax.bar(1, s["now_sales_tax"], bottom=s["now_hardware"] + s["now_shipping_known"], width=0.6, color="#b9d6f7", zorder=2)
    ax.bar(2, s["later_hardware"], width=0.6, color=WARN, zorder=2)
    ax.bar(3, s["now_hardware"], width=0.6, color=BLUE, zorder=2)
    ax.bar(3, s["later_hardware"], bottom=s["now_hardware"], width=0.6, color=WARN, zorder=2)
    ax.axhline(CAP, color=RED, lw=3, ls=(0, (6, 4)), zorder=3)
    ax.text(3.45, CAP + 900, "cap $35,000", color=RED, fontsize=20, ha="right")
    lab = [(0, s["before_hardware_with_dec17_reads"], money(s["before_hardware_with_dec17_reads"])),
           (1, s["now_total"], money(s["now_total"]) + " with\nshipping and tax"),
           (2, s["later_hardware"], money(s["later_hardware"])),
           (3, s["full_machine_hardware"], money(s["full_machine_hardware"]))]
    for x, y, t in lab:
        ax.text(x, y + 800, t, ha="center", va="bottom", fontsize=20, color=INK)
    ax.set_xticks(xs)
    ax.set_xticklabels(["Before\n(order rows)", "Now", "Later", "Full machine\n(now + later)"], fontsize=20, color=INK)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(kfmt))
    ax.set_ylim(0, 72000)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=1, zorder=0)
    ax.set_axisbelow(True)
    _title(fig, "FT-1's hardware against the $35,000 cap (model)",
           f"budget-35k/out/summary.json at PR 562. Now: {money(s['now_hardware'])} + {money(s['now_shipping_known'])} "
           f"shipping + {money(s['now_sales_tax'])} tax. Labor outside the cap.")
    _save(fig, "cap.png")


def draw_prs(c):
    plt = _plt()
    pts = [("base (merged)", c["sum_base"]["now_total"])]
    for pr in (562, 563, 561, 510, 556, 500, 517, 505, 506):
        if pr in c["prsum"]:
            pts.append((f"PR {pr}", c["prsum"][pr]["now_total"]))
    pts.sort(key=lambda kv: kv[1])
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.20, 0.10, 0.74, 0.72])
    ys = list(range(len(pts)))
    lo = 33800
    for y, (k, v) in zip(ys, pts):
        col = BLUE if k == "PR 562" else (INK2 if k.startswith("base") else OTHER)
        ax.plot([lo, v], [y, y], color=GRID, lw=2, zorder=1)
        ax.scatter([v], [y], s=220, color=col, zorder=3)
        ax.text(v - 30, y + 0.28, f"{money(v)}  ({money(CAP - v)} under)", fontsize=18, color=INK, ha="right", va="bottom")
    ax.axvline(CAP, color=RED, lw=3, ls=(0, (6, 4)))
    ax.text(CAP - 20, len(pts) - 0.35, "cap", color=RED, fontsize=20, ha="right")
    ax.set_yticks(ys)
    ax.set_yticklabels([k for k, _ in pts], fontsize=20, color=INK)
    ax.set_xlim(lo, 35150)
    ax.set_ylim(-0.6, len(pts) - 0.1)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))
    ax.tick_params(axis="x", labelsize=18)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    _title(fig, "Now total against the cap, as each branch computes it (model)",
           "budget-35k/out/summary.json at each pinned head; each PR re-ran budget.py on its own branch. Axis starts at $33,800.")
    _save(fig, "prs.png")


def draw_areas(c):
    plt = _plt()
    a = sorted(c["sum"]["by_area"].items(), key=lambda kv: -(kv[1]["now"] + kv[1]["later"]))
    a = [kv for kv in a if kv[1]["now"] + kv[1]["later"] > 0]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.33, 0.08, 0.63, 0.78])
    ys = list(range(len(a)))[::-1]
    for y, (k, v) in zip(ys, a):
        ax.barh(y + 0.19, v["now"], height=0.36, color=BLUE)
        ax.barh(y - 0.19, v["later"], height=0.36, color=WARN)
        ax.text(v["now"] + 80, y + 0.19, money(v["now"]), va="center", fontsize=14, color=INK)
        if v["later"] > 0:
            ax.text(v["later"] + 80, y - 0.19, money(v["later"]), va="center", fontsize=14, color=INK2)
    ax.set_yticks(ys)
    ax.set_yticklabels([k.replace(" (substitutes)", "") for k, _ in a], fontsize=17, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(kfmt))
    ax.set_xlim(0, max(max(v["now"], v["later"]) for _, v in a) * 1.15)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    fig.text(0.33, 0.885, "■ now", color=BLUE, fontsize=20)
    fig.text(0.45, 0.885, "■ later", color=WARN, fontsize=20)
    _title(fig, "Now and later, by sub-assembly (model)", "budget-35k/out/summary.json by_area, PR 562")
    _save(fig, "areas.png")


def draw_routes(c):
    plt = _plt()
    rt = route_totals(c)
    names = {"": "not on the order list", "card": "card (piston parts)", "eBay": "eBay (the used Zaber)",
             "Sterling's card": "Sterling's card (one-offs, L9)", "quote or PO": "quote or PO"}
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.34, 0.10, 0.60, 0.72])
    ys = list(range(len(rt)))[::-1]
    for y, (k, v) in zip(ys, rt):
        n = sum(1 for r in c["plan"] if r["phase"] == "now" and r["via"] == k)
        ax.barh(y, v, height=0.6, color=BLUE if k == "ME Orders" else (WARN if "card" in k or k == "eBay" else OTHER))
        ax.text(v + 300, y, f"{money(v)} · {n} lines", va="center", fontsize=20, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([names.get(k, k) for k, _ in rt], fontsize=19, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(kfmt))
    ax.set_xlim(0, rt[0][1] * 1.45)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    _title(fig, "The now list by route (model)", "plan-rows.csv 'via', phase now, PR 562; hardware before shipping and tax")
    _save(fig, "routes.png")


def draw_calendar(c):
    plt = _plt()
    import matplotlib.patches as mp
    bo = c["bo"]
    d0 = dt.date(2026, 12, 14)
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.04, 0.17, 0.92, 0.66])
    ax.set_xlim(0, 7)
    ax.set_ylim(6, 0)
    ax.axis("off")
    for k, nm in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        ax.text(k + 0.5, -0.15, nm, ha="center", va="bottom", fontsize=20, color=INK2)
    for w in range(6):
        for k in range(7):
            d = d0 + dt.timedelta(days=7 * w + k)
            pl, rx, rc = bo.places(d, "expected"), bo.receives(d, "expected"), bo.receives(d, "closed")
            if d in bo.HOLIDAYS:
                col, tx = "#5a1e1e", "holiday"
            elif d.weekday() >= 5:
                col, tx = "#161b22", ""
            elif pl:
                col, tx = "#1f4e86", "places + receives"
            elif rx and not rc:
                col, tx = "#6b4e0a", "receives?"
            elif rx:
                col, tx = "#2b3d52", "receives"
            else:
                col, tx = "#161b22", ""
            ax.add_patch(mp.Rectangle((k + 0.04, w + 0.04), 0.92, 0.92, color=col, lw=0))
            ax.text(k + 0.1, w + 0.12, d.strftime("%b %-d"), fontsize=17, color=INK, va="top", ha="left")
            if tx:
                ax.text(k + 0.5, w + 0.72, tx, fontsize=13, color=INK2 if tx != "holiday" else "#ffb4b4", ha="center")
            if d == bo.APPROVE:
                ax.add_patch(mp.Rectangle((k + 0.04, w + 0.04), 0.92, 0.92, fill=False, ec=INK, lw=3))
    items = [("#1f4e86", "office places orders; 350 EB receives"), ("#6b4e0a", "350 EB receives only if open (ask)"),
             ("#2b3d52", "receives, office not placing"), ("#5a1e1e", "BYU holiday")]
    for j, (col, t) in enumerate(items):
        x = 0.04 + (j % 2) * 0.47
        y = 0.085 - (j // 2) * 0.05
        fig.patches.append(mp.Rectangle((x, y), 0.025, 0.035, color=col, transform=fig.transFigure, figure=fig))
        fig.text(x + 0.033, y + 0.006, t, fontsize=17, color=INK2)
    _title(fig, "BYU's ordering calendar over the break (model)",
           "shop/byu_orders.py, the expected case: places() and receives(). White box: approval day, Thu Dec 17.")
    _save(fig, "calendar.png")


def draw_arrivals(c):
    plt = _plt()
    import matplotlib.dates as mdates
    rows = c["arr"]
    X0, X1 = dt.date(2026, 12, 17), dt.date(2027, 2, 1)
    fig = plt.figure(figsize=(18.4, 8.8), dpi=100)
    ax = fig.add_axes([0.11, 0.075, 0.87, 0.73])
    d = mdates.date2num
    x = X0
    bo = c["bo"]
    while x < X1:
        if x in bo.HOLIDAYS:
            ax.axvspan(d(x), d(x + dt.timedelta(days=1)), color="#3a2020", lw=0, zorder=0)
        elif x.weekday() >= 5:
            ax.axvspan(d(x), d(x + dt.timedelta(days=1)), color="#161b22", lw=0, zorder=0)
        x += dt.timedelta(days=1)
    order = ["S1", "S2", "FT-0", "FT-1"]
    y = 0.0
    yt, yl = [], []
    for st in order:
        rs = sorted([r for r in rows if r["state"] == st], key=lambda r: (r["hi"], r["lo"], r["id"]))
        if not rs:
            continue
        for i, r in enumerate(rs):
            yy = y + i
            lo, hi = day(r["lo"]), day(r["hi"])
            late = bool(r["need"]) and r["hi"] > r["need"]
            col = WARN if late else BLUE
            if r["sub"]:
                col = "#c297ff"
            ax.plot([d(lo) + 0.15, d(min(hi, X1)) + 0.85], [yy, yy], color=col, lw=6, solid_capstyle="butt", zorder=3)
            if r["closed"] and r["closed"] > r["hi"]:
                ax.scatter([d(day(r["closed"])) + 0.5], [yy], s=60, facecolors="none", edgecolors=INK2, lw=1.5, zorder=4)
            if r["need"]:
                ax.plot([d(day(r["need"])) + 0.5] * 2, [yy - 0.42, yy + 0.42], color=INK, lw=2.5, zorder=5)
            lab = r["id"]
            ax.text(d(min(hi, X1)) + 1.1, yy, lab, fontsize=11, color=INK2, va="center", zorder=6)
        yt.append(y + (len(rs) - 1) / 2)
        yl.append(f"{st}\n{len(rs)} rows")
        ax.axhline(y + len(rs) - 0.5 + 0.75, color=AXIS, lw=1)
        y += len(rs) + 1.5
    ax.set_ylim(y - 1.0, -1.0)
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=20, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(d(X0), d(X1))
    ticks = [dt.date(2026, 12, 17), dt.date(2026, 12, 21), dt.date(2026, 12, 28), dt.date(2027, 1, 4),
             dt.date(2027, 1, 11), dt.date(2027, 1, 18), dt.date(2027, 1, 25), dt.date(2027, 2, 1)]
    ax.set_xticks([d(t) + 0.5 for t in ticks])
    ax.set_xticklabels([t.strftime("%b %-d") for t in ticks], fontsize=20)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    fig.text(0.012, 0.955, "When the rows bought now land, if approved Thu Dec 17 (estimate: a mock, nothing is ordered)",
             fontsize=24, color=INK, weight="bold")
    fig.text(0.012, 0.915, "shop/out/order-now.csv (in_hand_low to in_hand_high; dot: if 350 EB is closed Dec 19 - Jan 3), "
             "rows bought now in out/order-now-cap.csv (PR 562); substitutes from returns.md (PR 563).",
             fontsize=16, color=INK2)
    for lx, col, lab_, lw in ((0.012, BLUE, "in hand by the day its state needs it", 6),
                              (0.265, WARN, "can land late", 6), (0.39, "#c297ff", "substitute (its listing's date)", 6),
                              (0.60, INK, "the day its state first needs it", 3)):
        fig.lines.append(plt.Line2D([lx, lx + 0.025], [0.868, 0.868], color=col, lw=lw, transform=fig.transFigure, figure=fig))
        fig.text(lx + 0.03, 0.868, lab_, fontsize=17, color=INK2, va="center")
    fig.text(0.83, 0.868, "○ if 350 EB closed", fontsize=17, color=INK2, va="center")
    _save(fig, "arrivals.png")


def draw_closed(c):
    plt = _plt()
    rows = c["arr"]
    cnt_e, cnt_c = defaultdict(int), defaultdict(int)
    for r in rows:
        cnt_e[day(r["hi"])] += 1
        cnt_c[day(r["closed"] or r["hi"])] += 1
    days = sorted(set(cnt_e) | set(cnt_c))
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.09, 0.16, 0.87, 0.66])
    import matplotlib.dates as mdates
    dn = mdates.date2num
    ax.bar([dn(x) - 0.2 for x in days], [cnt_e[x] for x in days], width=0.4, color=BLUE, label="350 EB open (expected)")
    ax.bar([dn(x) + 0.2 for x in days], [cnt_c[x] for x in days], width=0.4, color=WARN, label="350 EB closed Dec 19 - Jan 3")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %-d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0))
    ax.tick_params(axis="x", labelsize=18)
    ax.set_ylabel("rows in hand that day (late end)", fontsize=18)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", fontsize=18, frameon=False, labelcolor=INK)
    _title(fig, "Rows in hand by day: 350 EB open or closed (estimate)",
           "shop/out/order-now.csv, in_hand_high and in_hand_if_350eb_closed, rows bought now (PR 562)")
    _save(fig, "closed.png")


def draw_windows(c):
    plt = _plt()
    import matplotlib.dates as mdates
    last = md_tables(c["ret_md"], "## Incoming-test schedule")[1]
    X0, X1 = dt.date(2026, 12, 17), dt.date(2027, 2, 12)
    fig = plt.figure(figsize=(18.4, 8.8), dpi=100)
    ax = fig.add_axes([0.17, 0.08, 0.81, 0.72])
    d = mdates.date2num
    rows = [r for r in last if not r["part"].startswith("A30") and not r["part"].startswith("OSH")]
    for i, r in enumerate(rows):
        ih, cl, tp = drange(r["in hand"]), drange(r["window closes"]), drange(r["test planned"])
        if ih:
            ax.plot([d(ih[0]), d(ih[1]) + 1], [i, i], color=BLUE, lw=10, solid_capstyle="butt")
        if ih and cl:
            ax.plot([d(ih[1]) + 1, d(cl[0])], [i, i], color=GRID, lw=2)
        if cl:
            ax.plot([d(cl[0]), d(min(cl[1], X1)) + 1], [i, i], color=RED, lw=10, solid_capstyle="butt")
        if tp:
            ax.scatter([d(tp[0]) + 0.5], [i], marker="D", s=140, color=INK, zorder=5)
        if not ih and not cl:
            ax.text(d(X0) + 1, i, "no dates: " + short(r["can it be met?"], 70), fontsize=16, color=RED, va="center")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([short(r["part"], 18) for r in rows], fontsize=19, color=INK)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_xlim(d(X0), d(X1))
    ticks = [dt.date(2026, 12, 21), dt.date(2026, 12, 28), dt.date(2027, 1, 4), dt.date(2027, 1, 11),
             dt.date(2027, 1, 18), dt.date(2027, 1, 25), dt.date(2027, 2, 1), dt.date(2027, 2, 8)]
    ax.set_xticks([d(t) for t in ticks])
    ax.set_xticklabels([t.strftime("%b %-d") for t in ticks], fontsize=19)
    ax.grid(axis="x", color=GRID, lw=1)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    fig.text(0.012, 0.955, "Return windows against the incoming tests (source: the sellers' terms; dates estimate)",
             fontsize=24, color=INK, weight="bold")
    fig.text(0.012, 0.915, "shop/returns.md 'Last days to ask for a return' (PR 563). Xometry's window is 180 days; "
             "the A30 boards' is a 3-month complaint; OSH Cut's 30 business days.", fontsize=16, color=INK2)
    for lx, col, lab_ in ((0.012, BLUE, "in hand"), (0.12, RED, "window closes"), (0.27, INK, "◆ test planned")):
        if lab_.startswith("◆"):
            fig.text(lx, 0.868, lab_, fontsize=18, color=INK2, va="center")
        else:
            fig.lines.append(plt.Line2D([lx, lx + 0.025], [0.868, 0.868], color=col, lw=8, transform=fig.transFigure, figure=fig))
            fig.text(lx + 0.03, 0.868, lab_, fontsize=18, color=INK2, va="center")
    _save(fig, "windows.png")


def draw_later(c):
    plt = _plt()
    lt = md_block(c["readme"], "later")

    def trig(w):
        w = w.lower()
        if "after first coupons" in w:
            return "after first coupons", BLUE
        if "ehs" in w or "hygienist" in w or "bump test" in w:
            return "if EHS asks or clears it", WARN
        if "upgrade" in w or "x-vsr20a" in w:
            return "upgrade", "#c297ff"
        if "facilities" in w:
            return "Facilities and a later budget", RED
        return "if a check or gate fails", OTHER
    lt = sorted(lt, key=lambda r: -num(r["cost later"]))[:16]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.13, 0.08, 0.83, 0.74])
    ys = list(range(len(lt)))[::-1]
    seen = {}
    for y, r in zip(ys, lt):
        t, col = trig(r["when"])
        seen[t] = col
        v = num(r["cost later"])
        ax.barh(y, v, height=0.65, color=col)
        ax.text(v + 40, y, money(v), va="center", fontsize=15, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels([r["decision"] for r in lt], fontsize=16, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(kfmt))
    ax.set_xlim(0, max(num(r["cost later"]) for r in lt) * 1.18)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    for j, (t, col) in enumerate(seen.items()):
        fig.text(0.55, 0.40 - j * 0.045, "■ " + t, color=col, fontsize=18)
    _title(fig, "The later list: the 16 biggest decisions (model)", "budget-35k/README.md 'Later', PR 562; color: what triggers the purchase")
    _save(fig, "later.png")


def draw_vendors(c):
    plt = _plt()
    vt = [(v or "No vendor chosen yet", sum(r["cost_now"] for r in rs)) for v, rs in c["me_vendors"]]
    top, rest = vt[:14], vt[14:]
    labels = [re.sub(r"\s*\(.*?\)", "", v)[:30] for v, _ in top] + [f"{len(rest)} other vendors"]
    vals = [t for _, t in top] + [sum(t for _, t in rest)]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.32, 0.08, 0.62, 0.77])
    ys = list(range(len(vals)))[::-1]
    ax.barh(ys, vals, height=0.62, color=[BLUE] * len(top) + [OTHER])
    for yi, v in zip(ys, vals):
        ax.text(v + max(vals) * 0.012, yi, money(v), va="center", fontsize=18, color=INK)
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=18, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(vals) * 1.2)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(kfmt))
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    _title(fig, "ME Orders, bought now, by vendor (model)", "plan-rows.csv, phase now, via ME Orders (PR 562); one-offs and piston parts shown apart")
    _save(fig, "vendors.png")


def draw_nilfisk(c):
    plt = _plt()
    s = c["sum"]
    over, over2 = c["nilfisk"]
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.12, 0.12, 0.84, 0.70])
    bars = [("Now (PR 562)", s["now_total"], BLUE), ("+ a listed vacuum,\nall three modules", CAP + (over or 0), RED),
            ("+ a listed vacuum,\nshallow Ø40 only", CAP + (over2 or 0), WARN)]
    for x, (k, v, col) in enumerate(bars):
        ax.bar(x, v, width=0.55, color=col)
        ax.text(x, v + 300, money(v) + (f"\n{money(v - CAP)} over" if v > CAP else f"\n{money(CAP - v)} under"),
                ha="center", va="bottom", fontsize=20, color=INK)
    ax.axhline(CAP, color=RED, lw=3, ls=(0, (6, 4)))
    ax.text(2.45, CAP - 1300, "cap $35,000", color=RED, fontsize=20, ha="right")
    ax.set_xticks(range(len(bars)))
    ax.set_xticklabels([k for k, _, _ in bars], fontsize=19, color=INK)
    ax.set_ylim(30000, 40500)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x / 1000:.0f}k"))
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    _title(fig, "If the Nilfisk fails its check (model)", "budget-35k/README.md (PR 562); assumptions audit risk 6 (PR 561). Axis starts at $30,000.")
    _save(fig, "nilfisk.png")


def draw_cuts(c):
    plt = _plt()
    body = c["cuts_body"]
    fig = plt.figure(figsize=(18.4, 8.8), dpi=100)
    ax = fig.add_axes([0.40, 0.05, 0.50, 0.80])
    ys = list(range(len(body)))[::-1]
    col = {"1": BLUE, "2": WARN, "3": RED}
    vals = [num(r["saved now"]) for r in body]
    ax.barh(ys, vals, color=[col.get(r["risk (1-5)"].strip()[:1], OTHER) for r in body], height=0.7, zorder=2)
    fs = max(11, min(17, int(560 / max(len(body), 1))))
    for y, r, v in zip(ys, body, vals):
        ax.text(-max(vals) * 0.01, y, f"{r['rank']}. {short(r['cut'], 66)}", ha="right", va="center", fontsize=fs, color=INK)
        ax.text(v + max(vals) * 0.01, y, f"{r['saved now']}  ({r['category']}, risk {r['risk (1-5)']})", ha="left",
                va="center", fontsize=fs - 1, color=INK2)
    ax.set_xlim(0, max(vals) * 1.45)
    ax.set_ylim(-0.6, len(body) - 0.4)
    ax.axis("off")
    tot = c.get("cuts_tot")
    _title(fig, "The cuts, ranked by dollars saved per unit of risk (model)",
           f"budget-35k/README.md at PR 562; {len(body)} cuts" + (f", {tot['saved now']} in all" if tot else "") +
           ". Risk 1 (blue): nothing first coupons need; 2 (amber); 3 (red): used or BYU-built hardware.")
    _save(fig, "cuts.png")


def draw_chiller(c):
    """No picture of the CW-6000DN exists in the repo: its shipping box, to scale beside the chamber box."""
    plt = _plt()
    from matplotlib.patches import Rectangle
    fig = plt.figure(figsize=(13.0, 8.8), dpi=100)
    ax = fig.add_axes([0.06, 0.08, 0.60, 0.74])
    ax.add_patch(Rectangle((0, 0), 66, 92, fill=False, ec=WARN, lw=4))
    ax.text(33, 46, "chiller's box\n66 x 48 x 92 cm\n43-62 kg", ha="center", va="center", fontsize=24, color=WARN)
    ax.add_patch(Rectangle((80, 0), 40.6, 30.5, fill=False, ec=BLUE, lw=4))
    ax.text(100.3, 36, "the chamber box\n41 x 30 cm face", ha="center", va="bottom", fontsize=19, color=BLUE)
    ax.set_xlim(-5, 130)
    ax.set_ylim(-5, 105)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([-5, 130], [0, 0], color=AXIS, lw=2)
    lines = [("TEYU CW-6000DN, 110 V 60 Hz", "source"), ("$999 at Cloudray, new", "source"),
             ("Freight about $200", "estimate"), ("Listing: not in stock", "source"),
             ("No 30-day return at $1,000+", "source"), ("Return freight $200-400", "estimate"),
             ("Test: 22 ± 0.5 °C for 30 min", "source")]
    y = 0.78
    for t, tg in lines:
        fig.text(0.665, y, t, fontsize=17, color=INK)
        fig.text(0.665, y - 0.035, tg, fontsize=14, color=es.TAGC.get(tg, INK2))
        y -= 0.098
    _title(fig, "The chiller: no picture yet, so its box to scale",
           "Sizes and terms from shop/returns.md (PR 563); the chamber box from the order list")
    _save(fig, "chiller.png")


def draw_kept(c):
    """The kept safety items, as a picture: the box with its door, from the base's CAD, and the list beside it."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1300, 880
    im = Image.new("RGB", (W, H), BG)
    src = Image.open(B("img/cad-safety-door.png")).convert("RGB")
    src.thumbnail((720, 600))
    im.paste(src, (20, 150))
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(es.FONTB, 30)
    f = ImageFont.truetype(es.FONT, 25)
    fs = ImageFont.truetype(es.FONT, 20)
    d.text((24, 24), "Kept: what a safety review requires", font=fb, fill=INK)
    d.text((24, 70), "budget-35k/README.md 'Kept' (PR 562); picture: img/cad-safety-door.png (base CAD)", font=fs, fill=INK2)
    items = ["Emission light: S1's stack light, EMISSION ON", "Signage: S10, S25 labels, S11 holder",
             "Interlocks: safety relay, key switch, E-stop", "Door switches (S5), thermostats (S6)",
             "Class 1 box (E1), window stack (L8b)", "Eyewear: 3 pairs, OD 7+ (S2)", "Room O2 monitor (S4)",
             "Class D: the room's Amerex B570", "Beam dump (L9), trace analyzer (G5)", "FR lab coats, grounding, LOTO"]
    y = 160
    for t in items:
        d.text((770, y), "• " + t[:44], font=f, fill=INK)
        y += 62
    im.save(ASSETS / "kept.png")


PICS: dict = {}          # asset name -> (source, part, caption): every composite's picture, drawn in main()
COMPOSITES: list = []    # (kind, name, args): drawn in main(), after the slot is taken


def pic_src(src: str, part: str = "all"):
    """A picture from the base (or 'pr562:' for PR 562), cropped: 'right' half, 'top' square, or a tile 'tile:r,c,n'."""
    from PIL import Image
    p = es.pr_file(562, FTP + src[6:]) if src.startswith("pr562:") else (Path(src) if src.startswith("/") else B(src))
    im = Image.open(p).convert("RGB")
    w, h = im.size
    if part == "right":
        im = im.crop((w // 2, 0, w, h))
    elif part == "top":
        im = im.crop((0, 0, w, min(h, int(w * 0.75))))
    elif part.startswith("box:"):
        a, b_, c_, d_ = (float(x) for x in part[4:].split(","))
        im = im.crop((int(a * w), int(b_ * h), int(c_ * w), int(d_ * h)))
    elif part.startswith("tile:"):
        r, cc, n = (int(x) for x in part[5:].split(","))
        im = im.crop((cc * w // n, r * h // n, (cc + 1) * w // n, (r + 1) * h // n))
    return im


def _draw_head(d, title, sub):
    f, ls = es.fit(d, title, 1250, 30, 22, 1, bold=True)
    d.text((24, 16), ls[0], font=f, fill=INK)
    f2, ls2 = es.fit(d, sub, 1250, 18, 14, 1)
    d.text((24, 60), ls2[0], font=f2, fill=INK2)


def _draw_pic(im, d, src, part, caption, box=(20, 100, 450, 860)):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill="#161b22")
    p = pic_src(src, part)
    cap_h = 58 if caption else 0
    p.thumbnail((x1 - x0 - 16, y1 - y0 - 16 - cap_h))
    im.paste(p, (x0 + (x1 - x0 - p.size[0]) // 2, y0 + 8 + (y1 - y0 - 16 - cap_h - p.size[1]) // 2))
    if caption:
        f, ls = es.fit(d, caption, x1 - x0 - 16, 17, 14, 2)
        for k, ln in enumerate(ls):
            d.text((x0 + 8, y1 - cap_h + 4 + 22 * k), ln, font=f, fill=INK2)


def _clip(d, ln, f, w):
    """Cut a line that still overflows its column (one long word) and mark it with an ellipsis."""
    if d.textlength(ln, font=f) <= w:
        return ln
    while ln and d.textlength(ln + "…", font=f) > w:
        ln = ln[:-1]
    return ln + "…"


def comp_table(name, src, part, caption, title, sub, cols, rows, tags, widths):
    """A part picture at left and its order lines at right, 1300 x 880."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1300, 880), BG)
    d = ImageDraw.Draw(im)
    _draw_head(d, title, sub)
    _draw_pic(im, d, src, part, caption)
    x0, y = 470, 104
    fh = es.font(19, True)
    xs = [x0]
    for w_ in widths[:-1]:
        xs.append(xs[-1] + w_)
    for x, ctext, w_ in zip(xs, cols, widths):
        right = ctext in ("Cost", "Price", "Saved")
        tx = x + w_ - d.textlength(ctext, font=fh) - 8 if right else x
        d.text((tx, y), ctext, font=fh, fill=INK2)
    y += 34
    d.line((x0, y, 1285, y), fill=AXIS, width=2)
    rh = min(70, (850 - y) // max(len(rows), 1))
    for r, tg in zip(rows, tags):
        for k, (x, cell, w_) in enumerate(zip(xs, r, widths)):
            right = cols[k] in ("Cost", "Price", "Saved")
            f, ls = es.fit(d, str(cell), w_ - 12, 21, 16, 2 if rh >= 56 else 1)
            ls = [_clip(d, ln, f, w_ - 12) for ln in ls]
            for j, ln in enumerate(ls):
                col = es.TAGC.get(tg, INK) if right else INK
                tx = x + w_ - d.textlength(ln, font=f) - 8 if right else x
                d.text((tx, y + 6 + j * (f.size + 3)), ln, font=f, fill=col)
        y += rh
        d.line((x0, y - 2, 1285, y - 2), fill=GRID, width=1)
    fl = es.font(16)
    d.text((x0, 852), "cost color: ", font=fl, fill=INK2)
    lx = x0 + d.textlength("cost color: ", font=fl)
    for t in ("source", "estimate", "model"):
        d.text((lx, 852), t, font=fl, fill=es.TAGC[t])
        lx += d.textlength(t + "  ", font=fl)
    im.save(ASSETS / name)


def comp_text(name, src, part, caption, title, sub, lines):
    """A part picture at left and short lines of text at right (steps, checks), 1300 x 880."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1300, 880), BG)
    d = ImageDraw.Draw(im)
    _draw_head(d, title, sub)
    _draw_pic(im, d, src, part, caption)
    y = 110
    for text, tag in lines:
        f, ls = es.fit(d, text, 780, 24, 18, 3)
        for j, ln in enumerate(ls):
            d.text((480 if j == 0 else 500, y), ("• " if j == 0 else "") + ln, font=f, fill=INK)
            y += f.size + 6
        if tag:
            d.text((1280 - d.textlength(tag, font=es.font(16)), y - f.size - 4), tag, font=es.font(16), fill=es.TAGC.get(tag, INK2))
        y += 14
    im.save(ASSETS / name)


def comp_list(name, src, part, caption, title, sub, rows):
    """A part picture at left and a list of (text, value, tag) rows at right, 1300 x 880."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1300, 880), BG)
    d = ImageDraw.Draw(im)
    _draw_head(d, title, sub)
    _draw_pic(im, d, src, part, caption)
    rh = min(105, (850 - 110) // max(len(rows), 1))
    y = 112
    for text, value, tag in rows:
        vw = 0
        if value:
            fv, lv = es.fit(d, value, 250, 22, 15, 1, bold=True)
            vw = d.textlength(lv[0], font=fv) + 16
            d.text((1285 - d.textlength(lv[0], font=fv), y), lv[0], font=fv, fill=es.TAGC.get(tag, INK))
        f, ls = es.fit(d, text, int(805 - max(vw, 90)), 24, 17, 3 if rh >= 92 else 2)
        for j, ln in enumerate(ls):
            d.text((480, y + j * (f.size + 5)), ln, font=f, fill=INK)
        if tag:
            ft = es.font(15)
            d.text((1285 - d.textlength(tag, font=ft), y + 30), tag, font=ft, fill=es.TAGC.get(tag, INK2))
        y += rh
        d.line((480, y - 8, 1285, y - 8), fill=GRID, width=1)
    im.save(ASSETS / name)


def clst(name, src, part, caption, title, sub, rows):
    COMPOSITES.append(("list", name, (src, part, caption, title, sub, rows)))
    return img(name)


def ctable(name, src, part, caption, title, sub, cols, rows, tags, widths):
    COMPOSITES.append(("table", name, (src, part, caption, title, sub, cols, rows, tags, widths)))
    return img(name)


def ctext(name, src, part, caption, title, sub, lines):
    COMPOSITES.append(("text", name, (src, part, caption, title, sub, lines)))
    return img(name)


def draw_composites():
    for kind, name, a in COMPOSITES:
        {"table": comp_table, "text": comp_text, "list": comp_list}[kind](name, *a)


def crops():
    """Part pictures from the base's renders (and PR 562's), cropped to the part and saved small."""
    from PIL import Image
    jobs = [("img/lo-laser.png", "right", "laser.png"), ("img/lo-head.png", "right", "head.png"),
            ("img/lo-lens.png", "right", "lens.png"), ("img/lo-dump.png", "right", "dump.png"),
            ("cad/vendor/motion-powder/img/x-lsm150b.png", "right", "zaber.png"),
            ("cad/vendor/enclosure-frame/img/before-after-box.png", "right", "box.png"),
            ("img/electrical/pc.png", "right", "pc.png"),
            ("control/scan-controller/kicad/renders/hero-iso.png", "all", "board.png"),
            ("control/scan-controller/enclosure/img/enclosure-closed.png", "all", "enclosure.png"),
            ("sourcing/img/2026-12-11-laser-1-oco-m6860.png", "all", "laser-listing.png"),
            ("img/electrical/rtc4-slot-clip.png", "all", "rtc4.png"),
            ("img/gas-vacuum/parts-2.png", "tile:2,0,4", "analyzer.png"),
            ("img/gas-vacuum/parts-1.png", "tile:2,3,4", "o2.png")]
    ASSETS.mkdir(parents=True, exist_ok=True)
    for src, part, out in jobs:
        im = pic_src(src, part)
        im.thumbnail((1300, 880))
        im.save(ASSETS / out, quality=88)
    pis = Image.open(es.pr_file(562, FTP + "build-modules/cad/out/iso-below.png")).convert("RGB")
    pis.thumbnail((1300, 880))
    pis.save(ASSETS / "piston.png")


# ------------------------------------------------------------------------------------------- main
def write_csv(c: dict, out: Path):
    cols = ["phase", "via", "vendor", "order_list_id", "bom_id", "group", "description", "part_number", "qty",
            "cost_now", "cost_later", "approve_by", "placed", "in_hand_low", "in_hand_high", "in_hand_if_350eb_closed",
            "returns", "when"]
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in sorted(c["plan"], key=lambda r: (r["phase"], r["via"], r["vendor"], -r["cost_now"])):
            o = c["on"].get(r["order_list_id"], {})
            ret = c["ret"].get(r["order_list_id"], {})
            w.writerow([r["phase"], r["via"], r["vendor"], r["order_list_id"], r["bom_id"], r["group"], r["description"],
                        r["part_number"], r["qty"], round(r["cost_now"], 2), round(r["cost_later"], 2),
                        o.get("approve_by", ""), o.get("placed", ""), o.get("in_hand_low", ""), o.get("in_hand_high", ""),
                        o.get("in_hand_if_350eb_closed", ""), ret.get("window", ""), r["when"]])


def main():
    c = load()
    S = Story()
    intro(S, c)
    cap_section(S, c)
    routes_section(S, c)
    nowlist_section(S, c)
    later_section(S, c)
    stock_section(S, c)
    arrivals_section(S, c)
    receiving_section(S, c)
    tests_section(S, c)
    risks_section(S, c)
    wrapup_section(S, c)
    SCR.mkdir(parents=True, exist_ok=True)
    with es.heavy_slot("ch1 charts and crops"):
        crops()
        draw_cap(c)
        draw_prs(c)
        draw_areas(c)
        draw_routes(c)
        draw_calendar(c)
        draw_vendors(c)
        draw_arrivals(c)
        draw_closed(c)
        draw_windows(c)
        draw_later(c)
        draw_nilfisk(c)
        draw_kept(c)
        draw_chiller(c)
        draw_cuts(c)
        draw_composites()
        import v21  # v2.1 (2026-12-22): the Dec 18 orders and the Dec 19 review, laid over v2's beats
        v21.draw(v21.load(es), globals())
    S.beats = v21.apply(S.beats, es, globals())
    for b in S.beats:
        b["say"] = us(b["say"])
        b["heading"] = us(b["heading"])
    doc = {"chapter": 1, "title": "Ordering, receiving and incoming tests", "beats": S.beats}
    (HERE / "storyboard.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    write_csv(c, HERE / "order-now-path.csv")
    old = HERE / "order-path.csv"
    if old.exists():
        old.unlink()
    n_img = sum(1 for b in S.beats if b["visual"]["type"] in ("image", "clip"))
    print(f"beats {len(S.beats)}; images and clips {n_img} ({100 * n_img / len(S.beats):.0f} %); "
          f"now {money(c['sum']['now_total'])}, headroom {money(c['sum']['headroom'])}")


if __name__ == "__main__":
    main()
