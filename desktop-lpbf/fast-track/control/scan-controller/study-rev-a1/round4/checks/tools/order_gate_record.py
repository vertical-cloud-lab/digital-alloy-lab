#!/usr/bin/env python3
"""Put the order gate's results (run_checks.sh, step order_gate) into one record.

    order_gate_record.py <order scratch dir> <yes|no: order files in the source folder's out/jlc/>
                         <exit of export.py check> <record|export|none> <exit of export.py gerbers jlc>
                         <sha256 of the board under test> <patches applied> <out.json>

"filed": export.py check on the BOM and placement file found in the source folder's out/jlc/, against this board.
"fresh": this board's own order files through the same gate. Either export.py's own record found in the source
folder's order/jlc/ (mode record: nothing is exported again, and the record counts only if its board_sha256 is the
board under test), or export.py gerbers jlc --dest <scratch> run here (mode export), or nothing (mode none: the source
folder has neither a record nor the out/ files export.py needs). Everything comes from export.py's own record
(order-checks.json); nothing is judged here except "refused with the source folder's own overrides", which reads the
record against the override file as it was before any patch.
"""
import csv
import hashlib
import json
import os
import sys

G, filed, rc_filed, mode, rc_fresh, board_sha, applied, outp = sys.argv[1:9]
O = os.path.dirname(outp)
own = {o["check"]: o for o in json.load(open(f"{G}/overrides_of_the_source_folder.json")).get("overrides", [])}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def landing(path):
    """The rows the cpl_landing check would not let through, from assembly_checks.json: part, what is wrong, the rotation
    in the placement file and the one JLC's footprint needs."""
    if not path or not os.path.exists(path):
        return []
    d = json.load(open(path))
    for r in d.get("results", []):
        if r["check"] == "cpl_landing":
            return [{k: x.get(k) for k in ("part", "kind", "cpl_rotation", "jlc_rotation_needed", "position_error_mm")}
                    for x in r["details"] if x.get("part") and x.get("kind") not in ("counts", "pin1_unverifiable")]
    return []


def record(path, rc, checks_json=None):
    if not os.path.exists(path):
        return {"ran": False, "why": "export.py left no record (exit %s); see the step's log" % (rc or "?")}
    r = json.load(open(path))
    rows = r["checks"]
    named = lambda rs: ["%s (%s)" % (x["check"], x["count"]) for x in rs]
    blocked_own = []
    for x in rows:
        o = own.get(x["check"])
        if x["status"] == "fail" and (o is None or (o.get("max_count") is not None and (x.get("count") or 0) > int(o["max_count"]))):
            blocked_own.append(x["check"])
    return {"ran": True, "exit": int(rc) if rc not in ("", None) else None, "passed": r["passed"],
            "written_utc": r.get("generated_utc"), "board_sha256": r.get("board_sha256"),
            "pass": [x["check"] for x in rows if x["status"] == "pass"],
            "warn": named([x for x in rows if x["status"] == "warn"]),
            "fail": named([x for x in rows if x["status"] == "fail"]),
            "fail_not_overridden": named([x for x in rows if x["state"].startswith("FAIL")]),
            "fail_summaries": {x["check"]: (x.get("summary") or "")[:300] for x in rows if x["status"] == "fail"},
            "overrides_used": [{"check": o["check"], "count_now": o.get("count_now"), "max_count": o.get("max_count"),
                                "by": o.get("by"), "date": o.get("date"), "from": o.get("source")} for o in r.get("overrides_used", [])],
            "refused_with_the_source_folders_own_overrides": blocked_own,
            "placement_rows_that_do_not_land": landing(checks_json),
            "checks": {x["check"]: {"status": x["status"], "count": x["count"], "state": x["state"], "summary": x["summary"]} for x in rows}}


def rows_of(path, key):
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {r[key]: r for r in csv.DictReader(f)}


def bom_by_ref(path):
    if not os.path.exists(path):
        return None
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for d in r["Designator"].split(","):
                out[d.strip()] = (r["Comment"], r["Footprint"], r["LCSC Part #"])
    return out


res = {"order_files_in_the_source_folders_out_jlc": filed == "yes", "patches_applied_to_the_scratch_copy": applied.split(),
       "overrides_in_the_source_folder": sorted(own), "own_order_files": mode, "board_sha256": board_sha,
       "order_zip_present": os.path.exists(f"{G}/fresh_record/scan-controller-gerbers.zip")}
res["filed"] = (record(f"{O}/order_gate_filed.json", rc_filed, f"{O}/assembly_checks_filed.json") if filed == "yes" else
                {"ran": False, "not_applicable": True,
                 "why": "the source folder files no out/jlc/ BOM and placement file (its order files are the ones in order/)"})
if mode == "record":
    fr = record(f"{O}/order_gate_fresh.json", "")
    fr["from"] = "the source folder's order/jlc/ record, written %s by export.py (not exported again)" % fr.get("written_utc")
    # the record names the files it judged: are they still the ones in the folder?
    named = json.load(open(f"{O}/order_gate_fresh.json")).get("files", {})
    fr["files_as_recorded"] = {n: (sha(f"{G}/fresh_record/{n}") == h if os.path.exists(f"{G}/fresh_record/{n}") else "not in the folder")
                               for n, h in named.items()}
    changed = [n for n, ok in fr["files_as_recorded"].items() if ok is not True]
    if fr.get("board_sha256") != board_sha:
        fr = {"ran": False, "stale_record": fr,
              "why": "the record in the source folder's order/jlc/ was written (%s) for another state of the board (sha256 %s..., "
                     "this board is %s...): export again" % (fr.get("written_utc"), str(fr.get("board_sha256"))[:12], board_sha[:12])}
    elif not fr.get("checks"):
        fr = {"ran": False, "why": "the record in the source folder's order/jlc/ lists no checks"}
    elif changed:
        fr = {"ran": False, "stale_record": fr,
              "why": "the record in the source folder's order/jlc/ does not describe the files beside it (%s): export again" % ", ".join(changed)}
    res["fresh"] = fr
elif mode == "export":
    fr = record(f"{O}/order_gate_fresh.json", rc_fresh, f"{O}/assembly_checks_fresh.json")
    fr["from"] = "exported in scratch by this run (export.py gerbers jlc --dest)"
    res["fresh"] = fr
else:
    res["fresh"] = {"ran": False,
                    "why": "the source folder has no order record yet (order/jlc/order-checks.json, written by "
                           "`export.py gerbers jlc --dest order`), and not its own out/jlc_parts.json and "
                           "out/jlc_footprint_check/result.json to export with in scratch"}
a, c = rows_of(f"{G}/filed/scan-controller-cpl.csv", "Designator"), rows_of(f"{G}/fresh_record/scan-controller-cpl.csv", "Designator")
ba, bc = bom_by_ref(f"{G}/filed/scan-controller-bom.csv"), bom_by_ref(f"{G}/fresh_record/scan-controller-bom.csv")
if a is not None and c is not None and ba is not None and bc is not None:
    res["fresh_against_filed"] = {
        "placement_rows_filed": len(a), "placement_rows_fresh": len(c),
        "placement_rows_that_differ": sorted(k for k in a if k in c and a[k] != c[k]),
        "placement_rows_only_filed": sorted(set(a) - set(c)), "placement_rows_only_fresh": sorted(set(c) - set(a)),
        "bom_parts_that_differ": {k: {"filed": ba[k], "fresh": bc[k]} for k in sorted(ba) if k in bc and ba[k] != bc[k]},
        "bom_parts_only_filed": sorted(set(ba) - set(bc)), "bom_parts_only_fresh": sorted(set(bc) - set(ba))}
json.dump(res, open(outp, "w"), indent=1)
for k in ("filed", "fresh"):
    r = res[k]
    print(k + ":", {q: r[q] for q in ("ran", "exit", "passed", "fail", "fail_not_overridden", "warn", "from") if q in r}, r.get("why", ""))
print("fresh against filed:", {k: (v if not isinstance(v, dict) else list(v)) for k, v in res.get("fresh_against_filed", {}).items()})
