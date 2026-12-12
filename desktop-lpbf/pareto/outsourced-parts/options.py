"""options.csv for the outsourced-parts Pareto study (issue 391): one row per made piece x outsourcing route.

Sources, all on the fast-track branch unless said otherwise:
  - Xometry, PR 379 (fab/out/xometry/results/*.json, each quote's own record: five tiers per part with production
    days, price, whether the tier could be chosen on that quote, and where it is made);
  - OSH Cut and SendCutSend for the flat redesign (quotes/quotes.csv, version "flat": OSH Cut's set-cart line prices
    read in the browser, SendCutSend's configurator), SendCutSend CNC and JLCCNC for the machined pieces (no fits
    given to either), Craftcloud and JLC3DP for printing (printed/quotes/);
  - the lean run's lab routes (lean/out/made-parts.csv: the H2D prints and the Macor standoffs by hand);
  - this study's own fresh quotes and fits, when present (out/fresh_options.csv from fresh.py,
    out/predicted_options.csv from variants.py), catalog parts (out/catalog_options.csv from catalog.py) and OSH Cut's
    API quotes for MK-09g and MK-15d (out/oshcut_options.csv from oshcut_more.py) and for the cube's MK-01c, MK-08f
    and MK-12b drawn the flat study's way (out/oshcut_cube_options.csv from oshcut_cube.py), and JLCCNC's quotes for
    four simplified pieces with their drawings attached (out/jlccnc_options.csv from jlccnc_drawings.py),
    and SendCutSend's configurator for the five flat pieces only OSH Cut had priced (out/sendcutsend_options.csv
    from sendcutsend_more.py).
The complexity metrics come from out/inventory.csv (inventory.py).

Conventions (README.md "Methods"):
  - lead days: calendar days from an order placed Mon Dec 14 to the first BYU working day the part is in hand,
    from each vendor's business-day lead time (common.busday_add, common.in_hand);
  - costs: the vendor's price for the row's quantity, with shipping where the vendor shows it; Utah sales tax is not
    added (7.45 % in Provo unless bought tax-exempt through BYU: lean/README.md "Purchasing");
  - order-level fees (OSH Cut's expedite and rush fees, JLCCNC's UPS shipping) are rows of their own, part "order";
  - byu_hours: receiving and inspection plus whatever the route leaves to BYU (deburring, taps, reaming, press-ins).

    python desktop-lpbf/pareto/outsourced-parts/options.py   -> options.csv
"""
from __future__ import annotations

import collections
import datetime as dt
import glob
import json
import math
import re

from common import (FAB, FT, HERE, NEED_BY, ORDER_DAY, OUT, busday_add, cal_days, d, jdump, num, read_csv,
                    write_csv)

COLS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
        "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass",
        "safety_notes", "function_metrics", "status", "source_url", "read_utc", "notes"]
REL = "desktop-lpbf/fast-track/"
XSHIP = {"expedite": 1, "super_expedite": 1, "standard": 2, "domestic_economy": 3, "economy": 4}   # PR 379 README
XQUOTE_SPREAD = 1.09     # PR 379: the same piece was up to 9 % dearer on another quote (MK-09d): cost_high
NOFIT_FACTOR = 1.5       # estimate: a quote given no tolerances, threads or finish, raised for the drawing's fits
SLIP_BD = 2              # estimate: business days a vendor's date can slip (carrier, queue): lead_days_high

# Pieces whose function bears on safety (safety rules on PR 294): the beam enclosure (window stack, beam tube, lens
# collar, collimator adapter), the argon boundary (gland, cube plates, window), and anything that holds or touches
# aluminum powder (NFPA 484: conductive and grounded).
BEAM = {"MK-02a", "MK-02b", "MK-02c", "MK-02d", "MK-02e", "MK-02f", "MK-02g", "MK-02h", "MK-02i", "MK-02j",
        "MK-10a", "MK-10b", "MK-10c", "MK-10d", "MK-22b", "MK-22a", "MK-12", "MK-12b"}
GAS = {"MK-07", "MK-13", "MK-14", "MK-21c", "MK-01", "MK-01c", "MK-11a", "MK-11b", "MK-27a", "MK-27c", "MK-27b",
       "MK-27d", "MK-19b", "MK-21a"}
POWDER = {"MK-03", "MK-04", "MK-05", "MK-06a", "MK-06b", "MK-06c", "MK-06d", "MK-08a", "MK-08b", "MK-08c", "MK-08d",
          "MK-08e", "MK-08f", "MK-16", "MK-24", "MK-25", "MK-26", "MK-28a", "MK-28b", "MK-28c", "MK-28d", "MK-28e",
          "MK-29a", "MK-29b", "MK-29c", "MK-29d", "MK-30", "MK-15d", "MK-17b"}
# outside the box or used before the laser runs at power (printed/README.md): a polymer print is allowed
PRINT_OK = {"MK-18a", "MK-20a", "MK-20c", "MK-17b"}


def _nonsel():
    """fresh.py's factor on the price Xometry lists for a tier the quote could not select (expedite: x0.60)"""
    p = OUT / "fit_with_fresh.json"
    if not p.exists():
        return {}
    fits = json.load(open(p))["fits"]
    return {t: dict(factor=f["design_nonsel"]["nonsel_factor"], s=f["design_nonsel"]["loo_rmse_log"])
            for t, f in fits.items() if "design_nonsel" in f and t == "expedite"}


NONSEL = _nonsel()


def safety(pid: str, metal: bool, note_extra: str = ""):
    roles = [r for r, s in (("beam enclosure", BEAM), ("argon boundary or gas path", GAS),
                            ("holds or touches Al powder", POWDER)) if pid in s]
    if not roles and pid not in PRINT_OK:
        return "na", note_extra
    if metal:
        return "yes", "; ".join(roles + ["metal as drawn, function unchanged"] + ([note_extra] if note_extra else []))
    if pid in PRINT_OK:
        return "yes", "polymer allowed: outside the box or used before the laser runs at power (printed/README.md)"
    return "no", "; ".join(roles + ["polymer print fails it (printed/README.md: heat, scattered 1070 nm light, "
                                    "NFPA 484 grounding, outgassing)"])


def lead_from_bd(n_bd: float, low_bd=None, high_bd=None):
    n = int(round(n_bd))
    lo = int(round(low_bd)) if low_bd is not None else n
    hi = int(round(high_bd)) if high_bd is not None else n + SLIP_BD
    return (cal_days(ORDER_DAY, busday_add(ORDER_DAY, lo)), cal_days(ORDER_DAY, busday_add(ORDER_DAY, n)),
            cal_days(ORDER_DAY, busday_add(ORDER_DAY, hi)))


def bd_between(a: dt.date, b: dt.date) -> int:
    """business days from a (an order day) to b (an arrival), vendor holidays skipped"""
    n, day = 0, a
    while day < b:
        day += dt.timedelta(days=1)
        if day.weekday() < 5 and day.isoformat() not in ("2026-12-24", "2026-12-25", "2027-01-01"):
            n += 1
    return n


def metrics(inv: dict, extra: dict | None = None, lead_exp: int | None = None) -> str:
    m = collections.OrderedDict()
    if inv:
        for k, name, unit in (("stock_cm3", "stock_volume", "cm3"), ("part_cm3", "part_volume", "cm3"),
                              ("removed_cm3", "removed_volume", "cm3"), ("removed_pct", "removed_share", "%")):
            if inv.get(k) not in (None, ""):
                m[name] = f"{float(inv[k]):.1f} {unit}"
        for k in ("setups", "mill_setups", "lathe_setups", "n_features", "n_holes", "n_tapped", "entry_dirs"):
            if inv.get(k) not in (None, ""):
                m[k.replace("n_", "")] = int(float(inv[k]))
        if num(inv.get("cam_min_freecad")):
            m["cam_min_freecad"] = f"{float(inv['cam_min_freecad']):.1f} min"
        if num(inv.get("cam_min_recount")):
            m["cam_min_recount"] = f"{float(inv['cam_min_recount']):.1f} min"
        if num(inv.get("lathe_min")):
            m["lathe_min_est"] = f"{float(inv['lathe_min']):.1f} min"
        if inv.get("tol_in") not in (None, ""):
            m["tightest_tol"] = f"±{float(inv['tol_in']):g} in at {inv['tol_n']}"
        if num(inv.get("roughness_uin")):
            m["roughness"] = f"{float(inv['roughness_uin']):g} uin Ra"
        if inv.get("threads") not in (None, ""):
            m["threads"] = int(float(inv["threads"]))
        m["state"] = inv.get("state")
        m["need_by"] = inv.get("need_by")
        if lead_exp is not None and inv.get("need_days") not in (None, ""):
            m["meets_need"] = bool(lead_exp <= int(float(inv["need_days"])))
    if extra:
        m.update(extra)
    return jdump(m)


def row(**k):
    r = {c: "" for c in COLS}
    r["area"] = "made_parts"
    r.update(k)
    for c in ("cost_low_usd", "cost_exp_usd", "cost_high_usd"):
        if isinstance(r[c], float):
            r[c] = f"{r[c]:.2f}"
    return r


# ----------------------------------------------------------------------------------------------------------------
def xometry_rows(inv, byu):
    """every tier of every part on PR 379's quotes; a piece's superseded quotes are skipped (its CSV row names its
    latest), the expedite-check quotes are kept as their own rows"""
    xq = {r["piece"]: r for r in read_csv(FAB / "out" / "xometry-quotes.csv")}
    latest = {p: r["xometry_quote"] for p, r in xq.items() if r["xometry_quote"]}
    checks = {p: r["xometry_expedite_check_quote"] for p, r in xq.items() if r.get("xometry_expedite_check_quote")}
    out = []
    for f in sorted(glob.glob(str(FAB / "out" / "xometry" / "results" / "*.json"))):
        res = json.load(open(f))
        own = res.get("own") or {}
        q = own.get("quote") or res.get("quote")
        read = own.get("read_utc") or res.get("finished_utc", "")
        for part, rec in (own.get("parts") or {}).items():
            pid = part.replace(".step", "")
            check = checks.get(pid) == q
            if latest.get(pid) != q and not check:
                continue
            i = inv.get(pid, {})
            qty = rec.get("qty") or i.get("qty")
            for tier, t in (rec.get("tiers") or {}).items():
                if not t.get("price"):
                    continue
                if tier == "super_expedite" and not t.get("selectable"):
                    continue        # never selectable on any quote here (112 of 112), often below expedite
                prod = t["lead_days"]
                lo, ex, hi = lead_from_bd(prod + XSHIP[tier])
                card = None
                if not check:
                    # the card Xometry showed at this tier and price (read Dec 11, a Friday: one business day later
                    # for a Monday Dec 14 order); issue 391's as-drawn control matched this to the day
                    xr = xq.get(pid, {})
                    for c in ("least", "standard", "fastest"):
                        if (xr.get(f"xometry_{c}_tier") == tier and xr.get(f"xometry_ft1_{c}_arrives")
                                and abs(num(xr.get(f"xometry_ft1_{c}_usd"), -1) - t["price"]) < 0.01):
                            card = (c, d(xr[f"xometry_ft1_{c}_arrives"]))
                    if card:
                        a = busday_add(card[1], 1)
                        ex = cal_days(ORDER_DAY, a)
                        lo, hi = ex, cal_days(ORDER_DAY, busday_add(a, SLIP_BD))
                status = "quote" if t.get("selectable") else "estimate"
                p_lo = p_ex = float(t["price"])
                p_hi = t["price"] * XQUOTE_SPREAD
                nf = NONSEL.get(tier)
                if nf and not t.get("selectable"):
                    # an unselectable tier's listed price runs low (fresh.py: expedite x0.60); the price it would cost
                    p_ex = t["price"] / nf["factor"]
                    p_lo, p_hi = p_ex * math.exp(-nf["s"]), p_ex * math.exp(nf["s"])
                sp, sn = safety(pid, True)
                out.append(row(
                    option_id=f"MP-{pid}-xometry-{tier}" + ("-small" if check else ""),
                    description=f"{pid} {i.get('name', '')[:70]}: CNC at Xometry, {tier.replace('_', ' ')} tier "
                                f"({t.get('made', '')}), as drawn with the drawing's callouts",
                    vendor="Xometry", part_numbers=pid, qty=qty,
                    cost_low_usd=p_lo, cost_exp_usd=p_ex, cost_high_usd=p_hi,
                    lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
                    byu_hours=byu["machined_out"](pid), safety_pass=sp, safety_notes=sn,
                    function_metrics=metrics(i, {"route": "CNC, as drawn", "fits_quoted": True,
                                                 "xometry_tier": tier, "selectable_on_quote": bool(t.get("selectable")),
                                                 "production_bd": prod, "made": t.get("made")}, ex),
                    status=status,
                    source_url=f"https://www.xometry.com/quoting/quote/{q}/ (signed-in account only); "
                               f"{REL}fab/out/xometry/results/{f.split('/')[-1]}",
                    read_utc=read,
                    notes=(f"Xometry's '{card[0]}' card arrives {card[1].isoformat()} for a Dec 11 order; +1 business "
                       f"day for Dec 14; " if card else f"{prod} production days + {XSHIP[tier]} shipping (PR 379's "
                       f"rule); ") +
                      ("tier not selectable on this quote (Xometry's own record lists it; PR 379: a quote seems to "
                           "offer expedite only when every part on it qualifies, so a smaller quote may)" if
                           status == "estimate" else "") +
                          (f"; listed ${t['price']:.2f}, raised x{1 / nf['factor']:.2f} (fresh.py: on issue 391's "
                           f"quotes an unselectable tier's listed price ran low)" if nf and not t.get("selectable")
                           else "") +
                          ("; a small check quote (PR 379) " if check else "") +
                          "; Utah tax not included; Xometry's price, shipping not separately stated",
                ))
    return out


def flat_rows(inv, byu):
    """the flat redesign at OSH Cut (set-cart line prices, browser, Dec 11) and SendCutSend (configurator)"""
    Q = read_csv(FT / "quotes" / "quotes.csv")
    out = []
    by = collections.defaultdict(list)
    for r in Q:
        if r["version"] == "flat" and r["site"] in ("OSH Cut", "SendCutSend") and num(r["price_usd"]):
            by[(r["parent"], r["site"])].append(r)
    for (parent, site), rs in sorted(by.items()):
        i = inv.get(parent)
        if not i:
            continue
        qty_piece = int(float(i["qty"]))
        if site == "OSH Cut":
            # the set cart's line prices (no order-level fee in a line); the cart was read at each part's set quantity
            setc = [r for r in rs if "oshcut_flat_set" in r["screenshot"] or "set" in r["note"].lower()[:0]]
            if not setc:
                continue
            for opt in ("Standard", "Expedited", "Priority Rush"):
                lines = {}
                for r in setc:
                    if r["option"] == opt:
                        lines[r["part"]] = r
                if not lines:
                    continue
                price = sum(num(r["price_usd"]) for r in lines.values())
                bdays = {"Standard": 3, "Expedited": 2, "Priority Rush": 1}[opt] + 1    # ships + 1 day (Vineyard, UT)
                lo, ex, hi = lead_from_bd(bdays)
                sp, sn = safety(parent, True)
                ship = sorted({r["ship_or_delivery_date"][:10] for r in lines.values()})
                out.append(row(
                    option_id=f"MP-{parent}-oshcut-flat-{opt.lower().replace(' ', '-')}",
                    description=f"{parent} {i['name'][:60]}: flat redesign (flat/), laser-cut"
                                f"{', tapped, countersunk' if 'tap' in ' '.join(r['process'] for r in rs) else ''}"
                                f" at OSH Cut, {opt}; layers {', '.join(sorted(lines))}",
                    vendor="OSH Cut", part_numbers=parent, qty=qty_piece,
                    cost_low_usd=price, cost_exp_usd=price, cost_high_usd=price * 1.05,
                    lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
                    byu_hours=byu["flat"](parent), safety_pass=sp, safety_notes=sn,
                    function_metrics=metrics(i, {"route": "flat (laser-cut stack or plate)", "layers": len(lines),
                                                 "fits_quoted": True, "setups": 0}, ex),
                    status="quote",
                    source_url=f"https://www.oshcut.com (cart, no account); {REL}quotes/quotes.csv; "
                               f"{REL}quotes/screenshots/browser/oshcut_flat_set_standard_1.png to _7.png",
                    read_utc=max(r["date_read_utc"] for r in lines.values()),
                    notes=f"line prices in the FT-1 flat set cart (Dec 11; the lean run re-quoted its cart Dec 12 at "
                          f"about the same: lean/oshcut/lean_carts.csv); ships {ship[-1]} for a Dec 10 order; add "
                          f"the order-level row MP-order-oshcut-{opt.lower().replace(' ', '-')} once per order; "
                          f"shipping and tax at checkout (not shown)",
                ))
        else:
            q1 = {}
            for r in rs:
                if int(float(r["qty"])) in (1, qty_piece):
                    q1.setdefault(r["part"], {})[int(float(r["qty"]))] = r
            lines, arrivals, shots = [], [], []
            for part, byq in q1.items():
                r = byq.get(qty_piece) or byq.get(1)
                if not r:
                    continue
                mult = 1 if int(float(r["qty"])) == qty_piece else qty_piece
                lines.append(num(r["price_usd"]) * mult)
                a = d(r["ship_or_delivery_date"])
                if a:
                    arrivals.append(a)
                if r["screenshot"]:
                    shots.append(r["screenshot"])
            if not lines or not arrivals:
                continue
            price = sum(lines)
            n_bd = bd_between(dt.date(2026, 12, 10), max(arrivals))
            lo, ex, hi = lead_from_bd(n_bd)
            sp, sn = safety(parent, True)
            out.append(row(
                option_id=f"MP-{parent}-sendcutsend-flat",
                description=f"{parent} {i['name'][:60]}: flat redesign (flat/) at SendCutSend, its configurator's "
                            f"earliest arrival",
                vendor="SendCutSend", part_numbers=parent, qty=qty_piece,
                cost_low_usd=price, cost_exp_usd=price, cost_high_usd=price * 1.05,
                lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
                byu_hours=byu["flat"](parent), safety_pass=sp, safety_notes=sn,
                function_metrics=metrics(i, {"route": "flat (laser-cut)", "layers": len(lines), "fits_quoted": True,
                                             "setups": 0}, ex),
                status="quote",
                source_url=f"https://app.sendcutsend.com (no login); {REL}quotes/quotes.csv; "
                           + "; ".join(REL + "quotes/" + s for s in sorted(set(shots))[:4]),
                read_utc=max(r["date_read_utc"] for r in rs),
                notes="configurator price per layer at the piece's quantity; 'arrives as soon as' for a Dec 10 order, "
                      "re-based to Dec 14 in business days; shipping free on set-sized carts (quotes/README.md); "
                      "expedited options sit behind checkout and were not read",
            ))
    return out


def machined_floor_rows(inv, byu):
    """SendCutSend CNC (6061 only) and JLCCNC: shapes priced without their fits"""
    Q = read_csv(FT / "quotes" / "quotes.csv")
    out = []
    for r in Q:
        if r["version"] != "machined" or not num(r["price_usd"]):
            continue
        pid = r["parent"]
        i = inv.get(pid)
        if not i:
            continue
        qty_piece = int(float(i["qty"]))
        q = int(num(r["qty"], 0) or 0)
        if q != qty_piece and not (q == 1 and qty_piece > 1):
            continue
        if q == 1 and qty_piece > 1 and any(num(x["qty"], 0) == qty_piece and x["parent"] == pid and
                                            x["site"] == r["site"] and x["option"] == r["option"] for x in Q):
            continue
        price = num(r["price_usd"]) * (qty_piece if q == 1 else 1)
        if r["site"] == "SendCutSend":
            n_bd = bd_between(dt.date(2026, 12, 10), d(r["ship_or_delivery_date"]))
            lo, ex, hi = lead_from_bd(n_bd)
            vendor, oid = "SendCutSend", f"MP-{pid}-sendcutsend-cnc"
            desc = "CNC at SendCutSend (6061-T6), the model only"
            src = f"https://app.sendcutsend.com (no login); {REL}quotes/{r['screenshot']}"
        elif r["site"] == "JLCCNC":
            m = re.search(r"build (\d+) days", r["lead_time"])
            build = int(m.group(1)) if m else 6
            lo, ex, hi = lead_from_bd(build + 3, build + 2, build + 4 + SLIP_BD)
            vendor = "JLCCNC"
            tier = r["option"].split()[0].lower()
            oid = f"MP-{pid}-jlccnc-{tier}"
            desc = f"CNC at JLCCNC ({r['option']}, made in China, UPS Express Saver DDP), JLCCNC's defaults"
            src = f"https://jlccnc.com (quote page, no order); {REL}quotes/screenshots/{r['screenshot'].split('screenshots/')[-1]}"
        else:
            continue
        sp, sn = safety(pid, True, "fits not quoted: BYU checks them on receipt")
        out.append(row(
            option_id=oid, description=f"{pid} {i['name'][:60]}: {desc}", vendor=vendor, part_numbers=pid,
            qty=qty_piece, cost_low_usd=price, cost_exp_usd=price, cost_high_usd=price * NOFIT_FACTOR,
            lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
            byu_hours=byu["machined_nofit"](pid), safety_pass=sp, safety_notes=sn,
            function_metrics=metrics(i, {"route": "CNC, model only", "fits_quoted": False}, ex),
            status="quote", source_url=src, read_utc=r["date_read_utc"],
            notes="no tolerances, threads or finish given to the vendor, so a floor for the drawing's part; cost_high "
                  f"x{NOFIT_FACTOR} is an estimate for adding them" + (
                      "; JLCCNC: 'quotation will be completed in 2-4 hours' (a person reviews it); add the order's "
                      "UPS row MP-order-jlccnc-ups once" if vendor == "JLCCNC" else ""),
        ))
    return out


def printed_rows(inv, byu):
    Q = read_csv(FT / "quotes" / "quotes.csv")
    out = []
    seen = set()
    for r in Q:
        if r["version"] != "printed" or not num(r["price_usd"]):
            continue
        pid = r["parent"]
        i = inv.get(pid)
        if not i:
            continue
        metal = any(k in r["material"] for k in ("316L", "Al 6061", "AlSi10Mg"))
        kind = "cheapest" if r["option"].startswith("cheapest") else "fastest"
        key = (pid, r["site"], r["material"], kind)
        if key in seen:
            continue
        seen.add(key)
        if not metal and pid not in PRINT_OK:
            pass                                    # kept: the safety column rules it out
        a = d(r["ship_or_delivery_date"])
        n_bd = bd_between(dt.date(2026, 12, 11), a)
        lo, ex, hi = lead_from_bd(n_bd, n_bd, n_bd + SLIP_BD + (3 if r["site"] == "JLC3DP" else 0))
        qty_piece = int(float(i["qty"]))
        price = num(r["price_usd"]) * (qty_piece if int(float(r["qty"])) == 1 else 1)
        sp, sn = safety(pid, metal)
        mat = re.sub(r"[^a-z0-9]+", "-", r["material"].lower()).strip("-")
        out.append(row(
            option_id=f"MP-{pid}-print-{r['site'].lower()}-{mat}-{kind}",
            description=f"{pid} {i['name'][:50]}: printed in {r['material']} ({r['site']}, {kind} offer)",
            vendor=r["site"], part_numbers=pid, qty=qty_piece,
            cost_low_usd=price, cost_exp_usd=price, cost_high_usd=price * 1.1,
            lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
            byu_hours=byu["printed_metal"](pid) if metal else 0.25,
            safety_pass=sp, safety_notes=sn,
            function_metrics=metrics(i, {"route": f"print, {r['material']}", "fits_quoted": False}, ex),
            status="quote",
            source_url=f"{'https://craftcloud3d.com' if r['site'] == 'Craftcloud' else 'https://jlc3dp.com'} "
                       f"(instant quote, no account); {REL}printed/quotes/summary.csv",
            read_utc=r["date_read_utc"],
            notes=f"{r['option'][:120]}; price includes shipping as the site showed it"
                  + ("; metal print: BYU faces the base, reams and taps (about 1 h, printed/README.md, estimate)"
                     if metal else ""),
        ))
    return out


def lab_rows(inv):
    """the lean run's lab routes: H2D prints, Macor standoffs by hand; and the bought pieces"""
    out = []
    for r in read_csv(FT / "lean" / "out" / "made-parts.csv"):
        pid = r["piece"]
        i = inv.get(pid, {})
        if r["v1_vendor"] == "lab H2D":
            sp, sn = safety(pid, False)
            out.append(row(option_id=f"MP-{pid}-print-lab-h2d-pc", description=f"{pid} {i.get('name', '')[:60]}: "
                           f"printed in PC on the lab's Bambu H2D (printed/, lean/)", vendor="lab (H2D)",
                           part_numbers=pid, qty=r["qty"], cost_low_usd=1.0, cost_exp_usd=3.0, cost_high_usd=5.0,
                           lead_days_low=1, lead_days_exp=2, lead_days_high=3, byu_hours=num(r["v1_lab_h"]),
                           safety_pass=sp, safety_notes=sn,
                           function_metrics=metrics(i, {"route": "print, PC, lab H2D"}, 2), status="estimate",
                           source_url=f"{REL}printed/out/slice.csv; {REL}lean/out/made-parts.csv",
                           read_utc="2026-12-12", notes="filament only; the printer's time is unattended"))
        if r["v1_route"].startswith("hand"):
            out.append(row(option_id=f"MP-{pid}-lab-hand", description=f"{pid} {i.get('name', '')[:60]}: by hand in "
                           f"the lab from parts.csv H4's Macor rod (diamond saw, drill, lap)", vendor="lab",
                           part_numbers=pid, qty=r["qty"], cost_low_usd=0.0, cost_exp_usd=0.0, cost_high_usd=0.0,
                           lead_days_low=1, lead_days_exp=2, lead_days_high=3, byu_hours=num(r["v1_lab_h"]),
                           safety_pass="yes", safety_notes="ceramic standoffs insulate the 200 C block: as drawn",
                           function_metrics=metrics(i, {"route": "hand, lab"}, 2), status="estimate",
                           source_url=f"{REL}lean/out/made-parts.csv; {REL}fab/out/hours.csv",
                           read_utc="2026-12-12",
                           notes="minor machining at BYU (2.2 h); the rod is a bought line (parts.csv H4), not here"))
    extra = [("MK-24s", "hand", 4, 2.18), ("MK-20a", "h2d", 1, 0.2), ("MK-20c", "h2d", 3, 0.3)]
    have = {r["part_numbers"] for r in out}
    for pid, kind, qty, h in extra:
        if pid in have:
            continue
        i = inv.get(pid, {})
        if kind == "hand":
            out.append(row(option_id=f"MP-{pid}-lab-hand", description=f"{pid} {i.get('name', '')[:60]}: by hand "
                           f"in the lab from Macor rod, as MK-03s", vendor="lab", part_numbers=pid, qty=qty,
                           cost_low_usd=0.0, cost_exp_usd=0.0, cost_high_usd=0.0, lead_days_low=1, lead_days_exp=2,
                           lead_days_high=3, byu_hours=h, safety_pass="yes",
                           safety_notes="ceramic standoffs insulate the 200 C block: as drawn",
                           function_metrics=metrics(i, {"route": "hand, lab"}, 2), status="estimate",
                           source_url=f"{REL}fab/out/hours.csv", read_utc="2026-12-12",
                           notes="minor machining at BYU (fab/out/hours.csv: 2.18 h expected)"))
        else:
            sp, sn = safety(pid, False)
            out.append(row(option_id=f"MP-{pid}-print-lab-h2d-pc", description=f"{pid} {i.get('name', '')[:60]}: "
                           f"printed in PC on the lab's Bambu H2D (printed/; lean/ defers it with monitoring)",
                           vendor="lab (H2D)", part_numbers=pid, qty=qty, cost_low_usd=0.2, cost_exp_usd=0.5,
                           cost_high_usd=1.0, lead_days_low=1, lead_days_exp=2, lead_days_high=3, byu_hours=h,
                           safety_pass=sp, safety_notes=sn, function_metrics=metrics(i, {"route": "print, PC, lab H2D"}, 2),
                           status="estimate", source_url=f"{REL}printed/out/slice.csv; {REL}lean/README.md",
                           read_utc="2026-12-12", notes="filament only (lean/README.md: 3-7 g)"))
    return out


def order_rows():
    """order-level fees: one row per vendor and lead option, part 'order'"""
    out = []
    Q = read_csv(FT / "quotes" / "quotes.csv")
    # OSH Cut: a one-part cart's price less the same layer's set-cart line, at each lead option (MK-02b-3, MK-11a-3)
    fees = collections.defaultdict(list)
    for part in ("MK-02b-3", "MK-11a-3", "MK-02b-1"):
        one = {r["option"]: num(r["price_usd"]) for r in Q if r["part"] == part and r["site"] == "OSH Cut" and
               r["version"] == "flat" and r["qty"] == "1" and not r["screenshot"]}
        line = {r["option"]: num(r["price_usd"]) for r in Q if r["part"] == part and r["site"] == "OSH Cut" and
                r["version"] == "flat" and r["qty"] == "1" and "oshcut_flat_set" in r["screenshot"]}
        for opt in ("Standard", "Expedited", "Priority Rush"):
            if opt in one and opt in line:
                fees[opt].append(one[opt] - line[opt])
    for opt, v in fees.items():
        fee = sum(v) / len(v)
        bdays = {"Standard": 3, "Expedited": 2, "Priority Rush": 1}[opt] + 1
        lo, ex, hi = lead_from_bd(bdays)
        out.append(row(option_id=f"MP-order-oshcut-{opt.lower().replace(' ', '-')}",
                       description=f"OSH Cut order-level charge at {opt}, once per cart (a one-part cart less the "
                                   f"same layer's line in the set cart)",
                       vendor="OSH Cut", part_numbers="order", qty=1, cost_low_usd=min(v), cost_exp_usd=fee,
                       cost_high_usd=max(v), lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi, byu_hours=0,
                       safety_pass="na", function_metrics=jdump({"per": "order"}), status="quote",
                       source_url=f"{REL}quotes/quotes.csv (MK-02b-1, MK-02b-3, MK-11a-3)",
                       read_utc="2026-12-11", notes="the lean run's Dec 12 cart: Standard $1,028.84, Expedited "
                                                    "$1,388.97, Priority Rush $1,491.84 (lean/oshcut/lean_carts.csv)"))
    out.append(row(option_id="MP-order-jlccnc-ups", description="JLCCNC order shipping, UPS Express Saver DDP",
                   vendor="JLCCNC", part_numbers="order", qty=1, cost_low_usd=24.82, cost_exp_usd=40.29,
                   cost_high_usd=52.87, lead_days_low=0, lead_days_exp=0, lead_days_high=0, byu_hours=0,
                   safety_pass="na", function_metrics=jdump({"per": "order", "weight_kg_exp": 1.85}), status="quote",
                   source_url=(f"{REL}quotes/quotes.csv (JLCCNC batches 1 and 2); desktop-lpbf/pareto/outsourced-parts/"
                               "out/jlccnc/jlccnc_dec12.json; desktop-lpbf/pareto/outsourced-parts/out/jlccnc/"
                               "order_through_FT-1_five.png; desktop-lpbf/pareto/outsourced-parts/out/jlccnc/"
                               "order_all_thirteen.png"),
                   read_utc="2026-12-12T10:41:20Z",
                   notes="duties paid; per order; Dec 12 reads by order weight: low = one part alone ($24.82 up to "
                         "0.49 kg); exp = the five picks through FT-1 (MK-22b-S, MK-10c-S, MK-10a-S, MK-15c-S, "
                         "MK-07; 1.85 kg), and the same for the cube's six (1.63 kg); high = all 13 drawing-quoted "
                         "pieces in one order (3.52 kg); Dec 11: batch 2 alone $36.20, both batches $94.79"))
    return out


def byu_hours(inv):
    flat = json.load(open(FT / "flat" / "out" / "hours_flat.json"))["pieces"]
    flat = {p["pid"]: p for p in flat} if isinstance(flat, list) else flat

    def receive(pid):
        i = inv.get(pid, {})
        return 0.25 + (0.25 if str(i.get("seal")) == "True" else 0.0)

    def machined_out(pid):
        return round(receive(pid), 2)

    def machined_nofit(pid):
        i = inv.get(pid, {})
        tapped = int(float(i.get("n_tapped") or 0))
        return round(receive(pid) + 0.25 + tapped * 2.5 / 60, 2)     # check the fits; tap by hand at 2.5 min a hole

    def flat_h(pid):
        f = (flat.get(pid) or {}).get("flat") or {}
        if not f.get("total_h"):
            return 0.5
        return round(max(f["total_h"] - (f.get("cam_h") or 0.0), 0.25), 2)   # the flat pattern is drawn: no CAM

    def printed_metal(pid):
        return 1.25                                                   # printed/README.md: about 1 h, + receiving
    return dict(machined_out=machined_out, machined_nofit=machined_nofit, flat=flat_h, printed_metal=printed_metal)


def main():
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    byu = byu_hours(inv)
    rows = []
    rows += xometry_rows(inv, byu)
    rows += flat_rows(inv, byu)
    rows += machined_floor_rows(inv, byu)
    rows += printed_rows(inv, byu)
    rows += lab_rows(inv)
    fresh_ids = set()
    for extra in ("fresh_options.csv", "predicted_options.csv", "catalog_options.csv", "oshcut_options.csv",
                  "oshcut_cube_options.csv", "jlccnc_options.csv", "sendcutsend_options.csv"):
        p = OUT / extra
        if p.exists():
            got = read_csv(p)
            if extra == "fresh_options.csv":
                fresh_ids = {r["option_id"] for r in got}
            if extra == "predicted_options.csv":
                # a prediction is dropped where a fresh quote has the same piece, tier and quantity
                got = [r for r in got if r["option_id"].replace("-predicted", "") not in fresh_ids]
            rows += got
    rows += order_rows()
    ids = collections.Counter(r["option_id"] for r in rows)
    for r in rows:
        if ids[r["option_id"]] > 1:
            ids[r["option_id"]] -= 1
            r["option_id"] += f"-{ids[r['option_id']] + 1}"
    write_csv(HERE / "options.csv", rows, COLS)
    by = collections.Counter(r["vendor"] for r in rows)
    print(len(rows), "rows;", dict(by))


if __name__ == "__main__":
    main()
