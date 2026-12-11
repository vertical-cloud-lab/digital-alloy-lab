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
from datetime import date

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


def load_results() -> dict:
    out = {}
    for f in sorted((X / "results").glob("*.json")):
        r = json.loads(f.read_text())
        for part, c in (r.get("qty1") or {}).items():
            pid = part.rsplit(".", 1)[0]
            out[pid] = dict(quote=r["quote"], date=r["started_utc"][:10], q1=c,
                            qft1=(r.get("qty_ft1") or {}).get(part), cfg=(r.get("parts") or {}).get(part, {}),
                            drawing=(r.get("drawings") or {}).get(part), batch=r["batch"])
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


def money(x) -> str:
    return "" if x in (None, "") else f"${float(x):,.0f}"


def tables_md(rows: list, tot: dict) -> str:
    L = ["<!-- written by desktop-lpbf/analysis/outsourcing/xometry/fast_track_tables.py -->", "",
         "| Piece | State | Qty | Xometry qty 1: LE / Std / Fast | Xometry FT-1 qty: LE / Std / Fast | In house h (exp.) | "
         "In house at $65/h | SendCutSend qty 1 / FT-1 qty | Quote | Call (schedule) | Call (cost only) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        x1 = " / ".join(money(r.get(f"xometry_qty1_{k}_usd")) or "-" for k in ("least", "standard", "fastest"))
        xf = " / ".join(money(r.get(f"xometry_ft1_{k}_usd")) or "-" for k in ("least", "standard", "fastest"))
        sc = " / ".join(money(v) or "-" for v in (r.get("sendcutsend_usd_qty1"), r.get("sendcutsend_usd_qty_ft1")))
        if not r.get("xometry_quote"):
            x1 = xf = "-"
        L.append(f"| {r['piece']} | {r['state']} | {r['qty_ft1']} | {x1} | {xf} | {r.get('in_house_h_expected') or ''} | "
                 f"{money(r.get('in_house_usd_at_65'))} | {sc} | {r.get('xometry_quote') or ''} | {r['call']} | "
                 f"{r.get('call_cost_only', '')} |")
    L += ["", "| Lead time | Pieces | All in house | All Xometry | Cheapest mix | Bought / made in the mix |",
          "|---|---|---|---|---|---|"]
    for k, nm in (("least", "Least Expensive"), ("standard", "Standard"), ("fastest", "Fastest")):
        t = tot[k]
        L.append(f"| {nm} | {t['pieces']} | {money(t['all_in_house_usd'])} | {money(t['all_xometry_usd'])} | "
                 f"{money(t['cheapest_mix_usd'])} | {t['bought']} / {t['made']} |")
    t = tot["in_time"]
    L.append(f"| The cheapest option that arrives in time | {t['pieces']} | | | {money(t['cheapest_mix_usd'])} | "
             f"{t['bought']} / {t['made']} |")
    L += ["", "| State | Needed by | Pieces | In house at $65/h | Xometry LE | Xometry Std | Xometry Fast |",
          "|---|---|---|---|---|---|---|"]
    for stt, v in tot["by_state"].items():
        L.append(f"| {stt} | {NEED[stt]} | {v['pieces']} | {money(v['in_house_usd'])} | {money(v['xometry_least_usd'])} | "
                 f"{money(v['xometry_standard_usd'])} | {money(v['xometry_fastest_usd'])} |")
    return "\n".join(L) + "\n"


def main() -> None:
    man = json.loads((X / "manifest.json").read_text())
    res = load_results()
    hours = {r["pid"]: r for r in csv.DictReader(open(FT / "fab" / "out" / "hours.csv"))}
    flat = {r["pid"]: r for r in csv.DictReader(open(FT / "flat" / "out" / "hours_flat.csv"))}
    qrows = list(csv.DictReader(open(FT / "quotes" / "quotes.csv")))
    rows = []
    for m in man:
        pid, qty = m["pid"], m["qty"]
        h = hours.get(pid, {})
        fl = flat.get(pid, {})
        r = res.get(pid)
        sheet = m["process"] == "Sheet Metal"
        s1, sq, slead = scs_prices(pid, qty, sheet, qrows)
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
            sendcutsend_usd_qty1=s1, sendcutsend_usd_qty_ft1=sq, sendcutsend_arrives=slead,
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
                       xometry_mismatches=q1.get("mismatches"), xometry_dfm=cfg.get("dfm", ""),
                       xometry_error=cfg.get("error", ""), xometry_config_s=cfg.get("seconds"))
            for lead, key in zip(LEADS, ("least", "standard", "fastest")):
                o1, of = q1.get("options", {}).get(lead, {}), qf.get("options", {}).get(lead, {})
                row[f"xometry_qty1_{key}_usd"] = o1.get("total")
                row[f"xometry_qty1_{key}_arrives"] = str(arrival(o1.get("arrives")) or "")
                row[f"xometry_ft1_{key}_usd"] = of.get("total")
                row[f"xometry_ft1_{key}_each_usd"] = of.get("each")
                row[f"xometry_ft1_{key}_list_usd"] = of.get("list")
                row[f"xometry_ft1_{key}_arrives"] = str(arrival(of.get("arrives")) or "")
                row[f"xometry_ft1_{key}_other"] = "; ".join(of.get("other", []))[:200]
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
            p, a = row.get(f"xometry_ft1_{key}_usd"), row.get(f"xometry_ft1_{key}_arrives")
            if p and a:
                opts.append((p, key, date.fromisoformat(a)))
        in_time = [o for o in opts if o[2] <= need]
        row["xometry_cheapest_in_time_usd"] = min(in_time)[0] if in_time else None
        row["xometry_cheapest_in_time_lead"] = min(in_time)[1] if in_time else ""
        if row.get("xometry_quote") is None:
            call = "pending (no quote yet)" if row["piece"] == "MK-22b" else "not quoted"
        elif not opts:
            call = "make (Xometry gave no instant price)"
        elif not in_time:
            call = f"make (Xometry's fastest arrives {min(o[2] for o in opts)}, after {need})"
        elif ih is None or min(in_time)[0] < ih:
            call = f"buy (Xometry {min(in_time)[1]})"
        else:
            call = "make (in house costs less)"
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
    quoted = [r for r in rows if r.get("xometry_quote") and r.get("in_house_usd_at_65")]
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
    tot["by_state"] = {}
    for stt in NEED:
        q = [r for r in quoted if r["state"] == stt]
        if q:
            tot["by_state"][stt] = dict(pieces=len(q), in_house_usd=sum(r["in_house_usd_at_65"] for r in q),
                                        **{f"xometry_{k}_usd": round(sum(r.get(f"xometry_ft1_{k}_usd") or 0 for r in q), 2)
                                           for k in ("least", "standard", "fastest")})
    (X / "tables.md").write_text(tables_md(rows, tot))
    (X / "totals.json").write_text(json.dumps(tot, indent=1))
    print(json.dumps(tot, indent=1))
    print(len(rows), "rows;", sum(1 for r in rows if r.get("xometry_quote")), "quoted")


if __name__ == "__main__":
    main()
