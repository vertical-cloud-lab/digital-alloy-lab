#!/usr/bin/env python3
"""Read the live JLCPCB parts record, the LCSC record and JLC's part page for each LCSC number given.

    python3 fetch_live.py <outdir> C16360 C7394016 ...        # or: --bom scan-controller-bom.csv

Writes <outdir>/jlc/<C>.json (JLC's parts API, the one jlcpcb.com/parts uses, no sign-in), <outdir>/lcsc/<C>.json
(LCSC's product detail) and <outdir>/page/<C>.json (assembly type and PCBA type parsed from jlcpcb.com/partdetail).
Raw vendor data: keep <outdir> outside the repository. Each file records the UTC time of the read.
"""
import csv
import datetime as dt
import html
import json
import re
import sys
import time
from pathlib import Path

import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
API = "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList"
LCSC = "https://wmsc.lcsc.com/ftps/wm/product/detail?productCode="
PAGE = "https://jlcpcb.com/partdetail/"
H = {"User-Agent": UA}
# No shared session: after a part page sets cookies, the parts API answers HTTP 403 to requests that carry them.


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def jlc(code):
    for k in range(4):
        try:
            r = requests.post(API, json={"keyword": code, "currentPage": 1, "pageSize": 25}, timeout=40, headers=H)
            if r.status_code == 200:
                lst = ((r.json().get("data") or {}).get("componentPageInfo") or {}).get("list") or []
                hit = [x for x in lst if x.get("componentCode") == code]
                return {"read_utc": now(), "found": bool(hit), "record": hit[0] if hit else None, "n_results": len(lst)}
            err = "HTTP %s" % r.status_code
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:150]
        time.sleep(3 * (k + 1))
    return {"read_utc": now(), "found": False, "error": err}


def lcsc(code):
    for k in range(4):
        try:
            r = requests.get(LCSC + code, timeout=40, headers=H)
            if r.status_code == 200:
                d = r.json()
                return {"read_utc": now(), "found": bool(d.get("result")), "record": d.get("result"), "code": d.get("code")}
            err = "HTTP %s" % r.status_code
        except Exception as e:  # noqa: BLE001
            err = repr(e)[:150]
        time.sleep(3 * (k + 1))
    return {"read_utc": now(), "found": False, "error": err}


def page(suffix):
    out = {"read_utc": now(), "url": PAGE + suffix}
    t = None
    for k in range(3):
        try:
            r = requests.get(PAGE + suffix, timeout=40, headers=H)
            if r.status_code == 200:
                t = r.text
                break
            out["error"] = "HTTP %s" % r.status_code
        except Exception as e:  # noqa: BLE001
            out["error"] = repr(e)[:150]
        time.sleep(5 * (k + 1))
    if t is None:
        return out
    out.pop("error", None)
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", txt)))
    m = re.search(r"Assembly Type (SMT Assembly|Wave Soldering|Hand Soldering|Manual Soldering|THT Assembly|"
                  r"[A-Z][A-Za-z ]{2,30}?) PCBA Type (Economic and Standard|Standard Only|Economic Only)"
                  r"( X-ray Inspection Required)?", txt)
    if m:
        out.update(assembly_type=m.group(1), pcba_type=m.group(2), xray_required=bool(m.group(3)))
    mode = re.findall(r'assemblyMode\\?":\\?"(\w+)', t)
    if mode:
        out["assembly_mode"] = mode[0]
    for key in ("Discontinued", "Not Recommended", "NRND", "End of Life", "Obsolete", "Last Time Buy"):
        if re.search(r"\b%s\b" % re.escape(key), txt, re.I):
            out.setdefault("flags", []).append(key)
    return out


def main():
    out = Path(sys.argv[1])
    args = sys.argv[2:]
    if args and args[0] == "--bom":
        codes = sorted({r["LCSC Part #"] for r in csv.DictReader(open(args[1], newline=""))})
        args = args[2:]
    else:
        codes = []
    codes += [a for a in args if re.fullmatch(r"C\d+", a)]
    skip_page = "--no-page" in args
    for sub in ("jlc", "lcsc", "page"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    for c in codes:
        pj, pl, pp = out / "jlc" / f"{c}.json", out / "lcsc" / f"{c}.json", out / "page" / f"{c}.json"
        if not pj.exists():
            pj.write_text(json.dumps(jlc(c), ensure_ascii=False))
            time.sleep(0.4)
        if not pl.exists():
            pl.write_text(json.dumps(lcsc(c), ensure_ascii=False))
            time.sleep(0.4)
        j = json.loads(pj.read_text())
        if not skip_page and not pp.exists() and j.get("record") and j["record"].get("urlSuffix"):
            pp.write_text(json.dumps(page(j["record"]["urlSuffix"]), ensure_ascii=False))
            time.sleep(1.0)
        l = json.loads(pl.read_text())
        print(c, "jlc", (j.get("record") or {}).get("stockCount"), "lcsc", (l.get("record") or {}).get("stockNumber"),
              json.loads(pp.read_text()).get("pcba_type") if pp.exists() else "-", flush=True)


if __name__ == "__main__":
    main()
