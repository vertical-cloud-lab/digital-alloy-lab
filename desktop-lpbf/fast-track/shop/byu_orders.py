"""BYU's ordering lag: when an approved order reaches the vendor, and when it is in hand (issue 455, Sterling's comment
of 2026-12-17 00:22 UTC).

The order list of Dec 16 counted each vendor's lead time from the moment Sterling approves. ME Orders doesn't work that
way. After Sterling approves, a student secretary in the ME office places the order during office hours, often the
next business day. The vendor ships to the office at 350 EB, and someone picks it up there.

Our own records (approval or order creation, then arrival), from Sterling's comment:

    argon regulator (byu-finances 169)    approved Nov 5 (evening), arrived Nov 6: about 1 day
    Al rod (DAL 152)                      approved Sep 22, arrived Sep 24: 2 days
    sieves (byu-finances 132)             order created Oct 23-24, arrived Mon Oct 27: about 2 business days
    PLA filament (byu-vcl 132)            opened Jun 13, arrived Tue Jun 16
    caliper (byu-vcl 119)                 opened Jun 2, arrived Tue Jun 9
    OT-2 camera parts, ME Order 13690     created Nov 11; first box Nov 17 (4 business days), the lens Nov 24
    Thermo Fisher powder, ME Order 13300  never placed; the quote expired
    ESPI powders, ME Order 13301          shipped on the vendor's date, weeks later
    a purchase order (over $3,500)        request sent Dec 8, still going back and forth with the office on Dec 16

The routes ("via"):

- ME Orders: the office places the order one office day after approval (the same day at best), then the vendor's
  lead time runs. In stock at a US vendor, that is typically 2-4 business days from approval to in hand.
- quote or PO: anything over the P-card's $3,500 per-transaction limit, a vendor not yet set up, or anything that
  needs a quote. 5-15 office days (1-3 weeks) before the vendor has the order, counted only on days the office places
  orders, so longer over the break.
- Sterling's card: he places the order himself on the day he approves it. It is the only route that skips the office's
  queue, and it has the same $3,500 per-transaction limit. Don't split an order to get under it.

The office's calendar over the break is unknown (a question for Sterling to ask the ME office on Thu Dec 17), so these
cases:

- expected: the office places orders on Thu-Fri Dec 17-18 and again from Mon Jan 4. Nothing approved after Fri Dec 18
  is placed before Jan 4. 350 EB receives packages on every BYU working day, Dec 21-23 and Dec 28-30 included (Sterling's
  own estimate, "approved Thu Dec 17, most likely in hand Mon Dec 21 to Wed Dec 23", assumes this).
- closed: as expected, and 350 EB receives nothing from Sat Dec 19 to Sun Jan 3. Packages that land then wait there
  until Mon Jan 4. A quote or PO still takes the expected 10 office days.
- staffed: the office places orders the day they are approved and receives on every BYU working day (the best case).
- slow (quotes and POs only): 15 office days before the vendor has the order, otherwise as expected.

BYU's holidays (HR's schedule): Dec 24-25 and Dec 31 - Jan 1; and Mon Jan 18, Martin Luther King Jr. Day. Packages that
land on a closed day wait at 350 EB. Freight over 70 lb goes to BYU's freight dock at the ELLB (2350 N Freedom Blvd)
instead, which adds days: two working days here (assumed). Lead times are counted in BYU working days from the day the vendor has the order to
delivery at BYU, as order_list.py's reads were.

BYU's own rules (read on Dec 17 through the Internet Archive's copies, since byu.edu refused the runner):

- P-card: "Per-transaction limit: Up to $3,500"; "Requests to increase the per-transaction spending limit above the
  maximum of $3,500 to purchase a good or service will not be approved"; "Do not split a single purchase into multiple
  transactions to bypass spending limits" (purchasing.byu.edu/purchasing-cards). The only marketplace it bars is
  peer-to-peer payment (Venmo).
- Over $3,500: "you will need a purchase order through Workday"; competitive bids are "recommended for purchases of
  $5,000 or more" and required from $10,000 (purchasing.byu.edu/y-marketplace-purchase-orders). "Allow approximately 10
  days for Purchasing personnel to source your order and for your department approver to approve it"
  (purchasing.byu.edu/encumbrances); engineering's Capstone office: "Allow ten days to two weeks for a large order to
  be placed through University Purchasing; shipping time will then be added" (capstone.byu.edu/orders). "Vendors need
  to be set-up prior to an order being placed with a vendor" (purchasing.byu.edu/suppliers-vendors).
- eBay: "If you are purchasing from a source other than an established business (such as from eBay or a private
  individual), special purchasing requirements will apply" (capstone.byu.edu/orders).
- Receiving: "US Mail, FedEx, and UPS packages are delivered to BYU Mail Services at 701 E. University Parkway", and
  "LTL shipments are delivered to 2350 N. Freedom Blvd" (purchasing.byu.edu/suppliers-vendors); "Freight over 70 lbs.
  must be shipped to the ELLB: 2350 N Freedom Blvd" (pf.byu.edu/contact). Mail Services is open Mon-Fri 8:15 AM - 5:15
  PM, closed Dec 24-25 and Dec 31 - Jan 1 (print-mail.byu.edu/mail), so a package reaches 350 EB through it.
- Holidays: Dec 24-25, Dec 31 - Jan 1 and Mon Jan 18, 2027 (hrs.byu.edu/holiday-schedule); Winter classes start
  Jan 6, 2027 (academiccalendar.byu.edu).

Standard library only; imported by order_list.py, break_plan.py and cnc_compare.py.
"""
from __future__ import annotations

import datetime as dt

D = dt.date
APPROVE = D(2026, 12, 17)                    # Sterling approves Thursday morning's list
HOLIDAYS = {D(2026, 12, 24), D(2026, 12, 25), D(2026, 12, 31), D(2027, 1, 1), D(2027, 1, 18)}
DARK = (D(2026, 12, 19), D(2027, 1, 3))      # the office places no orders (expected), and receives nothing (closed)
CARD_LIMIT = 3500.0                          # BYU P-card, per transaction (purchasing.byu.edu, read Dec 16)
CENTRAL_RECEIVING_DAYS = 2                   # over 70 lb: through the ELLB freight dock (assumed)
PO_DAYS = (5, 10, 15)                        # office days before the vendor has a quote-or-PO order: best, expected
                                             # (also when 350 EB is closed), slow (1-3 weeks)
CASES = ("staffed", "expected", "closed")
VIAS = ("ME Orders", "quote or PO", "Sterling's card")


def byu_day(d):
    return d.weekday() < 5 and d not in HOLIDAYS


def places(d, case="expected"):
    """Does the ME office place orders on d?"""
    if not byu_day(d):
        return False
    return case == "staffed" or not (DARK[0] <= d <= DARK[1])


def receives(d, case="expected"):
    """Does 350 EB take in packages on d?"""
    if not byu_day(d):
        return False
    return case != "closed" or not (DARK[0] <= d <= DARK[1])


def nxt(d, pred, include=False):
    """The first day after d (or from d, with include) that pred accepts."""
    if include and pred(d):
        return d
    d += dt.timedelta(days=1)
    while not pred(d):
        d += dt.timedelta(days=1)
    return d


def bd_fwd(d, n):
    """n BYU working days after d (n = 0: d itself)."""
    while n > 0:
        d += dt.timedelta(days=1)
        if byu_day(d):
            n -= 1
    return d


def placed(approve, via, case="expected", po_days=None):
    """The day the vendor has the order."""
    if via == "Sterling's card":
        return approve
    if via == "quote or PO":
        n = po_days if po_days is not None else {"staffed": PO_DAYS[0], "expected": PO_DAYS[1],
                                                  "closed": PO_DAYS[1]}[case]
        d = approve
        for _ in range(n):
            d = nxt(d, lambda x: places(x, case))
        return d
    # ME Orders: one office day after approval; the same day at best
    return nxt(approve, lambda x: places(x, case), include=(case == "staffed"))


def in_hand(placed_on, lead_bd, case="expected", heavy=False):
    """In hand at 350 EB: lead_bd BYU working days after the vendor has the order, then the first day 350 EB takes in
    packages (the ELLB freight dock's days first, for freight over 70 lb)."""
    d = bd_fwd(placed_on, int(lead_bd))
    if heavy:
        d = bd_fwd(d, CENTRAL_RECEIVING_DAYS)
    return nxt(d, lambda x: receives(x, case), include=True)


def when(via, lead_lo, lead_hi, approve=APPROVE, heavy=False):
    """Everything order_list.py shows for one row: placement and in-hand dates in each case."""
    lo = lead_lo if lead_lo is not None else lead_hi
    mid = int(-(-(lo + lead_hi) // 2))
    out = dict(placed=placed(approve, via, "expected"), placed_best=placed(approve, via, "staffed"),
               placed_worst=placed(approve, via, "closed"))
    out["lo"] = in_hand(out["placed"], lo, "expected", heavy)
    out["mid"] = in_hand(out["placed"], mid, "expected", heavy)
    out["hi"] = in_hand(out["placed"], lead_hi, "expected", heavy)
    out["best"] = in_hand(out["placed_best"], lo, "staffed", heavy)
    out["closed"] = in_hand(out["placed_worst"], lead_hi, "closed", heavy)
    out["closed_mid"] = in_hand(placed(approve, via, "closed"), mid, "closed", heavy)
    # a quote or PO that takes 3 weeks to reach the vendor (the closed case keeps the expected 2 weeks)
    out["placed_slow"] = placed(approve, via, "expected", po_days=PO_DAYS[2] if via == "quote or PO" else None)
    out["slow"] = in_hand(out["placed_slow"], lead_hi, "expected", heavy)
    out["card_hi"] = in_hand(approve, lead_hi, "expected", heavy)
    out["card_mid"] = in_hand(approve, mid, "expected", heavy)
    return out


def latest_approval(via, lead_hi, need, heavy=False, first=APPROVE):
    """The last day Sterling can approve and still have it in hand by need (expected case, the lead's high end);
    None if even an approval on `first` is late."""
    best = None
    d = first
    while d <= need:
        if byu_day(d) and in_hand(placed(d, via, "expected"), lead_hi, "expected", heavy) <= need:
            best = d
        d += dt.timedelta(days=1)
    return best


def fmt(d):
    return d.strftime("%a %b %-d") if d else ""


def span(a, b):
    """'Mon Dec 21' or 'Mon Dec 21 - Wed Dec 23'."""
    if a == b or b is None:
        return fmt(a)
    return f"{fmt(a)} - {fmt(b)}"


if __name__ == "__main__":     # the cases on a few typical rows, for checking
    for via, lo, hi, heavy in (("ME Orders", 1, 2, False), ("ME Orders", 2, 4, False), ("Sterling's card", 1, 2, False),
                               ("ME Orders", 3, 7, True), ("quote or PO", 3, 10, False), ("ME Orders", 5, 10, False)):
        w = when(via, lo, hi, heavy=heavy)
        print(f"{via:16} lead {lo}-{hi}{' heavy' if heavy else ''}: placed {fmt(w['placed'])} (best {fmt(w['placed_best'])}),"
              f" in hand {span(w['lo'], w['hi'])}, best {fmt(w['best'])}, if 350 EB closed {fmt(w['closed'])}, "
              f"card {fmt(w['card_hi'])}")
