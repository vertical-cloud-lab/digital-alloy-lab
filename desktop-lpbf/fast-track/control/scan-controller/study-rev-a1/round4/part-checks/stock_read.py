#!/usr/bin/env python3
"""Live stock for every line of a JLCPCB BOM: JLCPCB's assembly parts library and LCSC, read now.

    python3 stock_read.py <bom.csv> <out.csv> [--boards 5] [--proxy 127.0.0.1:1080] [--pages] [--raw DIR]

<bom.csv> has the columns of kicad/out/jlc/scan-controller-bom.csv: Comment, Designator, Footprint, LCSC Part #.
<out.csv> gets one row per BOM line:

    line                     the line's number in the BOM file (the header is line 1)
    designators, qty         as in the BOM
    value, footprint         the BOM's Comment and Footprint
    lcsc                     the LCSC number
    maker, mpn_jlc           the maker and the maker part number as JLCPCB lists them
    package_jlc              JLCPCB's package text
    jlc_stock, lcsc_stock    pieces in stock now ("" = no record)
    jlc_type                 basic, preferred extended or extended
    jlc_minimum              JLCPCB's smallest quantity for assembly (leastPatchNumber)
    jlc_attrition            extra pieces JLCPCB asks for to cover placement loss (lossNumber)
    qty_this_lcsc            parts per board with this LCSC number, over all the lines that share it
    need_line                boards x qty for this line alone
    need_part_number         max(boards x qty_this_lcsc + jlc_attrition, jlc_minimum): what an order of that many
                             boards draws from stock for the part number
    stock_over_need          jlc_stock / need_part_number
    flag                     "" if fine; otherwise what is wrong (no record, cannot be bought, stock 0, below the need,
                             under 5x the need, under 200 pieces, no LCSC record)
    assembly_type, pcba_type only with --pages: SMT or wave/hand soldering, and Economic and Standard or Standard Only
    read_utc, lcsc_read_utc  when each record was read
    jlc_page                 the part's page at JLCPCB

What is assumed for the need: the attrition and the minimum are the two numbers in JLCPCB's public parts record. JLCPCB
shows the exact attrition for an order only at BOM matching, after an upload, so this is an estimate (the same rule as
kicad/jlc_parts.py). Stock is a snapshot: JLCPCB reserves parts only when an order is paid.

What it needs: Python 3 and curl. No sign-in, no key, read-only. The two endpoints, the page URL and the user agent
are the ones in ../../review/layout/stock/scripts/fetch_live.py, imported from there. Requests go one at a time, 0.4 s
apart (with --pages, 78 part numbers took 5 minutes on 2026-12-25; without it, about half). That day the runner reached both sites
directly. If they answer HTTP 403, the script stops after two in a row: start the lab's tunnel (CLAUDE.md, "Onshape:
signing in through the browser": rig.sh start, rig.sh check) and run again with --proxy 127.0.0.1:1080.

Exit status: 0 every line is in stock for the order; 2 a line is short, unread or cannot be bought; 3 stopped at HTTP 403.
--raw DIR keeps the raw vendor records (keep DIR outside the repository).
"""
import argparse
import csv
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True   # leave no __pycache__ beside the review's scripts
sys.path.insert(0, str(HERE.parent.parent / "review" / "layout" / "stock" / "scripts"))
try:
    from fetch_live import API, LCSC, PAGE, UA   # the endpoints and user agent this morning's reads used
except ImportError:   # fetch_live.py moved, or `requests` (which it imports) is not installed: the same four values
    API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
    LCSC = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode="
    PAGE = "https://jlcpcb.com/partdetail/"
    UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


class Blocked(Exception):
    pass


STATE = {"proxy": None, "forbidden_in_a_row": 0}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def curl(url, post=None, tries=4):
    """(body text or None, last HTTP status). No cookies are kept: the parts API refuses requests that carry a part
    page's cookies."""
    code = "000"
    for k in range(tries):
        cmd = ["curl", "-sS", "-m", "40", "-A", UA, "-w", "\n%{http_code}"]
        if STATE["proxy"]:
            cmd += ["--socks5-hostname", STATE["proxy"]]
        if post is not None:
            cmd += ["-H", "Content-Type: application/json", "--data-binary", json.dumps(post)]
        p = subprocess.run(cmd + [url], capture_output=True, text=True)
        body, _, code = p.stdout.rpartition("\n")
        code = code.strip() or "000"
        if p.returncode == 0 and code == "200":
            STATE["forbidden_in_a_row"] = 0
            return body, code
        if code == "403":
            STATE["forbidden_in_a_row"] += 1
            if STATE["forbidden_in_a_row"] >= 2:
                raise Blocked(url)
        time.sleep(3 * (k + 1))
    return None, code


def jlc(code):
    body, status = curl(API, post={"keyword": code, "currentPage": 1, "pageSize": 25})
    out = {"read_utc": now(), "found": False, "record": None}
    if body is None:
        out["error"] = "HTTP " + status
        return out
    try:
        lst = ((json.loads(body).get("data") or {}).get("componentPageInfo") or {}).get("list") or []
    except ValueError:
        out["error"] = "not JSON"
        return out
    hit = [x for x in lst if x.get("componentCode") == code]
    out.update(found=bool(hit), record=hit[0] if hit else None)
    return out


def lcsc(code):
    body, status = curl(LCSC + code)
    out = {"read_utc": now(), "found": False, "record": None}
    if body is None:
        out["error"] = "HTTP " + status
        return out
    try:
        d = json.loads(body)
    except ValueError:
        out["error"] = "not JSON"
        return out
    out.update(found=bool(d.get("result")), record=d.get("result"))
    return out


def page(suffix):
    """Assembly type and PCBA type from the part's page (the parse is fetch_live.py's)."""
    body, status = curl(PAGE + suffix, tries=3)
    out = {"read_utc": now()}
    if body is None:
        out["error"] = "HTTP " + status
        return out
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", txt)))
    m = re.search(r"Assembly Type (SMT Assembly|Wave Soldering|Hand Soldering|Manual Soldering|THT Assembly|"
                  r"[A-Z][A-Za-z ]{2,30}?) PCBA Type (Economic and Standard|Standard Only|Economic Only)"
                  r"( X-ray Inspection Required)?", txt)
    if m:
        out.update(assembly_type=m.group(1), pcba_type=m.group(2) + (", X-ray" if m.group(3) else ""))
    return out


def main():
    ap = argparse.ArgumentParser(description="Live JLCPCB and LCSC stock for every line of a JLCPCB BOM.")
    ap.add_argument("bom")
    ap.add_argument("out")
    ap.add_argument("--boards", type=int, default=5)
    ap.add_argument("--proxy", help="SOCKS5 proxy host:port (the lab's tunnel is 127.0.0.1:1080)")
    ap.add_argument("--pages", action="store_true", help="also read each part's page for its assembly and PCBA type")
    ap.add_argument("--raw", help="keep the raw records in this folder (outside the repository)")
    a = ap.parse_args()
    STATE["proxy"] = a.proxy
    rows = list(csv.DictReader(open(a.bom, newline="")))
    need_cols = {"Comment", "Designator", "Footprint", "LCSC Part #"}
    if not rows or not need_cols <= set(rows[0]):
        sys.exit("the BOM needs the columns " + ", ".join(sorted(need_cols)))
    per_code = {}
    for r in rows:
        c = r["LCSC Part #"].strip()
        per_code[c] = per_code.get(c, 0) + len([d for d in r["Designator"].split(",") if d.strip()])
    raw = Path(a.raw) if a.raw else None
    if raw:
        for sub in ("jlc", "lcsc", "page"):
            (raw / sub).mkdir(parents=True, exist_ok=True)
    recs, start = {}, now()
    try:
        for n, c in enumerate(sorted(per_code, key=lambda s: (len(s), s)), start=1):
            if not re.fullmatch(r"C\d+", c):
                recs[c] = ({"read_utc": now(), "found": False, "record": None, "error": "not an LCSC number"},
                           {"read_utc": now(), "found": False, "record": None}, {})
                continue
            j = jlc(c)
            time.sleep(0.4)
            k = lcsc(c)
            time.sleep(0.4)
            pg = {}
            if a.pages and j["record"] and j["record"].get("urlSuffix"):
                pg = page(j["record"]["urlSuffix"])
                time.sleep(1.0)
            recs[c] = (j, k, pg)
            if raw:
                (raw / "jlc" / f"{c}.json").write_text(json.dumps(j, ensure_ascii=False))
                (raw / "lcsc" / f"{c}.json").write_text(json.dumps(k, ensure_ascii=False))
                if pg:
                    (raw / "page" / f"{c}.json").write_text(json.dumps(pg, ensure_ascii=False))
            print("%3d/%d %-11s jlc %9s  lcsc %9s" % (n, len(per_code), c, (j["record"] or {}).get("stockCount", j.get("error", "none")),
                                                      (k["record"] or {}).get("stockNumber", k.get("error", "none"))), flush=True)
    except Blocked as e:
        print("HTTP 403 twice in a row at %s\nStopped. Start the lab's tunnel (rig.sh start, rig.sh check) and run again with "
              "--proxy 127.0.0.1:1080. Nothing was written." % e, file=sys.stderr)
        return 3
    out, bad = [], 0
    for i, r in enumerate(rows, start=2):
        c = r["LCSC Part #"].strip()
        jw, kw, pg = recs[c]
        j, k = jw["record"] or {}, kw["record"] or {}
        qty = len([d for d in r["Designator"].split(",") if d.strip()])
        loss, least = j.get("lossNumber") or 0, j.get("leastPatchNumber") or 0
        need = max(a.boards * per_code[c] + loss, least)
        stock = j.get("stockCount") if j else None
        flags = []
        if not j:
            flags.append("no JLCPCB record" + (" (%s)" % jw["error"] if jw.get("error") else ""))
        else:
            if str(j.get("isBuyComponent")) != "1":
                flags.append("JLCPCB: cannot be bought %s" % (j.get("noBuyReason") or ""))
            if not stock:
                flags.append("stock 0")
            elif stock < need:
                flags.append("below the need")
            elif stock < 5 * need:
                flags.append("under 5x the need")
            if stock and stock < 200:
                flags.append("under 200 pieces")
        if not k:
            flags.append("no LCSC record")
        if any(f.startswith(("no JLCPCB", "JLCPCB:", "stock 0", "below")) for f in flags):
            bad += 1
        lib = j.get("componentLibraryType")
        out.append({
            "line": i, "designators": r["Designator"], "qty": qty, "value": r["Comment"], "footprint": r["Footprint"], "lcsc": c,
            "maker": j.get("componentBrandEn") or k.get("brandNameEn") or "", "mpn_jlc": j.get("componentModelEn") or "",
            "package_jlc": j.get("componentSpecificationEn") or "",
            "jlc_stock": "" if stock is None else stock, "lcsc_stock": k.get("stockNumber", "") if k else "",
            "jlc_type": "" if not j else ("basic" if lib == "base" else "preferred extended" if j.get("preferredComponentFlag") else "extended"),
            "jlc_minimum": least if j else "", "jlc_attrition": loss if j else "", "qty_this_lcsc": per_code[c],
            "need_line": a.boards * qty, "need_part_number": need if j else "",
            "stock_over_need": round(stock / need, 1) if stock is not None and need else "",
            "flag": "; ".join(flags), "assembly_type": pg.get("assembly_type", ""), "pcba_type": pg.get("pcba_type", ""),
            "read_utc": jw["read_utc"], "lcsc_read_utc": kw["read_utc"],
            "jlc_page": (PAGE + j["urlSuffix"]) if j.get("urlSuffix") else "",
        })
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    flagged = [o for o in out if o["flag"]]
    print("\n%d lines, %d parts per board, %d LCSC numbers (%d basic, %d extended); read %s to %s%s; need for %d boards" % (
        len(out), sum(o["qty"] for o in out), len(per_code),
        len({o["lcsc"] for o in out if o["jlc_type"] == "basic"}), len({o["lcsc"] for o in out if "extended" in o["jlc_type"]}),
        start, now(), " through " + a.proxy if a.proxy else " (direct)", a.boards))
    for o in flagged:
        print("  line %-3d %-11s %-28s jlc %9s  need %5s  %s" % (o["line"], o["lcsc"], o["designators"][:28], o["jlc_stock"],
                                                               o["need_part_number"], o["flag"]))
    print("%d lines flagged, %d of them stop an order -> %s" % (len(flagged), bad, a.out))
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
