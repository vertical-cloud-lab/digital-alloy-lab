#!/usr/bin/env python3
"""#413: OSH Cut's design check and a fresh one-part price for the four hopper walls (MK-08a/b, MK-28a/b) after the
outlet re-cut (a 1.5 mm slit with the lips 1.0 mm up; fab/parts.py lip_fold()), read the same way as the 2026-12-11
per-part records (oshcut/<part>.json): the bent STEP from flat/out/step/, OSH Cut's 0.036 in. 304 #2B (id 59, its
nearest to the 0.031 in. the walls are drawn in), qty 1, one part per cart, finishing none.

OSH Cut's public REST API (https://app.oshcut.com/api/openapi.json) needs no account and no key. Every request
carries X-Requested-By: oshcut and waits at least 2 s after the one before. The design check (check_manufacturability)
saves nothing; the price needs a cart, which stays a draft until someone signs in and checks out. Cart links and
part ids open the cart for anyone, so they are redacted before anything is written.

    python3 oshcut_hopper_413.py --label after                       # this tree's files
    python3 oshcut_hopper_413.py --label before --root <old tree>/desktop-lpbf/fast-track --no-quote
    # writes oshcut/hopper_413.json (one entry per label) and oshcut/hopper_413.md
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import time

import requests

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "oshcut"
API = "https://app.oshcut.com"
HDR = {"X-Requested-By": "oshcut"}
GAP = 2.2
PARTS = ("MK-08a", "MK-08b", "MK-28a", "MK-28b")
MID = 59
SECRET_KEYS = {"order_guid", "cart_url", "part_id", "partId", "guid", "url", "link"}
_last = [0.0]


def redact(x):
    if isinstance(x, dict):
        return {k: ("<redacted>" if k in SECRET_KEYS else redact(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [redact(v) for v in x]
    if isinstance(x, str) and re.search(r"oshcut\.com/(cart|order)|O-[0-9a-f]{8}-", x):
        return "<redacted>"
    return x


def call(method, path, **kw):
    wait = GAP - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    r = requests.request(method, API + path, headers=HDR, timeout=300, **kw)
    _last[0] = time.time()
    lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("----UPDATE----")]
    try:
        body = json.loads(lines[-1]) if lines else {}
    except ValueError:
        body = {"text": r.text[-500:]}
    if r.status_code >= 400:
        raise RuntimeError(f"{method} {path}: HTTP {r.status_code}: {json.dumps(redact(body))[:400]}")
    return body


def dfm(path):
    with open(path, "rb") as fh:
        return call("POST", "/api/dfm_check", files={"file": (path.name, fh, "application/octet-stream")},
                    data={"materialId": str(MID), "summary": "true", "units": "mm"})


def quote_one(pid, path):
    with open(path, "rb") as fh:
        c = call("POST", "/api/partner/cart/create", files=[("files", (path.name, fh, "application/octet-stream"))],
                 data={"parts": json.dumps([{"file": path.name, "qty": 1, "name": pid, "material_sheet_id": MID}])})
    guid = c.get("order_guid")
    if not guid:
        raise RuntimeError(f"{pid}: cart create failed: {json.dumps(redact(c))[:400]}")
    q = call("POST", "/api/order/quote", json={"order_guid": guid, "summary": True})
    pr = (c.get("parts") or [{}])[0]
    return dict(upload=dict(type=pr.get("type"), dfm_errors=pr.get("dfm_errors"), dfm_warnings=pr.get("dfm_warnings"),
                            warnings=pr.get("warnings")),
                lead_options=q.get("lead_options"), prices_valid_until=q.get("prices_valid_until"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--root", default=str(FT), help="the fast-track folder whose flat/out/step/ files to check")
    ap.add_argument("--no-quote", action="store_true", help="design check only (no cart)")
    a = ap.parse_args()
    root = pathlib.Path(a.root)
    OUT.mkdir(exist_ok=True)
    jf = OUT / "hopper_413.json"
    allres = json.loads(jf.read_text()) if jf.exists() else {}
    res = dict(read_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
               material_sheet_id=MID, parts={}, notes=[])
    for pid in PARTS:
        path = root / "flat" / "out" / "step" / f"{pid}.step"
        rec = {}
        try:
            d = dfm(path)
            rec["dfm"] = {k: d.get(k) for k in ("part_type", "material", "size", "bend_count", "manufacturable",
                                                 "findings")}
            if not a.no_quote:
                rec["quote"] = quote_one(pid, path)
        except Exception as e:                                       # keep what was read; go on to the next part
            res["notes"].append(f"{pid}: {e}")
            res["parts"][pid] = rec
            continue
        res["parts"][pid] = rec
        print(pid, rec["dfm"].get("manufacturable"), [f["title"] for f in rec["dfm"].get("findings") or []],
              [(o["name"], o["total_usd"]) for o in (rec.get("quote") or {}).get("lead_options") or []], flush=True)
    allres[a.label] = redact(res)
    jf.write_text(json.dumps(allres, indent=1))
    md = ["# OSH Cut's design check on the hopper walls, before and after #413's re-cut", "",
          "Written by `../oshcut_hopper_413.py`: OSH Cut's public `check_manufacturability` on each wall's bent STEP "
          "(`flat/out/step/`) in its 0.036 in. 304 #2B (id 59), and, for `after`, a one-part cart's price at each lead "
          "time. The walls go to SendCutSend in 0.030 in. 304 (`flat/README.md` item 6); OSH Cut is the check.", "",
          "| Files | Read (UTC) | Part | Manufacturable | Bends | Size | Findings | Standard | Standby |",
          "|---|---|---|---|---|---|---|---:|---:|"]
    for lab, r in allres.items():
        for pid, rec in r["parts"].items():
            d = rec.get("dfm") or {}
            fs = "; ".join(f"{f['severity']}: {f['title']}" for f in d.get("findings") or []) or "none"
            lo = {o["name"]: o["total_usd"] for o in ((rec.get("quote") or {}).get("lead_options") or [])}
            md.append(f"| {lab} | {r['read_utc']} | {pid} | {d.get('manufacturable')} | {d.get('bend_count')} | "
                      f"{d.get('size')} | {fs} | {lo.get('Standard', '-')} | {lo.get('Standby', '-')} |")
        for n in r.get("notes") or []:
            md.append(f"\n{lab}: {n}")
    (OUT / "hopper_413.md").write_text("\n".join(md) + "\n")
    return 1 if res["notes"] else 0


if __name__ == "__main__":
    sys.exit(main())
