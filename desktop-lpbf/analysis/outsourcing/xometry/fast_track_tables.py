"""Tables for the fast track's Xometry quotes (issue 367, third run, 2026-12-11).

Reads fab/out/xometry/manifest.json and the batch results in fab/out/xometry/results/*.json (written by
`xometry_quote.py batch`), the in-house hours (fab/out/hours.csv, PR 266's allowances as fab/hours.py applies them),
the flat study's disposition and hours (flat/out/hours_flat.csv), and SendCutSend's instant quotes (quotes/quotes.csv).
Writes fab/out/xometry-quotes.csv (one row per piece) and fab/out/xometry/tables.md (the tables for
xometry-quotes.md), and fab/out/xometry/totals.json.

Make or buy, per piece:
- in house = expected hours x $65 (CAM, setup, run, deburr; no stock), and the piece is needed by its state's date in
  the flat study's two-person schedule (NEED below);
- buy = the cheapest Xometry lead time that arrives by that date, if it costs less than in house;
- for FT-1V and FT-1T3, which the 3-week schedule doesn't reach before the first coupons (Jan 6), every lead time is
  in time;
- the flat study's own call (OSH Cut flat parts) is shown beside it: where a piece is now a laser-cut part, the
  Xometry price is for the machined piece it replaces.

    python fast_track_tables.py
"""
from __future__ import annotations

import csv
import json
import pathlib
from datetime import date, timedelta

REPO = pathlib.Path(__file__).resolve().parents[4]
FT = REPO / "desktop-lpbf" / "fast-track"
X = FT / "fab" / "out" / "xometry"
RATE = 65.0
LEADS = ("Least Expensive", "Standard", "Fastest")
# The date each state's pieces are needed, from flat/out/schedule_flat.json (two people, expected hours, orders on
# Mon Dec 14): S1 and S2 parts by their assembly steps (Dec 18), FT-0 by its assembly (Dec 21), FT-1's by the
# FT-0 -> FT-1 upgrade (Dec 23). FT-1V and FT-1T3 come after the first coupons (Jan 6).
NEED = {"S1": date(2026, 12, 18), "S2": date(2026, 12, 18), "FT-0": date(2026, 12, 21), "FT-1": date(2026, 12, 23),
        "FT-1V": date(2027, 1, 6), "FT-1T3": date(2027, 1, 6)}
MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
# Each part's own arrival date. Xometry's quote page gives every part the same date per option, the slowest part's
# (the quote's own record has each part's lead time in production days, per tier). A part's own date is its lead time
# plus the tier's shipping days, in business days from the order (weekends, Dec 25 and Jan 1 off). Shipping days per
# tier are read off each quote (card date minus its slowest part's lead time); where a tier isn't on a quote's cards,
# these defaults (the values every quote gave) apply. Orders go in on the schedule's day, Mon Dec 14 (the dates
# Xometry shows are for an order on Dec 11, one business day earlier).
HOLIDAYS = {date(2026, 12, 25), date(2027, 1, 1)}
TRANSIT = {"expedite": 1, "super_expedite": 1, "standard": 2, "domestic_economy": 3, "economy": 4}
QUOTED_ON, ORDER = date(2026, 12, 11), date(2026, 12, 14)
# MK-22b is quoted as PR 364 redrew it (84 mm flange), so its hours come from PR 364's fab/out/hours.csv at 1a303249
# (fab/hours.py on the new block), and SendCutSend's price, read for the old clamp block, is left out.
HOURS_OVERRIDE = {"MK-22b": dict(total_h="5.23", low_h="2.29", high_h="7.59",
                                 source="PR 364's fab/out/hours.csv at 1a303249 (the 84 mm flange)")}
SCS_STALE = {"MK-22b": "SendCutSend's $385 was for the old clamp block (80 x 67.5 x 25), not PR 364's 84 mm flange"}
# Pieces Xometry gave no instant price for, and why (filled in from the runs; see xometry-quotes.md).
MACOR = ("Macor is not among Xometry's 62 CNC materials (no ceramic or glass; 'Other' covers metal and "
         "plastic only); uploaded in Q40-5948-6033, then removed from it so its aluminum price can't be ordered")
NOT_PRICED: dict[str, str] = {"MK-03s": MACOR, "MK-24s": MACOR}


def arrival(s: str | None) -> date | None:
    """'Dec 31' or 'Thu, Dec 31' -> a date in Dec 2026 or Jan 2027."""
    if not s:
        return None
    s = s.split(",")[-1].strip()
    try:
        mon, day = s.split()[:2]
        m = MONTHS[mon[:3]]
        return date(2026 if m >= 11 else 2027, m, int(day))
    except Exception:
        return None


def iso_date(s: str | None) -> date | None:
    """'2026-12-15 (arrives as soon as Tue, Dec 15)' -> date(2026, 12, 15)."""
    try:
        return date.fromisoformat((s or "")[:10])
    except ValueError:
        return None


def add_bd(d: date, n: int) -> date:
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n -= 1
    return d


def bd_between(a: date, b: date) -> int:
    n = 0
    while a < b:
        a += timedelta(days=1)
        if a.weekday() < 5 and a not in HOLIDAYS:
            n += 1
    return n


def calibrate(r: dict) -> tuple[dict, dict]:
    """Per quote: which Xometry tier each card option is (matched by price), and each tier's shipping days."""
    own = (r.get("own") or {}).get("parts") or {}
    votes = {}
    for part, c in (r.get("qty_ft1") or {}).items():
        tiers = (own.get(part) or {}).get("tiers") or {}
        for lab, o in (c.get("options") or {}).items():
            for k, t in tiers.items():
                if t.get("price") is not None and o.get("total") is not None and abs(t["price"] - o["total"]) < 0.02:
                    votes.setdefault(lab, {}).setdefault(k, 0)
                    votes[lab][k] += 1
    lab2key = {lab: max(v, key=v.get) for lab, v in votes.items()}
    transit = dict(TRANSIT)
    for lab, k in lab2key.items():
        lmax = max((p["tiers"][k]["lead_days"] for p in own.values() if k in p.get("tiers", {})), default=None)
        first = next(iter((r.get("qty_ft1") or {}).values()), {})
        a = arrival(((first.get("options") or {}).get(lab) or {}).get("arrives"))
        if lmax is not None and a:
            transit[k] = bd_between(QUOTED_ON, a) - lmax
    return lab2key, transit


def load_results() -> dict:
    out = {}
    for f in sorted((X / "results").glob("*.json")):
        r = json.loads(f.read_text())
        lab2key, transit = calibrate(r)
        own = (r.get("own") or {}).get("parts") or {}
        for part, c in (r.get("qty1") or {}).items():
            pid = part.rsplit(".", 1)[0]
            out[pid] = dict(quote=r["quote"], date=r["started_utc"][:10], q1=c,
                            qft1=(r.get("qty_ft1") or {}).get(part), cfg=(r.get("parts") or {}).get(part, {}),
                            drawing=(r.get("drawings") or {}).get(part), batch=r["batch"],
                            own=own.get(part) or {}, lab2key=lab2key, transit=transit)
    return out


def scs_prices(pid: str, qty: int, sheet: bool, rows: list) -> tuple:
    """SendCutSend's instant price for the piece itself: CNC for a machined piece, laser cut and bent for a sheet one."""
    def pick(q):
        best = None
        for r in rows:
            if r["part"] != pid or r["site"] != "SendCutSend" or not r["price_usd"]:
                continue
            if int(float(r["qty"] or 0)) != q:
                continue
            p = r["process"]
            ok = ("bent" in p or "countersunk" in p) if sheet else ("CNC" in p)
            if not ok:
                continue
            if not sheet and "simplified" not in r["note"] and best is not None:
                continue
            best = r
        return best
    r1, rq = pick(1), pick(qty)
    lead = (r1 or rq or {}).get("ship_or_delivery_date", "")
    return (float(r1["price_usd"]) if r1 else None, float(rq["price_usd"]) if rq else None, lead)


def dfm_summary(dfm: str) -> str:
    """'8/8 passed' (CNC) or '15/15 passed' (sheet), or the checks that did not pass, e.g.
    'Wall Thickness Check: Warning (thicken to 0.024″)'."""
    if not dfm:
        return ""
    t = [x.strip() for x in dfm.split("|")]
    n = next((x for x in t if "/" in x and x.replace("/", "").isdigit()), "")
    bad = []
    for i, x in enumerate(t[1:-1], 1):
        if t[i + 1] in ("Warning", "Failed", "Needs review") and x not in ("Needs review", "DFM Check") and \
                not x.startswith(","):
            note = ""
            for y in t[i + 2:i + 6]:
                if "at least" in y:
                    note = " (thicken to " + y.split("at least", 1)[1].split()[0].rstrip(".") + ")"
            bad.append(f"{x}: {t[i + 1]}{note}")
    return "; ".join(dict.fromkeys(bad)) if bad else (f"{n} passed" if n else dfm[:80])


def drawing_threads(cfg: dict, card: dict) -> str:
    """What Xometry read as the thread count on the drawing, against the drawing's own count as entered: 'matches'
    (the card says "Matches your drawing"), or the count it read instead (from the configuration dialog's "Drawing
    Shows: N"), or '' where the card has no drawing read."""
    if not card.get("drawing_read"):
        return ""
    if "Threads and Tapped Holes" in (card.get("matches") or []):
        return "matches"
    for reads in (cfg.get("drawing_reads_after") or {}, cfg.get("drawing_reads") or {}):
        v = reads.get("Threads and Tapped Holes", "")
        if v.startswith("shows"):
            return v.replace("shows ", "")
    return "mismatch"


def settings_check(m: dict, card: dict) -> str:
    """The card's settings against the manifest (the drawing): 'ok', or what differs."""
    st = card.get("settings") or {}
    bad = []
    th = st.get("Threads and Tapped Holes")
    if m.get("threads") is not None and th is not None and str(th).strip() != str(m["threads"]):
        bad.append(f"threads {th} (drawing {m['threads']})")
    tol = st.get("Precision Tolerance", "")
    if m.get("tight"):
        if not tol.startswith(m["tight"]):
            bad.append(f"tolerance {tol[:12]} (drawing {m['tight']})")
        elif f"tightest tolerance: {m.get('tight_n') or 1}" not in tol:
            bad.append(f"tolerance locations {tol.split(':')[-1].strip()} (drawing {m.get('tight_n') or 1})")
    elif tol and not tol.startswith("±.005") and not (tol.startswith("±.010") and "PEEK" in st.get("Material", "")):
        # (±.010″ is Xometry's standard for plastics, about ISO 2768-m at these sizes)
        bad.append(f"tolerance {tol[:12]} (drawing standard)")
    ro = st.get("Precision Surface Roughness", "")
    if m.get("rough_uin"):
        if f"{m['rough_uin']}uin" not in ro:
            bad.append(f"roughness {ro} (drawing {m['rough_uin']} uin)")
        elif f"Locations: {m.get('rough_n') or 1}" not in ro:
            bad.append(f"roughness at {ro.split(',')[-1].strip()} (drawing {m.get('rough_n') or 1} location(s))")
    fin = st.get("Finish", "")
    if m.get("finish") == "black" and "Black" not in fin:
        bad.append(f"finish {fin} (drawing black anodize)")
    return "; ".join(bad) or "ok"


def money(x) -> str:
    return "" if x in (None, "") else f"${float(x):,.0f}"


def blocks(rows: list, tot: dict, quotes: list) -> dict:
    """The generated tables, by name. tables.md has them all; xometry-quotes.md takes each between its
    <!-- name:begin --> and <!-- name:end --> markers."""
    B = {}
    L = ["| Quote | Batch | Pieces | Made | Upload | Configured (all pieces) | Arrives (quote page): LE / Std / Fast |",
         "|---|---|---|---|---|---|---|"]
    for q in quotes:
        L.append(f"| `{q['quote']}` | {q['batch']} | {q['n']} | {q['date']} | {q['upload_s'] or '-'} s | "
                 f"{q['configured_s'] or '-'} s | {q['arrives']} |")
    B["quotes"] = L
    L = ["| Piece | State | FT-1 qty | Xometry, qty 1: LE / Std / Fast | Xometry, FT-1 qty: LE / Std / Fast | "
         "In house, h (expected) | In house at $65/h | SendCutSend, qty 1 / FT-1 qty | Quote | Call (in time) | "
         "Call (cost only) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        x1 = " / ".join(money(r.get(f"xometry_qty1_{k}_usd")) or "-" for k in ("least", "standard", "fastest"))
        xf = " / ".join(money(r.get(f"xometry_ft1_{k}_usd")) or "-" for k in ("least", "standard", "fastest"))
        sc = " / ".join(money(v) or "-" for v in (r.get("sendcutsend_usd_qty1"), r.get("sendcutsend_usd_qty_ft1")))
        if not r.get("xometry_quote") or r.get("xometry_not_priced"):
            x1 = xf = "not priced" if r.get("xometry_not_priced") else "-"
        L.append(f"| {r['piece']} | {r['state']} | {r['qty_ft1']} | {x1} | {xf} | {r.get('in_house_h_expected') or ''} | "
                 f"{money(r.get('in_house_usd_at_65'))} | {sc} | {r.get('xometry_quote') or ''} | {r['call']} | "
                 f"{r.get('call_cost_only', '')} |")
    B["pieces"] = L
    L = ["| Lead time | Pieces | All in house | All Xometry | Cheapest mix | Bought / made in the mix |",
         "|---|---|---|---|---|---|"]
    for k, nm in (("least", "Least Expensive"), ("standard", "Standard"), ("fastest", "Fastest")):
        t = tot[k]
        L.append(f"| {nm} | {t['pieces']} | {money(t['all_in_house_usd'])} | {money(t['all_xometry_usd'])} | "
                 f"{money(t['cheapest_mix_usd'])} | {t['bought']} / {t['made']} |")
    t = tot["any"]
    L.append(f"| Any: the cheapest of the three, per piece | {t['pieces']} | {money(t['all_in_house_usd'])} | "
             f"{money(t['all_xometry_usd'])} | {money(t['cheapest_mix_usd'])} | {t['bought']} / {t['made']} |")
    t = tot["in_time"]
    L.append(f"| The cheapest option that arrives by the piece's need date | {t['pieces']} | | | "
             f"{money(t['cheapest_mix_usd'])} | {t['bought']} / {t['made']} |")
    t = tot["not_priced"]
    if t["pieces"]:
        L.append(f"| Not priced by Xometry (in house in every mix) | {t['pieces']} | {money(t['in_house_usd'])} | | | |")
    B["totals"] = L
    L = ["| State | Needed by | Pieces priced | In house at $65/h | Xometry LE | Xometry Std | Xometry Fast |",
         "|---|---|---|---|---|---|---|"]
    for stt, v in tot["by_state"].items():
        L.append(f"| {stt} | {NEED[stt]} | {v['pieces']} | {money(v['in_house_usd'])} | {money(v['xometry_least_usd'])} | "
                 f"{money(v['xometry_standard_usd'])} | {money(v['xometry_fastest_usd'])} |")
    B["states"] = L
    L = ["| Piece | Threads on the drawing (entered) | Xometry's read of the drawing | Drawing read on the card | DFM |",
         "|---|---|---|---|---|"]
    for r in rows:
        if not r.get("xometry_quote"):
            continue
        th = r.get("xometry_threads_read_on_drawing")
        dfm = r.get("xometry_dfm_summary") or ""
        if th in ("matches",) and dfm.endswith("passed") and r.get("xometry_drawing_read", "").startswith("yes"):
            continue
        L.append(f"| {r['piece']} | {r['callout_threads']} | {th or '-'} | {r.get('xometry_drawing_read', '')} | "
                 f"{dfm or '-'} |")
    B["reads"] = L
    return {k: "\n".join(v) + "\n" for k, v in B.items()}


def splice(md: pathlib.Path, bl: dict) -> None:
    """Put each generated table between its markers in a hand-written page."""
    if not md.exists():
        return
    t = md.read_text()
    for k, v in bl.items():
        a, b = f"<!-- {k}:begin -->", f"<!-- {k}:end -->"
        if a in t and b in t:
            t = t[:t.index(a) + len(a)] + "\n" + v + t[t.index(b):]
    md.write_text(t)


def main() -> None:
    man = json.loads((X / "manifest.json").read_text())
    res = load_results()
    hours = {r["pid"]: r for r in csv.DictReader(open(FT / "fab" / "out" / "hours.csv"))}
    flat = {r["pid"]: r for r in csv.DictReader(open(FT / "flat" / "out" / "hours_flat.csv"))}
    qrows = list(csv.DictReader(open(FT / "quotes" / "quotes.csv")))
    rows = []
    for m in man:
        pid, qty = m["pid"], m["qty"]
        h = HOURS_OVERRIDE.get(pid) or hours.get(pid, {})
        fl = flat.get(pid, {})
        r = res.get(pid)
        sheet = m["process"] == "Sheet Metal"
        s1, sq, slead = scs_prices(pid, qty, sheet, qrows) if pid not in SCS_STALE else (None, None, "")
        exp_h = float(h.get("total_h") or 0)
        row = dict(
            piece=pid, name=m["name"], state=m["state"], route=m["route"], material=m["material"], qty_ft1=qty,
            size_mm=m["size_mm"], batch=m["batch"], xometry_process=m["process"],
            step_file=m["step"] if not m["step"].startswith("/tmp/") else
            "fab/parts.py export (" + m["step"].split("/")[-1] + ")", step_source=m["step_source"],
            drawing=m["drawing"], callout_tolerance=(f"{m['tight']} at {m['tight_n']}" if m["tight"] else "standard ±.005″"),
            callout_roughness_uin=m["rough_uin"] or 125, callout_threads=m["threads"],
            callout_finish=m["finish"] or "as machined", in_house_h_low=h.get("low_h"), in_house_h_expected=h.get("total_h"),
            in_house_h_high=h.get("high_h"), in_house_usd_at_65=round(exp_h * RATE) if exp_h else None,
            flat_study=fl.get("disposition", "not in the flat study (FT-1V)"), flat_study_route=fl.get("flat_route", ""),
            flat_study_h_expected=fl.get("flat_expected_h", ""), need_by=str(NEED[m["state"]]),
            in_house_h_source=h.get("source", "fab/out/hours.csv"),
            sendcutsend_usd_qty1=s1, sendcutsend_usd_qty_ft1=sq, sendcutsend_arrives=slead,
            sendcutsend_basis=(SCS_STALE.get(pid) or
                               ("" if sq is None and s1 is None else
                                "laser cut (and bent), SendCutSend's own sheet service" if sheet else
                                "SendCutSend CNC, model only: no tolerances, threads or finish given, so a floor")),
            xometry_not_priced=NOT_PRICED.get(pid, ""),
        )
        if r:
            q1, qf, cfg = r["q1"], r["qft1"] or r["q1"], r["cfg"]
            st = q1.get("settings", {})
            row.update(xometry_quote=r["quote"], xometry_date=r["date"],
                       xometry_material=st.get("Material"), xometry_finish=st.get("Finish"),
                       xometry_threads=st.get("Threads and Tapped Holes"), xometry_tolerance=st.get("Precision Tolerance"),
                       xometry_roughness=st.get("Precision Surface Roughness"),
                       xometry_drawing=r.get("drawing"), xometry_drawing_reads=json.dumps(cfg.get("drawing_reads", {}),
                                                                                       ensure_ascii=False),
                       xometry_mismatches=q1.get("mismatches"), xometry_dfm_summary=dfm_summary(cfg.get("dfm", "")),
                       xometry_threads_read_on_drawing=drawing_threads(cfg, q1),
                       xometry_drawing_read=("yes: " + ", ".join(q1.get("matches") or []) + " match" +
                                             (f"; {q1.get('mismatches')} mismatch" if q1.get("mismatches") else "")
                                             if q1.get("drawing_read") else "no (not read on the card)"),
                       xometry_settings_entered="; ".join(cfg.get("set", [])),
                       xometry_settings_check=settings_check(m, qf),
                       xometry_dfm=cfg.get("dfm", ""),
                       xometry_error=cfg.get("error", ""), xometry_config_s=cfg.get("seconds"))
            own, lab2key, transit = r["own"], r["lab2key"], r["transit"]
            tiers = own.get("tiers") or {}
            for lead, key in zip(LEADS, ("least", "standard", "fastest")):
                o1, of = q1.get("options", {}).get(lead, {}), qf.get("options", {}).get(lead, {})
                if row["xometry_not_priced"]:
                    o1 = of = {}
                tk = lab2key.get(lead, "")
                t = tiers.get(tk) or {}
                row[f"xometry_{key}_tier"] = tk
                row[f"xometry_{key}_made"] = t.get("made", "")
                row[f"xometry_{key}_own_lead_days"] = t.get("lead_days")
                row[f"xometry_ft1_{key}_own_arrives"] = (str(add_bd(ORDER, t["lead_days"] + transit.get(tk, 2)))
                                                         if t.get("lead_days") is not None and of else "")
                row[f"xometry_qty1_{key}_usd"] = o1.get("total")
                row[f"xometry_qty1_{key}_arrives"] = str(arrival(o1.get("arrives")) or "")
                row[f"xometry_ft1_{key}_usd"] = of.get("total")
                row[f"xometry_ft1_{key}_each_usd"] = of.get("each")
                row[f"xometry_ft1_{key}_list_usd"] = of.get("list")
                row[f"xometry_ft1_{key}_arrives"] = str(arrival(of.get("arrives")) or "")
                row[f"xometry_ft1_{key}_other"] = "; ".join(of.get("other", []))[:200]
            # Xometry's expedite tier is on the cards only of the small quotes (1, 2 and 8 parts here); on the 10-14-part
            # CNC quotes it isn't selectable, its record there just repeats standard's lead time, and the cards' Fastest
            # is Xometry's standard tier.
            row["xometry_expedite_offered"] = bool((tiers.get("expedite") or {}).get("selectable"))
        rows.append(row)
    # make or buy
    for row in rows:
        ih = row["in_house_usd_at_65"]
        cheapest = None
        for key in ("least", "standard", "fastest"):
            p = row.get(f"xometry_ft1_{key}_usd")
            if p and (cheapest is None or p < cheapest[0]):
                cheapest = (p, key)
        row["call_cost_only"] = ("" if cheapest is None or ih is None else
                                 f"buy (Xometry {cheapest[1]})" if cheapest[0] < ih else "make")
        ih = row["in_house_usd_at_65"]
        need = date.fromisoformat(row["need_by"])
        opts = []
        for key in ("least", "standard", "fastest"):
            p, a = row.get(f"xometry_ft1_{key}_usd"), (row.get(f"xometry_ft1_{key}_own_arrives") or
                                                       row.get(f"xometry_ft1_{key}_arrives"))
            if p and a:
                opts.append((p, key, date.fromisoformat(a)))
        row["xometry_cheapest_any_usd"] = min(opts)[0] if opts else None
        row["xometry_cheapest_any_lead"] = min(opts)[1] if opts else ""
        in_time = [o for o in opts if o[2] <= need]
        row["xometry_cheapest_in_time_usd"] = min(in_time)[0] if in_time else None
        row["xometry_cheapest_in_time_lead"] = min(in_time)[1] if in_time else ""
        if row["xometry_not_priced"]:
            call = "make (Xometry: " + row["xometry_not_priced"] + ")"
        elif row.get("xometry_quote") is None:
            call = "not quoted"
        elif not opts:
            call = "make (Xometry gave no instant price)"
        elif not in_time:
            call = f"make (Xometry's earliest arrives {min(o[2] for o in opts)}, after {need})"
        elif ih is None or min(in_time)[0] < ih:
            call = f"buy (Xometry {min(in_time)[1]})"
        else:
            call = "make (in house costs less)"
        # sheet pieces: SendCutSend's laser-cut-and-bent price is a like-for-like quote, so it is in the call
        scs, scs_date = row.get("sendcutsend_usd_qty_ft1"), iso_date(row.get("sendcutsend_arrives"))
        if row["xometry_process"] == "Sheet Metal" and scs and (scs_date is None or scs_date <= need):
            best = min([p for p in (row.get("xometry_cheapest_in_time_usd"), ih) if p] or [scs + 1])
            if scs < best:
                call = "buy (SendCutSend, the fab plan's route)"
        if row["flat_study"] == "flat" and row.get("xometry_quote"):
            call = "flat part (OSH Cut, the flat study's plan); machined: " + call
        row["call"] = call
    cols = list(rows[0].keys())
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(FT / "fab" / "out" / "xometry-quotes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    # totals: the cheapest mix at each lead time (per piece, the cheaper of in house and that Xometry option)
    tot = {}
    quoted = [r for r in rows if r.get("xometry_quote") and r.get("in_house_usd_at_65") and not r["xometry_not_priced"]]
    for key in ("least", "standard", "fastest"):
        mix, n_buy, xo, inh = 0.0, 0, 0.0, 0.0
        for r in quoted:
            p, ih = r.get(f"xometry_ft1_{key}_usd"), r["in_house_usd_at_65"]
            inh += ih
            xo += p if p else ih
            if p and p < ih:
                mix += p
                n_buy += 1
            else:
                mix += ih
        tot[key] = dict(pieces=len(quoted), cheapest_mix_usd=round(mix, 2), bought=n_buy, made=len(quoted) - n_buy,
                        all_xometry_usd=round(xo, 2), all_in_house_usd=round(inh, 2))
    # the schedule-aware mix: per piece the cheaper of in house and the cheapest Xometry option that arrives in time
    mix, n_buy = 0.0, 0
    for r in quoted:
        p, ih = r.get("xometry_cheapest_in_time_usd"), r["in_house_usd_at_65"]
        if p and p < ih:
            mix += p
            n_buy += 1
        else:
            mix += ih
    tot["in_time"] = dict(pieces=len(quoted), cheapest_mix_usd=round(mix, 2), bought=n_buy, made=len(quoted) - n_buy)
    # any lead time: per piece the cheaper of in house and the cheapest of Xometry's three options
    mix, n_buy, xo = 0.0, 0, 0.0
    for r in quoted:
        p, ih = r.get("xometry_cheapest_any_usd"), r["in_house_usd_at_65"]
        xo += p if p else ih
        if p and p < ih:
            mix += p
            n_buy += 1
        else:
            mix += ih
    tot["any"] = dict(pieces=len(quoted), cheapest_mix_usd=round(mix, 2), bought=n_buy, made=len(quoted) - n_buy,
                      all_xometry_usd=round(xo, 2), all_in_house_usd=tot["least"]["all_in_house_usd"])
    # the pieces Xometry did not price stay in house in every mix; their cost, to add for the whole fast track
    rest = [r for r in rows if r not in quoted]
    tot["not_priced"] = dict(pieces=len(rest), in_house_usd=round(sum(r["in_house_usd_at_65"] or 0 for r in rest), 2),
                             pids=[r["piece"] for r in rest])
    tot["by_state"] = {}
    for stt in NEED:
        q = [r for r in quoted if r["state"] == stt]
        if q:
            tot["by_state"][stt] = dict(pieces=len(q), in_house_usd=sum(r["in_house_usd_at_65"] for r in q),
                                        **{f"xometry_{k}_usd": round(sum(r.get(f"xometry_ft1_{k}_usd") or 0 for r in q), 2)
                                           for k in ("least", "standard", "fastest")})
    quotes = []
    for f in sorted((X / "results").glob("*.json")):
        q = json.loads(f.read_text())
        on = {p: c for p, c in (q.get("qty1") or {}).items() if p.split(".")[0] not in NOT_PRICED}  # Macor: removed
        c = next(iter(on.values()), {})
        arr = " / ".join(((c.get("options") or {}).get(k) or {}).get("arrives", "-") for k in LEADS)
        quotes.append(dict(quote=q["quote"], batch=q["batch"], n=len(on), date=q["started_utc"][:10],
                           upload_s=q.get("upload_s"), configured_s=q.get("configured_s"), arrives=arr))
    bl = blocks(rows, tot, quotes)
    (X / "tables.md").write_text("<!-- written by desktop-lpbf/analysis/outsourcing/xometry/fast_track_tables.py -->\n\n"
                                 + "\n".join(f"### {k}\n\n{v}" for k, v in bl.items()))
    splice(FT / "fab" / "out" / "xometry-quotes.md", bl)
    (X / "totals.json").write_text(json.dumps(tot, indent=1))
    print(json.dumps(tot, indent=1))
    print(len(rows), "rows;", sum(1 for r in rows if r.get("xometry_quote")), "uploaded;",
          sum(1 for r in rows if r.get("xometry_quote") and not r.get("xometry_not_priced")), "priced")


if __name__ == "__main__":
    main()
