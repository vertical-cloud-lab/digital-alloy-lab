"""Buy or make: every CNC piece on the path to FT-1, now that the shops are closed over the break (issue 455).

Follow-up of 2026-12-16 23:11 UTC: no shop access Dec 18 - Jan 5. For each CNC piece of S1, S2, FT-0 and FT-1 (route.py's
recommended mix, out/queue.md), this compares

- **SendCutSend CNC, ordered now:** today's price and "Arrives as soon as" date, read live from its no-login
  configurator on the runner (out/sendcutsend-cnc-2026-12-16.csv). It machines 6061-T6 only, from the model alone, to
  ±.005″ overall ("We do not offer specialized or custom tolerancing for milled parts"; sendcutsend.com, read Dec 16),
  so it is offered only for pieces whose tightest callout is ±.005″ or looser. It doesn't tap unless asked; the
  threads here are tapped by hand at the bench.
- **Xometry, ordered now:** for the six pieces it makes, the Dec 17 re-quote (out/xometry-requote-2026-12-17.csv,
  quote Q45-2968-7519, each piece with its drawing), with Xometry's own arrival date for an order placed Dec 17, a
  working day later for each day the order is placed after that. For the rest, the Dec 11 quotes
  (fab/out/xometry-quotes.csv, quoted with each piece's drawing, so to its tolerances), with arrival estimated: the tier's production days from the day the order reaches Xometry (skipping weekends and Dec 24-25, Dec 31
  - Jan 1), plus its shipping days (expedite 1, standard 2, domestic economy 3, economy 4), and never before Mon Jan 4,
  since Xometry's holiday page says CNC orders had to be in by Dec 9 to arrive by Dec 31.

Since Sterling's comment of 2026-12-17 00:22 UTC, the vendors' clocks start when the ME office places the order, not at
approval (byu_orders.py): approved Thu Dec 17, placed Fri Dec 18, so SendCutSend's read date (Thursday's batch) moves a
working day later, if the office places it by SendCutSend's 12:00 PM PT cut-off, and then waits for a day 350 EB
receives. The CSV also gives each date on Sterling's card (placed Thursday), the card-candidate comparison.
- **Made in the first week of Winter semester:** break_plan.py's no-shop scenario (C) with every piece made in house:
  117 EB from Wed Jan 6 at semester hours, four people at a class day (4 h) each. The cost is the hours at $65/h, the
  rate the fab tables use.

The recommendation, in order:

1. SendCutSend, when it holds the piece's tolerances and arrives by the date assembly needs the piece;
2. Xometry, when the shop would be late and the cheapest Xometry tier that arrives in time costs at most 1.5 times the
   shop's hours at $65/h, or $250 more (buying time from January's shop at a fair price);
3. the shop, when it finishes the piece no more than 2 working days after the need date (first tracks wait on the
   approvals until about Jan 13 anyway);
4. otherwise Xometry's cheapest tier that beats the shop at no more than twice its cost; otherwise the shop.

Need dates: S1 Mon Jan 4 (its frame goes up then), S2 Wed Jan 6, FT-0 Thu Jan 7, FT-1 Mon Jan 11. A piece the shop
makes and then sends out for black anodizing (MK-19b, MK-21a) would count as done at its last shop session: the anodize
is for stray light (the route masks the O-ring groove and the seat), so it can follow first tracks. Both wait for now,
with the layer camera and the raking lights (break_plan.WAIT_PIECES; budget-35k decisions B0555 and B0556). Set ANODIZE_BD to
the anodizer's working days to make FT-0 wait for it instead (no anodizer's lead was read). MK-22b stays in the shop: its bore is cut to the collimator's
measured diameter (its drawing), and the collimator comes with the laser.

    python3 desktop-lpbf/fast-track/shop/cnc_compare.py

Writes out/cnc-compare.csv and out/cnc-compare.md. break_plan.py and order_list.py read the CSV.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import break_plan as B  # noqa: E402
import byu_orders as O  # noqa: E402

FT = HERE.parent
OUT = HERE / "out"
D = dt.date
ORDER = D(2026, 12, 17)                 # Sterling approves (and, on his card, places)
PLACED = O.placed(ORDER, "ME Orders")   # the ME office places it: Fri Dec 18 (expected)
XOM_FIRST = D(2027, 1, 4)            # Xometry: CNC ordered after Dec 9 doesn't arrive by Dec 31
XOM_CLOSED = {D(2026, 12, 24), D(2026, 12, 25), D(2026, 12, 31), D(2027, 1, 1)}
SHIP = {"expedite": 1, "standard": 2, "domestic_economy": 3, "economy": 4}
NEED = {"S1": D(2027, 1, 4), "S2": D(2027, 1, 6), "FT-0": D(2027, 1, 7), "FT-1": D(2027, 1, 11)}
RATE = 65.0
LOOSE = (None, "±.005″")            # SendCutSend's ±.005″ holds these
SCS_CSV = OUT / "sendcutsend-cnc-2026-12-16.csv"
# Xometry's Dec 17 re-quote of the six pieces it makes (one quote, each with its drawing): every tier's price at the
# FT-1 quantity and Xometry's own arrival date for an order placed Dec 17. It replaces the Dec 11 quotes for them.
REQUOTE_CSV = OUT / "xometry-requote-2026-12-17.csv"
CNC = ("ST-25Y", "DM-1", "VF-4")
ANODIZE_BD = 0      # 0: anodize after first tracks (a decision to confirm; see the docstring)
KEEP = {"MK-22b": "its bore is cut to the collimator's measured diameter + 0.10 (the drawing), and the collimator comes "
                  "with the laser (L1, about Dec 30)"}


def bd(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in XOM_CLOSED:
            n -= 1
    return d


def money(x):
    return float(str(x).replace(",", "").replace("$", "")) if str(x).strip() not in ("", "None") else None


def prose_usd(x):
    """A price in prose: to the dollar under $1,000, else to the nearest $500 (the repo's rule)."""
    return f"${x:,.0f}" if x < 1000 else f"about ${int(round(x / 500.0)) * 500:,}"


def pieces():
    """The CNC pieces of S1-FT-1 in route.py's mix (a step on the ST-25Y, DM-1 or VF-4), excluding waiting ones."""
    P = B.pieces_and_hours()
    return [pid for pid in B.queue_order(P) if pid != "E1 box" and P[pid]["state"] in B.TO_FT1 and
            any(s[0] in CNC for s in P[pid]["steps"])], P


def inhouse_dates(P):
    """Each piece's last shop session in scenario C with everything made here (the 'make' option)."""
    sess, fin, rem, _, _, _ = B.plan(P, "C", 1, False)
    last = {}
    for x in sess:
        last[x["pid"]] = max(last.get(x["pid"], x["date"]), x["date"])
    return last, fin


def nbd(a, b):
    """Working days from a to b (b after a)."""
    n, d = 0, a
    while d < b:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in XOM_CLOSED:
            n += 1
    return n


def requotes():
    """{pid: [option]} from the Dec 17 re-quote: Xometry's own arrival date for an order placed Dec 17."""
    out = {}
    if REQUOTE_CSV.exists():
        for r in csv.DictReader(open(REQUOTE_CSV)):
            out.setdefault(r["piece"], []).append(dict(tier=r["tier"], made=r["made"], usd=float(r["usd"]),
                                                       days=int(r["lead_days"]), xom_arrives=D.fromisoformat(r["arrives"]),
                                                       quote=r["quote"], read_utc=r["read_utc"]))
    return out


def xometry_options(q, qty, placed=PLACED, rq=None):
    """[(tier, made, price at the FT-1 quantity, production days, in-hand estimate)] for an order that reaches
    Xometry on `placed`: from the Dec 17 re-quote where there is one (Xometry's own arrival date, a working day later
    for each working day the order is placed after Dec 17), else from the Dec 11 quote."""
    if rq:
        return [dict(o, arrive=O.in_hand(bd(o["xom_arrives"], nbd(ORDER, placed)), 0)) for o in rq]
    opts = []
    for slot in ("least", "standard", "fastest"):
        tier = q.get(f"xometry_{slot}_tier")
        price = money(q.get(f"xometry_ft1_{slot}_usd"))
        days = q.get(f"xometry_{slot}_own_lead_days")
        if not tier or price is None or not days:
            continue
        arr = O.in_hand(max(bd(placed, int(float(days)) + SHIP.get(tier, 3)), XOM_FIRST), 0)
        opts.append(dict(tier=tier, made=q.get(f"xometry_{slot}_made", ""), usd=price, days=int(float(days)), arrive=arr))
    return opts


def main():
    pids, P = pieces()
    man = {p["pid"]: p for p in json.load(open(FT / "fab/out/xometry/manifest.json"))}
    xq = {r["piece"]: r for r in csv.DictReader(open(FT / "fab/out/xometry-quotes.csv"))}
    hours = {r["pid"]: r for r in csv.DictReader(open(FT / "fab/out/hours.csv"))}
    scs = {r["pid"]: r for r in csv.DictReader(open(SCS_CSV))} if SCS_CSV.exists() else {}
    made_on, _ = inhouse_dates(P)
    RQ = requotes()
    rows = []
    for pid in pids:
        p, m, q, h, s = P[pid], man.get(pid, {}), xq.get(pid, {}), hours.get(pid, {}), scs.get(pid, {})
        qty = int(m.get("qty") or 1)
        st = p["state"]
        need = NEED[st]
        tight = m.get("tight")
        threads = int(m.get("threads") or 0)
        mat = m.get("material", "")
        h_lo, h_ex, h_hi = (round(float(h.get(k) or 0), 1) for k in ("low_h", "total_h", "high_h"))
        make_d = made_on.get(pid)
        if make_d and m.get("finish") == "black" and ANODIZE_BD:
            make_d = bd(make_d, ANODIZE_BD)
        # SendCutSend
        scs_usd = money(s.get("ft1_subtotal_usd")) if s else None
        # the read date is Thursday's batch (read after Wednesday's cut-off); the office places it a working day later
        scs_card = D.fromisoformat(s["ft1_arrives"]) if s.get("ft1_arrives") else None
        scs_arr = O.in_hand(bd(scs_card, nbd(ORDER, PLACED)), 0) if scs_card else None
        if not s:
            scs_why = "not 6061" if not mat.startswith("6061") else "not read"
        elif s.get("error"):
            scs_why = "no price: " + s["error"][:80]
        elif tight not in LOOSE:
            n = int(m.get('tight_n') or 1)
            scs_why = f"holds only ±.005″; the drawing has {tight} on {n} feature{'s' if n > 1 else ''}"
        else:
            scs_why = ""
        scs_ok = scs_usd is not None and scs_arr is not None and not scs_why
        # Xometry
        xo = xometry_options(q, qty, rq=RQ.get(pid))
        in_time = sorted([o for o in xo if o["arrive"] <= need], key=lambda o: o["usd"])
        fastest = min(xo, key=lambda o: (o["arrive"], o["usd"])) if xo else None
        xpick = in_time[0] if in_time else fastest
        xom_why = "" if xo else ("no Macor at Xometry" if "Macor" in mat else "no Dec 11 price")
        # decision
        make_usd = h_ex * RATE
        late = 0
        if make_d:
            dd = need
            while dd < make_d:
                dd = bd(dd, 1)
                late += 1
        fair = [o for o in in_time if o["usd"] <= max(1.5 * make_usd, make_usd + 250)]
        beats = sorted([o for o in xo if make_d and o["arrive"] < make_d and o["usd"] <= 2 * make_usd],
                       key=lambda o: o["usd"])
        anod = (" (then outside anodizing)" if ANODIZE_BD else " (anodized after first tracks)") \
            if m.get("finish") == "black" else ""
        if pid in KEEP:
            rec, why, xpick = "make in January", KEEP[pid], (xpick if xo else None)
        elif scs_ok and scs_arr <= need:
            cheaper = sorted([o for o in xo if o["usd"] < scs_usd], key=lambda o: o["usd"])
            rec, why = "SendCutSend now", (f"holds its tolerances and arrives {scs_arr:%a %b %-d}, before {need:%b %-d}"
                                           + (f" (Xometry's {cheaper[0]['tier'].replace('_', ' ')} is "
                                              f"${cheaper[0]['usd']:,.0f} but arrives about "
                                              f"{cheaper[0]['arrive']:%b %-d})" if cheaper else ""))
        elif fair and make_d and make_d > need:
            xpick = fair[0]
            rec, why = "Xometry now", (f"{xpick['tier'].replace('_', ' ')} arrives about {xpick['arrive']:%a %b %-d} for "
                                       f"${xpick['usd']:,.0f}; the shop would finish it {B.fmt_d(make_d)}{anod}, after "
                                       f"{need:%b %-d}, for {h_ex:.1f} h")
        elif make_d and late <= 2:
            rec, why = "make in January", (f"the shop finishes it {B.fmt_d(make_d)}{anod}"
                                           + (f", {late} working day{'s' if late > 1 else ''} after {need:%b %-d}"
                                              if late else f", by {need:%b %-d}")
                                           + ((f"; the cheapest Xometry tier in time costs {prose_usd(in_time[0]['usd'])}"
                                               if late else
                                               f"; Xometry's {in_time[0]['tier'].replace('_', ' ')} (${in_time[0]['usd']:,.0f}, "
                                               f"about {in_time[0]['arrive']:%b %-d}) is the fallback if January's "
                                               f"shop time runs short") if in_time else ""))
        elif beats:
            xpick = beats[0]
            rec, why = "Xometry now", (f"the shop would finish it only {B.fmt_d(make_d)}{anod}; Xometry's "
                                       f"{xpick['tier'].replace('_', ' ')} arrives about {xpick['arrive']:%a %b %-d} "
                                       f"for ${xpick['usd']:,.0f}")
        else:
            rec, why = "make in January", (f"the shop finishes it {B.fmt_d(make_d)}{anod}"
                                           + (f" ({xom_why})" if xom_why else "; no vendor is in time at a fair price"))
        bench = round(0.25 + (0.1 * threads if rec == "SendCutSend now" else 0.0), 2)
        arrive = scs_arr if rec == "SendCutSend now" else (xpick["arrive"] if rec == "Xometry now" else None)
        # on Sterling's card the order reaches Xometry Thursday: the cheapest tier in time from then
        xo_c = xometry_options(q, qty, placed=ORDER, rq=RQ.get(pid))
        in_time_c = sorted([o for o in xo_c if o["arrive"] <= need], key=lambda o: o["usd"])
        xcard = in_time_c[0] if in_time_c else (min(xo_c, key=lambda o: (o["arrive"], o["usd"])) if xo_c else None)
        card = scs_card if rec == "SendCutSend now" else (xcard["arrive"] if rec == "Xometry now" and xcard else None)
        card_usd = scs_usd if rec == "SendCutSend now" else (xcard["usd"] if rec == "Xometry now" and xcard else None)
        usd = scs_usd if rec == "SendCutSend now" else (xpick["usd"] if rec == "Xometry now" else round(h_ex * RATE))
        rows.append(dict(
            pid=pid, name=p["name"], state=st, qty=qty, material=mat, tightest=tight or "±.005″ (standard)",
            tight_features=m.get("tight_n") or "", threads=threads, need_by=need.isoformat(),
            make_hours_low=h_lo, make_hours_expected=h_ex, make_hours_high=h_hi, make_usd_at_65=round(h_ex * RATE),
            make_done=make_d.isoformat() if make_d else "",
            scs_usd_ft1_qty=f"{scs_usd:.2f}" if scs_usd is not None else "", scs_usd_qty1=s.get("q1_each_usd", ""),
            scs_arrives=scs_arr.isoformat() if scs_arr else "", scs_note=scs_why, scs_read_utc=s.get("read_utc", ""),
            xom_tier=xpick["tier"] if xpick else "", xom_made=xpick["made"] if xpick else "",
            xom_usd_ft1_qty=f"{xpick['usd']:.2f}" if xpick else "", xom_production_days=xpick["days"] if xpick else "",
            xom_arrives_est=xpick["arrive"].isoformat() if xpick else "",
            xom_fastest=(f"{fastest['tier']} ${fastest['usd']:.2f} about {fastest['arrive']:%b %-d}" if fastest else ""),
            xom_quote=(RQ[pid][0]["quote"] if pid in RQ else q.get("xometry_quote", "")),
            xom_note=xom_why or ("Dec 17 re-quote; Xometry's own arrival date" if pid in RQ else
                                 "Dec 11 price (the Dec 16 re-quote stopped at a captcha)"),
            recommendation=rec, why=why, order_by=ORDER.isoformat() if rec != "make in January" else "",
            placed=PLACED.isoformat() if rec != "make in January" else "",
            arrives=arrive.isoformat() if arrive else "", arrives_on_card=card.isoformat() if card else "",
            card_tier=(xcard["tier"] if rec == "Xometry now" and xcard else ""),
            usd_on_card=f"{card_usd:.2f}" if card_usd is not None else "",
            usd=f"{usd:.2f}" if usd is not None else "",
            bench_h_after_arrival=bench if rec != "make in January" else ""))
    OUT.mkdir(exist_ok=True)
    with open(OUT / "cnc-compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    write_md(rows)
    for r in rows:
        print(f"{r['pid']:7} {r['state']:5} {r['tightest']:>20} make {r['make_done'] or '-':10} "
              f"SCS {r['scs_arrives'] or '-':10} {r['scs_usd_ft1_qty'] or '-':>9}  XOM {r['xom_tier'] or '-':16} "
              f"{r['xom_arrives_est'] or '-':10} {r['xom_usd_ft1_qty'] or '-':>8}  -> {r['recommendation']}")


def fmt(iso):
    return D.fromisoformat(iso).strftime("%a %b %-d") if iso else "-"


def usd(x):
    return f"${float(x):,.2f}" if str(x).strip() else "-"


def write_md(rows):
    L = ["# Buy or make: the CNC pieces on the path to FT-1 (`cnc_compare.py`)", "",
         "No shop access Dec 18 - Jan 5 (issue 455, follow-up of Dec 16). Each piece: SendCutSend CNC (the Dec 16 "
         "live price and date; 6061 only, ±.005″, no drawing), Xometry (with the drawing's tolerances: the Dec 17 "
         "re-quote and Xometry's own dates for the six pieces it makes, else the Dec 11 price with arrival estimated, "
         "Jan 4 at the earliest), or made in 117 EB from Jan 6 (scenario C, everything made here). "
         "Prices are at FT-1's quantity.", "",
         "Dates count BYU's ordering lag (`byu_orders.py`, Sterling's comment of Dec 17): approved Thu Dec 17, the ME "
         "office places the order Fri Dec 18, and the vendor's clock starts then. On Sterling's card it starts "
         "Thursday; the totals give both.", "",
         "| Piece | State | Qty | Tightest callout | Make: hours (low / exp. / high), done | SendCutSend now | "
         "Xometry now (Dec 17 or Dec 11 price) | Recommendation |",
         "|---|---|---:|---|---|---|---|---|"]
    for r in rows:
        mk = (f"{r['make_hours_low']} / {r['make_hours_expected']} / {r['make_hours_high']} h, "
              f"{fmt(r['make_done'])}")
        sc = (f"{usd(r['scs_usd_ft1_qty'])}, {fmt(r['scs_arrives'])}" + (f" ({r['scs_note']})" if r['scs_note'] else "")
              if r['scs_usd_ft1_qty'] else (r['scs_note'] or "-"))
        xo = (f"{usd(r['xom_usd_ft1_qty'])} {r['xom_tier'].replace('_', ' ')}, about {fmt(r['xom_arrives_est'])}"
              if r['xom_usd_ft1_qty'] else (r['xom_note'] or "-"))
        L.append(f"| {r['pid']} {short(r['name'])} | {r['state']} | {r['qty']} | {r['tightest']}"
                 f"{' x' + str(r['tight_features']) if r['tight_features'] else ''} | {mk} | {sc} | {xo} | "
                 f"**{r['recommendation']}**: {r['why']} |")
    buy = {k: [r for r in rows if r["recommendation"] == k] for k in ("SendCutSend now", "Xometry now")}
    made = [r for r in rows if r["recommendation"] == "make in January"]
    L += ["", "## Totals", ""]
    for k, rs in buy.items():
        L.append(f"- **{k}:** {', '.join(r['pid'] for r in rs)}: {prose_usd(sum(float(r['usd']) for r in rs))} at "
                 f"FT-1's quantities (each piece's price is in the table), in hand {', '.join(fmt(a) for a in sorted({r['arrives'] for r in rs}))}.")
    for k, rs in buy.items():
        if rs:
            L.append(f"- **{k}, on Sterling's card (placed Thu Dec 17):** "
                     f"{prose_usd(sum(float(r['usd_on_card'] or r['usd']) for r in rs))}, in hand "
                     f"{', '.join(fmt(a) for a in sorted({r['arrives_on_card'] for r in rs if r['arrives_on_card']}))}"
                     + (" (the cheapest tiers still in time from Thursday)." if k == "Xometry now" else "."))
    L.append(f"- **Made in 117 EB from Jan 6:** {', '.join(r['pid'] for r in made)}: "
             f"{sum(float(r['make_hours_expected']) for r in made):.1f} h expected.")
    L += ["", "## How each piece was called", "",
          "1. SendCutSend, when it holds the piece's tolerances (±.005″ or looser) and arrives by the date assembly "
          "needs the piece.",
          "2. Xometry, when the shop would be late and the cheapest Xometry tier that arrives in time costs at most "
          "1.5 times the shop's hours at $65/h, or $250 more.",
          "3. The shop, when it finishes the piece no more than 2 working days after the need date.",
          "4. Otherwise Xometry's cheapest tier that beats the shop at no more than twice its cost; otherwise the shop.",
          "",
          "Need dates: S1 Mon Jan 4, S2 Wed Jan 6, FT-0 Thu Jan 7, FT-1 Mon Jan 11. MK-22b stays in the shop whatever "
          "the price: its bore is cut to the measured collimator. MK-19b and MK-21a wait with the layer camera and "
          "the raking lights, whose bars the $35,000 plan defers (issue 495). The six pieces bought from "
          "Xometry were quoted again on Dec 17 (Q45-2968-7519; set MK-05 to 10 before checkout); the rest keep their "
          "Dec 11 quotes. The SendCutSend reads, "
          "with their times, are in [`sendcutsend-cnc-2026-12-16.csv`](sendcutsend-cnc-2026-12-16.csv), with a screenshot of "
          "each in [`sendcutsend-cnc-2026-12-16/`](sendcutsend-cnc-2026-12-16/) (`<piece>_q<quantity>.jpg`). Its prices "
          "include the default media-blast finish; MK-19b and MK-21a were read with black anodize."]
    (OUT / "cnc-compare.md").write_text("\n".join(L) + "\n")


def short(name, n=48):
    if len(name) <= n:
        return name
    cut = name[:n].rsplit(" ", 1)[0]
    if cut.count("(") > cut.count(")"):
        cut = cut[:cut.rfind("(")]
    return cut.rstrip(" ,;:") + "…"


if __name__ == "__main__":
    main()
