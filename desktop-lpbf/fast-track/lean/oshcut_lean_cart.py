#!/usr/bin/env python3
"""A fresh OSH Cut quote for the lean FT-1's flat parts: variant 1's cart, then variant 2's (the same plus the
blanks for MK-02a and MK-05).

The lean cart is the FT-1 flat set that quotes/ priced on 2026-12-11 (quotes/quotes.csv, "FT-1 flat set (S1..FT-1)")
without the pieces this build doesn't cut at OSH Cut: the two printed pieces, the monitoring pieces, the hopper's
sheet pieces (SendCutSend) and the nozzle and collector stacks (metal printed). Each part gets the same file,
material, quantity, taps and countersinks as that set cart (quotes/oshcut/set_FT-1_flat_set.json, and each part's
own record in quotes/oshcut/<part>.json for which holes carry which feature).

OSH Cut's public REST API (https://app.oshcut.com/api/openapi.json) needs no account and no key. Every request
carries X-Requested-By: oshcut and waits at least 2 s after the one before. Nothing is ordered: a cart is a draft
until someone signs in and checks out. Cart links, order and part GUIDs and part ids open the cart for anyone, so
they are redacted before anything is written.

    python3 oshcut_lean_cart.py          # needs requests; writes oshcut/lean_carts.json and oshcut/lean_carts.csv
"""
import csv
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
GAP = 2.2                        # seconds between requests (at least 2)
TOL_IN = 0.004                   # hole centers match within this (in.)

PRINTED = {"MK-18a", "MK-17b"}
MONITORING = {"MK-19", "MK-19b", "MK-21a", "MK-20a", "MK-20c", "MK-22a", "MK-15d"}
SCS_SHEET = {"MK-08a", "MK-08b", "MK-08c-1", "MK-08c-2", "MK-08c-3"}
NOZZLE = {"MK-11a", "MK-11b"}
V2_ONLY = ("MK-02a-blank", "MK-05")
SECRET_KEYS = {"order_guid", "cart_url", "part_id", "partId", "guid", "url", "link"}

_last = [0.0]
LOG = []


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
    r = requests.request(method, API + path, headers=HDR, timeout=180, **kw)
    _last[0] = time.time()
    try:
        body = r.json()
    except ValueError:
        body = {"text": r.text[:500]}
    LOG.append(dict(method=method, path=path, http=r.status_code, utc=dt.datetime.utcnow().isoformat(timespec="seconds") + "Z"))
    if r.status_code >= 400:
        raise RuntimeError(f"{method} {path}: HTTP {r.status_code}: {json.dumps(redact(body))[:400]}")
    return body


def lean_parts():
    rows = list(csv.DictReader(open(FT / "quotes" / "quotes.csv", newline="")))
    cart = next(r for r in rows if r["part"].startswith("FT-1 flat set") and r["option"] == "Standard"
                and r["site"] == "OSH Cut")
    m = re.search(r"parts \(qty incl\. spares\): (.*?)(?: \||$)", cart["note"])
    parts = {a: int(b) for a, b in re.findall(r"(MK-[\w-]+?) x(\d+)", m.group(1))}
    keep = {}
    for p, q in parts.items():
        base = re.sub(r"-(\d|blank)$", "", p)
        if base in PRINTED or base in MONITORING or p in SCS_SHEET or base in NOZZLE:
            continue
        keep[p] = q
    return keep


def recipe_of(pid, set_rec):
    item = next(it for it in set_rec["items"] if it["pid"] == pid)
    files = {}
    for k, v in set_rec["steps"].items():
        if k.startswith("create"):
            for p in v["parts"]:
                files[p["name"]] = p["file"]
    f = files[pid]
    path = next((FT / d / f for d in ("flat/out/dxf", "flat/out/step") if (FT / d / f).exists()), None)
    if path is None:
        raise SystemExit(f"{pid}: {f} not found under flat/out/")
    rec = json.loads((FT / "quotes" / "oshcut" / f"{pid}.json").read_text())
    after = rec["steps"].get("get_part_after") or rec["steps"]["get_part"]
    feats = [h for h in after.get("holes", []) if h["hole_type"] != "HOLE_TYPE_STANDARD"]
    return dict(pid=pid, file=f, path=path, mid=item["mid"], qty=item["qty"], bends=item["bends"], feats=feats,
                taps=item["taps"], csk=item["csk"])


def create(recs, order_guid=None):
    files = [("files", (r["file"], open(r["path"], "rb"), "application/octet-stream")) for r in recs]
    opts = []
    for r in recs:
        o = {"file": r["file"], "qty": r["qty"], "name": r["pid"], "material_sheet_id": r["mid"]}   # finishing: OSH
        # Cut's default ('none'), as in the set cart; asking for deburring raises DFM errors on the small parts
        if r["file"].lower().endswith(".dxf"):
            o["units"] = "mm"
        opts.append(o)
    data = {"parts": json.dumps(opts)}
    if order_guid:
        data["order_guid"] = order_guid
    try:
        return call("POST", "/api/partner/cart/create", files=files, data=data)
    finally:
        for _, (_, fh, _) in files:
            fh.close()


def process(part_id, recipe):
    return call("POST", "/api/arcify/process", json={"partId": part_id, "version": "latest", "recipe": recipe})


def summary(part_id):
    return call("QUERY", "/api/arcify/get_json", json={"partId": part_id, "version": "latest", "summary": True})


def holes_of(s):
    return s.get("holes") or [c for c in s.get("contours", []) if "center_in" in c]


def apply_features(part_id, r, out):
    """Give the new part's holes the features the set cart's part had, matched by center and diameter."""
    if not r["feats"]:
        return
    s = summary(part_id)
    units = s.get("native_units_per_inch", 25.4)
    new = holes_of(s)
    groups = {}
    for h in r["feats"]:
        c = h["center_in"]
        m = [n for n in new if abs(n["center_in"]["x"] - c["x"]) < TOL_IN and abs(n["center_in"]["y"] - c["y"]) < TOL_IN
             and abs(n.get("diameter_in", 0) - h.get("diameter_in", 0)) < TOL_IN]
        if len(m) != 1:
            raise RuntimeError(f"{r['pid']}: hole at ({c['x']}, {c['y']}) matched {len(m)} holes in the new upload")
        if h["hole_type"] == "HOLE_TYPE_TAP":
            key = ("tap", h["thread"])
        else:
            cs = h["countersink"]
            key = ("csk", round(cs["outside_diameter_in"] * units, 3), cs["angle_deg"], cs["side"])
        groups.setdefault(key, []).append(m[0]["contour_id"])
    for key, ids in groups.items():
        if key[0] == "tap":
            process(part_id, {"name": "setHoleFeature", "contourIds": ids, "holeType": "HOLE_TYPE_TAP"})
            process(part_id, {"name": "setHoleProperty", "contourIds": ids, "propertyName": "holeThread",
                              "propertyValue": key[1]})
        else:
            process(part_id, {"name": "setHoleFeature", "contourIds": ids, "holeType": "HOLE_TYPE_COUNTERSINK"})
            for prop, val in (("countersinkOutsideDiameter", key[1]), ("countersinkAngle", key[2]),
                              ("countersinkSide", key[3])):
                process(part_id, {"name": "setHoleProperty", "contourIds": ids, "propertyName": prop,
                                  "propertyValue": val})
    s2 = summary(part_id)
    got = {}
    for h in holes_of(s2):
        if h["hole_type"] != "HOLE_TYPE_STANDARD":
            got[h["hole_type"]] = got.get(h["hole_type"], 0) + 1
    want = {}
    for h in r["feats"]:
        want[h["hole_type"]] = want.get(h["hole_type"], 0) + 1
    out["features"] = dict(applied={f"{k[0]} {k[1]}" + (f" {k[2]} deg {k[3]}" if k[0] == "csk" else ""): len(v)
                                    for k, v in groups.items()}, check=dict(want=want, got=got, ok=want == got))
    if want != got:
        raise RuntimeError(f"{r['pid']}: features after processing {got}, wanted {want}")


def quote(order_guid):
    q = call("POST", "/api/order/quote", json={"order_guid": order_guid, "summary": True})
    return q


def main():
    OUT.mkdir(exist_ok=True)
    set_rec = json.loads((FT / "quotes" / "oshcut" / "set_FT-1_flat_set.json").read_text())
    parts = lean_parts()
    recs = {p: recipe_of(p, set_rec) for p in parts}
    for p, q in parts.items():
        if recs[p]["qty"] != q:
            raise SystemExit(f"{p}: qty {recs[p]['qty']} in the set record, {q} in quotes.csv")
    v1 = [p for p in parts if p not in V2_ONLY]
    v2 = [p for p in parts if p in V2_ONLY]
    res = dict(read_utc=dt.datetime.utcnow().isoformat(timespec="seconds") + "Z", parts={}, quotes={}, notes=[])
    guid = None
    try:
        for batch_name, batch in (("variant 1", v1), ("variant 2's blanks", v2)):
            for i in range(0, len(batch), 8):
                chunk = [recs[p] for p in batch[i:i + 8]]
                c = create(chunk, guid)
                guid = guid or c.get("order_guid")
                if not c.get("success", True) or not guid:
                    raise RuntimeError(f"cart create failed: {json.dumps(redact(c))[:400]}")
                for pr in c["parts"]:
                    rr = next(r for r in chunk if r["file"] == pr["file"])
                    out = dict(file=pr["file"], qty=pr.get("qty"), type=pr.get("type"), dfm_errors=pr.get("dfm_errors"),
                               dfm_warnings=pr.get("dfm_warnings"), warnings=pr.get("warnings"))
                    if pr.get("dfm_errors"):
                        res["notes"].append(f"{rr['pid']}: DFM errors {pr['dfm_errors']}")
                    apply_features(pr["part_id"], rr, out)
                    s = summary(pr["part_id"])
                    out["material"] = s.get("material")
                    out["bend_count"] = s.get("bend_count")
                    res["parts"][rr["pid"]] = out
            label = "variant 1" if batch_name == "variant 1" else "variant 2"
            res["quotes"][label] = quote(guid)
    except Exception as e:                                  # stop at the first failure; keep what was read
        res["notes"].append(f"stopped: {e}")
    res["log"] = LOG
    (OUT / "lean_carts.json").write_text(json.dumps(redact(res), indent=1))
    with open(OUT / "lean_carts.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cart", "lead", "ship_date", "business_days", "total_usd", "prices_valid_until", "read_utc"])
        for k, q in res["quotes"].items():
            for o in q.get("lead_options", []):
                w.writerow([k, o["name"], o["ship_date"], o.get("business_days"), f"{o['total_usd']:.2f}",
                            q.get("prices_valid_until", ""), res["read_utc"]])
    print(json.dumps({k: [(o["name"], o["total_usd"], o["ship_date"]) for o in q.get("lead_options", [])]
                      for k, q in res["quotes"].items()}, indent=1))
    print("notes:", res["notes"])
    return 0 if not any(n.startswith("stopped") for n in res["notes"]) else 1


if __name__ == "__main__":
    sys.exit(main())
